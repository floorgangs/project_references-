# PLAN.md: kế hoạch xây prototype CaliLog

> Nếu phiên làm việc bị dừng giữa chừng: đọc mục **Trạng thái** ngay dưới đây để biết
> đang ở giai đoạn nào, rồi làm tiếp giai đoạn đầu tiên chưa được đánh dấu `[x]`.

## Trạng thái

- Giai đoạn hiện tại: **đã xong cả 8 giai đoạn** (0–8). Còn lại chỉ là việc bạn xem và chỉnh theo ý mình.
- Lần cập nhật gần nhất: 2026-12-19

## Quy ước chung

- Mỗi giai đoạn kết thúc bằng: chạy `pytest`, chạy thử app (mở server và gọi thử các trang), rồi `git commit`.
- Không tạo remote, không push.
- Schema database (`schema.sql`) được viết **đầy đủ ngay từ giai đoạn 1** cho mọi bảng, để không phải
  migrate giữa các giai đoạn. Các giai đoạn sau chỉ thêm route, service và template.
- `SECRET_KEY` (đọc từ biến môi trường hoặc file trong `instance/`) và `CSRFProtect` được bật **ngay từ
  giai đoạn 1**, vì form nào cũng cần token CSRF và flash message cũng cần session. Giai đoạn 6 thêm
  đăng nhập, trang setup, kiểm thử bảo mật và `SECURITY.md`.
- `seed_demo.py` được **bổ sung dần**: giai đoạn nào thêm bảng mới thì thêm dữ liệu demo cho bảng đó,
  để lần chạy thử nào cũng có dữ liệu.

## Các giai đoạn

- [x] **0. Kế hoạch**: `PLAN.md`, `ASSUMPTIONS.md`, `git init`, `.gitignore`, `.venv`
- [x] **1. Ghi buổi tập + danh sách bài tập**
  - `app.py`, `db.py`, `schema.sql` (toàn bộ bảng), `init_db.py`, `requirements.txt`
  - Blueprint `workouts`: CRUD bản ghi tập, lọc theo bài tập và khoảng ngày, phân trang, xóa bằng POST, 404
  - Blueprint `exercises`: thêm, sửa, chặn xóa khi đã có dữ liệu
  - Route xuất CSV, `backup.py`
  - `seed_demo.py` bản đầu (bài tập + 8 tháng bản ghi tập)
  - Template gốc `base.html` (Pico.css qua CDN), flash message, hộp thoại xác nhận
- [x] **2. Dashboard + heatmap + bảng kỷ lục**
  - `services/heatmap.py` (lưới 7 hàng × ~53 cột, 5 mức màu, chọn năm)
  - `services/streaks.py` (streak theo tuần)
  - `services/records.py` (PR, flash "🏆 New PR")
  - Biểu đồ số hiệp mỗi tuần theo nhóm bài (Chart.js)
  - Test: streak, mức màu heatmap
- [x] **3. Program**
  - Blueprint `programs`: CRUD program, bài dự kiến, ghi buổi tập từ trang program
  - `services/program_report.py`: tiến độ "Day X of Y", tỷ lệ tuân thủ, mốc test, báo cáo cuối đợt
  - Form chấm điểm, nhận xét, Keep / Adjust / Drop; danh sách so sánh có sắp xếp
  - Test: tỷ lệ tuân thủ, phần trăm cải thiện
- [x] **4. Chỉ số cơ thể + ảnh**
  - Blueprint `body`: hồ sơ, CRUD chỉ số, BMI, biểu đồ, bảng tổng hợp theo năm
  - Blueprint `photos`: upload (Pillow kiểm tra nội dung), lưu ngoài `static/`, thư viện theo năm, trang so sánh
  - Test: upload (.exe, .php đổi đuôi, > 5 MB)
- [x] **5. Test thể lực**
  - `data/standards.csv` (ngưỡng tạm, có ghi nguồn), `services/standards.py`
  - Blueprint `benchmarks`: ghi kết quả, tổng quan, xếp mức, biểu đồ lịch sử, radar, banner cảnh báo
  - Test: xếp mức theo bảng chuẩn
- [x] **6. Đăng nhập + bảo mật**
  - Blueprint `auth`: setup lần đầu, đăng nhập, đăng xuất, đổi mật khẩu, bắt buộc đăng nhập mọi trang
  - Xử lý lỗi CSRF, header bảo mật, `SECURITY.md`
  - Test: CSRF, SQL injection, bắt buộc đăng nhập
- [x] **7. Thang kỹ năng (tùy chọn)**
  - Blueprint `skills`: Front lever, Planche, Handstand, Muscle-up; đánh dấu bậc đã đạt
- [x] **8. Kiểm thử + tài liệu**
  - Rà lại `seed_demo.py`, `backup.py`
  - Smoke test (đăng nhập rồi GET mọi trang), chạy toàn bộ test
  - `README.md`, `REQUIREMENTS_CHECKLIST.md`, hoàn thiện `ASSUMPTIONS.md`
  - Kiểm tra giao diện bằng ảnh chụp (Edge headless)

