"""Smoke test: nạp dữ liệu demo, đăng nhập qua trang /login, rồi GET mọi route nhận GET; tất cả phải trả về 200,
trừ /login và /setup trả về 302 vì đã đăng nhập (xem ASSUMPTIONS.md, mục 5.1).

Test tự duyệt app.url_map, nên thêm route mới mà quên khai báo id mẫu ở ids_for_url()
thì test sẽ báo lỗi KeyError, nhắc mình cập nhật.
"""
import io
from datetime import date

from flask import url_for
from PIL import Image

import db
import seed_demo
from conftest import TEST_PASSWORD

# Đã đăng nhập thì 2 trang này chuyển hướng (302) thay vì hiện form: trang login về dashboard,
# trang setup bị khóa vì đã có mật khẩu.
EXPECTED_REDIRECTS = {"auth.login", "auth.setup"}


def ids_for_url(conn):
    """Một giá trị có thật cho từng tham số xuất hiện trong URL (vd. <int:workout_id>)."""
    def first(sql, params=()):
        return conn.execute(sql, params).fetchone()[0]

    # Dùng program đã xong để trang báo cáo cuối đợt cũng trả về 200
    program_id = first("SELECT MIN(id) FROM programs WHERE status = 'completed'")
    return {
        "workout_id": first("SELECT MIN(id) FROM workouts"),
        "exercise_id": first("SELECT MIN(id) FROM exercises"),
        "program_id": program_id,
        "item_id": first("SELECT MIN(id) FROM program_exercises WHERE program_id = ?", (program_id,)),
        "metric_id": first("SELECT MIN(id) FROM body_metrics"),
        "photo_id": first("SELECT MIN(id) FROM photos"),
        "test_id": first("SELECT MIN(id) FROM benchmark_tests"),
        "result_id": first("SELECT MIN(id) FROM benchmark_results"),
    }


def upload_two_photos(client):
    """Dữ liệu demo không có ảnh, nên upload 2 ảnh thật để trang ảnh và trang so sánh có nội dung."""
    for name in ("front.png", "side.png"):
        buffer = io.BytesIO()
        Image.new("RGB", (6, 8), (90, 90, 90)).save(buffer, format="PNG")
        buffer.seek(0)
        response = client.post("/photos/upload", data={"date": date.today().isoformat(), "photo": (buffer, name)},
                               content_type="multipart/form-data")
        assert response.status_code == 302


def test_every_get_page_returns_200(app, anon_client):
    conn = db.connect(app.config["DATABASE"])
    seed_demo.seed(conn, date.today())   # mật khẩu test đã có sẵn nên seed không đổi mật khẩu
    client = anon_client
    response = client.post("/login", data={"password": TEST_PASSWORD})
    assert response.status_code == 302 and response.headers["Location"] == "/", "login failed"
    upload_two_photos(client)
    ids = ids_for_url(conn)
    conn.close()

    checked = []
    for rule in app.url_map.iter_rules():
        if "GET" not in rule.methods or rule.endpoint == "static":
            continue
        values = {name: ids[name] for name in rule.arguments}
        with app.test_request_context():
            url = url_for(rule.endpoint, **values)
        response = client.get(url)
        expected = 302 if rule.endpoint in EXPECTED_REDIRECTS else 200
        assert response.status_code == expected, f"GET {url} returned {response.status_code}"
        checked.append(url)
    assert len(checked) >= 30
