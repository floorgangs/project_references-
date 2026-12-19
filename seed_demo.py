"""seed_demo.py: tạo dữ liệu demo để mở app lên là thấy ngay heatmap và các biểu đồ.

Cách dùng:
    python seed_demo.py           # thêm dữ liệu demo (tự tạo database nếu chưa có)
    python seed_demo.py --force   # XÓA database cũ rồi tạo lại với dữ liệu demo

Mọi ngày tháng đều tính lùi từ hôm nay, nên chạy lúc nào cũng thấy dữ liệu "gần đây".
Số ngẫu nhiên dùng hạt giống cố định (random.Random(42)), nên cùng một ngày chạy lại cho cùng kết quả.
"""
import argparse
import os
import random
import sys
from datetime import date, timedelta

from werkzeug.security import generate_password_hash

import db

DEMO_WEEKS = 35            # khoảng 8 tháng bản ghi tập
BREAK_WEEKS = {9, 10, 21}  # các tuần nghỉ hẳn (du lịch, ốm)
LIGHT_WEEKS = {5, 16, 27}  # các tuần bận, chỉ tập 2 buổi (làm đứt streak)

# (tên, nhóm, đơn vị)
EXERCISES = [
    ("Push-up", "push", "reps"),
    ("Dips", "push", "reps"),
    ("Pike push-up", "push", "reps"),
    ("Pull-up", "pull", "reps"),
    ("Australian row", "pull", "reps"),
    ("Front lever raise", "pull", "reps"),
    ("Squat", "legs", "reps"),
    ("Pistol squat", "legs", "reps"),
    ("Plank", "core", "seconds"),
    ("L-sit", "core", "seconds"),
    ("Handstand hold", "skill", "seconds"),
    ("Jump rope", "cardio", "seconds"),
    ("Deep squat hold", "mobility", "seconds"),
]

# "Sức" tối đa trong 1 hiệp theo thời gian: danh sách (ngày thứ t kể từ đầu dữ liệu demo, giá trị).
# Giữa hai mốc thì nội suy tuyến tính. Một số đoạn đi ngang (không tiến bộ) cho giống thực tế.
CAPACITY = {
    "Push-up": [(0, 16), (14, 19), (53, 27), (84, 26), (224, 31), (252, 33)],
    "Dips": [(0, 8), (14, 10), (53, 15), (224, 18), (252, 20)],
    "Pike push-up": [(0, 5), (84, 8), (110, 8), (224, 11), (252, 12)],
    "Pull-up": [(0, 5), (14, 6), (53, 10), (84, 10), (224, 12), (252, 13)],
    "Australian row": [(0, 12), (14, 14), (53, 20), (252, 24)],
    "Front lever raise": [(0, 2), (252, 7)],
    "Squat": [(0, 30), (252, 50)],
    "Pistol squat": [(0, 1), (120, 3), (252, 6)],
    "Plank": [(0, 50), (84, 75), (110, 78), (224, 105), (252, 115)],
    "L-sit": [(0, 5), (84, 12), (110, 12), (252, 20)],
    "Handstand hold": [(0, 6), (84, 15), (110, 16), (252, 32)],
    "Jump rope": [(0, 90), (252, 240)],
    "Deep squat hold": [(0, 30), (252, 120)],
}

# Buổi tập thường (ngoài program) luân phiên 3 kiểu; mỗi buổi lấy 4–6 bài đầu danh sách.
SESSION_TEMPLATES = [
    ["Push-up", "Pull-up", "Dips", "Pike push-up", "Australian row", "Plank"],
    ["Squat", "Pistol squat", "L-sit", "Plank", "Deep squat hold", "Jump rope"],
    ["Handstand hold", "Front lever raise", "L-sit", "Pull-up", "Push-up", "Deep squat hold"],
]

