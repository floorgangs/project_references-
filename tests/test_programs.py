"""Test các trang program (mục 3.C): tạo, bài dự kiến, ghi buổi tập từ program, tuân thủ, báo cáo, so sánh."""
from datetime import date, timedelta

TODAY = date.today()


def create_program(db_conn, name="Test block", start=None, weeks=2, per_week=3, status="active", rating=None):
    start = start or TODAY - timedelta(days=13)
    cur = db_conn.execute(
        "INSERT INTO programs (name, goal, start_date, duration_weeks, sessions_per_week, status, rating) "
        "VALUES (?, 'goal', ?, ?, ?, ?, ?)",
        (name, start.isoformat(), weeks, per_week, status, rating),
    )
    db_conn.commit()
    return cur.lastrowid


def plan(db_conn, program_id, exercise_id, sets=3, reps=10):
    cur = db_conn.execute(
        "INSERT INTO program_exercises (program_id, exercise_id, target_sets, target_reps) VALUES (?, ?, ?, ?)",
        (program_id, exercise_id, sets, reps))
    db_conn.commit()
    return cur.lastrowid


def test_create_program_and_end_date_is_calculated(client, db_conn):
    response = client.post("/programs/new", data={
        "name": "Pull block", "goal": "More pull-ups", "start_date": "2026-01-05",
        "duration_weeks": "6", "sessions_per_week": "3",
    })
    assert response.status_code == 302
    html = client.get(response.headers["Location"]).get_data(as_text=True)
    assert "2026-01-05 → 2026-02-15" in html


def test_invalid_program_is_rejected(client, db_conn):
    response = client.post("/programs/new", data={
        "name": "", "start_date": "2026-01-05", "duration_weeks": "0", "sessions_per_week": "9",
    })
    html = response.get_data(as_text=True)
    assert response.status_code == 400
    assert "Name is required." in html
    assert "Duration (weeks) must be greater than 0." in html
    assert "Sessions per week must be at most 7." in html


def test_add_edit_and_remove_planned_exercise(client, db_conn, push_up_id):
    program_id = create_program(db_conn)
    client.post(f"/programs/{program_id}/exercises",
                data={"exercise_id": push_up_id, "target_sets": "4", "target_reps": "12"})
    item = db_conn.execute("SELECT * FROM program_exercises").fetchone()
    assert (item["target_sets"], item["target_reps"]) == (4, 12)

    duplicate = client.post(f"/programs/{program_id}/exercises",
                            data={"exercise_id": push_up_id, "target_sets": "3", "target_reps": "10"})
    assert duplicate.status_code == 400
    assert "already planned" in duplicate.get_data(as_text=True)

    client.post(f"/programs/{program_id}/exercises/{item['id']}/edit",
                data={"exercise_id": push_up_id, "target_sets": "5", "target_reps": "8"})
    assert db_conn.execute("SELECT target_sets FROM program_exercises").fetchone()[0] == 5

    client.post(f"/programs/{program_id}/exercises/{item['id']}/delete")
    assert db_conn.execute("SELECT COUNT(*) FROM program_exercises").fetchone()[0] == 0


def test_planned_exercise_of_another_program_is_404(client, db_conn, push_up_id):
    first = create_program(db_conn, "First")
    second = create_program(db_conn, "Second")
    item_id = plan(db_conn, first, push_up_id)
    assert client.get(f"/programs/{second}/exercises/{item_id}/edit").status_code == 404


def test_detail_page_links_to_prefilled_workout_form(client, db_conn, push_up_id):
    program_id = create_program(db_conn)
    plan(db_conn, program_id, push_up_id, sets=4, reps=12)
    html = client.get(f"/programs/{program_id}").get_data(as_text=True)
    assert f"/workouts/new?program_id={program_id}&amp;exercise_id={push_up_id}&amp;sets=4&amp;reps=12" in html
    form = client.get(f"/workouts/new?program_id={program_id}").get_data(as_text=True)
    assert f'<option value="{program_id}" selected>' in form


