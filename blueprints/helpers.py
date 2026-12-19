"""helpers.py: các hàm nhỏ dùng chung cho blueprint: đọc và kiểm tra dữ liệu form, chuyển hướng an toàn.

Mỗi hàm parse_* nhận chuỗi từ form, trả về giá trị đã chuyển kiểu (hoặc None),
và thêm câu báo lỗi (tiếng Anh, hiện cho người dùng) vào danh sách `errors` nếu không hợp lệ.
"""
import math
from datetime import date
from urllib.parse import urlsplit


def parse_date(raw, label, errors, required=True, allow_future=False):
    """Đọc ngày dạng YYYY-MM-DD; báo lỗi nếu thiếu, sai định dạng, hoặc ở tương lai."""
    raw = (raw or "").strip()
    if not raw:
        if required:
            errors.append(f"{label} is required.")
        return None
    try:
        value = date.fromisoformat(raw)
    except ValueError:
        errors.append(f"{label} must be a valid date (YYYY-MM-DD).")
        return None
    if not allow_future and value > date.today():
        errors.append(f"{label} cannot be in the future.")
        return None
    return value.isoformat()


def parse_int(raw, label, errors, min_value=None, max_value=None, required=True):
    """Đọc số nguyên và kiểm tra nằm trong khoảng [min_value, max_value]."""
    raw = (raw or "").strip()
    if not raw:
        if required:
            errors.append(f"{label} is required.")
        return None
    try:
        value = int(raw)
    except ValueError:
        errors.append(f"{label} must be a whole number.")
        return None
    return _check_range(value, label, errors, min_value, max_value)


def parse_float(raw, label, errors, min_value=None, max_value=None, required=True):
    """Đọc số thực (dấu chấm hoặc dấu phẩy thập phân) và kiểm tra khoảng giá trị."""
    raw = (raw or "").strip().replace(",", ".")
    if not raw:
        if required:
            errors.append(f"{label} is required.")
        return None
    try:
        value = float(raw)
    except ValueError:
        errors.append(f"{label} must be a number.")
        return None
    if math.isnan(value) or math.isinf(value):
        errors.append(f"{label} must be a number.")
        return None
    return _check_range(value, label, errors, min_value, max_value)


def _check_range(value, label, errors, min_value, max_value):
    """Kiểm tra giá trị nằm trong khoảng cho phép; trả về None nếu ngoài khoảng."""
    if min_value is not None and value < min_value:
        if min_value == 1:
            errors.append(f"{label} must be greater than 0.")
        else:
            errors.append(f"{label} must be at least {min_value}.")
        return None
    if max_value is not None and value > max_value:
        errors.append(f"{label} must be at most {max_value}.")
        return None
    return value


def clean_text(raw, label, errors, max_length=1000, required=False):
    """Bỏ khoảng trắng hai đầu; chuỗi rỗng thành None; báo lỗi nếu quá dài."""
    value = (raw or "").strip()
    if not value:
        if required:
            errors.append(f"{label} is required.")
        return None
    if len(value) > max_length:
        errors.append(f"{label} is too long (max {max_length} characters).")
        return None
    return value


def parse_filter_date(raw):
    """Đọc ngày trong ô lọc (query string); sai định dạng thì bỏ qua (trả về None)."""
    try:
        return date.fromisoformat((raw or "").strip()).isoformat()
    except ValueError:
        return None


def safe_next_url(target):
    """Chỉ chấp nhận đường dẫn nội bộ dạng '/...' để tránh lỗi open redirect sang trang web khác."""
    if not target or not target.startswith("/") or target.startswith("//") or "\\" in target:
        return None
    parts = urlsplit(target)
    if parts.scheme or parts.netloc:
        return None
    return target
