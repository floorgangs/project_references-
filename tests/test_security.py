"""Test bảo mật (mục 3.H và 5): SQL injection và CSRF. Test đăng nhập nằm ở test_auth.py."""
import re

import db
from conftest import TEST_PASSWORD, make_app

INJECTION = "x'); DROP TABLE workouts; --"


def test_sql_injection_in_note_is_stored_verbatim(client, db_conn, push_up_id):
    response = client.post("/workouts/new", data={
        "date": "2026-01-05", "exercise_id": str(push_up_id), "sets": "3", "reps": "10", "note": INJECTION,
    })
    assert response.status_code == 302
    # Chuỗi được lưu nguyên văn (không bị chạy như câu SQL) và bảng workouts vẫn còn
    assert db_conn.execute("SELECT note FROM workouts").fetchone()["note"] == INJECTION
    # Trang danh sách vẫn mở được; chuỗi hiện ra đã được escape (dấu ' thành &#39;)
    page = client.get("/workouts/")
    assert page.status_code == 200
    assert "x&#39;); DROP TABLE workouts; --" in page.get_data(as_text=True)


def test_sql_injection_in_filters_is_ignored(client, push_up_id, make_workout):
    make_workout(push_up_id, "2026-01-05")
    response = client.get("/workouts/?exercise_id=1 OR 1=1&date_from=' OR '1'='1")
    assert response.status_code == 200
    assert "2026-01-05" in response.get_data(as_text=True)  # bộ lọc sai định dạng bị bỏ qua


def test_sql_injection_in_login_password_does_not_log_in(anon_client):
    response = anon_client.post("/login", data={"password": "' OR '1'='1"})
    assert response.status_code == 400


def csrf_token(client, url):
    """Lấy token CSRF từ form trên trang (như trình duyệt thật)."""
    html = client.get(url).get_data(as_text=True)
    return re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)


def count_exercises(app):
    conn = db.connect(app.config["DATABASE"])
    count = conn.execute("SELECT COUNT(*) FROM exercises").fetchone()[0]
    conn.close()
    return count


def test_post_without_csrf_token_is_rejected(tmp_path):
    """App bật CSRF như khi chạy thật: mọi POST thiếu token (hoặc token sai) bị từ chối với mã 400."""
    app = make_app(tmp_path, csrf=True)
    client = app.test_client()

    # Ngay cả form đăng nhập cũng cần token
    assert client.post("/login", data={"password": TEST_PASSWORD}).status_code == 400
    token = csrf_token(client, "/login")
    assert client.post("/login", data={"password": TEST_PASSWORD, "csrf_token": token}).status_code == 302

    exercise = {"name": "Muscle-up", "category": "pull", "unit": "reps"}
    missing = client.post("/exercises/new", data=exercise)
    assert missing.status_code == 400 and "security token" in missing.get_data(as_text=True)
    assert client.post("/exercises/new", data=dict(exercise, csrf_token="forged-token")).status_code == 400
    assert count_exercises(app) == 0                            # không có gì được lưu

    token = csrf_token(client, "/exercises/new")
    assert client.post("/exercises/new", data=dict(exercise, csrf_token=token)).status_code == 302
    assert count_exercises(app) == 1

    # Đăng xuất cũng cần token: trang web khác không thể tự đăng xuất bạn
    assert client.post("/logout").status_code == 400
