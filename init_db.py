"""init_db.py: tạo database mới (instance/calilog.db) từ schema.sql và reference_data.sql.

Cách dùng:
    python init_db.py           # tạo mới nếu chưa có database
    python init_db.py --force   # XÓA database cũ (mất hết dữ liệu) rồi tạo lại
"""
import argparse
import os
import sys

import db


def main():
    """Chạy từ dòng lệnh: tạo database mới; đã có database thì từ chối, trừ khi thêm --force."""
    parser = argparse.ArgumentParser(description="Create a new, empty CaliLog database.")
    parser.add_argument("--force", action="store_true",
                        help="delete the existing database first (ALL data is lost)")
    args = parser.parse_args()

    path = db.DEFAULT_DB_PATH
    if os.path.exists(path):
        if not args.force:
            print(f"Database already exists: {path}")
            print("Nothing changed. Use --force to delete it and start over (all data will be lost).")
            sys.exit(1)
        try:
            os.remove(path)
        except PermissionError:
            print("Cannot delete the database: it is in use. Stop the app (Ctrl+C) and try again.")
            sys.exit(1)

    db.create_database(path)
    print(f"Created new database: {path}")


if __name__ == "__main__":
    main()
