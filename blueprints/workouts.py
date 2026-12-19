"""workouts.py: ghi buổi tập: thêm, xem (danh sách có lọc), sửa, xóa, xuất CSV."""
import csv
import io
import math
from datetime import date

from flask import Blueprint, Response, flash, redirect, render_template, request, url_for

from blueprints.helpers import clean_text, parse_date, parse_filter_date, parse_int, safe_next_url
from db import fetch_one_or_404, get_db
from services import records

bp = Blueprint("workouts", __name__, url_prefix="/workouts")

PER_PAGE = 50
MAX_SETS = 100
MAX_REPS = 10000  # đủ cho cả bài tính bằng giây (10000 s ≈ 2,8 giờ)

# Mỗi điều kiện lọc có dạng "(? IS NULL OR ...)": khi không lọc thì truyền None và điều kiện luôn đúng.
# Nhờ vậy câu SQL là chuỗi cố định, giá trị người dùng chỉ đi qua tham số `?` (không ghép chuỗi).
LIST_SQL = """
    SELECT w.id, w.date, w.sets, w.reps, w.note, w.is_test,
           e.name AS exercise_name, e.unit,
           p.id AS program_id, p.name AS program_name
    FROM workouts w
    JOIN exercises e ON e.id = w.exercise_id
    LEFT JOIN programs p ON p.id = w.program_id
    WHERE (? IS NULL OR w.exercise_id = ?)
      AND (? IS NULL OR w.date >= ?)
      AND (? IS NULL OR w.date <= ?)
    ORDER BY w.date DESC, w.id DESC
    LIMIT ? OFFSET ?
"""

COUNT_SQL = """
    SELECT COUNT(*)
    FROM workouts w
    WHERE (? IS NULL OR w.exercise_id = ?)
      AND (? IS NULL OR w.date >= ?)
      AND (? IS NULL OR w.date <= ?)
"""

INSERT_SQL = """
    INSERT INTO workouts (date, exercise_id, sets, reps, note, program_id, is_test)
    VALUES (?, ?, ?, ?, ?, ?, ?)
"""

UPDATE_SQL = """
    UPDATE workouts
    SET date = ?, exercise_id = ?, sets = ?, reps = ?, note = ?, program_id = ?, is_test = ?
    WHERE id = ?
"""

EXPORT_SQL = """
    SELECT w.date, e.name AS exercise, e.category, e.unit, w.sets, w.reps, w.is_test,
           p.name AS program, w.note
    FROM workouts w
    JOIN exercises e ON e.id = w.exercise_id
    LEFT JOIN programs p ON p.id = w.program_id
    ORDER BY w.date, w.id
"""


def load_exercises():
    """Danh sách bài tập cho ô chọn (dropdown), sắp theo tên."""
    return get_db().execute("SELECT id, name, category, unit FROM exercises ORDER BY name").fetchall()


def load_program_choices(selected_id=None):
    """Program cho ô chọn: các program đang chạy, cộng program đang được chọn (khi sửa bản ghi cũ)."""
    return get_db().execute(
        "SELECT id, name, status FROM programs WHERE status = 'active' OR id = ? ORDER BY start_date DESC",
        (selected_id,),
    ).fetchall()


def validate_workout(form):
    """Kiểm tra form bản ghi tập. Trả về (data, errors); errors rỗng nghĩa là hợp lệ."""
    db = get_db()
    errors = []
    workout_date = parse_date(form.get("date"), "Date", errors)

    exercise = None
    exercise_id = parse_int(form.get("exercise_id"), "Exercise", errors, min_value=1)
    if exercise_id is not None:
        exercise = db.execute("SELECT id, unit FROM exercises WHERE id = ?", (exercise_id,)).fetchone()
        if exercise is None:
            errors.append("Please choose an exercise from the list.")

    reps_label = "Seconds" if exercise is not None and exercise["unit"] == "seconds" else "Reps"
    sets = parse_int(form.get("sets"), "Sets", errors, min_value=1, max_value=MAX_SETS)
    reps = parse_int(form.get("reps"), reps_label, errors, min_value=1, max_value=MAX_REPS)
    note = clean_text(form.get("note"), "Note", errors, max_length=1000)

    program_id = parse_int(form.get("program_id"), "Program", errors, min_value=1, required=False)
    if program_id is not None:
        if db.execute("SELECT id FROM programs WHERE id = ?", (program_id,)).fetchone() is None:
            errors.append("The selected program does not exist.")

    data = {
        "date": workout_date,
        "exercise_id": exercise_id,
        "sets": sets,
        "reps": reps,
        "note": note,
        "program_id": program_id,
        "is_test": 1 if form.get("is_test") == "1" else 0,
    }
    return data, errors


REPS_LABELS = {"reps": "Reps (per set)", "seconds": "Seconds (per set)"}


def render_workout_form(form, title, status=200, workout_id=None):
    """Hiện form bản ghi tập (dùng chung cho thêm và sửa). `form` chứa giá trị đang có trong các ô."""
    try:
        selected_program = int(form.get("program_id") or 0) or None
    except ValueError:
        selected_program = None
    exercises = load_exercises()
    # Nhãn ô "Reps"/"Seconds" theo đơn vị của bài đang chọn (app.js đổi nhãn khi chọn bài khác).
    selected_unit = None
    for e in exercises:
        if str(e["id"]) == str(form.get("exercise_id") or ""):
            selected_unit = e["unit"]
    return render_template(
        "workouts/form.html",
        form=form,
        title=title,
        workout_id=workout_id,
        exercises=exercises,
        programs=load_program_choices(selected_program),
        reps_label=REPS_LABELS.get(selected_unit, "Reps or seconds (per set)"),
        next_url=safe_next_url(form.get("next")) or "",
    ), status


