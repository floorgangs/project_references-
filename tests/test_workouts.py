"""Test phần ghi buổi tập (mục 3.A): thêm/sửa/xóa, kiểm tra dữ liệu nhập, lọc, quản lý bài tập, CSV."""
import re
from datetime import date, timedelta

import pytest


def valid_form(ex_id, **changes):
    """Dữ liệu form hợp lệ; truyền tham số để đổi từng ô."""
    data = {"date": "2026-01-05", "exercise_id": str(ex_id), "sets": "3", "reps": "12", "note": "keep me"}
    data.update(changes)
    return data


def count_workouts(db_conn):
    return db_conn.execute("SELECT COUNT(*) FROM workouts").fetchone()[0]


def test_create_workout(client, db_conn, push_up_id):
    response = client.post("/workouts/new", data=valid_form(push_up_id, is_test="1"))
    assert response.status_code == 302
    row = db_conn.execute("SELECT * FROM workouts").fetchone()
    assert (row["date"], row["sets"], row["reps"], row["note"], row["is_test"]) == ("2026-01-05", 3, 12, "keep me", 1)


@pytest.mark.parametrize("field, value, message", [
    ("sets", "0", "Sets must be greater than 0."),
    ("sets", "-2", "Sets must be greater than 0."),
    ("reps", "0", "Reps must be greater than 0."),
    ("reps", "abc", "Reps must be a whole number."),
    ("date", "", "Date is required."),
    ("exercise_id", "", "Exercise is required."),
])
def test_invalid_input_shows_flash_and_keeps_values(client, db_conn, push_up_id, field, value, message):
    response = client.post("/workouts/new", data=valid_form(push_up_id, **{field: value}))
    html = response.get_data(as_text=True)
    assert response.status_code == 400
    assert message in html                 # flash message báo lỗi
    assert "keep me" in html               # ô ghi chú vẫn giữ giá trị đã nhập
    assert count_workouts(db_conn) == 0    # không lưu gì


def test_seconds_exercise_uses_seconds_label_in_errors(client, plank_id):
    response = client.post("/workouts/new", data=valid_form(plank_id, reps="0"))
    assert "Seconds must be greater than 0." in response.get_data(as_text=True)


def test_future_date_is_rejected(client, db_conn, push_up_id):
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    response = client.post("/workouts/new", data=valid_form(push_up_id, date=tomorrow))
    assert response.status_code == 400
    assert "cannot be in the future" in response.get_data(as_text=True)
    assert count_workouts(db_conn) == 0


def test_edit_workout(client, db_conn, push_up_id, make_workout):
    workout_id = make_workout(push_up_id, "2026-01-05", reps=10)
    assert client.get(f"/workouts/{workout_id}/edit").status_code == 200
    response = client.post(f"/workouts/{workout_id}/edit", data=valid_form(push_up_id, reps="15"))
    assert response.status_code == 302
    assert db_conn.execute("SELECT reps FROM workouts WHERE id = ?", (workout_id,)).fetchone()[0] == 15


def test_unknown_id_returns_404(client):
    assert client.get("/workouts/9999/edit").status_code == 404
    assert client.post("/workouts/9999/edit", data={}).status_code == 404
    assert client.post("/workouts/9999/delete").status_code == 404


def test_delete_only_accepts_post(client, db_conn, push_up_id, make_workout):
    workout_id = make_workout(push_up_id, "2026-01-05")
    assert client.get(f"/workouts/{workout_id}/delete").status_code == 405
    assert client.post(f"/workouts/{workout_id}/delete").status_code == 302
    assert count_workouts(db_conn) == 0


def test_delete_form_has_confirmation(client, push_up_id, make_workout):
    make_workout(push_up_id, "2026-01-05")
    html = client.get("/workouts/").get_data(as_text=True)
    assert 'data-confirm="Delete this workout record?"' in html


