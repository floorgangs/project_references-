# ASSUMPTIONS.md: những điểm mơ hồ và cách đã chọn

Mục đích của file này là để bạn tìm ra **những chỗ mình hiểu khác với ý bạn**.
Mỗi mục gồm 4 phần:

- **Yêu cầu gốc**: câu bạn đã viết trong prompt (trích nguyên văn hoặc tóm tắt sát)
- **Cách hiểu**: mình hiểu câu đó thế nào, và nó mơ hồ ở đâu
- **Lựa chọn**: mình đã làm gì trong code
- **Lý do**: vì sao chọn như vậy

Mục nào ảnh hưởng đến con số hiển thị trên màn hình (streak, tỷ lệ tuân thủ, mức xếp loại…) thì
có ghi thêm **file liên quan**, để bạn sửa đúng chỗ nếu muốn đổi.

---

## 0. Chung

### 0.1 Thư mục làm việc không trống

- **Yêu cầu gốc:** "Làm trong thư mục hiện tại (thư mục mới, trống). Không đọc, không sửa bất kỳ thư mục nào khác."
- **Cách hiểu:** Thư mục hiện tại khi bắt đầu là `D:\Projects`, nhưng nó **không trống**: trong đó đã có
  thư mục `FeedbackOnlineSystem` (một dự án khác).
- **Lựa chọn:** Tạo thư mục con mới `D:\Projects\calilog` và làm toàn bộ trong đó, kể cả `git init`.
  Không mở, không đọc nội dung của `FeedbackOnlineSystem` hay `D:\progress-tracking`.
- **Lý do:** Nếu `git init` ngay tại `D:\Projects` thì dự án kia sẽ nằm trong working tree của repo CaliLog,
  dễ bị `git add` nhầm, trái với yêu cầu "không sửa thư mục khác". Một thư mục con mới đúng với tinh thần
  "thư mục mới, trống".

### 0.2 Các blueprint

- **Yêu cầu gốc:** "các blueprint `workouts`, `programs`, `body`, `benchmarks`, `auth`" (ghi là *ví dụ*).
- **Cách hiểu:** Đây là gợi ý cách chia, không phải danh sách bắt buộc.
- **Lựa chọn:** Giữ 5 blueprint trên và tách thêm 4 blueprint nhỏ: `dashboard` (trang chủ), `exercises`
  (danh sách bài tập), `photos` (ảnh thể trạng), `skills` (thang kỹ năng). Tất cả nằm trong thư mục `blueprints/`.
- **Lý do:** Mỗi file ngắn và chỉ lo một việc, nên người mới học dễ tìm code hơn. Ví dụ ảnh có logic upload riêng,
  để chung với chỉ số cơ thể thì file `body.py` sẽ rất dài.

### 0.3 Giao diện chỉ có giao diện sáng

- **Yêu cầu gốc:** Không nói gì về giao diện tối.
- **Cách hiểu:** Pico.css mặc định tự chuyển sang giao diện tối theo cài đặt của hệ điều hành, khi đó màu
  heatmap và biểu đồ phải có bộ màu tối riêng.
- **Lựa chọn:** Ép giao diện sáng (`<html data-theme="light">`).
- **Lý do:** Ít code hơn. Mình kiểm tra được bằng ảnh chụp màn hình, và màu biểu đồ không bị lệch giữa hai chế độ.

### 0.4 Lỗi nhập liệu trả về HTTP 400

- **Yêu cầu gốc:** "Báo lỗi bằng flash message và giữ lại dữ liệu đã nhập trong form."
- **Cách hiểu:** Không nói mã HTTP.
- **Lựa chọn:** Khi dữ liệu không hợp lệ, trang form được render lại với flash lỗi, các ô giữ nguyên giá trị đã nhập,
  và mã trạng thái là **400**. Khi thành công thì chuyển hướng (302) về danh sách.
- **Lý do:** 400 đúng nghĩa "yêu cầu không hợp lệ" và dễ kiểm tra trong test. Mẫu "POST → redirect" tránh việc
  bấm F5 gửi form lần nữa.

---

## 1. Mô hình dữ liệu

### 1.1 Các thay đổi so với mô hình đề xuất

- **Yêu cầu gốc:** "Được phép điều chỉnh nếu cần, nhưng phải ghi lý do."
- **Lựa chọn và lý do:**
  - `profile.id` có ràng buộc `CHECK (id = 1)`, để bảng hồ sơ chắc chắn chỉ có 1 dòng.
  - `programs.finished_date` (**thêm mới**): ngày bấm "Finish program". Cột này cần cho trường hợp kết thúc sớm:
    thanh tiến độ dừng lại ở ngày đó.
  - `program_exercises` có `UNIQUE (program_id, exercise_id)`: một bài chỉ xuất hiện một lần trong một program,
    nếu không thì báo cáo đầu/cuối đợt sẽ bị trùng.
  - `benchmark_tests.name` là `UNIQUE`. File `data/standards.csv` nối với bảng này qua **tên test** (cột `test`).
  - Ba bảng thang kỹ năng: `skill_ladders (id, name, description)`,
    `skill_steps (id, ladder_id, position, name)`, `skill_progress (id, step_id UNIQUE, achieved_date, note)`.
  - Khóa ngoại: xóa program thì các bản ghi tập vẫn giữ nhưng `program_id` thành `NULL` (`ON DELETE SET NULL`),
    còn bài dự kiến của program bị xóa theo (`CASCADE`). Bài tập đã có dữ liệu thì không xóa được (`RESTRICT`).
  - Ngày lưu dạng chuỗi ISO `YYYY-MM-DD` (kiểu TEXT). SQLite so sánh chuỗi ISO đúng theo thứ tự thời gian,
    nên lọc theo khoảng ngày chỉ cần `date >= ?`.

### 1.2 Dữ liệu tham chiếu do `init_db.py` tạo, không phải `seed_demo.py`

- **Yêu cầu gốc:** "Các bài test có sẵn (tạo bằng seed)". `init_db.py`: "tạo database mới từ `schema.sql`".
- **Cách hiểu:** Nếu danh sách test thể lực chỉ do `seed_demo.py` tạo, thì khi bạn dùng app thật (không chạy demo)
  trang test thể lực sẽ trống trơn và không có cách nào thêm test.
- **Lựa chọn:** Tách làm hai loại:
  - *Dữ liệu tham chiếu* (7 bài test kèm mô tả cách làm, 4 thang kỹ năng kèm các bậc) nằm trong
    `reference_data.sql` và được `init_db.py` nạp ngay sau `schema.sql`.
  - *Dữ liệu demo* (bản ghi tập, program, cân nặng, kết quả test, mật khẩu `demo`) do `seed_demo.py` tạo.
- **Lý do:** Database mới luôn có đủ thứ cần thiết để dùng thật, còn dữ liệu giả chỉ xuất hiện khi bạn chủ động chạy demo.

### 1.3 App tự tạo database nếu chưa có

- **Yêu cầu gốc:** Có script `init_db.py`.
- **Lựa chọn:** Vẫn có `init_db.py`. Ngoài ra, khi chạy `python app.py` mà chưa có file `instance/calilog.db`,
  app tự gọi cùng hàm khởi tạo đó.
- **Lý do:** Tránh lỗi khó hiểu `no such table` nếu bạn quên bước init.
  `init_db.py` **từ chối ghi đè** database đã tồn tại nếu không có `--force`, để không vô tình xóa dữ liệu thật.

---

<!-- Các mục của từng tính năng (A → I) được bổ sung ở mỗi giai đoạn. -->
