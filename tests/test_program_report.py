"""Test phần tính toán của program (mục 3.C): ngày kết thúc, tiến độ, tỷ lệ tuân thủ, phần trăm cải thiện."""
from datetime import date

import pytest

from services.program_report import (adherence_pct, average_improvement, change, end_date, milestones_from_tests,
                                     planned_sessions, progress, sort_summaries, weekly_volume)

START = date(2026, 1, 5)  # thứ Hai


def test_end_date_counts_start_day_as_day_one():
    assert end_date(START, 6) == date(2026, 2, 15)   # 6 tuần = 42 ngày: 5/1 → 15/2
    assert end_date(START, 1) == date(2026, 1, 11)


def test_progress_day_x_of_y():
    assert progress(START, 4, date(2026, 1, 5)) == (1, 28, 4)       # ngày bắt đầu là Day 1
    assert progress(START, 4, date(2026, 1, 18)) == (14, 28, 50)
    assert progress(START, 4, date(2026, 3, 1)) == (28, 28, 100)    # đã qua ngày kết thúc
    assert progress(START, 4, date(2026, 1, 1)) == (0, 28, 0)       # chưa bắt đầu


def test_progress_stops_at_finish_date_when_finished_early():
    assert progress(START, 4, date(2026, 3, 1), finished_date=date(2026, 1, 11)) == (7, 28, 25)


def test_planned_sessions_grow_in_proportion_to_days():
    assert planned_sessions(3, 7) == 3
    assert planned_sessions(3, 14) == 6
    assert planned_sessions(4, 3) == pytest.approx(1.714, abs=0.001)
    assert planned_sessions(4, 0) == 0


@pytest.mark.parametrize("done, planned, expected", [
    (6, 6, 100.0),
    (3, 6, 50.0),
    (7, 6, 116.7),     # tập nhiều hơn dự kiến: không cắt ở 100%
    (0, 12, 0.0),
    (2, 1.5, 133.3),   # số buổi dự kiến đến hôm nay có thể là số lẻ
    (5, 0, None),      # chưa có buổi nào dự kiến → không tính được
])
def test_adherence_pct(done, planned, expected):
    assert adherence_pct(done, planned) == expected


@pytest.mark.parametrize("baseline, final, diff, pct", [
    (6, 10, 4, 66.7),
    (12, 12, 0, 0.0),
    (20, 15, -5, -25.0),
    (15, 16, 1, 6.7),
    (0, 5, 5, None),   # không chia cho 0
])
def test_improvement_percent(baseline, final, diff, pct):
    assert change(baseline, final) == (diff, pct)


def test_milestones_are_first_and_last_test_of_each_exercise():
    rows = [
        (1, "2026-01-05", 6), (1, "2026-02-13", 10), (1, "2026-01-20", 8),  # bài 1: 3 lần test
        (2, "2026-01-05", 20), (2, "2026-01-05", 22),                         # bài 2: 2 bản ghi cùng 1 ngày
    ]
    milestones = milestones_from_tests(rows)
    assert milestones[1] == {"baseline": ("2026-01-05", 6), "final": ("2026-02-13", 10)}
    assert milestones[2] == {"baseline": ("2026-01-05", 22), "final": None}  # mới test 1 ngày → chưa so sánh


def test_average_improvement_ignores_exercises_without_two_tests():
    assert average_improvement([{"pct": 50.0}, {"pct": 0.0}, {"pct": None}]) == 25.0
    assert average_improvement([{"pct": None}]) is None


def test_weekly_volume_counts_sets_per_program_week():
    rows = [(date(2026, 1, 5), 3), (date(2026, 1, 11), 2), (date(2026, 1, 12), 4),
            (date(2026, 1, 19), 9),   # sau khi program kết thúc → bỏ qua
            (date(2026, 1, 4), 1)]    # trước ngày bắt đầu → bỏ qua
    assert weekly_volume(rows, START, 2) == {"labels": ["W1", "W2"], "data": [5, 4], "label": "Sets"}


def test_sort_summaries_keeps_empty_values_last():
    def summary(name, rating, improvement):
        return {"program": {"name": name, "start_date": "2026-01-01", "rating": rating},
                "adherence_total": 80.0, "avg_improvement": improvement}
    items = [summary("A", 3, 10.0), summary("B", None, None), summary("C", 5, 40.0)]
    assert [s["program"]["name"] for s in sort_summaries(items, "improvement", True)] == ["C", "A", "B"]
    assert [s["program"]["name"] for s in sort_summaries(items, "improvement", False)] == ["A", "C", "B"]
    assert [s["program"]["name"] for s in sort_summaries(items, "rating", True)] == ["C", "A", "B"]
