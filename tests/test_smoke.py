"""Smoke test: nạp dữ liệu demo, rồi GET mọi route nhận GET; tất cả phải trả về 200.

Test tự duyệt app.url_map, nên thêm route mới mà quên khai báo id mẫu ở ids_for_url()
thì test sẽ báo lỗi KeyError, nhắc mình cập nhật.
"""
import io
from datetime import date

from flask import url_for
from PIL import Image

import db
import seed_demo

# Route chưa trả về 200 ở giai đoạn này (nếu có, sẽ bỏ dần).
TEMPORARY_REDIRECTS = set()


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


def test_every_get_page_returns_200(app, client):
    conn = db.connect(app.config["DATABASE"])
    seed_demo.seed(conn, date.today())
    upload_two_photos(client)
    ids = ids_for_url(conn)
    conn.close()

    checked = []
    for rule in app.url_map.iter_rules():
        if "GET" not in rule.methods or rule.endpoint == "static" or rule.endpoint in TEMPORARY_REDIRECTS:
            continue
        values = {name: ids[name] for name in rule.arguments}
        with app.test_request_context():
            url = url_for(rule.endpoint, **values)
        response = client.get(url)
        assert response.status_code == 200, f"GET {url} returned {response.status_code}"
        checked.append(url)
    assert len(checked) >= 5
