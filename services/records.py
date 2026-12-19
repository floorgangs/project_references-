"""records.py: kỷ lục cá nhân (PR) = số lần / số giây tốt nhất trong MỘT hiệp của từng bài."""
from constants import CATEGORIES

# Với mỗi bài: reps lớn nhất, và ngày ĐẦU TIÊN đạt được con số đó.
PR_SQL = """
    SELECT e.id AS exercise_id, e.name, e.category, e.unit, best.best_reps,
           (SELECT MIN(w.date) FROM workouts w
            WHERE w.exercise_id = e.id AND w.reps = best.best_reps) AS achieved_on
    FROM exercises e
    JOIN (SELECT exercise_id, MAX(reps) AS best_reps
          FROM workouts GROUP BY exercise_id) AS best ON best.exercise_id = e.id
"""


def personal_records(db):
    """Bảng kỷ lục: mỗi bài một dòng (kết quả tốt nhất + ngày đạt), sắp theo nhóm bài rồi tên."""
    rows = db.execute(PR_SQL).fetchall()
    return sorted(rows, key=lambda r: (CATEGORIES.index(r["category"]), r["name"].lower()))


def previous_best(db, exercise_id, exclude_workout_id):
    """Kỷ lục của bài, không tính bản ghi `exclude_workout_id` (None nếu chưa có bản ghi nào khác)."""
    row = db.execute(
        "SELECT MAX(reps) FROM workouts WHERE exercise_id = ? AND id != ?",
        (exercise_id, exclude_workout_id),
    ).fetchone()
    return row[0]


def is_new_pr(new_reps, old_best):
    """Là PR mới khi đã có kỷ lục cũ và kết quả mới VƯỢT HẲN kỷ lục đó (bằng thì không tính)."""
    return old_best is not None and new_reps > old_best
