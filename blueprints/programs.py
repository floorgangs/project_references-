"""programs.py: program tập: tạo/sửa/xóa, bài dự kiến, tiến độ, tuân thủ, báo cáo cuối đợt, so sánh."""
from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for

from blueprints.helpers import clean_text, parse_date, parse_int
from db import fetch_one_or_404, get_db
from services import program_report

bp = Blueprint("programs", __name__, url_prefix="/programs")

SORT_COLUMNS = ["name", "start", "rating", "adherence", "improvement"]
DECISIONS = ["keep", "adjust", "drop"]

INSERT_SQL = """
    INSERT INTO programs (name, goal, start_date, duration_weeks, sessions_per_week)
    VALUES (?, ?, ?, ?, ?)
"""

UPDATE_SQL = """
    UPDATE programs SET name = ?, goal = ?, start_date = ?, duration_weeks = ?, sessions_per_week = ?
    WHERE id = ?
"""

TEST_LOG_SQL = """
    SELECT w.id, w.date, w.reps, e.name, e.unit
    FROM workouts w JOIN exercises e ON e.id = w.exercise_id
    WHERE w.program_id = ? AND w.is_test = 1
    ORDER BY w.date, e.name
"""

RECENT_SQL = """
    SELECT w.id, w.date, w.sets, w.reps, w.is_test, w.note, e.name, e.unit
    FROM workouts w JOIN exercises e ON e.id = w.exercise_id
    WHERE w.program_id = ?
    ORDER BY w.date DESC, w.id DESC
    LIMIT 15
"""


def validate_program(form):
    """Kiểm tra form program: tên, ngày bắt đầu, số tuần (1–52), số buổi mỗi tuần (1–7)."""
    errors = []
    data = {
        "name": clean_text(form.get("name"), "Name", errors, max_length=80, required=True),
        "goal": clean_text(form.get("goal"), "Goal", errors, max_length=500),
        "start_date": parse_date(form.get("start_date"), "Start date", errors, allow_future=True),
        "duration_weeks": parse_int(form.get("duration_weeks"), "Duration (weeks)", errors, min_value=1, max_value=52),
        "sessions_per_week": parse_int(form.get("sessions_per_week"), "Sessions per week", errors,
                                       min_value=1, max_value=7),
    }
    return data, errors


def validate_planned_exercise(form, program_id, item_id=None):
    """Kiểm tra form bài dự kiến: bài phải tồn tại, chưa có trong program, số hiệp/số lần mục tiêu > 0."""
    db = get_db()
    errors = []
    exercise_id = parse_int(form.get("exercise_id"), "Exercise", errors, min_value=1)
    if exercise_id is not None:
        if db.execute("SELECT id FROM exercises WHERE id = ?", (exercise_id,)).fetchone() is None:
            errors.append("Please choose an exercise from the list.")
        elif db.execute(
            "SELECT id FROM program_exercises WHERE program_id = ? AND exercise_id = ? AND id IS NOT ?",
            (program_id, exercise_id, item_id),
        ).fetchone():
            errors.append("This exercise is already planned in this program.")
    target_sets = parse_int(form.get("target_sets"), "Target sets", errors, min_value=1, max_value=100)
    target_reps = parse_int(form.get("target_reps"), "Target reps / seconds", errors, min_value=1, max_value=10000)
    return {"exercise_id": exercise_id, "target_sets": target_sets, "target_reps": target_reps}, errors


def load_program(program_id):
    """Đọc một program theo id; không có thì trả về 404."""
    return fetch_one_or_404("SELECT * FROM programs WHERE id = ?", (program_id,))


def render_detail(program, add_form=None, status=200):
    """Hiện trang chi tiết program (dùng lại khi form thêm bài dự kiến bị lỗi)."""
    db = get_db()
    planned = db.execute(program_report.PLANNED_SQL, (program["id"],)).fetchall()
    planned_ids = {row["exercise_id"] for row in planned}
    choices = [e for e in db.execute("SELECT id, name, unit FROM exercises ORDER BY name") if e["id"] not in planned_ids]
    return render_template(
        "programs/detail.html",
        s=program_report.summarize(db, program, date.today()),
        planned=planned,
        exercise_choices=choices,
        tests=db.execute(TEST_LOG_SQL, (program["id"],)).fetchall(),
        recent=db.execute(RECENT_SQL, (program["id"],)).fetchall(),
        add_form=add_form or {},
    ), status


