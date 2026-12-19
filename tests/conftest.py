"""conftest.py: fixture dùng chung cho mọi test.

Mỗi test có một database SQLite tạm riêng (trong thư mục tmp_path của pytest),
nên các test không ảnh hưởng nhau và không đụng tới instance/calilog.db thật.
"""
import pytest
from werkzeug.security import generate_password_hash

import db
from app import create_app

TEST_PASSWORD = "test-password-123"


def set_password(database_path, password=TEST_PASSWORD):
    """Đặt mật khẩu thẳng vào database test. Dùng hash pbkdf2 ít vòng cho test chạy nhanh
    (app thật dùng mặc định của werkzeug, chậm hơn nhiều để khó dò mật khẩu)."""
    conn = db.connect(database_path)
    conn.execute("UPDATE profile SET password_hash = ? WHERE id = 1",
                 (generate_password_hash(password, method="pbkdf2:sha256:1000"),))
    conn.commit()
    conn.close()


def make_app(tmp_path, csrf=False, with_password=True):
    """Tạo app với database tạm riêng. Mặc định tắt CSRF cho gọn (test CSRF bật lại) và đã có mật khẩu."""
    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "test-secret-key",
        "DATABASE": str(tmp_path / "test.db"),
        "UPLOAD_FOLDER": str(tmp_path / "uploads"),
        "WTF_CSRF_ENABLED": csrf,
    })
    if with_password:
        set_password(app.config["DATABASE"])
    return app


@pytest.fixture
def app(tmp_path):
    """App dùng database tạm, đã đặt mật khẩu TEST_PASSWORD, CSRF tắt."""
    return make_app(tmp_path)


@pytest.fixture
def client(app):
    """Trình duyệt giả ĐÃ đăng nhập (đánh dấu thẳng vào phiên cho nhanh; luồng đăng nhập thật có test riêng)."""
    client = app.test_client()
    with client.session_transaction() as sess:
        sess["logged_in"] = True
    return client


@pytest.fixture
def anon_client(app):
    """Trình duyệt giả CHƯA đăng nhập."""
    return app.test_client()


@pytest.fixture
def db_conn(app):
    """Kết nối thẳng tới database tạm của test: để chuẩn bị dữ liệu và kiểm tra kết quả."""
    conn = db.connect(app.config["DATABASE"])
    yield conn
    conn.close()


@pytest.fixture
def push_up_id(db_conn):
    """Một bài tập tính theo số lần (reps)."""
    cur = db_conn.execute("INSERT INTO exercises (name, category, unit) VALUES ('Push-up', 'push', 'reps')")
    db_conn.commit()
    return cur.lastrowid


@pytest.fixture
def plank_id(db_conn):
    """Một bài tập tính theo giây (seconds)."""
    cur = db_conn.execute("INSERT INTO exercises (name, category, unit) VALUES ('Plank', 'core', 'seconds')")
    db_conn.commit()
    return cur.lastrowid


def add_workout(conn, exercise_id, day, sets=3, reps=10, note=None, program_id=None, is_test=0):
    """Thêm nhanh một bản ghi tập vào database test; trả về id."""
    cur = conn.execute(
        "INSERT INTO workouts (date, exercise_id, sets, reps, note, program_id, is_test) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (day, exercise_id, sets, reps, note, program_id, is_test),
    )
    conn.commit()
    return cur.lastrowid


@pytest.fixture
def make_workout(db_conn):
    """Trả về hàm add_workout đã gắn sẵn kết nối database test."""
    def _make(exercise_id, day, **kwargs):
        return add_workout(db_conn, exercise_id, day, **kwargs)
    return _make
