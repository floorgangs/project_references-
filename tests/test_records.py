"""Test bảng kỷ lục và flash "🏆 New PR" (mục 3.B.3)."""


def post_workout(client, exercise_id, reps, day="2026-02-01"):
    return client.post("/workouts/new", data={
        "date": day, "exercise_id": str(exercise_id), "sets": "3", "reps": str(reps),
    }, follow_redirects=True).get_data(as_text=True)


def test_first_record_is_not_a_new_pr(client, push_up_id):
    html = post_workout(client, push_up_id, 12)
    assert "Workout saved." in html
    assert "New PR" not in html


def test_beating_the_record_shows_new_pr(client, push_up_id, make_workout):
    make_workout(push_up_id, "2026-01-05", reps=12)
    html = post_workout(client, push_up_id, 13)
    assert "🏆 New PR: Push-up, 13 reps in one set (previous best: 12 reps)." in html


def test_equal_or_lower_is_not_a_new_pr(client, push_up_id, make_workout):
    make_workout(push_up_id, "2026-01-05", reps=12)
    assert "New PR" not in post_workout(client, push_up_id, 12)
    assert "New PR" not in post_workout(client, push_up_id, 8)


def test_record_of_another_exercise_does_not_count(client, push_up_id, plank_id, make_workout):
    make_workout(plank_id, "2026-01-05", reps=90)
    make_workout(push_up_id, "2026-01-05", reps=10)
    assert "New PR" in post_workout(client, push_up_id, 11)


def test_editing_a_record_above_the_best_shows_new_pr(client, push_up_id, make_workout):
    make_workout(push_up_id, "2026-01-05", reps=12)
    workout_id = make_workout(push_up_id, "2026-01-07", reps=10)
    html = client.post(f"/workouts/{workout_id}/edit", data={
        "date": "2026-01-07", "exercise_id": str(push_up_id), "sets": "3", "reps": "14",
    }, follow_redirects=True).get_data(as_text=True)
    assert "🏆 New PR" in html


def test_pr_table_shows_best_and_first_date(client, push_up_id, plank_id, make_workout):
    make_workout(push_up_id, "2026-01-05", reps=12)
    make_workout(push_up_id, "2026-01-09", reps=15)
    make_workout(push_up_id, "2026-01-20", reps=15)   # bằng kỷ lục: ngày đạt vẫn là lần đầu
    make_workout(plank_id, "2026-01-06", reps=95)
    html = client.get("/").get_data(as_text=True)
    table = html[html.index("Personal records"):]
    assert "15 reps</td>" in table and "2026-01-09" in table and "2026-01-20" not in table
    assert "95 s</td>" in table
