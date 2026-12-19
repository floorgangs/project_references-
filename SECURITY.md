# SECURITY.md: CaliLog được bảo vệ thế nào

CaliLog là app **một người dùng**, chạy trên máy cá nhân, server chỉ nghe ở `127.0.0.1`.
Dưới đây là từng lớp bảo vệ, file code liên quan và test kiểm tra nó.

## 1. Chống SQL injection

- Mọi câu SQL được **viết sẵn thành hằng số**. Giá trị người dùng nhập luôn đi qua **tham số `?`**, ví dụ
  `db.execute("SELECT * FROM workouts WHERE id = ?", (workout_id,))`. Thư viện `sqlite3` gửi giá trị tách riêng khỏi câu
  lệnh, nên chuỗi như `x'); DROP TABLE workouts; --` chỉ được lưu như chữ bình thường.
- Không có chỗ nào ghép chuỗi hay dùng f-string để tạo câu SQL. Bộ lọc tùy chọn (danh sách buổi tập) dùng mẫu
  `(? IS NULL OR exercise_id = ?)`, nên câu SQL không bao giờ thay đổi theo dữ liệu nhập.
- Sắp xếp bảng program được làm trong Python sau khi đọc dữ liệu. Tham số `sort` trên URL chỉ được nhận nếu nằm trong
  danh sách cột cho phép.
- Test: `tests/test_security.py` (chuỗi injection được lưu nguyên văn và bảng vẫn còn, bộ lọc chứa injection bị bỏ qua).

## 2. Chống CSRF

- `CSRFProtect` của Flask-WTF bật cho **toàn app** (`app.py`). Mọi request POST phải kèm token hợp lệ (ô ẩn `csrf_token`
  trong từng form, gắn với phiên đăng nhập). Thiếu token hoặc token sai thì trả về **400** và không lưu gì.
- Mọi thao tác thay đổi dữ liệu (thêm, sửa, xóa, upload, **đăng xuất**) đều dùng POST. GET chỉ để xem, nên gửi GET tới link xóa
  sẽ nhận 405.
- Cookie phiên đặt `SameSite=Lax`, thêm một lớp chặn request gửi từ trang web khác.
- Test: `test_post_without_csrf_token_is_rejected` (bật CSRF như khi chạy thật: không có token → 400, token giả → 400,
  token đúng → lưu được).

## 3. Kiểm tra file upload

- Chỉ nhận đuôi `.jpg/.jpeg/.png/.webp`, **rồi kiểm tra nội dung thật** bằng Pillow (`Image.open` + `verify()`). Phải là ảnh
  JPEG, PNG hoặc WEBP thật mới được nhận. Nếu không có Pillow thì code dự phòng kiểm tra magic bytes (`services/images.py`).
- Giới hạn **5 MB** cho mỗi request (`MAX_CONTENT_LENGTH`), lớn hơn thì trả về 413.
- Tên file do app tự đặt: **uuid4 + đuôi theo nội dung thật**. Tên gốc người dùng gửi lên không được dùng, nên không thể dùng
  `../` để ghi ra ngoài thư mục, không ghi đè được file khác, và không đoán được tên file.
- File nằm trong `instance/uploads/`, **ngoài `static/`**, nên không có URL trực tiếp. Ảnh chỉ xem được qua
  `/photos/<id>/file`; route này cần đăng nhập và trả file bằng `send_from_directory`.
- Header `X-Content-Type-Options: nosniff`: trình duyệt không tự "đoán" một file là HTML hay JavaScript.
- Test: `tests/test_uploads.py` (từ chối `.exe`, file `.php` đổi đuôi `.jpg`, file chỉ có vài byte đầu giống JPEG, file > 5 MB;
  nhận ảnh PNG thật, lưu tên uuid, xem được qua route nhưng không qua `/static/`).

## 4. Mật khẩu và phiên đăng nhập

- Mật khẩu **chỉ lưu dạng hash** bằng `werkzeug.security.generate_password_hash` (mặc định là scrypt, có salt ngẫu nhiên),
  kiểm tra bằng `check_password_hash`. Mật khẩu gốc không được lưu hay ghi log ở đâu cả.
