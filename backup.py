"""backup.py: sao lưu database bằng hàm backup() của sqlite3.

Bản sao lưu nằm trong backups/calilog-YYYY-MM-DD-HHMM.db.
Dùng backup() thay vì copy file vì nó chép an toàn kể cả khi app đang chạy và đang ghi dữ liệu.
Lưu ý: chỉ sao lưu database; ảnh trong instance/uploads/ không nằm trong bản sao lưu.
"""
import os
import sqlite3
import sys
from datetime import datetime

import db

BACKUP_DIR = os.path.join(db.BASE_DIR, "backups")


def backup_database(source_path, backup_dir, now=None):
    """Chép toàn bộ database sang file mới đặt tên theo thời gian; trả về đường dẫn file sao lưu."""
    now = now or datetime.now()
    os.makedirs(backup_dir, exist_ok=True)
    target_path = os.path.join(backup_dir, f"calilog-{now:%Y-%m-%d-%H%M}.db")

    source = sqlite3.connect(source_path)
    target = sqlite3.connect(target_path)
    try:
        source.backup(target)
    finally:
        target.close()
        source.close()
    return target_path


def main():
    """Chạy từ dòng lệnh: sao lưu instance/calilog.db vào thư mục backups/."""
    if not os.path.exists(db.DEFAULT_DB_PATH):
        print(f"No database found at {db.DEFAULT_DB_PATH}. Run init_db.py first.")
        sys.exit(1)
    path = backup_database(db.DEFAULT_DB_PATH, BACKUP_DIR)
    print(f"Backup written to {path}")


if __name__ == "__main__":
    main()
