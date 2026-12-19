"""conftest.py: fixture dùng chung cho mọi test.

Mỗi test có một database SQLite tạm riêng (trong thư mục tmp_path của pytest),
nên các test không ảnh hưởng nhau và không đụng tới instance/calilog.db thật.
"""
import pytest

import db
from app import create_app


@pytest.fixture
def app(tmp_path):
    """App dùng database tạm. CSRF tắt cho gọn; test CSRF tự bật lại trong app riêng."""
    return create_app({
        "TESTING": True,
        "SECRET_KEY": "test-secret-key",
        "DATABASE": str(tmp_path / "test.db"),
        "UPLOAD_FOLDER": str(tmp_path / "uploads"),
        "WTF_CSRF_ENABLED": False,
    })


@pytest.fixture
def client(app):
    """Trình duyệt giả để gửi request tới app."""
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
