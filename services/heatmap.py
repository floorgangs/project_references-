"""heatmap.py: lưới heatmap kiểu Anki và dòng thống kê bên dưới.

Lưới có 7 hàng (thứ Hai → Chủ nhật) và mỗi cột là một tuần, nên 365 ngày khoảng 53 cột.
Màu của một ô chia 5 mức theo tổng số hiệp trong ngày.
"""
from datetime import date, timedelta

# Ngưỡng tổng số hiệp để đạt mức màu 1, 2, 3, 4 (mức 0 = ngày không tập):
#   0 hiệp → 0 | 1–5 → 1 | 6–11 → 2 | 12–17 → 3 | từ 18 → 4
LEVEL_THRESHOLDS = [1, 6, 12, 18]


def level_for_sets(total_sets):
    """Mức màu (0–4) của một ngày theo tổng số hiệp của ngày đó."""
    level = 0
    for number, threshold in enumerate(LEVEL_THRESHOLDS, start=1):
        if total_sets >= threshold:
            level = number
    return level


def legend_labels():
    """Nhãn chú thích cho 5 mức màu, ví dụ ["0", "1–5", "6–11", "12–17", "18+"]."""
    labels = ["0"]
    for i, low in enumerate(LEVEL_THRESHOLDS):
        if i + 1 < len(LEVEL_THRESHOLDS):
            labels.append(f"{low}–{LEVEL_THRESHOLDS[i + 1] - 1}")
        else:
            labels.append(f"{low}+")
    return labels


def display_range(year, today):
    """Khoảng ngày hiển thị: cả năm `year` (1/1 → 31/12), hoặc 365 ngày gần nhất nếu year là None."""
    if year is None:
        return today - timedelta(days=364), today
    return date(year, 1, 1), date(year, 12, 31)


def build_heatmap(sets_by_day, start, end, today):
    """Dựng lưới heatmap: danh sách các tuần (cột), mỗi tuần 7 ô từ thứ Hai đến Chủ nhật.

    Mỗi ô có: date, sets, level, in_range (False nếu nằm ngoài khoảng hoặc ở tương lai → vẽ ô trống).
    Mỗi tuần có month_label: tên tháng nếu tuần đó chứa ngày mùng 1.
    """
    weeks = []
    monday = start - timedelta(days=start.weekday())
    while monday <= end:
        cells = []
        month_label = ""
        for offset in range(7):
            day = monday + timedelta(days=offset)
            in_range = start <= day <= end and day <= today
            sets = sets_by_day.get(day, 0) if in_range else 0
            cells.append({
                "date": day,
                "sets": sets,
                "level": level_for_sets(sets),
                "in_range": in_range,
                "is_today": day == today,
            })
            if day.day == 1 and start <= day <= end:
                month_label = day.strftime("%b")
        weeks.append({"cells": cells, "month_label": month_label})
        monday += timedelta(weeks=1)
    return weeks


def summary_stats(sets_by_day, start, end, today):
    """Thống kê trong khoảng [start, end], không tính ngày tương lai:
    số hiệp trung bình mỗi ngày có tập, % số ngày có tập, tổng số buổi tập."""
    last = min(end, today)
    if last < start:
        return {"avg_sets": 0, "pct_days": 0, "sessions": 0, "days_in_range": 0}
    days_in_range = (last - start).days + 1
    training_days = [day for day, sets in sets_by_day.items() if start <= day <= last and sets > 0]
    total_sets = sum(sets_by_day[day] for day in training_days)
    sessions = len(training_days)
    return {
        "avg_sets": round(total_sets / sessions, 1) if sessions else 0,
        "pct_days": round(sessions / days_in_range * 100),
        "sessions": sessions,
        "days_in_range": days_in_range,
    }