@bp.route("/")
def index():
    """Danh sách program: program đang chạy (kèm tiến độ) và bảng so sánh các program đã xong, sắp xếp được."""
    db = get_db()
    today = date.today()
    summaries = [program_report.summarize(db, p, today)
                 for p in db.execute("SELECT * FROM programs ORDER BY start_date DESC")]
    running = [s for s in summaries if s["program"]["status"] == "active"]
    completed = [s for s in summaries if s["program"]["status"] == "completed"]

    sort = request.args.get("sort", "improvement")
    if sort not in SORT_COLUMNS:
        sort = "improvement"
    direction = "asc" if request.args.get("dir") == "asc" else "desc"
    completed = program_report.sort_summaries(completed, sort, descending=(direction == "desc"))
    return render_template("programs/list.html", running=running, completed=completed,
                           sort=sort, direction=direction)


@bp.route("/new", methods=["GET", "POST"])
def create():
    """Tạo program mới. Ngày kết thúc tự tính từ ngày bắt đầu và số tuần."""
    if request.method == "POST":
        data, errors = validate_program(request.form)
        if errors:
            for message in errors:
                flash(message, "error")
            return render_template("programs/form.html", form=request.form, title="New program"), 400
        db = get_db()
        cursor = db.execute(INSERT_SQL, (data["name"], data["goal"], data["start_date"],
                                         data["duration_weeks"], data["sessions_per_week"]))
        db.commit()
        flash("Program created. Now add the exercises you plan to do.", "success")
        return redirect(url_for("programs.detail", program_id=cursor.lastrowid))
    form = {"start_date": date.today().isoformat(), "duration_weeks": "6", "sessions_per_week": "3"}
    return render_template("programs/form.html", form=form, title="New program")


@bp.route("/<int:program_id>")
def detail(program_id):
    """Trang chi tiết: tiến độ "Day X of Y", tỷ lệ tuân thủ, bài dự kiến, test day, khối lượng theo tuần."""
    return render_detail(load_program(program_id))


@bp.route("/<int:program_id>/edit", methods=["GET", "POST"])
def edit(program_id):
    """Sửa thông tin program (tên, mục tiêu, ngày bắt đầu, số tuần, số buổi mỗi tuần)."""
    program = load_program(program_id)
    if request.method == "POST":
        data, errors = validate_program(request.form)
        if errors:
            for message in errors:
                flash(message, "error")
            return render_template("programs/form.html", form=request.form, title="Edit program",
                                   program=program), 400
        db = get_db()
        db.execute(UPDATE_SQL, (data["name"], data["goal"], data["start_date"], data["duration_weeks"],
                                data["sessions_per_week"], program_id))
        db.commit()
        flash("Program updated.", "success")
        return redirect(url_for("programs.detail", program_id=program_id))
    return render_template("programs/form.html", form=dict(program), title="Edit program", program=program)


@bp.route("/<int:program_id>/delete", methods=["POST"])
def delete(program_id):
    """Xóa program. Bản ghi tập vẫn giữ lại (chỉ bỏ liên kết), bài dự kiến bị xóa theo."""
    program = load_program(program_id)
    db = get_db()
    db.execute("DELETE FROM programs WHERE id = ?", (program_id,))
    db.commit()
    flash(f"Program '{program['name']}' deleted. Its workout records were kept (no longer linked to a program).",
          "success")
    return redirect(url_for("programs.index"))


@bp.route("/<int:program_id>/exercises", methods=["POST"])
def add_exercise(program_id):
    """Thêm một bài dự kiến (kèm số hiệp và số lần mục tiêu) vào program."""
    program = load_program(program_id)
    data, errors = validate_planned_exercise(request.form, program_id)
    if errors:
        for message in errors:
            flash(message, "error")
        return render_detail(program, add_form=request.form, status=400)
    db = get_db()
    db.execute("INSERT INTO program_exercises (program_id, exercise_id, target_sets, target_reps) VALUES (?, ?, ?, ?)",
               (program_id, data["exercise_id"], data["target_sets"], data["target_reps"]))
    db.commit()
    flash("Exercise added to the plan.", "success")
    return redirect(url_for("programs.detail", program_id=program_id))