# 3 program demo. start_week tính từ tuần đầu của dữ liệu demo.
# plan: bài dự kiến → (số hiệp, số lần/giây mục tiêu). baseline/final: kết quả test đầu/cuối đợt.
PROGRAMS = [
    {
        "name": "Pull-up Foundations",
        "goal": "Go from 6 to 10 strict pull-ups and build pulling volume.",
        "start_week": 2, "weeks": 6, "per_week": 3,
        "plan": {"Pull-up": (5, 5), "Australian row": (3, 12), "Push-up": (3, 15), "Dips": (3, 8)},
        "baseline": {"Pull-up": 6, "Australian row": 14, "Push-up": 19, "Dips": 10},
        "final": {"Pull-up": 10, "Australian row": 20, "Push-up": 27, "Dips": 15},
        "review": (5, "keep", "Clear progress on every test. Five sets of five pull-ups three times "
                              "a week worked well. Keep this as my base block."),
    },
    {
        "name": "Handstand & Core Block",
        "goal": "Longer handstand holds and a 20 s L-sit.",
        "start_week": 12, "weeks": 4, "per_week": 4,
        "plan": {"Handstand hold": (5, 12), "L-sit": (4, 8), "Plank": (3, 60), "Pike push-up": (3, 6)},
        "baseline": {"Handstand hold": 15, "L-sit": 12, "Plank": 75, "Pike push-up": 8},
        "final": {"Handstand hold": 16, "L-sit": 12, "Plank": 77, "Pike push-up": 8},
        "review": (2, "adjust", "Almost no progress. Four sessions a week was too much during exams "
                                "and the holds felt the same at the end. Next time: fewer sessions, "
                                "more wall drills."),
    },
    {
        "name": "Push Strength",
        "goal": "40 push-ups in one set and 25 dips.",
        "start_week": DEMO_WEEKS - 3, "weeks": 8, "per_week": 3,
        "plan": {"Push-up": (4, 20), "Dips": (4, 12), "Pike push-up": (3, 8), "Plank": (3, 75)},
        "baseline": {"Push-up": 31, "Dips": 18, "Pike push-up": 11, "Plank": 105},
        "final": None,   # program đang chạy dở: chưa có test cuối đợt
        "review": None,
    },
]

NOTES = ["Felt strong today", "Tired after exams", "Short session, busy day", "New personal best feeling",
         "Slept badly", "Trained outdoors", "Elbow a bit sore", "Great energy"]

HAS_DATA_SQL = """
    SELECT (SELECT COUNT(*) FROM workouts) + (SELECT COUNT(*) FROM programs)
         + (SELECT COUNT(*) FROM body_metrics) + (SELECT COUNT(*) FROM benchmark_results)
         + (SELECT COUNT(*) FROM photos) + (SELECT COUNT(*) FROM skill_progress)
"""


def demo_start(today):
    """Ngày bắt đầu dữ liệu demo: thứ Hai của tuần cách đây DEMO_WEEKS tuần."""
    this_monday = today - timedelta(days=today.weekday())
    return this_monday - timedelta(weeks=DEMO_WEEKS)


def capacity(name, t):
    """Nội suy tuyến tính "sức" tối đa của bài `name` vào ngày thứ t."""
    points = CAPACITY[name]
    if t <= points[0][0]:
        return points[0][1]
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * (t - t0) / (t1 - t0)
    return points[-1][1]


def program_for_week(week):
    """Program đang chạy trong tuần `week` (hoặc None)."""
    for program in PROGRAMS:
        if program["start_week"] <= week < program["start_week"] + program["weeks"]:
            return program
    return None


def session_days(week, program, rng):
    """Chọn các ngày tập trong tuần (0 = thứ Hai … 6 = Chủ nhật)."""
    if week in BREAK_WEEKS:
        return []
    if week in LIGHT_WEEKS:
        return [1, 4]
    if program and program["per_week"] == 4:
        return rng.choice([[0, 1, 3, 5], [0, 2, 4, 6], [0, 2, 4]])  # đôi khi chỉ được 3 buổi
    if program:
        return rng.choice([[0, 2, 4], [0, 2, 4], [1, 3, 5]])
    return rng.choice([[0, 2, 4], [0, 2, 4, 5], [1, 3, 5], [0, 1, 3, 5], [0, 2, 5]])