def test_progress_and_adherence_on_detail_page(client, db_conn, push_up_id, make_workout):
    program_id = create_program(db_conn, start=TODAY - timedelta(days=13), weeks=4, per_week=3)
    for days_ago in (12, 10, 8):        # 3 buổi trong 14 ngày đầu
        make_workout(push_up_id, (TODAY - timedelta(days=days_ago)).isoformat(), program_id=program_id)
    make_workout(push_up_id, (TODAY - timedelta(days=8)).isoformat(), program_id=program_id)  # cùng ngày → vẫn 1 buổi
    html = client.get(f"/programs/{program_id}").get_data(as_text=True)
    assert "Day 14 of 28" in html
    # Dự kiến đến hôm nay = 3 × 14 / 7 = 6 buổi → 3/6 = 50%; toàn program = 3/12 = 25%
    assert "3 sessions done of ~6.0 planned so far" in html
    assert "50%" in html and "3 of 12 planned sessions" in html and "25%" in html


def test_report_is_hidden_until_finished_then_shows_comparison(client, db_conn, push_up_id, make_workout):
    program_id = create_program(db_conn, start=TODAY - timedelta(days=13), weeks=4)
    plan(db_conn, program_id, push_up_id)
    make_workout(push_up_id, (TODAY - timedelta(days=13)).isoformat(), sets=1, reps=20, program_id=program_id, is_test=1)
    make_workout(push_up_id, TODAY.isoformat(), sets=1, reps=25, program_id=program_id, is_test=1)

    early = client.get(f"/programs/{program_id}/report")
    assert early.status_code == 302                     # chưa hết hạn, chưa bấm Finish

    finish = client.post(f"/programs/{program_id}/finish")
    assert finish.headers["Location"].endswith(f"/programs/{program_id}/report")
    row = db_conn.execute("SELECT status, finished_date FROM programs").fetchone()
    assert (row["status"], row["finished_date"]) == ("completed", TODAY.isoformat())

    html = client.get(f"/programs/{program_id}/report").get_data(as_text=True)
    assert "+5" in html and "+25%" in html               # 20 → 25 = +25%


def test_report_opens_automatically_after_end_date(client, db_conn):
    program_id = create_program(db_conn, start=TODAY - timedelta(days=30), weeks=2)
    assert client.get(f"/programs/{program_id}/report").status_code == 200


def test_review_is_saved_and_validated(client, db_conn):
    program_id = create_program(db_conn, start=TODAY - timedelta(days=30), weeks=2)
    bad = client.post(f"/programs/{program_id}/review", data={"rating": "9", "decision": "maybe"})
    assert bad.status_code == 400
    client.post(f"/programs/{program_id}/review", data={"rating": "4", "decision": "adjust", "review": "Good"})
    row = db_conn.execute("SELECT rating, decision, review, status FROM programs").fetchone()
    assert tuple(row) == (4, "adjust", "Good", "completed")


def test_completed_programs_can_be_sorted(client, db_conn, push_up_id, make_workout):
    old = TODAY - timedelta(days=60)
    big = create_program(db_conn, "Big gains", start=old, status="completed", rating=2)
    small = create_program(db_conn, "Small gains", start=old, status="completed", rating=5)
    for program_id, final in ((big, 30), (small, 21)):
        plan(db_conn, program_id, push_up_id)
        make_workout(push_up_id, old.isoformat(), sets=1, reps=20, program_id=program_id, is_test=1)
        make_workout(push_up_id, (old + timedelta(days=13)).isoformat(), sets=1, reps=final,
                     program_id=program_id, is_test=1)

    by_improvement = client.get("/programs/?sort=improvement&dir=desc").get_data(as_text=True)
    assert by_improvement.index("Big gains") < by_improvement.index("Small gains")      # +50% trước +5%
    by_rating = client.get("/programs/?sort=rating&dir=desc").get_data(as_text=True)
    assert by_rating.index("Small gains") < by_rating.index("Big gains")                # 5/5 trước 2/5


def test_deleting_program_keeps_workouts(client, db_conn, push_up_id, make_workout):
    program_id = create_program(db_conn)
    make_workout(push_up_id, TODAY.isoformat(), program_id=program_id)
    client.post(f"/programs/{program_id}/delete")
    assert db_conn.execute("SELECT COUNT(*) FROM programs").fetchone()[0] == 0
    assert db_conn.execute("SELECT program_id FROM workouts").fetchone()[0] is None
