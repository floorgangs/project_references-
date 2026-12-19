"""Test bảo mật (mục 3.H và 5): SQL injection. Các test CSRF/đăng nhập được thêm ở giai đoạn 6."""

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
