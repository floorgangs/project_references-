"""weekly_volume.py: tổng số hiệp mỗi tuần, chia theo nhóm bài (cho biểu đồ cột chồng ở dashboard)."""
from datetime import timedelta

from constants import CATEGORIES, CATEGORY_COLORS
from services.streaks import week_start


def weekly_sets_by_category(rows, start, end):
    """rows: các bộ (ngày, nhóm bài, số hiệp). Trả về dữ liệu biểu đồ: mỗi tuần (thứ Hai) trong
    [start, end] một cột, kể cả tuần không tập (= 0); chỉ giữ các nhóm có dữ liệu, màu cố định theo nhóm."""
    mondays = []
    monday = week_start(start)
    while monday <= end:
        mondays.append(monday)
        monday += timedelta(weeks=1)
    position = {m: i for i, m in enumerate(mondays)}

    totals = {category: [0] * len(mondays) for category in CATEGORIES}
    for day, category, sets in rows:
        i = position.get(week_start(day))
        if i is not None:
            totals[category][i] += sets

    datasets = [
        {"label": category, "data": totals[category], "color": CATEGORY_COLORS[category]}
        for category in CATEGORIES
        if any(totals[category])
    ]
    return {
        "labels": [m.strftime("%b %d") for m in mondays],
        "weeks": [m.isoformat() for m in mondays],
        "datasets": datasets,
        "totals": [sum(totals[c][i] for c in CATEGORIES) for i in range(len(mondays))],
    }
