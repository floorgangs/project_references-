"""streaks.py: streak tính theo TUẦN.

- Một buổi tập = một ngày có ít nhất một bản ghi.
- Một tuần (thứ Hai → Chủ nhật) "đạt" khi có ít nhất `target` buổi tập.
- Streak = số tuần đạt liên tiếp.
"""
from datetime import timedelta


def week_start(day):
    """Ngày thứ Hai của tuần chứa `day`."""
    return day - timedelta(days=day.weekday())


def sessions_per_week(session_days):
    """Đếm số buổi tập (số ngày khác nhau) trong từng tuần; trả về dict {thứ Hai: số buổi}."""
    counts = {}
    for day in set(session_days):
        monday = week_start(day)
        counts[monday] = counts.get(monday, 0) + 1
    return counts


def weekly_streaks(session_days, target, today):
    """Trả về (streak hiện tại, streak dài nhất), đơn vị là tuần.

    Tuần hiện tại chưa kết thúc: nếu đã đạt thì được tính, nếu chưa đạt thì KHÔNG làm đứt streak
    (streak hiện tại đếm lùi từ tuần trước).
    """
    counts = sessions_per_week(day for day in session_days if day <= today)
    good_weeks = {monday for monday, n in counts.items() if n >= target}

    # Streak dài nhất: duyệt các tuần đạt theo thứ tự thời gian, đếm chuỗi tuần liền nhau
    longest = 0
    run = 0
    previous = None
    for monday in sorted(good_weeks):
        if previous is not None and monday - previous == timedelta(weeks=1):
            run += 1
        else:
            run = 1
        longest = max(longest, run)
        previous = monday

    # Streak hiện tại: bắt đầu từ tuần này nếu đã đạt, nếu chưa thì từ tuần trước, rồi đếm lùi
    monday = week_start(today)
    if monday not in good_weeks:
        monday -= timedelta(weeks=1)
    current = 0
    while monday in good_weeks:
        current += 1
        monday -= timedelta(weeks=1)

    return current, longest
