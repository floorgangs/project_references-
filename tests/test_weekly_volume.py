"""Test biểu đồ số hiệp mỗi tuần, chia theo nhóm bài (mục 3.B.4)."""
from datetime import date

from constants import CATEGORY_COLORS
from services.weekly_volume import weekly_sets_by_category


def test_sets_are_summed_per_monday_week_and_category():
    rows = [
        (date(2026, 1, 5), "push", 3), (date(2026, 1, 11), "push", 2),  # thứ Hai 5/1 và Chủ nhật 11/1: cùng một tuần
        (date(2026, 1, 7), "pull", 4),
        (date(2026, 1, 12), "push", 1),                                 # thứ Hai 12/1: tuần sau
    ]
    chart = weekly_sets_by_category(rows, date(2026, 1, 5), date(2026, 1, 18))
    assert chart["weeks"] == ["2026-01-05", "2026-01-12"]
    assert chart["labels"] == ["Jan 05", "Jan 12"]
    assert {d["label"]: d["data"] for d in chart["datasets"]} == {"push": [5, 1], "pull": [4, 0]}
    assert chart["totals"] == [9, 1]


def test_empty_weeks_are_zero_and_unused_categories_are_hidden():
    rows = [(date(2026, 1, 21), "legs", 6), (date(2025, 12, 31), "legs", 5)]   # dòng thứ hai nằm ngoài khoảng
    chart = weekly_sets_by_category(rows, date(2026, 1, 5), date(2026, 1, 25))
    assert chart["totals"] == [0, 0, 6]
    assert [d["label"] for d in chart["datasets"]] == ["legs"]


def test_color_follows_the_category_not_its_position():
    chart = weekly_sets_by_category([(date(2026, 1, 5), "core", 2)], date(2026, 1, 5), date(2026, 1, 11))
    assert chart["datasets"][0]["color"] == CATEGORY_COLORS["core"]
