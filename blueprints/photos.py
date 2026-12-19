"""photos.py: ảnh thể trạng: upload (kiểm tra nội dung), thư viện theo năm, xem ảnh, so sánh 2 ảnh.

Ảnh lưu trong instance/uploads/ với tên ngẫu nhiên (uuid), KHÔNG nằm trong static/,
nên chỉ xem được qua route /photos/<id>/file (route này cần đăng nhập như mọi trang khác).
"""
import os
import uuid
from datetime import date

from flask import Blueprint, current_app, flash, redirect, render_template, request, send_from_directory, url_for

from blueprints.helpers import clean_text, parse_date
from db import fetch_one_or_404, get_db
from services import body, images

bp = Blueprint("photos", __name__, url_prefix="/photos")


def load_weights():
    """Mọi lần cân, dạng (ngày, cân nặng), để tìm lần cân gần ngày chụp ảnh nhất."""
    return [(date.fromisoformat(r["date"]), r["weight_kg"])
            for r in get_db().execute("SELECT date, weight_kg FROM body_metrics ORDER BY date")]


@bp.route("/")
def index():
    """Thư viện ảnh, nhóm theo năm (mới nhất trước)."""
    groups = {}
    for photo in get_db().execute("SELECT id, date, note FROM photos ORDER BY date DESC, id DESC"):
        groups.setdefault(photo["date"][:4], []).append(photo)
    return render_template("photos/index.html", groups=groups)


@bp.route("/upload", methods=["GET", "POST"])
def upload():
    """Upload ảnh: chỉ nhận ảnh JPG/PNG/WEBP thật (kiểm tra cả đuôi lẫn nội dung), tối đa 5 MB, lưu tên ngẫu nhiên."""
    if request.method == "POST":
        errors = []
        photo_date = parse_date(request.form.get("date"), "Date", errors)
        note = clean_text(request.form.get("note"), "Note", errors, max_length=500)
        file = request.files.get("photo")
        image_ext = None
        if file is None or not file.filename:
            errors.append("Please choose an image file.")
        elif not images.has_allowed_extension(file.filename):
            errors.append("Only JPG, PNG or WEBP images are accepted.")
        else:
            image_ext = images.detect_image_type(file.stream)
            if image_ext is None:
                errors.append("This file is not a valid JPG, PNG or WEBP image (its content was checked, "
                              "not just its name).")
        if errors:
            for message in errors:
                flash(message, "error")
            return render_template("photos/upload.html", form=request.form), 400

        # Tên file do app tự đặt (uuid + đuôi theo nội dung thật), không dùng tên người dùng gửi lên
        stored_filename = f"{uuid.uuid4().hex}.{image_ext}"
        folder = current_app.config["UPLOAD_FOLDER"]
        os.makedirs(folder, exist_ok=True)
        file.save(os.path.join(folder, stored_filename))
        db = get_db()
        db.execute("INSERT INTO photos (date, stored_filename, note) VALUES (?, ?, ?)",
                   (photo_date, stored_filename, note))
        db.commit()
        flash("Photo uploaded.", "success")
        return redirect(url_for("photos.index"))
    return render_template("photos/upload.html", form={"date": date.today().isoformat()})


@bp.route("/<int:photo_id>/file")
def file(photo_id):
    """Trả về file ảnh từ instance/uploads/ (không có link trực tiếp trong static/)."""
    photo = fetch_one_or_404("SELECT stored_filename FROM photos WHERE id = ?", (photo_id,))
    response = send_from_directory(current_app.config["UPLOAD_FOLDER"], photo["stored_filename"])
    response.headers["Cache-Control"] = "private, max-age=3600"  # chỉ trình duyệt của bạn được lưu đệm
    return response


@bp.route("/<int:photo_id>/edit", methods=["GET", "POST"])
def edit(photo_id):
    """Sửa ngày chụp và ghi chú của ảnh (không thay file)."""
    photo = fetch_one_or_404("SELECT * FROM photos WHERE id = ?", (photo_id,))
    if request.method == "POST":
        errors = []
        photo_date = parse_date(request.form.get("date"), "Date", errors)
        note = clean_text(request.form.get("note"), "Note", errors, max_length=500)
        if errors:
            for message in errors:
                flash(message, "error")
            return render_template("photos/edit.html", photo=photo, form=request.form), 400
        db = get_db()
        db.execute("UPDATE photos SET date = ?, note = ? WHERE id = ?", (photo_date, note, photo_id))
        db.commit()
        flash("Photo updated.", "success")
        return redirect(url_for("photos.index"))
    return render_template("photos/edit.html", photo=photo, form=dict(photo))


@bp.route("/<int:photo_id>/delete", methods=["POST"])
def delete(photo_id):
    """Xóa ảnh: xóa cả dòng trong database lẫn file trên đĩa."""
    photo = fetch_one_or_404("SELECT * FROM photos WHERE id = ?", (photo_id,))
    db = get_db()
    db.execute("DELETE FROM photos WHERE id = ?", (photo_id,))
    db.commit()
    try:
        os.remove(os.path.join(current_app.config["UPLOAD_FOLDER"], photo["stored_filename"]))
    except FileNotFoundError:
        pass  # file đã mất từ trước: vẫn coi như xóa xong
    flash("Photo deleted.", "success")
    return redirect(url_for("photos.index"))


@bp.route("/compare")
def compare():
    """So sánh 2 ảnh cạnh nhau (?a=id&b=id), kèm ngày chụp và cân nặng ghi gần nhất với từng ngày đó.
    Mặc định: ảnh cũ nhất và ảnh mới nhất."""
    photos = get_db().execute("SELECT id, date, note FROM photos ORDER BY date, id").fetchall()
    if len(photos) < 2:
        return render_template("photos/compare.html", photos=photos, sides=None)

    by_id = {p["id"]: p for p in photos}
    a_id = request.args.get("a", type=int)
    b_id = request.args.get("b", type=int)
    if a_id not in by_id:
        a_id = photos[0]["id"]
    if b_id not in by_id:
        b_id = photos[-1]["id"]

    weights = load_weights()
    sides = []
    for photo_id in (a_id, b_id):
        photo = by_id[photo_id]
        sides.append({"photo": photo, "weight": body.nearest_metric(weights, date.fromisoformat(photo["date"]))})
    return render_template("photos/compare.html", photos=photos, sides=sides, a_id=a_id, b_id=b_id)
