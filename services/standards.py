"""standards.py: xếp mức kết quả test thể lực theo bảng ngưỡng trong data/standards.csv.

Mỗi dòng CSV: test, sex, age_min, age_max, level, min_value, source.
`min_value` là ngưỡng để ĐẠT mức đó (bài "càng cao càng tốt": kết quả >= ngưỡng).
"Below average" không có dòng riêng: dưới ngưỡng Average là Below average.
"""
import csv
import textwrap

LEVELS = ["Below average", "Average", "Good", "Athlete", "Elite"]  # từ thấp đến cao
CSV_LEVELS = LEVELS[1:]
SEXES = ("male", "female")


def load_standards(path):
    """Đọc file CSV ngưỡng, đổi các cột số sang số. Dòng sai định dạng → ValueError kèm số dòng."""
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for line_no, row in enumerate(csv.DictReader(f), start=2):
            try:
                item = {
                    "test": row["test"].strip(),
                    "sex": row["sex"].strip(),
                    "age_min": int(row["age_min"]),
                    "age_max": int(row["age_max"]),
                    "level": row["level"].strip(),
                    "min_value": float(row["min_value"]),
                    "source": (row["source"] or "").strip(),
                }
            except (KeyError, TypeError, ValueError, AttributeError) as exc:
                raise ValueError(f"{path}, line {line_no}: cannot read this row ({exc!r})") from exc
            if item["level"] not in CSV_LEVELS or item["sex"] not in SEXES:
                raise ValueError(f"{path}, line {line_no}: unknown level or sex")
            rows.append(item)
    return rows


def age_in_year(birth_year, year):
    """Tuổi tính đơn giản = năm − năm sinh (lớn hơn tuổi thật 1 nếu năm đó chưa tới sinh nhật)."""
    return None if birth_year is None else year - birth_year


def thresholds_for(standards, test_name, sex, age):
    """Các ngưỡng áp dụng cho một bài test, giới tính và tuổi: {mức: dòng CSV}. Không có → {}."""
    if sex is None or age is None:
        return {}
    return {r["level"]: r for r in standards
            if r["test"] == test_name and r["sex"] == sex and r["age_min"] <= age <= r["age_max"]}


def classify(value, thresholds, higher_is_better=True):
    """Mức của một kết quả: mức cao nhất mà kết quả đạt ngưỡng (>= nếu càng cao càng tốt, <= nếu ngược lại).
    Không đạt cả ngưỡng Average → "Below average". Không có ngưỡng nào → None (không xếp được)."""
    if not thresholds:
        return None
    for level in reversed(CSV_LEVELS):
        row = thresholds.get(level)
        if row is None:
            continue
        reached = value >= row["min_value"] if higher_is_better else value <= row["min_value"]
        if reached:
            return level
    return LEVELS[0]


def next_level(value, thresholds, higher_is_better=True):
    """Mức kế tiếp và ngưỡng cần đạt, ví dụ ("Good", 25.0). Đã Elite hoặc không có ngưỡng → None."""
    current = classify(value, thresholds, higher_is_better)
    if current is None:
        return None
    for level in LEVELS[LEVELS.index(current) + 1:]:
        if level in thresholds:
            return level, thresholds[level]["min_value"]
    return None


def is_placeholder(source):
    """Ngưỡng chưa kiểm chứng: cột source để trống hoặc bắt đầu bằng "PLACEHOLDER"."""
    return not source or source.strip().upper().startswith("PLACEHOLDER")


def uses_placeholder(thresholds):
    """True nếu có ít nhất một ngưỡng tạm trong nhóm ngưỡng đang dùng."""
    return any(is_placeholder(row["source"]) for row in thresholds.values())


def evaluate(standards, test, value, year, sex, birth_year):
    """Mọi thứ trang web cần cho một kết quả: mức, chỉ số mức (1–5, dùng cho radar), mức kế tiếp,
    có dùng ngưỡng tạm không, và lý do nếu không xếp được. `year` là năm làm test (để tính tuổi lúc đó)."""
    age = age_in_year(birth_year, year)
    thresholds = thresholds_for(standards, test["name"], sex, age)
    higher = bool(test["higher_is_better"])
    level = classify(value, thresholds, higher)
    if sex is None or birth_year is None:
        reason = "Set your sex and birth year in your profile to see a level."
    elif not thresholds:
        reason = f"No reference values for this test at age {age}."
    else:
        reason = None
    return {
        "level": level,
        "level_index": LEVELS.index(level) + 1 if level else None,
        "next": next_level(value, thresholds, higher),
        "placeholder": uses_placeholder(thresholds),
        "reason": reason,
        "age": age,
    }


def wrap_label(name, width=16):
    """Chia tên dài thành tối đa 2 dòng cho nhãn biểu đồ radar ("Knee-to-wall ankle mobility" → 2 dòng)."""
    lines = textwrap.wrap(name, width)
    return lines if len(lines) <= 2 else [lines[0], " ".join(lines[1:])]
