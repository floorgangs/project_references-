"""Test xếp mức test thể lực theo bảng ngưỡng (mục 3.F) và kiểm tra file data/standards.csv."""
from collections import defaultdict

import pytest

from services.standards import (CSV_LEVELS, LEVELS, age_in_year, classify, evaluate, is_placeholder,
                                load_standards, next_level, thresholds_for, uses_placeholder, wrap_label)

PLACEHOLDER = "PLACEHOLDER - needs verification"


def thresholds(average, good, athlete, elite, source=PLACEHOLDER):
    values = dict(zip(CSV_LEVELS, (average, good, athlete, elite)))
    return {level: {"level": level, "min_value": value, "source": source} for level, value in values.items()}


PUSH_UPS = thresholds(15, 25, 40, 55)


@pytest.mark.parametrize("value, expected", [
    (0, "Below average"), (14, "Below average"), (15, "Average"), (24, "Average"),
    (25, "Good"), (39.5, "Good"), (40, "Athlete"), (55, "Elite"), (80, "Elite"),
])
def test_classify_higher_is_better(value, expected):
    assert classify(value, PUSH_UPS) == expected   # đúng ngưỡng là đạt mức đó


def test_classify_lower_is_better():
    run_seconds = thresholds(300, 260, 230, 210)     # ví dụ bài chạy tính giờ: càng ít giây càng tốt
    assert classify(310, run_seconds, higher_is_better=False) == "Below average"
    assert classify(300, run_seconds, higher_is_better=False) == "Average"
    assert classify(250, run_seconds, higher_is_better=False) == "Good"
    assert classify(200, run_seconds, higher_is_better=False) == "Elite"


def test_negative_values_for_sit_and_reach():
    reach = thresholds(-5, 0, 8, 15)
    assert classify(-8, reach) == "Below average"
    assert classify(-5, reach) == "Average"
    assert classify(0, reach) == "Good"


def test_no_thresholds_means_no_level():
    assert classify(30, {}) is None
    assert next_level(30, {}) is None


def test_next_level():
    assert next_level(5, PUSH_UPS) == ("Average", 15)
    assert next_level(18, PUSH_UPS) == ("Good", 25)
    assert next_level(60, PUSH_UPS) is None          # đã Elite


def test_placeholder_detection():
    assert is_placeholder(PLACEHOLDER)
    assert is_placeholder("placeholder")
    assert is_placeholder("")                        # không ghi nguồn cũng coi là chưa kiểm chứng
    assert not is_placeholder("Verified source (example)")
    assert uses_placeholder(PUSH_UPS)
    assert not uses_placeholder(thresholds(15, 25, 40, 55, source="Verified source (example)"))


def write_csv(path, lines):
    path.write_text("test,sex,age_min,age_max,level,min_value,source\n" + "\n".join(lines) + "\n", encoding="utf-8")
    return path


@pytest.fixture
def small_standards(tmp_path):
    lines = []
    for (age_min, age_max), values in {(18, 29): (15, 25, 40, 55), (30, 39): (14, 22, 36, 50)}.items():
        for level, value in zip(CSV_LEVELS, values):
            lines.append(f"Max push-ups,male,{age_min},{age_max},{level},{value},{PLACEHOLDER}")
    return load_standards(write_csv(tmp_path / "standards.csv", lines))


def test_age_band_selection(small_standards):
    assert age_in_year(2003, 2026) == 23
    assert age_in_year(None, 2026) is None
    assert thresholds_for(small_standards, "Max push-ups", "male", 29)["Average"]["min_value"] == 15
    assert thresholds_for(small_standards, "Max push-ups", "male", 30)["Average"]["min_value"] == 14
    assert thresholds_for(small_standards, "Max push-ups", "female", 23) == {}
    assert thresholds_for(small_standards, "Max push-ups", "male", 16) == {}     # dưới 18: không có bảng
    assert thresholds_for(small_standards, "Max push-ups", None, 23) == {}


def test_evaluate_uses_age_in_the_year_of_the_test(small_standards):
    test = {"name": "Max push-ups", "higher_is_better": 1}
    # 14 lần: năm 2026 (23 tuổi, ngưỡng Average 15) → Below average; năm 2033 (30 tuổi, ngưỡng 14) → Average
    assert evaluate(small_standards, test, 14, 2026, "male", 2003)["level"] == "Below average"
    result = evaluate(small_standards, test, 14, 2033, "male", 2003)
    assert result["level"] == "Average" and result["level_index"] == 2 and result["placeholder"]


def test_evaluate_explains_missing_level(small_standards):
    test = {"name": "Max push-ups", "higher_is_better": 1}
    no_profile = evaluate(small_standards, test, 20, 2026, None, 2003)
    assert no_profile["level"] is None and "profile" in no_profile["reason"]
    too_young = evaluate(small_standards, test, 20, 2026, "male", 2012)
    assert too_young["level"] is None and "age 14" in too_young["reason"]


def test_bad_csv_row_is_reported_with_line_number(tmp_path):
    path = write_csv(tmp_path / "bad.csv", [f"Max push-ups,male,18,29,Superb,15,{PLACEHOLDER}"])
    with pytest.raises(ValueError, match="line 2"):
        load_standards(path)
    path = write_csv(tmp_path / "bad2.csv", [f"Max push-ups,male,18,29,Average,lots,{PLACEHOLDER}"])
    with pytest.raises(ValueError, match="line 2"):
        load_standards(path)


def test_wrap_label():
    assert wrap_label("Plank hold") == ["Plank hold"]
    assert wrap_label("Knee-to-wall ankle mobility") == ["Knee-to-wall", "ankle mobility"]


def test_project_standards_csv_is_complete(app, db_conn):
    """File thật: khớp tên bài test trong database, mỗi nhóm đủ 4 mức tăng dần, các nhóm tuổi liền nhau."""
    rows = load_standards(app.config["STANDARDS_CSV"])
    test_names = {name for (name,) in db_conn.execute("SELECT name FROM benchmark_tests")}
    assert {r["test"] for r in rows} == test_names

    groups = defaultdict(dict)
    bands = defaultdict(set)
    for r in rows:
        groups[(r["test"], r["sex"], r["age_min"], r["age_max"])][r["level"]] = r["min_value"]
        bands[(r["test"], r["sex"])].add((r["age_min"], r["age_max"]))
        assert r["source"], "every row must name its source or say PLACEHOLDER"
    for key, levels in groups.items():
        values = [levels[level] for level in CSV_LEVELS]
        assert values == sorted(values) and len(set(values)) == 4, key
    for key, ranges in bands.items():
        ordered = sorted(ranges)
        assert ordered[0][0] == 18 and ordered[-1][1] == 99, key
        assert all(a[1] + 1 == b[0] for a, b in zip(ordered, ordered[1:])), key
    assert LEVELS[0] == "Below average" and LEVELS[1:] == CSV_LEVELS
