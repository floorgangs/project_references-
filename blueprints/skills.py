"""skills.py: thang kỹ năng (Front lever, Planche, Handstand, Muscle-up): đánh dấu bậc đã đạt kèm ngày."""
from flask import Blueprint, flash, redirect, render_template, request, url_for

from blueprints.helpers import clean_text, parse_date
from db import fetch_one_or_404, get_db
from services.skills import ladder_summary

bp = Blueprint("skills", __name__, url_prefix="/skills")

# Mọi bậc của mọi thang; LEFT JOIN để bậc chưa đạt vẫn có dòng (achieved_date là NULL)
STEPS_SQL = """
SELECT s.id, s.ladder_id, s.position, s.name, p.achieved_date, p.note
FROM skill_steps s
LEFT JOIN skill_progress p ON p.step_id = s.id
ORDER BY s.ladder_id, s.position
"""


def load_ladders():
    """Mọi thang kỹ năng, kèm các bậc và phần tóm tắt tiến độ của từng thang."""
    db = get_db()
    steps_by_ladder = {}
    for step in db.execute(STEPS_SQL):
        steps_by_ladder.setdefault(step["ladder_id"], []).append(step)
    ladders = []
    for ladder in db.execute("SELECT id, name, description FROM skill_ladders ORDER BY id"):
        steps = steps_by_ladder.get(ladder["id"], [])
        achieved = {s["id"]: s["achieved_date"] for s in steps if s["achieved_date"]}
        ladders.append({"ladder": ladder, "steps": steps, "summary": ladder_summary(steps, achieved)})
    return ladders


@bp.route("/")
def index():
    """Trang thang kỹ năng: bậc đã đạt hiện ngày đạt, bậc chưa đạt có form đánh dấu."""
    return render_template("skills/index.html", ladders=load_ladders())


@bp.route("/steps/<int:step_id>/achieve", methods=["POST"])
def achieve(step_id):
    """Đánh dấu một bậc đã đạt, hoặc sửa ngày đạt nếu đã đánh dấu. Không tự đánh dấu các bậc thấp hơn."""
    step = fetch_one_or_404("SELECT id, ladder_id, name FROM skill_steps WHERE id = ?", (step_id,))
    errors = []
    achieved_date = parse_date(request.form.get("achieved_date"), "Date", errors)
    note = clean_text(request.form.get("note"), "Note", errors, max_length=200)
    if errors:
        for message in errors:
            flash(message, "error")
        return render_template("skills/index.html", ladders=load_ladders()), 400
    db = get_db()
    # "ON CONFLICT ... DO UPDATE": bậc đã có dòng trong skill_progress thì cập nhật ngày, chưa có thì thêm mới
    db.execute(
        "INSERT INTO skill_progress (step_id, achieved_date, note) VALUES (?, ?, ?) "
        "ON CONFLICT (step_id) DO UPDATE SET achieved_date = excluded.achieved_date, note = excluded.note",
        (step_id, achieved_date, note),
    )
    db.commit()
    flash(f"Marked '{step['name']}' as achieved.", "success")
    return redirect(url_for("skills.index", _anchor=f"ladder-{step['ladder_id']}"))


@bp.route("/steps/<int:step_id>/undo", methods=["POST"])
def undo(step_id):
    """Bỏ đánh dấu một bậc (ví dụ khi bấm nhầm)."""
    step = fetch_one_or_404("SELECT id, ladder_id, name FROM skill_steps WHERE id = ?", (step_id,))
    db = get_db()
    db.execute("DELETE FROM skill_progress WHERE step_id = ?", (step_id,))
    db.commit()
    flash(f"'{step['name']}' is no longer marked as achieved.", "success")
    return redirect(url_for("skills.index", _anchor=f"ladder-{step['ladder_id']}"))
