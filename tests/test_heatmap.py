"""Test heatmap (mục 3.B.1–2): mức màu, hình dạng lưới, chọn năm, số liệu thống kê."""
from datetime import date

import pytest

from services.heatmap import build_heatmap, display_range, legend_labels, level_for_sets, summary_stats

TODAY = date(2026, 12, 19)  # thứ Bảy


@pytest.mark.parametrize("sets, level", [
    (0, 0), (1, 1), (5, 1), (6, 2), (11, 2), (12, 3), (17, 3), (18, 4), (60, 4),
])
def test_color_level_by_total_sets(sets, level):
    assert level_for_sets(sets) == level


def test_legend_matches_thresholds():
    assert legend_labels() == ["0", "1–5", "6–11", "12–17", "18+"]


def test_last_365_days_grid_shape():
    start, end = display_range(None, TODAY)
    weeks = build_heatmap({}, start, end, TODAY)
    assert all(len(week["cells"]) == 7 for week in weeks)          # 7 hàng
    assert len(weeks) == 53                                          # khoảng 53 cột
    assert weeks[0]["cells"][0]["date"].weekday() == 0               # hàng đầu là thứ Hai
    shown = [cell for week in weeks for cell in week["cells"] if cell["in_range"]]
    assert len(shown) == 365
    assert shown[0]["date"] == date(2025, 12, 20) and shown[-1]["date"] == TODAY


def test_selected_year_shows_whole_calendar_year():
    start, end = display_range(2024, TODAY)
    weeks = build_heatmap({}, start, end, TODAY)
    shown = [cell for week in weeks for cell in week["cells"] if cell["in_range"]]
    assert len(shown) == 366                                         # 2024 là năm nhuận
    assert shown[0]["date"] == date(2024, 1, 1) and shown[-1]["date"] == date(2024, 12, 31)
    labels = [week["month_label"] for week in weeks if week["month_label"]]
    assert labels[:3] == ["Jan", "Feb", "Mar"] and len(labels) == 12


def test_future_days_of_current_year_are_blank():
    start, end = display_range(2026, TODAY)
    weeks = build_heatmap({}, start, end, TODAY)
    cells = {cell["date"]: cell for week in weeks for cell in week["cells"]}
    assert cells[TODAY]["in_range"] and cells[TODAY]["is_today"]
    assert not cells[date(2026, 12, 20)]["in_range"]


def test_cells_carry_sets_and_level():
    sets_by_day = {date(2026, 12, 14): 20, date(2026, 12, 16): 4}
    start, end = display_range(None, TODAY)
    cells = {c["date"]: c for w in build_heatmap(sets_by_day, start, end, TODAY) for c in w["cells"]}
    assert (cells[date(2026, 12, 14)]["sets"], cells[date(2026, 12, 14)]["level"]) == (20, 4)
    assert (cells[date(2026, 12, 16)]["sets"], cells[date(2026, 12, 16)]["level"]) == (4, 1)
    assert cells[date(2026, 12, 15)]["level"] == 0


def test_summary_stats():
    sets_by_day = {date(2026, 12, 10): 10, date(2026, 12, 12): 20, date(2025, 1, 1): 99}
    stats = summary_stats(sets_by_day, date(2026, 12, 10), date(2026, 12, 19), TODAY)
    assert stats == {"avg_sets": 15, "pct_days": 20, "sessions": 2, "days_in_range": 10}


def test_summary_stats_ignore_future_part_of_the_year():
    stats = summary_stats({date(2026, 1, 1): 5}, date(2026, 1, 1), date(2026, 12, 31), TODAY)
    assert stats["days_in_range"] == 353      # 1/1 → 19/12/2026


def test_dashboard_page_renders_heatmap(client, push_up_id, make_workout):
    today = date.today()
    make_workout(push_up_id, today.isoformat(), sets=7)
    html = client.get("/").get_data(as_text=True)
    assert html.count('class="hm-cell hm-l') >= 365
    assert f'title="{today.isoformat()}: 7 sets"' in html
    assert "Current streak" in html and "Longest streak" in html


def test_dashboard_year_filter(client, push_up_id, make_workout):
    make_workout(push_up_id, "2025-03-04", sets=4)
    html = client.get("/?year=2025").get_data(as_text=True)
    assert 'title="2025-03-04: 4 sets"' in html
    assert "2025-01-01 → 2025-12-31" in html