def seed_exercises(conn):
    """Thêm các bài tập demo; trả về dict tên → id."""
    conn.executemany("INSERT OR IGNORE INTO exercises (name, category, unit) VALUES (?, ?, ?)", EXERCISES)
    return {row["name"]: row["id"] for row in conn.execute("SELECT id, name FROM exercises")}


def seed_programs(conn, today, exercise_ids):
    """Thêm 3 program demo (2 đã xong, 1 đang chạy) và các bài dự kiến; trả về dict tên → id."""
    start = demo_start(today)
    program_ids = {}
    for p in PROGRAMS:
        start_date = start + timedelta(weeks=p["start_week"])
        end_date = start_date + timedelta(days=p["weeks"] * 7 - 1)
        if p["review"]:
            rating, decision, review = p["review"]
            status, finished = "completed", end_date.isoformat()
        else:
            rating = decision = review = finished = None
            status = "active"
        cursor = conn.execute(
            """INSERT INTO programs (name, goal, start_date, duration_weeks, sessions_per_week,
                                     status, finished_date, rating, review, decision)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (p["name"], p["goal"], start_date.isoformat(), p["weeks"], p["per_week"],
             status, finished, rating, review, decision),
        )
        program_ids[p["name"]] = cursor.lastrowid
        for name, (sets, reps) in p["plan"].items():
            conn.execute(
                "INSERT INTO program_exercises (program_id, exercise_id, target_sets, target_reps) VALUES (?, ?, ?, ?)",
                (cursor.lastrowid, exercise_ids[name], sets, reps),
            )
    return program_ids


def seed_workouts(conn, rng, today, exercise_ids, program_ids):
    """Tạo bản ghi tập trong DEMO_WEEKS tuần: 3–4 buổi/tuần, có tuần nghỉ, tiến bộ tăng dần nhưng không đều."""
    start = demo_start(today)
    rows = []
    template_index = 0
    last_session = None

    for week in range(DEMO_WEEKS + 1):
        program = program_for_week(week)
        days = session_days(week, program, rng)
        for i, weekday in enumerate(days):
            day = start + timedelta(weeks=week, days=weekday)
            if day > today:
                break
            t = (day - start).days
            # Vừa nghỉ dài (hơn 10 ngày) thì yếu đi một chút
            fatigue = 0.9 if last_session and (day - last_session).days > 10 else 1.0
            last_session = day
            program_id = program_ids.get(program["name"]) if program else None
            iso = day.isoformat()

            # Test day: buổi đầu tiên và buổi cuối cùng của program (mỗi bài 1 hiệp, cố hết sức)
            tests = None
            if program and week == program["start_week"] and i == 0:
                tests = program["baseline"]
            elif program and week == program["start_week"] + program["weeks"] - 1 and i == len(days) - 1:
                tests = program["final"]
            if tests:
                for name, value in tests.items():
                    rows.append((iso, exercise_ids[name], 1, value, "Test day", program_id, 1))
                continue

            if program:
                # Buổi trong program: làm đủ các bài dự kiến, đôi khi thiếu 1 hiệp
                for name, (target_sets, target_reps) in program["plan"].items():
                    sets = target_sets - 1 if rng.random() < 0.15 else target_sets
                    cap = capacity(name, t) * fatigue * 0.9
                    reps = max(1, round(min(target_reps * rng.uniform(0.9, 1.1), cap)))
                    rows.append((iso, exercise_ids[name], sets, reps, None, program_id, 0))
            else:
                # Buổi thường: luân phiên 3 kiểu buổi, mỗi bài 2–4 hiệp ở 60–85% sức tối đa
                names = SESSION_TEMPLATES[template_index % 3][: rng.randint(4, 6)]
                template_index += 1
                for name in names:
                    reps = max(1, round(capacity(name, t) * fatigue * rng.uniform(0.6, 0.85)))
                    note = rng.choice(NOTES) if rng.random() < 0.04 else None
                    rows.append((iso, exercise_ids[name], rng.randint(2, 4), reps, note, None, 0))

    conn.executemany(
        """INSERT INTO workouts (date, exercise_id, sets, reps, note, program_id, is_test)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        rows,
    )
    return len(rows)


