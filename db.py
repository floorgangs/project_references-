"""db.py: mở/đóng kết nối SQLite và tạo database mới.

Quy tắc: mọi câu SQL trong app đều là chuỗi cố định, giá trị truyền vào bằng tham số `?`.
"""
import os
import sqlite3

from flask import abort, current_app, g

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB_PATH = os.path.join(BASE_DIR, "instance", "calilog.db")
SCHEMA_FILE = os.path.join(BASE_DIR, "schema.sql")
REFERENCE_DATA_FILE = os.path.join(BASE_DIR, "reference_data.sql")


def connect(db_path):
    """Mở một kết nối mới: mỗi dòng trả về đọc được theo tên cột, và bật kiểm tra khóa ngoại."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def get_db():
    """Lấy kết nối của request hiện tại (tạo ở lần gọi đầu, dùng lại trong cả request)."""
    if "db" not in g:
        g.db = connect(current_app.config["DATABASE"])
    return g.db


def close_db(error=None):
    """Đóng kết nối khi request kết thúc."""
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def create_database(db_path):
    """Tạo database mới: chạy schema.sql rồi nạp dữ liệu tham chiếu (bài test, thang kỹ năng)."""
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    conn = connect(db_path)
    try:
        with open(SCHEMA_FILE, encoding="utf-8") as f:
            conn.executescript(f.read())
        with open(REFERENCE_DATA_FILE, encoding="utf-8") as f:
            conn.executescript(f.read())
        conn.commit()
    finally:
        conn.close()


def fetch_one_or_404(sql, params=()):
    """Chạy câu SELECT lấy một dòng; không có dòng nào thì dừng request với lỗi 404."""
    row = get_db().execute(sql, params).fetchone()
    if row is None:
        abort(404)
    return row


def init_app(app):
    """Gắn database vào app: tự đóng kết nối sau mỗi request, tự tạo database nếu chưa có file."""
    app.teardown_appcontext(close_db)
    if not os.path.exists(app.config["DATABASE"]):
        create_database(app.config["DATABASE"])
