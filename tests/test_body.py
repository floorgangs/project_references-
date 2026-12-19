"""Test chỉ số cơ thể và hồ sơ (mục 3.D): BMI, tổng hợp theo năm, lọc năm, cân nặng gần một ngày nhất."""
from datetime import date

from services.body import bmi, nearest_metric, yearly_summary


def test_bmi():
    assert bmi(70, 175) == 22.9          # 70 ÷ 1.75² = 22.86
    assert bmi(68.5, 172) == 23.2
    assert bmi(70, None) is None         # chưa có chiều cao trong hồ sơ


def test_yearly_summary():
    rows = [(date(2025, 1, 5), 72.0, 84.0), (date(2025, 6, 1), 68.0, None), (date(2025, 12, 28), 70.0, 80.0),
            (date(2026, 3, 1), 69.5, None)]
    summary = yearly_summary(rows)
    assert summary[0] == {"year": 2026, "count": 1, "avg": 69.5, "min": 69.5, "max": 69.5, "avg_waist": None}
    assert summary[1] == {"year": 2025, "count": 3, "avg": 70.0, "min": 68.0, "max": 72.0, "avg_waist": 82.0}


def test_nearest_metric_before_or_after_and_ties():
    metrics = [(date(2026, 1, 1), 70.0), (date(2026, 1, 11), 71.0), (date(2026, 1, 21), 72.0)]
    assert nearest_metric(metrics, date(2026, 1, 13)) == (date(2026, 1, 11), 71.0, 2)
    assert nearest_metric(metrics, date(2026, 1, 19)) == (date(2026, 1, 21), 72.0, 2)
    assert nearest_metric(metrics, date(2026, 1, 16)) == (date(2026, 1, 11), 71.0, 5)  # cách đều → lấy lần trước
    assert nearest_metric([], date(2026, 1, 16)) is None


def test_profile_is_saved_and_validated(client, db_conn):
    bad = client.post("/profile", data={"height_cm": "20", "birth_year": "1800", "sex": "x",
                                        "weekly_session_target": "9"})
    html = bad.get_data(as_text=True)
    assert bad.status_code == 400
    assert "Height (cm) must be at least 50." in html and "Weekly session target must be at most 7." in html
    client.post("/profile", data={"height_cm": "172", "birth_year": "2003", "sex": "male",
                                  "weekly_session_target": "4"})
    row = db_conn.execute("SELECT height_cm, birth_year, sex, weekly_session_target FROM profile").fetchone()
    assert tuple(row) == (172.0, 2003, "male", 4)


def test_body_metric_crud_and_bmi(client, db_conn):
    db_conn.execute("UPDATE profile SET height_cm = 175")
    db_conn.commit()
    assert client.post("/body/new", data={"date": "2026-01-04", "weight_kg": "70", "waist_cm": ""}).status_code == 302
    row = db_conn.execute("SELECT id, weight_kg, waist_cm FROM body_metrics").fetchone()
    assert (row["weight_kg"], row["waist_cm"]) == (70.0, None)        # vòng eo được để trống
    assert "22.9" in client.get("/body/").get_data(as_text=True)       # BMI hiện ra

    client.post(f"/body/{row['id']}/edit", data={"date": "2026-01-04", "weight_kg": "71,5", "waist_cm": "80"})
    assert db_conn.execute("SELECT weight_kg FROM body_metrics").fetchone()[0] == 71.5   # nhận cả dấu phẩy
    client.post(f"/body/{row['id']}/delete")
    assert db_conn.execute("SELECT COUNT(*) FROM body_metrics").fetchone()[0] == 0


def test_invalid_weight_is_rejected(client):
    response = client.post("/body/new", data={"date": "2026-01-04", "weight_kg": "abc", "note": "keep"})
    assert response.status_code == 400
    assert "Weight (kg) must be a number." in response.get_data(as_text=True)


def test_year_filter_and_summary(client, db_conn):
    db_conn.executemany("INSERT INTO body_metrics (date, weight_kg) VALUES (?, ?)",
                        [("2025-03-02", 72.0), ("2025-09-07", 68.0), ("2026-02-01", 69.0)])
    db_conn.commit()
    html = client.get("/body/?year=2025").get_data(as_text=True)
    entries = html[html.index("<strong>Entries</strong>"):]
    assert "2025-03-02" in entries and "2026-02-01" not in entries
    assert "70.0 kg" in html          # trung bình năm 2025 trong bảng tổng hợp
