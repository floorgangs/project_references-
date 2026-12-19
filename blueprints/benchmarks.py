"""benchmarks.py: test thể lực: tổng quan (kết quả mới nhất, mức xếp loại, radar), chi tiết từng bài test,
ghi / sửa / xóa kết quả. Ngưỡng xếp mức đọc từ data/standards.csv (xem services/standards.py)."""
from datetime import date

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

from blueprints.body import load_profile
from blueprints.helpers import clean_text, parse_date, parse_float, parse_int
from db import fetch_one_or_404, get_db
from services import standards

bp = Blueprint("benchmarks", __name__, url_prefix="/benchmarks")

# Kết quả mới nhất của mỗi bài test. LEFT JOIN: bài chưa làm lần nào vẫn có một dòng (cột kết quả là NULL).
LATEST_SQL = """
SELECT t.id, t.name, t.unit, t.higher_is_better,
       r.id AS result_id, r.date, r.value,
       (SELECT COUNT(*) FROM benchmark_results c WHERE c.test_id = t.id) AS result_count
FROM benchmark_tests t
LEFT JOIN benchmark_results r ON r.id = (
    SELECT r2.id FROM benchmark_results r2
    WHERE r2.test_id = t.id
    ORDER BY r2.date DESC, r2.id DESC
    LIMIT 1)
ORDER BY t.id
"""

# Giới hạn hợp lý cho một kết quả, theo đơn vị của bài test (chặn gõ nhầm kiểu 3000 lần hít đất)
VALUE_LIMITS = {"reps": (0, 1000), "s": (0, 7200), "m": (0, 6000), "cm": (-50, 100)}


def load_reference():
    """Đọc bảng ngưỡng. Mỗi request đọc lại file, nên sửa CSV xong chỉ cần tải lại trang."""
    return standards.load_standards(current_app.config["STANDARDS_CSV"])


def evaluate(reference, test, value, day, profile):
    """Xếp mức một kết quả, dùng tuổi của bạn trong năm làm test."""
    return standards.evaluate(reference, test, value, int(day[:4]), profile["sex"], profile["birth_year"])


@bp.route("/")
def index():
    """Tổng quan: kết quả mới nhất của từng bài test, mức xếp loại, mức kế tiếp và biểu đồ radar."""
    profile = load_profile()
    reference = load_reference()
    rows = []
    for test in get_db().execute(LATEST_SQL):
        result = evaluate(reference, test, test["value"], test["date"], profile) if test["result_id"] else None
        rows.append({"test": test, "eval": result})

    radar = {
        "labels": [standards.wrap_label(r["test"]["name"]) for r in rows],
        "values": [r["eval"]["level_index"] if r["eval"] else None for r in rows],
        "details": [f"{r['test']['value']:g} {r['test']['unit']}, {r['eval']['level'] or 'no level'}"
                    if r["eval"] else "Not tested yet" for r in rows],
        "levels": standards.LEVELS,
    }
    return render_template(
        "benchmarks/index.html",
        rows=rows,
        radar=radar,
        show_radar=any(v is not None for v in radar["values"]),
        profile=profile,
        show_banner=any(r["eval"] and r["eval"]["placeholder"] for r in rows),
    )


@bp.route("/<int:test_id>")
def detail(test_id):
    """Một bài test: cách làm, ngưỡng cho nhóm của bạn, biểu đồ lịch sử và danh sách kết quả."""
    test = fetch_one_or_404("SELECT * FROM benchmark_tests WHERE id = ?", (test_id,))
    profile = load_profile()
    reference = load_reference()
    results = get_db().execute(
        "SELECT id, date, value, note FROM benchmark_results WHERE test_id = ? ORDER BY date DESC, id DESC",
        (test_id,),
    ).fetchall()
    rows = [dict(r, eval=evaluate(reference, test, r["value"], r["date"], profile)) for r in results]

    # Bảng ngưỡng hiện trên trang: nhóm của bạn theo tuổi năm nay
    age = standards.age_in_year(profile["birth_year"], date.today().year)
    group = standards.thresholds_for(reference, test["name"], profile["sex"], age)
    chart = {
        "label": test["name"],
        "unit": test["unit"],
        "points": [{"x": r["date"], "y": r["value"]} for r in reversed(results)],
        "beginAtZero": test["unit"] != "cm",  # cm (sit-and-reach) có thể âm
    }
    return render_template(
        "benchmarks/detail.html",
        test=test,
        rows=rows,
        chart=chart,
        group=[group[level] for level in standards.CSV_LEVELS if level in group],
        age=age,
        profile=profile,
        show_banner=standards.uses_placeholder(group) or any(r["eval"]["placeholder"] for r in rows),
    )


