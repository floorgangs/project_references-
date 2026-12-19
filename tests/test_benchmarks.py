"""Test các trang test thể lực (mục 3.F): ghi kết quả, xếp mức, banner ngưỡng tạm, dòng ghi chú."""
from datetime import date

import pytest

BANNER = "Reference values not verified"
DISCLAIMER = "Levels are not medical advice"


def bench_id(db_conn, name):
    return db_conn.execute("SELECT id FROM benchmark_tests WHERE name = ?", (name,)).fetchone()[0]


def set_profile(db_conn, sex="male", age=23):
    db_conn.execute("UPDATE profile SET sex = ?, birth_year = ? WHERE id = 1", (sex, date.today().year - age))
    db_conn.commit()


def add_result(client, test_id, value, day=None, note=""):
    return client.post("/benchmarks/results/new", data={
        "test_id": str(test_id), "date": day or date.today().isoformat(), "value": str(value), "note": note})


def test_overview_without_results(client):
    html = client.get("/benchmarks/").get_data(as_text=True)
    assert "Max push-ups" in html and "Knee-to-wall ankle mobility" in html
    assert "Not tested yet" in html
    assert DISCLAIMER in html          # dòng ghi chú luôn hiện
    assert BANNER not in html          # chưa có mức nào được tính → chưa dùng ngưỡng nào


def test_result_gets_level_and_placeholder_banner(client, db_conn):
    set_profile(db_conn)
    push_ups = bench_id(db_conn, "Max push-ups")
    response = add_result(client, push_ups, 26)
    assert response.status_code == 302 and response.headers["Location"].endswith(f"/benchmarks/{push_ups}")

    overview = client.get("/benchmarks/").get_data(as_text=True)
    assert 'class="level level-3">Good<' in overview           # 26 ≥ 25 (ngưỡng tạm cho nam 18–29)
    assert "Athlete at 40 reps" in overview                     # mức kế tiếp
    assert BANNER in overview and DISCLAIMER in overview

    detail = client.get(f"/benchmarks/{push_ups}").get_data(as_text=True)
    assert BANNER in detail and "Placeholder" in detail and "<strong>26</strong> reps" in detail


def test_detail_shows_banner_even_without_results(client, db_conn):
    set_profile(db_conn)
    html = client.get(f"/benchmarks/{bench_id(db_conn, 'Plank hold')}").get_data(as_text=True)
    assert "Reference values" in html and BANNER in html and DISCLAIMER in html


def test_no_level_without_profile(client, db_conn):
    add_result(client, bench_id(db_conn, "Max pull-ups"), 8)
    html = client.get("/benchmarks/").get_data(as_text=True)
    assert "Set your sex and birth year in your profile" in html
    assert BANNER not in html and DISCLAIMER in html


@pytest.mark.parametrize("field, value, message", [
    ("value", "abc", "Result must be a number."),
    ("value", "-1", "Result must be at least 0."),
    ("value", "5000", "Result must be at most 1000."),
    ("value", "", "Result is required."),
    ("date", "2999-01-01", "Date cannot be in the future."),
    ("test_id", "999", "Please choose a test from the list."),
    ("test_id", "", "Test is required."),
])
def test_invalid_result_is_rejected_and_values_kept(client, db_conn, field, value, message):
    data = {"test_id": str(bench_id(db_conn, "Max push-ups")), "date": "2026-01-10", "value": "20",
            "note": "keep me"}
    data[field] = value
    response = client.post("/benchmarks/results/new", data=data)
    html = response.get_data(as_text=True)
    assert response.status_code == 400
    assert message in html and 'value="keep me"' in html
    assert db_conn.execute("SELECT COUNT(*) FROM benchmark_results").fetchone()[0] == 0


def test_sit_and_reach_accepts_negative_values(client, db_conn):
    assert add_result(client, bench_id(db_conn, "Sit-and-reach"), "-4,5").status_code == 302
    assert db_conn.execute("SELECT value FROM benchmark_results").fetchone()[0] == -4.5


def test_edit_and_delete_result(client, db_conn):
    plank = bench_id(db_conn, "Plank hold")
    add_result(client, plank, 60, day="2026-01-10")
    result_id = db_conn.execute("SELECT id FROM benchmark_results").fetchone()[0]
    assert 'value="60"' in client.get(f"/benchmarks/results/{result_id}/edit").get_data(as_text=True)

    client.post(f"/benchmarks/results/{result_id}/edit",
                data={"test_id": str(plank), "date": "2026-01-11", "value": "75", "note": ""})
    assert tuple(db_conn.execute("SELECT date, value FROM benchmark_results").fetchone()) == ("2026-01-11", 75.0)

    assert client.get(f"/benchmarks/results/{result_id}/delete").status_code == 405     # chỉ nhận POST
    response = client.post(f"/benchmarks/results/{result_id}/delete")
    assert response.headers["Location"].endswith(f"/benchmarks/{plank}")
    assert db_conn.execute("SELECT COUNT(*) FROM benchmark_results").fetchone()[0] == 0


def test_prefilled_test_from_query_string(client, db_conn):
    cooper = bench_id(db_conn, "Cooper 12-minute run")
    html = client.get(f"/benchmarks/results/new?test_id={cooper}").get_data(as_text=True)
    assert f'<option value="{cooper}" selected>' in html


def test_unknown_ids_return_404(client):
    assert client.get("/benchmarks/999").status_code == 404
    assert client.get("/benchmarks/results/999/edit").status_code == 404
    assert client.post("/benchmarks/results/999/delete").status_code == 404