- Trang **setup chỉ dùng được khi chưa có mật khẩu**. Sau khi đặt xong, trang bị khóa, nên không ai đặt lại mật khẩu qua đó.
- **Mọi trang đều yêu cầu đăng nhập**, trừ `/login`, `/setup` và file tĩnh (CSS, JS). Việc kiểm tra nằm ở **một chỗ duy nhất**
  (`require_login` trong `blueprints/auth.py`, chạy trước mọi request), nên route mới thêm vào cũng tự được bảo vệ.
- Khi đăng nhập, phiên cũ bị xóa trước khi đánh dấu "đã đăng nhập" (chống tấn công cố định phiên). Tham số `next` chỉ nhận
  đường dẫn nội bộ dạng `/...` (chống chuyển hướng sang trang web khác).
- `SECRET_KEY` lấy từ biến môi trường `CALILOG_SECRET_KEY`, nếu không có thì đọc file `instance/secret_key` (lần chạy đầu tự sinh
  32 byte ngẫu nhiên). Khóa không nằm trong code, và `instance/` có trong `.gitignore`.
- Cookie phiên có `HttpOnly` (JavaScript không đọc được) và `SameSite=Lax`.
- Test: `tests/test_auth.py` (duyệt **mọi route**: chưa đăng nhập đều bị chuyển tới `/login`; setup bị khóa; sai mật khẩu;
  `next` không an toàn bị bỏ qua; đăng xuất; đổi mật khẩu; header bảo mật).

## 5. Vì sao IDOR không áp dụng

IDOR (*Insecure Direct Object Reference*) là lỗi khi người dùng A đổi id trên URL, ví dụ `/workouts/42/edit`, để xem hoặc sửa
dữ liệu **của người dùng B**. CaliLog chỉ có **một người dùng**: mọi dòng trong database đều thuộc về người đó, nên không có
"dữ liệu của người khác" để lộ. Điều kiện duy nhất là phải đăng nhập, và điều kiện này được kiểm tra cho mọi route (kể cả route
xem ảnh). Id không tồn tại thì trả về 404.

Nếu sau này app có nhiều người dùng, IDOR sẽ thành vấn đề thật: phải thêm cột `user_id` vào các bảng, và **mọi** câu truy vấn
phải lọc thêm `AND user_id = ?` theo người đang đăng nhập.

## 6. Các lớp khác

- **XSS:** Jinja2 tự escape mọi biến khi hiển thị, không template nào dùng `|safe`, dữ liệu cho biểu đồ đi qua `|tojson`.
- **Header:** `X-Frame-Options: DENY` (trang khác không nhúng được app, chống clickjacking), `Referrer-Policy: same-origin`.
- **CDN:** Pico.css và Chart.js được ghim phiên bản và có mã kiểm tra toàn vẹn (SRI). Nếu file trên CDN bị sửa, trình duyệt sẽ
  không chạy nó.

## 7. Giới hạn đã biết

Những điểm này chấp nhận được cho một prototype chạy trên máy cá nhân, nhưng cần sửa nếu đưa app lên mạng:

- Dùng server phát triển của Flask qua HTTP thường (không có HTTPS). `python app.py` chạy với `debug=True`: **không bao giờ mở
  ra mạng ngoài**, vì trang debug cho phép chạy code Python từ trình duyệt.
- Không giới hạn số lần đăng nhập sai.
- Phiên của Flask lưu trong cookie có chữ ký, không lưu trên server. Vì vậy đổi mật khẩu không đăng xuất các trình duyệt khác.
  Muốn đăng xuất ở mọi nơi: xóa file `instance/secret_key` (hoặc đổi `CALILOG_SECRET_KEY`) rồi chạy lại app.
- Chưa có Content-Security-Policy, vì template có vài đoạn `<script>` viết thẳng trong trang để vẽ biểu đồ.
- Ảnh giữ nguyên thông tin EXIF (có thể gồm vị trí GPS). Database và ảnh không được mã hóa trên đĩa.
- Quên mật khẩu thì không có cách lấy lại qua giao diện. Cách xử lý (dữ liệu vẫn giữ nguyên, chỉ xóa mật khẩu) có trong `README.md`.