def seed_profile(conn, today):
    """Hồ sơ demo: cao 172 cm, nam, 23 tuổi, mục tiêu 3 buổi/tuần."""
    conn.execute(
        "UPDATE profile SET height_cm = 172, birth_year = ?, sex = 'male', weekly_session_target = 3 WHERE id = 1",
        (today.year - 23,),
    )


# Cân nặng theo thời gian: (tỷ lệ quãng thời gian đã qua 0 → 1, cân nặng). Giảm mỡ rồi tăng cơ chậm.
WEIGHT_CURVE = [(0.0, 72.4), (0.35, 68.6), (0.55, 68.9), (1.0, 70.6)]
WAIST_CURVE = [(0.0, 84.5), (0.35, 79.8), (1.0, 80.6)]
BODY_NOTES = ["Morning, fasted", "After a holiday weekend", "Felt bloated", "New scale"]


def interpolate(curve, fraction):
    """Nội suy tuyến tính trên đường cong dạng [(tỷ lệ, giá trị), ...]."""
    for (f0, v0), (f1, v1) in zip(curve, curve[1:]):
        if fraction <= f1:
            return v0 + (v1 - v0) * (fraction - f0) / (f1 - f0)
    return curve[-1][1]


def seed_body_metrics(conn, rng, today):
    """Cân mỗi Chủ nhật trong 2 năm gần nhất (104 lần); vòng eo đo 2 tuần một lần."""
    last_sunday = today - timedelta(days=(today.weekday() + 1) % 7)
    first = last_sunday - timedelta(weeks=103)
    total_days = (last_sunday - first).days
    rows = []
    day = first
    week = 0
    while day <= last_sunday:
        fraction = (day - first).days / total_days
        weight = round(interpolate(WEIGHT_CURVE, fraction) + rng.gauss(0, 0.3), 1)
        waist = round(interpolate(WAIST_CURVE, fraction) + rng.gauss(0, 0.3), 1) if week % 2 == 0 else None
        note = rng.choice(BODY_NOTES) if rng.random() < 0.05 else None
        rows.append((day.isoformat(), weight, waist, note))
        day += timedelta(weeks=1)
        week += 1
    conn.executemany("INSERT INTO body_metrics (date, weight_kg, waist_cm, note) VALUES (?, ?, ?, ?)", rows)
    return len(rows)


# Kết quả test thể lực: 3 đợt test vào thứ Bảy của tuần 1, 17 và 33 (tính từ ngày bắt đầu dữ liệu demo).
# Số liệu khớp với mức năng lực ở CAPACITY; None = đợt đó không làm bài này.
BENCHMARK_WEEKS = [1, 17, 33]
BENCHMARK_RESULTS = {
    "Max push-ups": [18, 27, 32],
    "Max pull-ups": [6, 10, 12],
    "Plank hold": [55, 82, 110],
    "Cooper 12-minute run": [2150, None, 2380],
    "Sit-and-reach": [-8, -4, -1],
    "Deep squat hold": [35, 75, 115],
    "Knee-to-wall ankle mobility": [7, 8, 9.5],
}
BENCHMARK_NOTES = {("Cooper 12-minute run", 1): "Windy day on the track"}


def seed_benchmarks(conn, today):
    """Ba đợt test thể lực; bài tiến bộ nhiều, bài gần như đứng yên."""
    test_ids = {name: test_id for test_id, name in conn.execute("SELECT id, name FROM benchmark_tests")}
    start = demo_start(today)
    rows = []
    for name, values in BENCHMARK_RESULTS.items():
        for week, value in zip(BENCHMARK_WEEKS, values):
            if value is not None:
                day = start + timedelta(weeks=week, days=5)  # thứ Bảy
                rows.append((test_ids[name], day.isoformat(), value, BENCHMARK_NOTES.get((name, week))))
    conn.executemany("INSERT INTO benchmark_results (test_id, date, value, note) VALUES (?, ?, ?, ?)", rows)
    return len(rows)


