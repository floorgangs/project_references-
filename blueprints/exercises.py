"""exercises.py: quản lý danh sách bài tập: thêm, sửa, xóa (chỉ khi bài chưa được dùng)."""
from flask import Blueprint, flash, redirect, render_template, request, url_for

from blueprints.helpers import clean_text
from constants import CATEGORIES, UNITS
from db import fetch_one_or_404, get_db

bp = Blueprint("exercises", __name__, url_prefix="/exercises")

LIST_SQL = """
    SELECT e.id, e.name, e.category, e.unit,
           (SELECT COUNT(*) FROM workouts w WHERE w.exercise_id = e.id) AS workout_count,
           (SELECT COUNT(*) FROM program_exercises pe WHERE pe.exercise_id = e.id) AS program_count
    FROM exercises e
"""

ONE_SQL = """
    SELECT e.id, e.name, e.category, e.unit,
           (SELECT COUNT(*) FROM workouts w WHERE w.exercise_id = e.id) AS workout_count,
           (SELECT COUNT(*) FROM program_exercises pe WHERE pe.exercise_id = e.id) AS program_count
    FROM exercises e
    WHERE e.id = ?
"""


def sort_by_category(rows):
    """Sắp bài tập theo thứ tự nhóm cố định (push, pull, legs...) rồi theo tên."""
    return sorted(rows, key=lambda r: (CATEGORIES.index(r["category"]), r["name"].lower()))


def validate_exercise(form, exercise_id=None):
    """Kiểm tra form bài tập: tên bắt buộc và không trùng; nhóm và đơn vị phải nằm trong danh sách."""
    errors = []
    name = clean_text(form.get("name"), "Name", errors, max_length=60, required=True)
    category = form.get("category")
    unit = form.get("unit")
    if category not in CATEGORIES:
        errors.append("Please choose a category.")
    if unit not in UNITS:
        errors.append("Please choose a unit (reps or seconds).")
    if name:
        duplicate = get_db().execute(
            "SELECT id FROM exercises WHERE name = ? COLLATE NOCASE AND id IS NOT ?",
            (name, exercise_id),
        ).fetchone()
        if duplicate:
            errors.append(f"An exercise named '{name}' already exists.")
    return {"name": name, "category": category, "unit": unit}, errors


@bp.route("/")
def index():
    """Danh sách bài tập kèm số bản ghi tập và số program đang dùng mỗi bài."""
    rows = sort_by_category(get_db().execute(LIST_SQL).fetchall())
    return render_template("exercises/list.html", exercises=rows)


@bp.route("/new", methods=["GET", "POST"])
def create():
    """Thêm bài tập mới."""
    if request.method == "POST":
        data, errors = validate_exercise(request.form)
        if errors:
            for message in errors:
                flash(message, "error")
            return render_template("exercises/form.html", form=request.form, title="New exercise",
                                   unit_locked=False), 400
        db = get_db()
        db.execute("INSERT INTO exercises (name, category, unit) VALUES (?, ?, ?)",
                   (data["name"], data["category"], data["unit"]))
        db.commit()
        flash(f"Exercise '{data['name']}' added.", "success")
        return redirect(url_for("exercises.index"))
    form = {"name": "", "category": "push", "unit": "reps"}
    return render_template("exercises/form.html", form=form, title="New exercise", unit_locked=False)


@bp.route("/<int:exercise_id>/edit", methods=["GET", "POST"])
def edit(exercise_id):
    """Sửa bài tập. Không cho đổi đơn vị khi bài đã có dữ liệu tập (số cũ sẽ bị hiểu sai nghĩa)."""
    exercise = fetch_one_or_404(ONE_SQL, (exercise_id,))
    unit_locked = exercise["workout_count"] > 0
    if request.method == "POST":
        data, errors = validate_exercise(request.form, exercise_id)
        if unit_locked and data["unit"] != exercise["unit"]:
            errors.append(
                f"Cannot change the unit of '{exercise['name']}': it already has "
                f"{exercise['workout_count']} workout records stored in {exercise['unit']}."
            )
        if errors:
            for message in errors:
                flash(message, "error")
            return render_template("exercises/form.html", form=request.form, title="Edit exercise",
                                   exercise=exercise, unit_locked=unit_locked), 400
        db = get_db()
        db.execute("UPDATE exercises SET name = ?, category = ?, unit = ? WHERE id = ?",
                   (data["name"], data["category"], data["unit"], exercise_id))
        db.commit()
        flash(f"Exercise '{data['name']}' updated.", "success")
        return redirect(url_for("exercises.index"))
    return render_template("exercises/form.html", form=dict(exercise), title="Edit exercise",
                           exercise=exercise, unit_locked=unit_locked)


@bp.route("/<int:exercise_id>/delete", methods=["POST"])
def delete(exercise_id):
    """Xóa bài tập; từ chối và nói rõ lý do nếu bài đã có bản ghi tập hoặc đang nằm trong program."""
    exercise = fetch_one_or_404(ONE_SQL, (exercise_id,))
    if exercise["workout_count"] > 0:
        flash(
            f"Cannot delete '{exercise['name']}': it has {exercise['workout_count']} workout records. "
            "Delete those records first if you really want to remove this exercise.",
            "error",
        )
        return redirect(url_for("exercises.index"))
    if exercise["program_count"] > 0:
        flash(
            f"Cannot delete '{exercise['name']}': it is planned in {exercise['program_count']} program(s). "
            "Remove it from those programs first.",
            "error",
        )
        return redirect(url_for("exercises.index"))
    db = get_db()
    db.execute("DELETE FROM exercises WHERE id = ?", (exercise_id,))
    db.commit()
    flash(f"Exercise '{exercise['name']}' deleted.", "success")
    return redirect(url_for("exercises.index"))