def flash_errors(errors):
    """Hiện từng lỗi nhập liệu thành một flash message."""
    for message in errors:
        flash(message, "error")


def flash_if_new_pr(exercise_id, reps, workout_id):
    """Hiện flash "🏆 New PR" nếu kết quả vừa lưu vượt kỷ lục cũ của bài (so với mọi bản ghi khác)."""
    db = get_db()
    old_best = records.previous_best(db, exercise_id, workout_id)
    if records.is_new_pr(reps, old_best):
        exercise = db.execute("SELECT name, unit FROM exercises WHERE id = ?", (exercise_id,)).fetchone()
        unit = "s" if exercise["unit"] == "seconds" else "reps"
        flash(f"🏆 New PR: {exercise['name']}, {reps} {unit} in one set (previous best: {old_best} {unit}).", "pr")


@bp.route("/")
def index():
    """Danh sách bản ghi tập, mới nhất trên cùng; lọc theo bài tập và khoảng ngày; chia trang."""
    exercise_id = request.args.get("exercise_id", type=int)
    date_from = parse_filter_date(request.args.get("date_from"))
    date_to = parse_filter_date(request.args.get("date_to"))
    if date_from and date_to and date_from > date_to:
        flash("The 'From' date is after the 'To' date, so no workout can match.", "info")
    filter_params = (exercise_id, exercise_id, date_from, date_from, date_to, date_to)

    db = get_db()
    total = db.execute(COUNT_SQL, filter_params).fetchone()[0]
    total_pages = max(1, math.ceil(total / PER_PAGE))
    page = min(max(request.args.get("page", 1, type=int), 1), total_pages)
    rows = db.execute(LIST_SQL, filter_params + (PER_PAGE, (page - 1) * PER_PAGE)).fetchall()

    return render_template(
        "workouts/list.html",
        workouts=rows,
        exercises=load_exercises(),
        total=total,
        page=page,
        total_pages=total_pages,
        filters={"exercise_id": exercise_id, "date_from": date_from, "date_to": date_to},
    )


@bp.route("/new", methods=["GET", "POST"])
def create():
    """Thêm bản ghi tập. Query string có thể điền sẵn các ô (vd. từ trang program: ?program_id=2)."""
    if request.method == "POST":
        data, errors = validate_workout(request.form)
        if errors:
            flash_errors(errors)
            return render_workout_form(request.form, "Log workout", status=400)
        db = get_db()
        cursor = db.execute(INSERT_SQL, (data["date"], data["exercise_id"], data["sets"], data["reps"],
                                         data["note"], data["program_id"], data["is_test"]))
        db.commit()
        flash("Workout saved.", "success")
        flash_if_new_pr(data["exercise_id"], data["reps"], cursor.lastrowid)
        return redirect(safe_next_url(request.form.get("next")) or url_for("workouts.index"))

    form = {
        "date": date.today().isoformat(),
        "exercise_id": request.args.get("exercise_id", ""),
        "sets": request.args.get("sets", ""),
        "reps": request.args.get("reps", ""),
        "program_id": request.args.get("program_id", ""),
        "is_test": request.args.get("is_test", ""),
        "note": "",
        "next": request.args.get("next", ""),
    }
    return render_workout_form(form, "Log workout")


@bp.route("/<int:workout_id>/edit", methods=["GET", "POST"])
def edit(workout_id):
    """Sửa một bản ghi tập; id không tồn tại → 404."""
    row = fetch_one_or_404("SELECT * FROM workouts WHERE id = ?", (workout_id,))
    if request.method == "POST":
        data, errors = validate_workout(request.form)
        if errors:
            flash_errors(errors)
            return render_workout_form(request.form, "Edit workout", status=400, workout_id=workout_id)
        db = get_db()
        db.execute(UPDATE_SQL, (data["date"], data["exercise_id"], data["sets"], data["reps"],
                                data["note"], data["program_id"], data["is_test"], workout_id))
        db.commit()
        flash("Workout updated.", "success")
        flash_if_new_pr(data["exercise_id"], data["reps"], workout_id)
        return redirect(safe_next_url(request.form.get("next")) or url_for("workouts.index"))

    form = dict(row)
    form["next"] = request.args.get("next", "")
    return render_workout_form(form, "Edit workout", workout_id=workout_id)


@bp.route("/<int:workout_id>/delete", methods=["POST"])
def delete(workout_id):
    """Xóa một bản ghi tập (chỉ nhận POST); id không tồn tại → 404."""
    fetch_one_or_404("SELECT id FROM workouts WHERE id = ?", (workout_id,))
    db = get_db()
    db.execute("DELETE FROM workouts WHERE id = ?", (workout_id,))
    db.commit()
    flash("Workout deleted.", "success")
    return redirect(safe_next_url(request.form.get("next")) or url_for("workouts.index"))


@bp.route("/export.csv")
def export_csv():
    """Xuất toàn bộ bản ghi tập ra file CSV (UTF-8 có BOM để Excel hiển thị đúng tiếng Việt)."""
    rows = get_db().execute(EXPORT_SQL).fetchall()
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["date", "exercise", "category", "unit", "sets", "reps_or_seconds",
                     "is_test", "program", "note"])
    for r in rows:
        writer.writerow([r["date"], r["exercise"], r["category"], r["unit"], r["sets"], r["reps"],
                         r["is_test"], r["program"] or "", r["note"] or ""])
    filename = f"calilog-workouts-{date.today().isoformat()}.csv"
    return Response(
        "\ufeff" + buffer.getvalue(),
        content_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
