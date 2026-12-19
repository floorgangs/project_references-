"""body.py: hồ sơ cá nhân và chỉ số cơ thể (cân nặng, vòng eo, BMI, biểu đồ, tổng hợp theo năm)."""
from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for

from blueprints.helpers import clean_text, parse_date, parse_float, parse_int
from db import fetch_one_or_404, get_db
from services import body

bp = Blueprint("body", __name__)

METRICS_SQL = "SELECT id, date, weight_kg, waist_cm, note FROM body_metrics ORDER BY date DESC, id DESC"


def load_profile():
    """Đọc dòng hồ sơ duy nhất (id = 1)."""
    return get_db().execute("SELECT * FROM profile WHERE id = 1").fetchone()


def validate_metric(form):
    """Kiểm tra form chỉ số cơ thể: ngày (không ở tương lai), cân nặng 20–400 kg, vòng eo 30–300 cm (có thể trống)."""
    errors = []
    data = {
        "date": parse_date(form.get("date"), "Date", errors),
        "weight_kg": parse_float(form.get("weight_kg"), "Weight (kg)", errors, min_value=20, max_value=400),
        "waist_cm": parse_float(form.get("waist_cm"), "Waist (cm)", errors, min_value=30, max_value=300,
                                required=False),
        "note": clean_text(form.get("note"), "Note", errors, max_length=500),
    }
    return data, errors


@bp.route("/profile", methods=["GET", "POST"])
def profile():
    """Hồ sơ: chiều cao (để tính BMI), năm sinh và giới tính (để xếp mức test thể lực), số buổi mục tiêu mỗi tuần."""
    current = load_profile()
    if request.method == "POST":
        errors = []
        height = parse_float(request.form.get("height_cm"), "Height (cm)", errors, min_value=50, max_value=250,
                             required=False)
        birth_year = parse_int(request.form.get("birth_year"), "Birth year", errors, min_value=1900,
                               max_value=date.today().year, required=False)
        sex = request.form.get("sex") or None
        if sex not in (None, "male", "female"):
            errors.append("Please choose male or female (or leave it empty).")
        target = parse_int(request.form.get("weekly_session_target"), "Weekly session target", errors,
                           min_value=1, max_value=7)
        if errors:
            for message in errors:
                flash(message, "error")
            return render_template("body/profile.html", form=request.form), 400
        db = get_db()
        db.execute("UPDATE profile SET height_cm = ?, birth_year = ?, sex = ?, weekly_session_target = ? WHERE id = 1",
                   (height, birth_year, sex, target))
        db.commit()
        flash("Profile saved.", "success")
        return redirect(url_for("body.profile"))
    form = dict(current)
    if form["height_cm"] is not None:
        form["height_cm"] = f"{form['height_cm']:g}"  # 172.0 → "172"
    return render_template("body/profile.html", form=form)


@bp.route("/body/")
def index():
    """Chỉ số cơ thể: số mới nhất + BMI, bảng tổng hợp theo năm, biểu đồ cân nặng và vòng eo (lọc theo năm)."""
    db = get_db()
    profile_row = load_profile()
    rows = db.execute(METRICS_SQL).fetchall()
    all_years = sorted({int(r["date"][:4]) for r in rows}, reverse=True)
    year = request.args.get("year", type=int)
    if year not in all_years:
        year = None  # None = mọi năm

    height = profile_row["height_cm"]
    shown = [r for r in rows if year is None or r["date"].startswith(str(year))]
    entries = [dict(r, bmi=body.bmi(r["weight_kg"], height)) for r in shown]
    # Lần ghi mới nhất (không phụ thuộc năm đang lọc), kèm BMI
    latest = dict(rows[0], bmi=body.bmi(rows[0]["weight_kg"], height)) if rows else None
    latest_waist = next((r for r in rows if r["waist_cm"] is not None), None)  # eo không đo mỗi lần
    chronological = list(reversed(shown))
    weight_chart = {"label": "Weight", "unit": "kg",
                    "points": [{"x": r["date"], "y": r["weight_kg"]} for r in chronological]}
    waist_chart = {"label": "Waist", "unit": "cm",
                   "points": [{"x": r["date"], "y": r["waist_cm"]} for r in chronological if r["waist_cm"]]}

    return render_template(
        "body/index.html",
        profile=profile_row,
        latest=latest,
        latest_waist=latest_waist,
        entries=entries,
        years=all_years,
        year=year,
        summary=body.yearly_summary(
            (date.fromisoformat(r["date"]), r["weight_kg"], r["waist_cm"]) for r in rows),
        weight_chart=weight_chart,
        waist_chart=waist_chart,
    )


@bp.route("/body/new", methods=["GET", "POST"])
def create():
    """Thêm một lần ghi chỉ số cơ thể."""
    if request.method == "POST":
        data, errors = validate_metric(request.form)
        if errors:
            for message in errors:
                flash(message, "error")
            return render_template("body/form.html", form=request.form, title="Add body metrics"), 400
        db = get_db()
        db.execute("INSERT INTO body_metrics (date, weight_kg, waist_cm, note) VALUES (?, ?, ?, ?)",
                   (data["date"], data["weight_kg"], data["waist_cm"], data["note"]))
        db.commit()
        flash("Body metrics saved.", "success")
        return redirect(url_for("body.index"))
    return render_template("body/form.html", form={"date": date.today().isoformat()}, title="Add body metrics")


@bp.route("/body/<int:metric_id>/edit", methods=["GET", "POST"])
def edit(metric_id):
    """Sửa một lần ghi chỉ số cơ thể; id không tồn tại → 404."""
    row = fetch_one_or_404("SELECT * FROM body_metrics WHERE id = ?", (metric_id,))
    if request.method == "POST":
        data, errors = validate_metric(request.form)
        if errors:
            for message in errors:
                flash(message, "error")
            return render_template("body/form.html", form=request.form, title="Edit body metrics"), 400
        db = get_db()
        db.execute("UPDATE body_metrics SET date = ?, weight_kg = ?, waist_cm = ?, note = ? WHERE id = ?",
                   (data["date"], data["weight_kg"], data["waist_cm"], data["note"], metric_id))
        db.commit()
        flash("Body metrics updated.", "success")
        return redirect(url_for("body.index"))
    return render_template("body/form.html", form=dict(row), title="Edit body metrics")


@bp.route("/body/<int:metric_id>/delete", methods=["POST"])
def delete(metric_id):
    """Xóa một lần ghi chỉ số cơ thể (chỉ nhận POST)."""
    fetch_one_or_404("SELECT id FROM body_metrics WHERE id = ?", (metric_id,))
    db = get_db()
    db.execute("DELETE FROM body_metrics WHERE id = ?", (metric_id,))
    db.commit()
    flash("Entry deleted.", "success")
    return redirect(url_for("body.index"))
