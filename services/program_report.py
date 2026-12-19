"""program_report.py: tiến độ, tỷ lệ tuân thủ và báo cáo cuối đợt của một program.

Quy ước:
- Ngày bắt đầu là "Day 1". Program N tuần dài N × 7 ngày.
- Một buổi tập = một ngày có ít nhất một bản ghi gắn với program, nằm trong khoảng [bắt đầu, kết thúc].
- Test day = bản ghi có is_test = 1. Với MỖI bài: lần test sớm nhất là mốc ban đầu, lần muộn nhất là mốc kết thúc.
"""
from datetime import date, timedelta


def end_date(start, duration_weeks):
    """Ngày kết thúc dự kiến = ngày bắt đầu + số tuần × 7 − 1 (vì ngày bắt đầu đã là ngày thứ 1)."""
    return start + timedelta(days=duration_weeks * 7 - 1)


def reference_day(today, end, finished_date=None):
    """Ngày "tính đến" cho tiến độ: hôm nay, nhưng không vượt quá ngày kết thúc
    (hoặc ngày bấm Finish, nếu program kết thúc sớm)."""
    last = end if finished_date is None else min(end, finished_date)
    return min(today, last)


def progress(start, duration_weeks, today, finished_date=None):
    """Thanh tiến độ "Day X of Y": trả về (X, Y, phần trăm). Program chưa bắt đầu thì X = 0."""
    total_days = duration_weeks * 7
    ref = reference_day(today, end_date(start, duration_weeks), finished_date)
    day_x = max(0, min((ref - start).days + 1, total_days))
    return day_x, total_days, round(day_x / total_days * 100)


def planned_sessions(sessions_per_week, days):
    """Số buổi dự kiến trong `days` ngày, tỷ lệ thuận với số buổi mỗi tuần (có thể là số lẻ)."""
    return sessions_per_week * days / 7


def adherence_pct(done, planned):
    """Tỷ lệ tuân thủ (%) = số buổi đã tập ÷ số buổi dự kiến × 100. Chưa có buổi dự kiến nào thì None."""
    if planned <= 0:
        return None
    return round(done / planned * 100, 1)


def change(baseline, final):
    """Chênh lệch và phần trăm thay đổi từ mốc ban đầu tới mốc kết thúc (phần trăm là None nếu mốc đầu = 0)."""
    diff = final - baseline
    pct = round(diff / baseline * 100, 1) if baseline else None
    return diff, pct


def milestones_from_tests(test_rows):
    """Tìm mốc đầu/cuối cho từng bài từ các bản ghi test (exercise_id, ngày, giá trị).

    Cùng một ngày có nhiều bản ghi test của một bài thì lấy giá trị lớn nhất của ngày đó.
    Trả về {exercise_id: {"baseline": (ngày, giá trị), "final": (ngày, giá trị) hoặc None nếu mới test 1 lần}}.
    """
    by_exercise = {}
    for exercise_id, day, value in test_rows:
        days = by_exercise.setdefault(exercise_id, {})
        days[day] = max(days.get(day, value), value)
    milestones = {}
    for exercise_id, days in by_exercise.items():
        first, last = min(days), max(days)
        milestones[exercise_id] = {
            "baseline": (first, days[first]),
            "final": (last, days[last]) if last != first else None,
        }
    return milestones


def average_improvement(rows):
    """Trung bình % thay đổi của các bài có đủ hai mốc test (None nếu chưa có bài nào)."""
    values = [row["pct"] for row in rows if row.get("pct") is not None]
    if not values:
        return None
    return round(sum(values) / len(values), 1)


def weekly_volume(workout_rows, start, duration_weeks):
    """Tổng số hiệp theo từng tuần của program (tuần 1 = 7 ngày đầu tính từ ngày bắt đầu).
    workout_rows: các bộ (ngày, số hiệp)."""
    totals = [0] * duration_weeks
    for day, sets in workout_rows:
        index = (day - start).days // 7
        if 0 <= index < duration_weeks:
            totals[index] += sets
    return {"labels": [f"W{i + 1}" for i in range(duration_weeks)], "data": totals, "label": "Sets"}


