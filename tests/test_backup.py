"""Test backup.py (mục 3.I): bản sao lưu dùng sqlite3 backup(), tên file calilog-YYYY-MM-DD-HHMM.db."""
import os
import sqlite3
from datetime import datetime

import backup


def test_backup_writes_a_full_copy_with_a_timestamped_name(app, push_up_id, make_workout, tmp_path):
    make_workout(push_up_id, "2026-01-05", note="before backup")
    path = backup.backup_database(app.config["DATABASE"], str(tmp_path / "backups"),
                                  now=datetime(2026, 3, 4, 7, 9))
    assert os.path.basename(path) == "calilog-2026-03-04-0709.db"
    copy = sqlite3.connect(path)
    try:
        assert copy.execute("SELECT note FROM workouts").fetchone()[0] == "before backup"
        assert copy.execute("SELECT COUNT(*) FROM benchmark_tests").fetchone()[0] == 7
    finally:
        copy.close()
