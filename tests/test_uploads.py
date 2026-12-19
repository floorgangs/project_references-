"""Test upload ảnh (mục 3.E và 5): từ chối .exe, .php đổi đuôi .jpg, file > 5 MB; nhận ảnh thật.

Ghi chú: nội dung PHP mẫu cố ý vô hại (chỉ echo). Chuỗi giống webshell thật sẽ bị
Windows Defender chặn ngay khi ghi file test.
"""
import io
import os
import re

from PIL import Image

from services.images import detect_image_type, sniff_magic_bytes

PHP_SCRIPT = b'<?php echo "hello from php"; ?>\n'


def png_bytes(size=(8, 8)):
    """Một ảnh PNG thật, tạo trong bộ nhớ bằng Pillow."""
    buffer = io.BytesIO()
    Image.new("RGB", size, (40, 120, 200)).save(buffer, format="PNG")
    return buffer.getvalue()


def upload(client, content, filename):
    return client.post("/photos/upload", data={
        "date": "2026-01-04", "note": "front",
        "photo": (io.BytesIO(content), filename),
    }, content_type="multipart/form-data")


def stored_files(app):
    return os.listdir(app.config["UPLOAD_FOLDER"])


def count_photos(db_conn):
    return db_conn.execute("SELECT COUNT(*) FROM photos").fetchone()[0]


def test_rejects_exe_file(app, client, db_conn):
    response = upload(client, b"MZ\x90\x00" + b"\x00" * 100, "program.exe")
    assert response.status_code == 400
    assert "Only JPG, PNG or WEBP images are accepted." in response.get_data(as_text=True)
    assert stored_files(app) == [] and count_photos(db_conn) == 0


def test_rejects_php_renamed_to_jpg(app, client, db_conn):
    response = upload(client, PHP_SCRIPT, "script.jpg")
    assert response.status_code == 400
    assert "not a valid JPG, PNG or WEBP image" in response.get_data(as_text=True)
    assert stored_files(app) == [] and count_photos(db_conn) == 0


def test_rejects_fake_jpeg_header_followed_by_other_content(app, client, db_conn):
    response = upload(client, b"\xff\xd8\xff\xe0" + PHP_SCRIPT * 10, "trick.jpg")
    assert response.status_code == 400
    assert stored_files(app) == [] and count_photos(db_conn) == 0


def test_rejects_file_larger_than_5_mb(app, client, db_conn):
    big = png_bytes() + b"\x00" * (5 * 1024 * 1024)
    response = upload(client, big, "big.png")
    assert response.status_code == 413
    assert "File too large" in response.get_data(as_text=True)
    assert stored_files(app) == [] and count_photos(db_conn) == 0


def test_accepts_real_png_and_stores_it_outside_static(app, client, db_conn):
    response = upload(client, png_bytes(), "my photo.png")
    assert response.status_code == 302
    row = db_conn.execute("SELECT id, stored_filename FROM photos").fetchone()
    assert re.fullmatch(r"[0-9a-f]{32}\.png", row["stored_filename"])       # tên ngẫu nhiên (uuid)
    assert stored_files(app) == [row["stored_filename"]]
    assert "static" not in os.path.abspath(app.config["UPLOAD_FOLDER"]).split(os.sep)
    served = client.get(f"/photos/{row['id']}/file")                         # chỉ xem được qua route
    assert served.status_code == 200 and served.mimetype == "image/png"
    assert client.get(f"/static/{row['stored_filename']}").status_code == 404


def test_png_named_jpg_is_stored_with_its_real_type(client, db_conn):
    assert upload(client, png_bytes(), "photo.jpg").status_code == 302
    assert db_conn.execute("SELECT stored_filename FROM photos").fetchone()[0].endswith(".png")


def test_upload_error_keeps_date_and_note(client):
    response = upload(client, b"not an image", "x.png")
    html = response.get_data(as_text=True)
    assert response.status_code == 400
    assert 'value="2026-01-04"' in html and 'value="front"' in html


def test_delete_photo_removes_file(app, client, db_conn):
    upload(client, png_bytes(), "a.png")
    photo_id = db_conn.execute("SELECT id FROM photos").fetchone()[0]
    client.post(f"/photos/{photo_id}/delete")
    assert stored_files(app) == [] and count_photos(db_conn) == 0


def test_compare_shows_nearest_weight(client, db_conn):
    upload(client, png_bytes(), "a.png")
    upload(client, png_bytes(), "b.png")
    db_conn.execute("UPDATE photos SET date = '2026-03-10' WHERE id = 2")
    db_conn.executemany("INSERT INTO body_metrics (date, weight_kg) VALUES (?, ?)",
                        [("2026-01-01", 71.0), ("2026-03-08", 69.4)])
    db_conn.commit()
    html = client.get("/photos/compare?a=1&b=2").get_data(as_text=True)
    assert "71.0 kg" in html and "(recorded 2026-01-01, 3 days apart)" in html
    assert "69.4 kg" in html and "(recorded 2026-03-08, 2 days apart)" in html


def test_magic_bytes_fallback():
    assert sniff_magic_bytes(b"\xff\xd8\xff\xe0\x00\x10JFIF") == "jpg"
    assert sniff_magic_bytes(b"\x89PNG\r\n\x1a\n\x00\x00") == "png"
    assert sniff_magic_bytes(b"RIFF\x24\x00\x00\x00WEBPVP8 ") == "webp"
    assert sniff_magic_bytes(PHP_SCRIPT) is None
    assert sniff_magic_bytes(b"MZ\x90\x00") is None


def test_detect_image_type_reads_content_and_rewinds():
    stream = io.BytesIO(png_bytes())
    assert detect_image_type(stream) == "png"
    assert stream.tell() == 0                      # con trỏ đã về đầu để lưu file
    assert detect_image_type(io.BytesIO(b"not an image")) is None