def test_list_filters_by_exercise_and_date_newest_first(client, push_up_id, plank_id, make_workout):
    make_workout(push_up_id, "2026-01-01")
    make_workout(push_up_id, "2026-02-01")
    make_workout(push_up_id, "2026-03-01")
    make_workout(plank_id, "2026-02-15")
    url = f"/workouts/?exercise_id={push_up_id}&date_from=2026-01-15&date_to=2026-03-31"
    html = client.get(url).get_data(as_text=True)
    assert "2026-02-01" in html and "2026-03-01" in html
    assert "2026-01-01" not in html          # trước khoảng ngày
    assert "2026-02-15" not in html          # bài khác
    assert html.index("2026-03-01") < html.index("2026-02-01")  # mới nhất nằm trên


def test_prefill_from_query_string(client, push_up_id):
    html = client.get(f"/workouts/new?exercise_id={push_up_id}&sets=4&reps=8").get_data(as_text=True)
    assert re.search(r'name="sets"[^>]*value="4"', html)
    assert re.search(rf'<option value="{push_up_id}"[^>]*selected', html)
    assert "Reps (per set)" in html  # nhãn theo đơn vị của bài đang chọn


# ---- Quản lý bài tập ----

def test_cannot_delete_exercise_with_workouts(client, db_conn, push_up_id, make_workout):
    make_workout(push_up_id, "2026-01-05")
    html = client.post(f"/exercises/{push_up_id}/delete", follow_redirects=True).get_data(as_text=True)
    assert "Cannot delete &#39;Push-up&#39;: it has 1 workout records" in html
    assert db_conn.execute("SELECT COUNT(*) FROM exercises").fetchone()[0] == 1


def test_can_delete_unused_exercise(client, db_conn, push_up_id):
    client.post(f"/exercises/{push_up_id}/delete")
    assert db_conn.execute("SELECT COUNT(*) FROM exercises").fetchone()[0] == 0


def test_duplicate_exercise_name_is_rejected_case_insensitive(client, push_up_id):
    response = client.post("/exercises/new", data={"name": "push-UP", "category": "push", "unit": "reps"})
    assert response.status_code == 400
    assert "already exists" in response.get_data(as_text=True)


def test_cannot_change_unit_of_exercise_with_workouts(client, db_conn, push_up_id, make_workout):
    make_workout(push_up_id, "2026-01-05")
    response = client.post(f"/exercises/{push_up_id}/edit",
                           data={"name": "Push-up", "category": "push", "unit": "seconds"})
    assert response.status_code == 400
    assert db_conn.execute("SELECT unit FROM exercises").fetchone()[0] == "reps"


def test_add_and_rename_exercise(client, db_conn):
    client.post("/exercises/new", data={"name": "Muscle-up", "category": "pull", "unit": "reps"})
    exercise_id = db_conn.execute("SELECT id FROM exercises WHERE name = 'Muscle-up'").fetchone()[0]
    client.post(f"/exercises/{exercise_id}/edit", data={"name": "Bar muscle-up", "category": "skill", "unit": "reps"})
    row = db_conn.execute("SELECT name, category FROM exercises WHERE id = ?", (exercise_id,)).fetchone()
    assert (row["name"], row["category"]) == ("Bar muscle-up", "skill")


# ---- Xuất CSV (mục 3.I) ----

def test_export_csv_contains_all_records(client, push_up_id, make_workout):
    make_workout(push_up_id, "2026-01-05", note="Tập tốt, hơi mệt")
    make_workout(push_up_id, "2026-01-07")
    response = client.get("/workouts/export.csv")
    assert response.status_code == 200
    assert response.headers["Content-Type"].startswith("text/csv")
    assert "attachment" in response.headers["Content-Disposition"]
    lines = response.data.decode("utf-8-sig").splitlines()
    assert lines[0] == "date,exercise,category,unit,sets,reps_or_seconds,is_test,program,note"
    assert len(lines) == 3
    assert '"Tập tốt, hơi mệt"' in lines[1]
