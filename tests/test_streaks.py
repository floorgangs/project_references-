"""Test streak theo tuần (mục 3.B.2): một tuần được tính khi có ít nhất `target` buổi (ngày có tập)."""
from datetime import date, timedelta

from services.streaks import sessions_per_week, week_start, weekly_streaks

MONDAY = date(2026, 1, 5)  # thứ Hai


def days_in_week(week_number, weekdays):
    """Các ngày tập của tuần thứ `week_number` (tính từ MONDAY), weekdays: 0 = thứ Hai."""
    monday = MONDAY + timedelta(weeks=week_number)
    return [monday + timedelta(days=d) for d in weekdays]


def test_week_start_is_monday():
    assert week_start(date(2026, 1, 11)) == date(2026, 1, 5)   # Chủ nhật → thứ Hai cùng tuần
    assert week_start(date(2026, 1, 5)) == date(2026, 1, 5)


def test_no_sessions_gives_zero():
    assert weekly_streaks([], 3, MONDAY) == (0, 0)


def test_several_records_on_one_day_count_as_one_session():
    same_day = [MONDAY, MONDAY, MONDAY]
    assert sessions_per_week(same_day) == {MONDAY: 1}
    assert weekly_streaks(same_day, 2, MONDAY + timedelta(days=6)) == (0, 0)


def test_three_good_weeks_and_current_week_in_progress():
    sessions = days_in_week(0, [0, 2, 4]) + days_in_week(1, [0, 2, 4]) + days_in_week(2, [1, 3, 5])
    sessions += days_in_week(3, [0])               # tuần hiện tại: mới 1 buổi, chưa đạt
    today = MONDAY + timedelta(weeks=3, days=2)    # thứ Tư của tuần thứ 4
    # Tuần hiện tại chưa đạt nhưng chưa kết thúc → không làm đứt streak
    assert weekly_streaks(sessions, 3, today) == (3, 3)


def test_current_week_counts_once_target_is_reached():
    sessions = days_in_week(0, [0, 2, 4]) + days_in_week(1, [0, 2, 4])
    today = MONDAY + timedelta(weeks=1, days=4)    # thứ Sáu tuần 2, đã đủ 3 buổi
    assert weekly_streaks(sessions, 3, today) == (2, 2)


def test_week_below_target_breaks_the_streak():
    sessions = (days_in_week(0, [0, 2, 4]) + days_in_week(1, [0, 2, 4])   # 2 tuần đạt
                + days_in_week(2, [0, 3])                                  # chỉ 2 buổi → đứt
                + days_in_week(3, [0, 2, 4]))                              # 1 tuần đạt
    today = MONDAY + timedelta(weeks=4, days=1)    # tuần 5, chưa tập buổi nào
    assert weekly_streaks(sessions, 3, today) == (1, 2)


def test_missed_last_week_means_current_streak_is_zero():
    sessions = days_in_week(0, [0, 2, 4]) + days_in_week(1, [0, 2, 4])
    today = MONDAY + timedelta(weeks=3, days=3)    # tuần 2 đạt, tuần 3 trống, đang ở tuần 4
    assert weekly_streaks(sessions, 3, today) == (0, 2)


def test_target_of_one_session():
    sessions = days_in_week(0, [6]) + days_in_week(1, [0]) + days_in_week(2, [3])
    today = MONDAY + timedelta(weeks=2, days=3)
    assert weekly_streaks(sessions, 1, today) == (3, 3)


def test_streak_continues_across_new_year():
    sessions = [date(2025, 12, 22), date(2025, 12, 24), date(2025, 12, 29), date(2026, 1, 2)]
    assert weekly_streaks(sessions, 2, date(2026, 1, 3)) == (2, 2)


def test_future_records_are_ignored():
    sessions = days_in_week(0, [0, 2, 4]) + days_in_week(5, [0, 2, 4])
    assert weekly_streaks(sessions, 3, MONDAY + timedelta(days=6)) == (1, 1)