## Ghi chú tiến độ

(Mỗi giai đoạn xong sẽ ghi 1–2 dòng ở đây: đã làm gì, test nào đã chạy.)

- **GĐ 0:** kế hoạch, giả định ban đầu, `git init`. Làm trong `D:\Projects\calilog` vì `D:\Projects` không trống.
- **GĐ 1:** CRUD bản ghi tập + bài tập, CSV, `backup.py`, `init_db.py`, `seed_demo.py` (bài tập, 3 program,
  khoảng 470 bản ghi). 24 test qua. Chạy thử server: các trang trả về 200, id không tồn tại trả về 404, POST thiếu
  token CSRF bị từ chối (400), POST có token thì lưu được (tiếng Việt lưu đúng).
- **GĐ 2:** dashboard (heatmap 7×53, chọn năm, dòng thống kê, streak theo tuần, PR + flash, biểu đồ cột chồng theo nhóm).
  58 test qua. Đã chụp màn hình bằng Edge headless để kiểm tra bố cục; `node --check` cho các file JS.
- **GĐ 3:** program (CRUD, bài dự kiến, Day X of Y, tuân thủ, test day, báo cáo + tự đánh giá, bảng so sánh
  sắp xếp được). 88 test qua. Đã chụp màn hình danh sách, chi tiết, báo cáo; sửa nút submit bị Pico kéo rộng 100%.
- **GĐ 4:** hồ sơ, chỉ số cơ thể (CRUD, BMI, 2 biểu đồ, lọc năm, tổng hợp theo năm), ảnh (upload kiểm tra bằng Pillow,
  tên uuid trong `instance/uploads/`, thư viện theo năm, so sánh 2 ảnh kèm cân nặng gần nhất). Seed thêm hồ sơ và 104 lần cân.
  106 test qua. Chạy thử server thật: upload có token → 302, thiếu token → 400, `.exe` → 400, 6 MB → 413.
  **Lưu ý:** không viết chuỗi giống webshell PHP thật vào file test, Windows Defender sẽ chặn ghi file
  (đã gặp, đổi sang đoạn PHP vô hại chỉ có `echo`).
- **GĐ 5:** test thể lực: `data/standards.csv` (224 dòng, **tất cả PLACEHOLDER**), `services/standards.py` (xếp 5 mức theo
  giới + tuổi năm làm test), tổng quan (mới nhất, mức, mức kế tiếp, radar), trang từng bài (cách làm, lịch sử, bảng ngưỡng),
  CRUD kết quả, banner "Reference values not verified" + dòng "not medical advice". Seed 20 kết quả. 141 test qua.
  Chạy thử server: các trang 200, id lạ 404, POST thiếu token 400. Đã chụp màn hình tổng quan và trang chi tiết.
- **GĐ 6:** `blueprints/auth.py` (setup lần đầu rồi khóa, đăng nhập bằng mật khẩu, đăng xuất POST, đổi mật khẩu,
  `require_login` cho mọi route), header bảo mật, `SECURITY.md`, seed đặt mật khẩu `demo` nếu chưa có. Test: duyệt mọi route khi
  chưa đăng nhập, CSRF thật (app bật CSRF), `next` an toàn, đổi mật khẩu. 160 test qua. Chạy thử server: chưa đăng nhập → 302
  `/login?next=…`, sai mật khẩu → 400, `demo` → vào được, đăng xuất không token → 400.
- **GĐ 7:** thang kỹ năng (`/skills/`): đánh dấu / sửa ngày / bỏ đánh dấu từng bậc (POST), bậc hiện tại = bậc cao nhất đã đạt,
  seed 6 bậc. 168 test qua. Chụp màn hình (server tạm có tự đăng nhập, chỉ trong scratchpad); thu gọn form các bậc chưa tới.
- **GĐ 8:** rà chú thích (mỗi route và hàm tính toán đều có docstring ngắn), thêm `tests/test_backup.py`,
  `tests/test_weekly_volume.py`, smoke test duyệt mọi route GET sau khi đăng nhập. Viết `README.md`,
  `REQUIREMENTS_CHECKLIST.md` (đối chiếu tên test và nhãn giao diện với code), hoàn thiện `ASSUMPTIONS.md`
  (5 điểm nên xem lại, mục kiểm thử). 172 test qua.
  Làm lại đúng các bước trong README trên một bản `git clone` sạch: tạo `.venv`, cài `requirements.txt`, `init_db.py`
  (chạy lần hai thì từ chối ghi đè), `seed_demo.py`, 172 test qua, `python app.py`, đăng nhập `demo`, các trang chính trả về 200.
  Đã xóa `instance/calilog.db` cũ (dữ liệu demo của GĐ 1) để các bước README chạy được ngay.