def sort_summaries(summaries, key, descending=True):
    """Sắp xếp bảng so sánh program theo một cột; ô trống (None) luôn nằm cuối dù sắp tăng hay giảm."""
    getters = {
        "name": lambda s: s["program"]["name"].lower(),
        "start": lambda s: s["program"]["start_date"],
        "rating": lambda s: s["program"]["rating"],
        "adherence": lambda s: s["adherence_total"],
        "improvement": lambda s: s["avg_improvement"],
    }
    get = getters[key]
    with_value = [s for s in summaries if get(s) is not None]
    empty = [s for s in summaries if get(s) is None]
    return sorted(with_value, key=get, reverse=descending) + empty


# ---- Phần đọc database: gom mọi con số của một program vào một dict ----

PLANNED_SQL = """
    SELECT pe.id, pe.exercise_id, pe.target_sets, pe.target_reps, e.name, e.unit
    FROM program_exercises pe
    JOIN exercises e ON e.id = pe.exercise_id
    WHERE pe.program_id = ?
    ORDER BY pe.id
"""

SESSION_DAYS_SQL = """
    SELECT DISTINCT date FROM workouts
    WHERE program_id = ? AND date BETWEEN ? AND ?
"""

TEST_ROWS_SQL = "SELECT exercise_id, date, reps FROM workouts WHERE program_id = ? AND is_test = 1"

VOLUME_ROWS_SQL = "SELECT date, sets FROM workouts WHERE program_id = ?"


def status_label(program, start, end, today):
    """Nhãn trạng thái hiển thị: Not started / Active / Ended, review pending / Completed."""
    if program["status"] == "completed":
        return "Completed"
    if today < start:
        return "Not started"
    if today > end:
        return "Ended, review pending"
    return "Active"


def summarize(db, program, today):
    """Tính mọi con số của một program: ngày kết thúc, tiến độ, tuân thủ, so sánh test, khối lượng tuần."""
    start = date.fromisoformat(program["start_date"])
    weeks = program["duration_weeks"]
    end = end_date(start, weeks)
    finished = date.fromisoformat(program["finished_date"]) if program["finished_date"] else None
    ref = reference_day(today, end, finished)
    day_x, total_days, progress_pct = progress(start, weeks, today, finished)

    # Tuân thủ: buổi đã tập (ngày khác nhau) so với buổi dự kiến
    session_days = {date.fromisoformat(r["date"])
                    for r in db.execute(SESSION_DAYS_SQL, (program["id"], start.isoformat(), end.isoformat()))}
    days_elapsed = max(0, (ref - start).days + 1)
    done_to_date = len([d for d in session_days if d <= ref])
    planned_to_date = planned_sessions(program["sessions_per_week"], days_elapsed)
    planned_total = program["sessions_per_week"] * weeks

    # So sánh mốc test đầu/cuối cho từng bài dự kiến
    milestones = milestones_from_tests(
        (r["exercise_id"], r["date"], r["reps"]) for r in db.execute(TEST_ROWS_SQL, (program["id"],))
    )
    comparison = []
    for item in db.execute(PLANNED_SQL, (program["id"],)):
        found = milestones.get(item["exercise_id"])
        row = {"name": item["name"], "unit": item["unit"], "baseline": None, "final": None, "diff": None, "pct": None}
        if found:
            row["baseline"] = found["baseline"]
            row["final"] = found["final"]
            if found["final"]:
                row["diff"], row["pct"] = change(found["baseline"][1], found["final"][1])
        comparison.append(row)

    volume_rows = [(date.fromisoformat(r["date"]), r["sets"]) for r in db.execute(VOLUME_ROWS_SQL, (program["id"],))]

    return {
        "program": program,
        "start": start,
        "end": end,
        "finished": finished,
        "status_label": status_label(program, start, end, today),
        "is_finished": program["status"] == "completed" or today > end,
        "has_started": today >= start,
        "day_x": day_x,
        "total_days": total_days,
        "progress_pct": progress_pct,
        "done_to_date": done_to_date,
        "planned_to_date": round(planned_to_date, 1),
        "adherence_to_date": adherence_pct(done_to_date, planned_to_date),
        "done_total": len(session_days),
        "planned_total": planned_total,
        "adherence_total": adherence_pct(len(session_days), planned_total),
        "comparison": comparison,
        "avg_improvement": average_improvement(comparison),
        "volume": weekly_volume(volume_rows, start, weeks),
    }