@bp.route("/<int:program_id>/exercises/<int:item_id>/edit", methods=["GET", "POST"])
def edit_exercise(program_id, item_id):
    """Sửa bài dự kiến (đổi bài, số hiệp hoặc số lần mục tiêu)."""
    program = load_program(program_id)
    item = fetch_one_or_404("SELECT * FROM program_exercises WHERE id = ? AND program_id = ?", (item_id, program_id))
    exercises = get_db().execute("SELECT id, name, unit FROM exercises ORDER BY name").fetchall()
    if request.method == "POST":
        data, errors = validate_planned_exercise(request.form, program_id, item_id)
        if errors:
            for message in errors:
                flash(message, "error")
            return render_template("programs/exercise_form.html", program=program, item=item,
                                   exercises=exercises, form=request.form), 400
        db = get_db()
        db.execute("UPDATE program_exercises SET exercise_id = ?, target_sets = ?, target_reps = ? WHERE id = ?",
                   (data["exercise_id"], data["target_sets"], data["target_reps"], item_id))
        db.commit()
        flash("Planned exercise updated.", "success")
        return redirect(url_for("programs.detail", program_id=program_id))
    return render_template("programs/exercise_form.html", program=program, item=item,
                           exercises=exercises, form=dict(item))


@bp.route("/<int:program_id>/exercises/<int:item_id>/delete", methods=["POST"])
def delete_exercise(program_id, item_id):
    """Xóa một bài dự kiến khỏi program (bản ghi tập đã có không bị ảnh hưởng)."""
    load_program(program_id)
    fetch_one_or_404("SELECT id FROM program_exercises WHERE id = ? AND program_id = ?", (item_id, program_id))
    db = get_db()
    db.execute("DELETE FROM program_exercises WHERE id = ?", (item_id,))
    db.commit()
    flash("Planned exercise removed.", "success")
    return redirect(url_for("programs.detail", program_id=program_id))


@bp.route("/<int:program_id>/finish", methods=["POST"])
def finish(program_id):
    """Nút "Finish program": đánh dấu đã xong (kết thúc sớm thì ghi ngày hôm nay) rồi mở báo cáo cuối đợt."""
    program = load_program(program_id)
    s = program_report.summarize(get_db(), program, date.today())
    if not s["has_started"]:
        flash("This program has not started yet, so it cannot be finished.", "error")
        return redirect(url_for("programs.detail", program_id=program_id))
    if program["status"] != "completed":
        finished = min(date.today(), s["end"]).isoformat()
        db = get_db()
        db.execute("UPDATE programs SET status = 'completed', finished_date = ? WHERE id = ?", (finished, program_id))
        db.commit()
        flash("Program finished. Here is your end-of-program report: rate it at the bottom.", "success")
    return redirect(url_for("programs.report", program_id=program_id))


@bp.route("/<int:program_id>/report")
def report(program_id):
    """Báo cáo cuối đợt: chỉ có khi đã qua ngày kết thúc hoặc đã bấm "Finish program"."""
    program = load_program(program_id)
    s = program_report.summarize(get_db(), program, date.today())
    if not s["is_finished"]:
        flash("The report becomes available after the end date, or once you press 'Finish program'.", "info")
        return redirect(url_for("programs.detail", program_id=program_id))
    return render_template("programs/report.html", s=s, form=dict(program), decisions=DECISIONS)


@bp.route("/<int:program_id>/review", methods=["POST"])
def review(program_id):
    """Lưu phần tự đánh giá: điểm 1–5, nhận xét, Keep / Adjust / Drop. Program được đánh dấu là đã xong."""
    program = load_program(program_id)
    db = get_db()
    s = program_report.summarize(db, program, date.today())
    if not s["is_finished"]:
        flash("You can review a program after its end date, or after pressing 'Finish program'.", "error")
        return redirect(url_for("programs.detail", program_id=program_id))

    errors = []
    rating = parse_int(request.form.get("rating"), "Rating", errors, min_value=1, max_value=5)
    decision = request.form.get("decision")
    if decision not in DECISIONS:
        errors.append("Please choose Keep, Adjust or Drop.")
    review_text = clean_text(request.form.get("review"), "Review", errors, max_length=2000)
    if errors:
        for message in errors:
            flash(message, "error")
        return render_template("programs/report.html", s=s, form=request.form, decisions=DECISIONS), 400

    finished = program["finished_date"] or min(date.today(), s["end"]).isoformat()
    db.execute(
        "UPDATE programs SET rating = ?, review = ?, decision = ?, status = 'completed', finished_date = ? WHERE id = ?",
        (rating, review_text, decision, finished, program_id),
    )
    db.commit()
    flash("Review saved.", "success")
    return redirect(url_for("programs.report", program_id=program_id))