def load_tests():
    """Danh sách bài test cho ô chọn trong form."""
    return get_db().execute("SELECT id, name, unit FROM benchmark_tests ORDER BY id").fetchall()


def validate_result(form):
    """Kiểm tra form kết quả: bài test có thật, ngày không ở tương lai, kết quả nằm trong giới hạn theo đơn vị."""
    errors = []
    test = None
    test_id = parse_int(form.get("test_id"), "Test", errors, min_value=1)
    if test_id is not None:
        test = get_db().execute("SELECT * FROM benchmark_tests WHERE id = ?", (test_id,)).fetchone()
        if test is None:
            errors.append("Please choose a test from the list.")
    result_date = parse_date(form.get("date"), "Date", errors)
    low, high = VALUE_LIMITS.get(test["unit"], (None, None)) if test else (None, None)
    value = parse_float(form.get("value"), "Result", errors, min_value=low, max_value=high)
    note = clean_text(form.get("note"), "Note", errors, max_length=500)
    return {"test_id": test_id, "date": result_date, "value": value, "note": note}, errors


def render_result_form(form, title, status=200):
    """Hiện form kết quả (dùng chung cho thêm và sửa)."""
    return render_template("benchmarks/result_form.html", form=form, title=title, tests=load_tests()), status


def flash_errors(errors):
    """Hiện từng lỗi kiểm tra dữ liệu thành một flash message."""
    for message in errors:
        flash(message, "error")


@bp.route("/results/new", methods=["GET", "POST"])
def create_result():
    """Ghi một kết quả test. Mở từ trang một bài test thì bài đó được chọn sẵn (?test_id=)."""
    if request.method == "POST":
        data, errors = validate_result(request.form)
        if errors:
            flash_errors(errors)
            return render_result_form(request.form, "Add test result", 400)
        db = get_db()
        db.execute("INSERT INTO benchmark_results (test_id, date, value, note) VALUES (?, ?, ?, ?)",
                   (data["test_id"], data["date"], data["value"], data["note"]))
        db.commit()
        flash("Result saved.", "success")
        return redirect(url_for("benchmarks.detail", test_id=data["test_id"]))
    form = {"test_id": request.args.get("test_id", ""), "date": date.today().isoformat()}
    return render_result_form(form, "Add test result")


@bp.route("/results/<int:result_id>/edit", methods=["GET", "POST"])
def edit_result(result_id):
    """Sửa một kết quả test; id không tồn tại → 404."""
    row = fetch_one_or_404("SELECT * FROM benchmark_results WHERE id = ?", (result_id,))
    if request.method == "POST":
        data, errors = validate_result(request.form)
        if errors:
            flash_errors(errors)
            return render_result_form(request.form, "Edit test result", 400)
        db = get_db()
        db.execute("UPDATE benchmark_results SET test_id = ?, date = ?, value = ?, note = ? WHERE id = ?",
                   (data["test_id"], data["date"], data["value"], data["note"], result_id))
        db.commit()
        flash("Result updated.", "success")
        return redirect(url_for("benchmarks.detail", test_id=data["test_id"]))
    form = dict(row)
    form["value"] = f"{row['value']:g}"  # 26.0 → "26"
    return render_result_form(form, "Edit test result")


@bp.route("/results/<int:result_id>/delete", methods=["POST"])
def delete_result(result_id):
    """Xóa một kết quả test (chỉ nhận POST), rồi quay về trang bài test đó."""
    row = fetch_one_or_404("SELECT test_id FROM benchmark_results WHERE id = ?", (result_id,))
    db = get_db()
    db.execute("DELETE FROM benchmark_results WHERE id = ?", (result_id,))
    db.commit()
    flash("Result deleted.", "success")
    return redirect(url_for("benchmarks.detail", test_id=row["test_id"]))