# Bậc kỹ năng đã đạt: (tên thang, bậc thứ mấy, tuần đạt, ghi chú). Front lever lên 2 bậc, các thang khác 1–2 bậc.
SKILL_PROGRESS = [
    ("Front lever", 1, 8, None),
    ("Front lever", 2, 30, "Held 8 s"),
    ("Planche", 1, 12, None),
    ("Handstand", 1, 14, None),
    ("Muscle-up", 1, 18, None),
    ("Muscle-up", 2, 26, None),
]


def seed_skills(conn, today):
    """Đánh dấu vài bậc kỹ năng đã đạt (vào thứ Tư của tuần tương ứng)."""
    start = demo_start(today)
    rows = []
    for ladder, position, week, note in SKILL_PROGRESS:
        step_id = conn.execute(
            "SELECT s.id FROM skill_steps s JOIN skill_ladders l ON l.id = s.ladder_id "
            "WHERE l.name = ? AND s.position = ?", (ladder, position)).fetchone()[0]
        rows.append((step_id, (start + timedelta(weeks=week, days=2)).isoformat(), note))
    conn.executemany("INSERT INTO skill_progress (step_id, achieved_date, note) VALUES (?, ?, ?)", rows)
    return len(rows)


DEMO_PASSWORD = "demo"


def seed_password(conn):
    """Đặt mật khẩu demo nếu chưa có mật khẩu nào. Đã đặt mật khẩu riêng thì giữ nguyên."""
    if conn.execute("SELECT password_hash FROM profile WHERE id = 1").fetchone()[0] is not None:
        return "unchanged (a password was already set)"
    conn.execute("UPDATE profile SET password_hash = ? WHERE id = 1", (generate_password_hash(DEMO_PASSWORD),))
    return f"{DEMO_PASSWORD!r} (log in with it)"


def seed(conn, today):
    """Tạo toàn bộ dữ liệu demo trong database đã có cấu trúc; trả về dict thống kê để in ra."""
    rng = random.Random(42)
    exercise_ids = seed_exercises(conn)
    program_ids = seed_programs(conn, today, exercise_ids)
    workout_count = seed_workouts(conn, rng, today, exercise_ids, program_ids)
    seed_profile(conn, today)
    body_count = seed_body_metrics(conn, rng, today)
    benchmark_count = seed_benchmarks(conn, today)
    skill_count = seed_skills(conn, today)
    password = seed_password(conn)
    conn.commit()
    return {"exercises": len(exercise_ids), "programs": len(program_ids), "workouts": workout_count,
            "body metric entries": body_count, "fitness test results": benchmark_count,
            "skill steps achieved": skill_count, "password": password}


def main():
    """Chạy từ dòng lệnh: thêm dữ liệu demo; database đã có dữ liệu thì từ chối, trừ khi thêm --force."""
    parser = argparse.ArgumentParser(description="Fill the CaliLog database with demo data.")
    parser.add_argument("--force", action="store_true",
                        help="delete the existing database first (ALL data is lost)")
    args = parser.parse_args()

    path = db.DEFAULT_DB_PATH
    if os.path.exists(path) and args.force:
        try:
            os.remove(path)
        except PermissionError:
            print("Cannot delete the database: it is in use. Stop the app (Ctrl+C) and try again.")
            sys.exit(1)
    if not os.path.exists(path):
        db.create_database(path)

    conn = db.connect(path)
    try:
        if conn.execute(HAS_DATA_SQL).fetchone()[0] > 0:
            print("The database already contains data, so nothing was changed.")
            print("Use --force to delete it and start over with demo data (all current data will be lost).")
            sys.exit(1)
        summary = seed(conn, date.today())
    finally:
        conn.close()

    print("Demo data created:")
    for key, value in summary.items():
        print(f"  {key}: {value}")


if __name__ == "__main__":
    main()
