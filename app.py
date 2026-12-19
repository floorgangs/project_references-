"""app.py: điểm khởi động của CaliLog: tạo app Flask, cấu hình, đăng ký các blueprint.

Chạy: python app.py   rồi mở http://127.0.0.1:5000
"""
import os
import secrets
from datetime import date

from flask import Flask, render_template
from flask_wtf.csrf import CSRFError, CSRFProtect

import db
from blueprints import auth, benchmarks, body, dashboard, exercises, photos, programs, skills, workouts
from constants import CATEGORIES
from services.standards import is_placeholder

csrf = CSRFProtect()


def load_secret_key(instance_path):
    """Lấy SECRET_KEY từ biến môi trường CALILOG_SECRET_KEY; nếu không có thì đọc file
    instance/secret_key (lần chạy đầu tự tạo khóa ngẫu nhiên và lưu vào file đó)."""
    from_env = os.environ.get("CALILOG_SECRET_KEY")
    if from_env:
        return from_env
    key_file = os.path.join(instance_path, "secret_key")
    if not os.path.exists(key_file):
        with open(key_file, "w", encoding="utf-8") as f:
            f.write(secrets.token_hex(32))
    with open(key_file, encoding="utf-8") as f:
        return f.read().strip()


def create_app(test_config=None):
    """Tạo và cấu hình app. `test_config` dùng trong pytest để trỏ sang database tạm."""
    app = Flask(__name__, instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)
    # Bỏ dòng trống do các thẻ {% ... %} của Jinja để lại, cho HTML sinh ra dễ đọc hơn
    app.jinja_env.trim_blocks = True
    app.jinja_env.lstrip_blocks = True

    app.config.from_mapping(
        DATABASE=os.path.join(app.instance_path, "calilog.db"),
        UPLOAD_FOLDER=os.path.join(app.instance_path, "uploads"),
        MAX_CONTENT_LENGTH=5 * 1024 * 1024,  # tối đa 5 MB cho mỗi request (dùng cho upload ảnh)
        STANDARDS_CSV=os.path.join(app.root_path, "data", "standards.csv"),
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if test_config:
        app.config.update(test_config)
    if not app.config.get("SECRET_KEY"):
        app.config["SECRET_KEY"] = load_secret_key(app.instance_path)

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    db.init_app(app)
    csrf.init_app(app)

    app.register_blueprint(auth.bp)
    app.register_blueprint(dashboard.bp)
    app.register_blueprint(workouts.bp)
    app.register_blueprint(exercises.bp)
    app.register_blueprint(programs.bp)
    app.register_blueprint(body.bp)
    app.register_blueprint(photos.bp)
    app.register_blueprint(benchmarks.bp)
    app.register_blueprint(skills.bp)

    register_error_handlers(app)
    register_template_helpers(app)
    app.after_request(add_security_headers)
    return app


def add_security_headers(response):
    """Thêm vài header bảo mật cơ bản vào mọi response."""
    response.headers.setdefault("X-Content-Type-Options", "nosniff")  # trình duyệt không tự đoán kiểu file
    response.headers.setdefault("X-Frame-Options", "DENY")            # trang khác không nhúng được app (clickjacking)
    response.headers.setdefault("Referrer-Policy", "same-origin")     # không gửi URL của app sang trang web khác
    return response


def register_error_handlers(app):
    """Trang lỗi thân thiện cho 404 (không tìm thấy), 413 (file quá lớn), 400 (thiếu CSRF token)."""

    @app.errorhandler(404)
    def not_found(error):
        # id hoặc đường dẫn không tồn tại.
        return render_template("errors/404.html"), 404

    @app.errorhandler(413)
    def too_large(error):
        # Request lớn hơn MAX_CONTENT_LENGTH (5 MB), ví dụ upload ảnh quá lớn.
        return render_template("errors/413.html"), 413

    @app.errorhandler(CSRFError)
    def csrf_failed(error):
        # Form POST thiếu token CSRF hoặc token sai / hết hạn: không lưu gì cả.
        return render_template("errors/csrf.html", reason=error.description), 400


def register_template_helpers(app):
    """Bộ lọc và biến dùng chung trong mọi template."""

    @app.template_filter("unit_short")
    def unit_short(unit):
        # Viết tắt đơn vị khi hiển thị: "seconds" → "s".
        return "s" if unit == "seconds" else unit

    @app.template_filter("percent")
    def percent(value):
        # Hiện phần trăm làm tròn: 91.4 → "91%"; không có số liệu (None) → "—".
        return "—" if value is None else f"{value:.0f}%"

    @app.template_filter("signed")
    def signed(value, suffix=""):
        # Hiện số kèm dấu: 4 → "+4", -2.5 → "-2.5", 66.7 → "+66.7%" (với suffix="%").
        return "—" if value is None else f"{value:+g}{suffix}"

    @app.template_filter("num")
    def num(value):
        # Số gọn: 26.0 → "26", 9.5 → "9.5", None → "—".
        return "—" if value is None else f"{value:g}"

    # Nguồn ngưỡng là PLACEHOLDER (chưa kiểm chứng)?
    app.add_template_filter(is_placeholder, "is_placeholder")

    @app.context_processor
    def inject_globals():
        # Biến dùng được trong mọi template: ngày hôm nay (giới hạn ô chọn ngày) và danh sách nhóm bài.
        return {"today_iso": date.today().isoformat(), "CATEGORIES": CATEGORIES}


if __name__ == "__main__":
    # Server phát triển, chỉ nghe trên máy này (127.0.0.1). debug=True: tự tải lại khi sửa code.
    create_app().run(host="127.0.0.1", port=5000, debug=True)
