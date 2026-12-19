"""Test thang kỹ năng (mục 3.G, tùy chọn): bậc hiện tại, đánh dấu / bỏ đánh dấu, kiểm tra ngày."""
from services.skills import ladder_summary


def steps(*positions):
    return [{"id": p, "position": p, "name": f"Step {p}"} for p in positions]


def test_summary_not_started():
    summary = ladder_summary(steps(1, 2, 3), {})
    assert summary["current"] is None and summary["next"]["id"] == 1
    assert (summary["achieved"], summary["total"]) == (0, 3)


def test_current_step_is_the_highest_achieved_even_with_gaps():
    summary = ladder_summary(steps(1, 2, 3, 4, 5), {1: "2026-01-01", 3: "2026-03-01"})
    assert summary["current"]["id"] == 3 and summary["next"]["id"] == 4 and summary["achieved"] == 2


def test_top_of_the_ladder_has_no_next_step():
    summary = ladder_summary(steps(1, 2), {2: "2026-01-01"})
    assert summary["current"]["id"] == 2 and summary["next"] is None


def step_id(db_conn, ladder, position):
    return db_conn.execute("SELECT s.id FROM skill_steps s JOIN skill_ladders l ON l.id = s.ladder_id "
                           "WHERE l.name = ? AND s.position = ?", (ladder, position)).fetchone()[0]


def progress_rows(db_conn):
    return db_conn.execute("SELECT step_id, achieved_date, note FROM skill_progress").fetchall()


def test_index_lists_the_four_ladders(client):
    html = client.get("/skills/").get_data(as_text=True)
    for name in ("Front lever", "Planche", "Handstand", "Muscle-up", "Tuck front lever", "Strict muscle-up"):
        assert name in html
    assert "Mark achieved" in html and "not started" in html


def test_mark_update_and_undo_a_step(client, db_conn):
    tuck = step_id(db_conn, "Front lever", 1)
    response = client.post(f"/skills/steps/{tuck}/achieve", data={"achieved_date": "2026-03-01", "note": "5 s"})
    assert response.status_code == 302 and response.headers["Location"] == "/skills/#ladder-1"
    assert [tuple(r) for r in progress_rows(db_conn)] == [(tuck, "2026-03-01", "5 s")]
    html = client.get("/skills/").get_data(as_text=True)
    assert "Current: <strong>Tuck front lever</strong>" in html and "✓ 2026-03-01" in html

    client.post(f"/skills/steps/{tuck}/achieve", data={"achieved_date": "2026-02-20"})    # sửa ngày, không thêm dòng
    assert [tuple(r) for r in progress_rows(db_conn)] == [(tuck, "2026-02-20", None)]

    client.post(f"/skills/steps/{tuck}/undo")
    assert progress_rows(db_conn) == []


def test_lower_steps_are_not_marked_automatically(client, db_conn):
    straddle = step_id(db_conn, "Front lever", 4)
    client.post(f"/skills/steps/{straddle}/achieve", data={"achieved_date": "2026-03-01"})
    assert len(progress_rows(db_conn)) == 1
    assert "Current: <strong>Straddle front lever</strong>" in client.get("/skills/").get_data(as_text=True)


def test_future_or_missing_date_is_rejected(client, db_conn):
    lean = step_id(db_conn, "Planche", 1)
    future = client.post(f"/skills/steps/{lean}/achieve", data={"achieved_date": "2999-01-01"})
    assert future.status_code == 400 and "Date cannot be in the future." in future.get_data(as_text=True)
    missing = client.post(f"/skills/steps/{lean}/achieve", data={"achieved_date": ""})
    assert missing.status_code == 400 and "Date is required." in missing.get_data(as_text=True)
    assert progress_rows(db_conn) == []


def test_unknown_step_returns_404(client):
    assert client.post("/skills/steps/999/achieve", data={"achieved_date": "2026-01-01"}).status_code == 404
    assert client.post("/skills/steps/999/undo").status_code == 404
    assert client.get("/skills/steps/1/achieve").status_code == 405     # chỉ nhận POST
