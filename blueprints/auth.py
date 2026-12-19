"""auth.py: đăng nhập cho một người dùng duy nhất: đặt mật khẩu lần đầu (setup), đăng nhập, đăng xuất,
đổi mật khẩu. Mọi trang khác đều yêu cầu đăng nhập (xem require_login bên dưới).

Mật khẩu chỉ lưu dạng hash (werkzeug.security), không bao giờ lưu bản gốc.
"""
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from blueprints.helpers import safe_next_url
from db import get_db

bp = Blueprint("auth", __name__)

# Các trang mở được khi chưa đăng nhập: trang đăng nhập, trang setup và file tĩnh (CSS, JS)
PUBLIC_ENDPOINTS = {"auth.login", "auth.setup", "static"}
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128


def stored_hash():
    """Hash mật khẩu đang lưu trong hồ sơ; None nếu chưa đặt mật khẩu (lần chạy đầu)."""
    return get_db().execute("SELECT password_hash FROM profile WHERE id = 1").fetchone()["password_hash"]


def validate_new_password(password, confirm, errors):
    """Mật khẩu mới: 8–128 ký tự và gõ lại khớp. Không cắt khoảng trắng (khoảng trắng cũng là ký tự hợp lệ)."""
    password = password or ""
    if len(password) < MIN_PASSWORD_LENGTH:
        errors.append(f"Password must be at least {MIN_PASSWORD_LENGTH} characters.")
    elif len(password) > MAX_PASSWORD_LENGTH:
        errors.append(f"Password must be at most {MAX_PASSWORD_LENGTH} characters.")
    elif password != (confirm or ""):
        errors.append("The two passwords do not match.")
    return password


def start_session():
    """Đăng nhập: xóa phiên cũ (tránh tấn công cố định phiên) rồi đánh dấu đã đăng nhập."""
    session.clear()
    session["logged_in"] = True


@bp.before_app_request
def require_login():
    """Chạy trước MỌI request: chưa có mật khẩu → trang setup; chưa đăng nhập → trang đăng nhập."""
    if request.endpoint in PUBLIC_ENDPOINTS:
        return None
    if stored_hash() is None:
        return redirect(url_for("auth.setup"))
    if not session.get("logged_in"):
        # Nhớ trang đang muốn mở để đăng nhập xong quay lại đúng trang đó (chỉ với GET)
        next_url = request.full_path.rstrip("?") if request.method == "GET" else None
        return redirect(url_for("auth.login", next=next_url))
    return None


@bp.route("/setup", methods=["GET", "POST"])
def setup():
    """Lần chạy đầu: đặt mật khẩu. Khi đã có mật khẩu thì trang này bị khóa (chuyển sang trang đăng nhập)."""
    if stored_hash() is not None:
        return redirect(url_for("auth.login"))
    if request.method == "POST":
        errors = []
        password = validate_new_password(request.form.get("password"), request.form.get("confirm"), errors)
        if errors:
            for message in errors:
                flash(message, "error")
            return render_template("auth/setup.html"), 400
        db = get_db()
        # "AND password_hash IS NULL": nếu có ai đặt mật khẩu trước một tích tắc thì không ghi đè
        cur = db.execute("UPDATE profile SET password_hash = ? WHERE id = 1 AND password_hash IS NULL",
                         (generate_password_hash(password),))
        db.commit()
        if cur.rowcount == 0:
            return redirect(url_for("auth.login"))
        start_session()
        flash("Password set. Welcome to CaliLog!", "success")
        return redirect(url_for("dashboard.index"))
    return render_template("auth/setup.html")


@bp.route("/login", methods=["GET", "POST"])
def login():
    """Đăng nhập bằng mật khẩu (app chỉ có một người dùng nên không cần tên đăng nhập)."""
    current = stored_hash()
    if current is None:
        return redirect(url_for("auth.setup"))
    if session.get("logged_in"):
        return redirect(url_for("dashboard.index"))
    if request.method == "POST":
        next_url = safe_next_url(request.form.get("next"))
        if check_password_hash(current, request.form.get("password") or ""):
            start_session()
            return redirect(next_url or url_for("dashboard.index"))
        flash("Wrong password.", "error")
        return render_template("auth/login.html", next=next_url), 400
    return render_template("auth/login.html", next=safe_next_url(request.args.get("next")))


@bp.route("/logout", methods=["POST"])
def logout():
    """Đăng xuất (chỉ nhận POST có token CSRF, để trang web khác không thể đăng xuất bạn)."""
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("auth.login"))


@bp.route("/account/password", methods=["GET", "POST"])
def change_password():
    """Đổi mật khẩu: phải nhập đúng mật khẩu hiện tại."""
    if request.method == "POST":
        errors = []
        if not check_password_hash(stored_hash(), request.form.get("current_password") or ""):
            errors.append("Current password is wrong.")
        password = validate_new_password(request.form.get("password"), request.form.get("confirm"), errors)
        if errors:
            for message in errors:
                flash(message, "error")
            return render_template("auth/change_password.html"), 400
        db = get_db()
        db.execute("UPDATE profile SET password_hash = ? WHERE id = 1", (generate_password_hash(password),))
        db.commit()
        start_session()
        flash("Password changed.", "success")
        return redirect(url_for("dashboard.index"))
    return render_template("auth/change_password.html")
