"""dashboard.py: trang chủ: heatmap kiểu Anki, dòng thống kê, bảng kỷ lục, biểu đồ số hiệp mỗi tuần."""
from datetime import date

from flask import Blueprint, render_template, request

from db import get_db
from services import heatmap, records, streaks, weekly_volume

bp = Blueprint("dashboard", __name__)

SETS_BY_DAY_SQL = "SELECT date, SUM(sets) AS total_sets FROM workouts GROUP BY date"

SETS_BY_CATEGORY_SQL = """
    SELECT w.date, e.category, SUM(w.sets) AS total_sets
    FROM workouts w
    JOIN exercises e ON e.id = w.exercise_id
    WHERE w.date BETWEEN ? AND ?
    GROUP BY w.date, e.category
"""


def load_sets_by_day(db):
    """Tổng số hiệp của từng ngày có tập (toàn bộ lịch sử): dict {date: số hiệp}."""
    return {date.fromisoformat(r["date"]): r["total_sets"] for r in db.execute(SETS_BY_DAY_SQL)}


def years_with_data(db, today):
    """Các năm có bản ghi tập (luôn có năm hiện tại), mới nhất trước: dùng cho ô chọn năm."""
    years = {int(r[0]) for r in db.execute("SELECT DISTINCT substr(date, 1, 4) FROM workouts")}
    years.add(today.year)
    return sorted(years, reverse=True)


@bp.route("/")
def index():
    """Trang chủ. ?year=2025 xem cả năm 2025; không có tham số thì xem 365 ngày gần nhất."""
    db = get_db()
    today = date.today()

    years = years_with_data(db, today)
    year = request.args.get("year", type=int)
    if year not in years:
        year = None  # năm không hợp lệ hoặc không chọn → 365 ngày gần nhất
    start, end = heatmap.display_range(year, today)

    sets_by_day = load_sets_by_day(db)
    target = db.execute("SELECT weekly_session_target FROM profile WHERE id = 1").fetchone()[0]
    current_streak, longest_streak = streaks.weekly_streaks(sets_by_day.keys(), target, today)

    last_day = min(end, today)
    category_rows = [
        (date.fromisoformat(r["date"]), r["category"], r["total_sets"])
        for r in db.execute(SETS_BY_CATEGORY_SQL, (start.isoformat(), last_day.isoformat()))
    ]

    return render_template(
        "dashboard/index.html",
        years=years,
        year=year,
        start=start,
        end=last_day,
        weeks=heatmap.build_heatmap(sets_by_day, start, end, today),
        legend=heatmap.legend_labels(),
        stats=heatmap.summary_stats(sets_by_day, start, end, today),
        target=target,
        current_streak=current_streak,
        longest_streak=longest_streak,
        records=records.personal_records(db),
        weekly=weekly_volume.weekly_sets_by_category(category_rows, start, last_day),
    )
