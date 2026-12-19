"""images.py: kiểm tra file upload có THẬT SỰ là ảnh JPG / PNG / WEBP hay không.

Hai lớp kiểm tra:
1. Đuôi file phải là jpg, jpeg, png hoặc webp (chặn nhanh .exe, .php...).
2. Đọc NỘI DUNG file: dùng Pillow mở và kiểm tra cấu trúc ảnh. Nếu Pillow không cài được thì
   so sánh "magic bytes" (vài byte đầu tiên đặc trưng cho mỗi định dạng).
Nhờ lớp 2, một file .php đổi đuôi thành .jpg vẫn bị từ chối.
"""
import os

try:
    from PIL import Image
except ImportError:  # Pillow chưa cài được → dùng cách kiểm tra magic bytes
    Image = None

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}

# Định dạng Pillow nhận ra → đuôi file dùng khi lưu
EXTENSION_FOR_FORMAT = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp"}


def has_allowed_extension(filename):
    """Đuôi file có thuộc jpg, jpeg, png, webp không (không phân biệt hoa thường)."""
    extension = os.path.splitext(filename or "")[1].lower().lstrip(".")
    return extension in ALLOWED_EXTENSIONS


def sniff_magic_bytes(header):
    """Nhận dạng ảnh qua các byte đầu file; trả về 'jpg', 'png', 'webp' hoặc None."""
    if header.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if header.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if header[:4] == b"RIFF" and header[8:12] == b"WEBP":
        return "webp"
    return None


def detect_image_type(stream):
    """Đọc nội dung file để biết có phải ảnh JPG/PNG/WEBP hợp lệ không.
    Trả về đuôi chuẩn ('jpg', 'png', 'webp') hoặc None. Luôn đưa con trỏ file về đầu khi xong."""
    stream.seek(0)
    try:
        if Image is None:
            return sniff_magic_bytes(stream.read(16))
        with Image.open(stream) as img:
            image_format = img.format
            img.verify()  # kiểm tra cấu trúc file; file hỏng hoặc giả sẽ báo lỗi
        return EXTENSION_FOR_FORMAT.get(image_format)
    except Exception:  # bất kỳ lỗi đọc ảnh nào cũng nghĩa là "không phải ảnh hợp lệ"
        return None
    finally:
        stream.seek(0)
