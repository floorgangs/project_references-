# REQUIREMENTS_CHECKLIST.md: từng tiêu chí ở mục 3 nằm ở đâu, kiểm tra thế nào

Cách dùng: chạy app theo `README.md` (đã chạy `seed_demo.py`), đăng nhập bằng `demo`, rồi đi lần lượt từng mục dưới đây.
Mỗi mục gồm:

- **Ở đâu:** trang hoặc route, và file code chính
- **Tự kiểm tra:** các bước bấm thử bằng tay
- **Test:** test tự động liên quan (chạy tất cả bằng `python -m pytest`)

Trạng thái: ✅ = đã làm đủ. Chỗ nào làm khác với chữ trong đề bài thì có ghi chú, và lý do nằm ở mục tương ứng trong
`ASSUMPTIONS.md`.

---

## A. Ghi buổi tập (CRUD)

### A.1 ✅ Thêm, xem, sửa, xóa bản ghi tập (ngày, bài tập, số hiệp, số lần / số giây, ghi chú, program, test day)

- **Ở đâu:** menu *Workouts → Log workout* (`/workouts/new`), *All workouts* (`/workouts/`), link *Edit*
  (`/workouts/<id>/edit`), nút *Delete* (POST `/workouts/<id>/delete`). Code: `blueprints/workouts.py`,
  `templates/workouts/`. "Xem" là trang danh sách (ASSUMPTIONS A.1).
- **Tự kiểm tra:**
  1. Mở *Log workout*, chọn bài **Plank**: nhãn ô số lần đổi thành **Seconds (per set)**. Chọn **Push-up**: nhãn đổi lại thành
     **Reps (per set)**.
  2. Điền ngày, số hiệp, số lần, ghi chú, chọn program *Push Strength*, tích *Test day*, rồi bấm *Save*: bản ghi mới nằm đầu danh sách.
  3. Bấm *Edit* ở dòng đó, đổi số hiệp rồi *Save*: danh sách hiện số mới.
- **Test:** `tests/test_workouts.py` (`test_create_workout`, `test_edit_workout`,
  `test_seconds_exercise_uses_seconds_label_in_errors`).

### A.2 ✅ Kiểm tra dữ liệu: số hiệp, số lần > 0, ngày bắt buộc; lỗi hiện bằng flash, form giữ dữ liệu đã nhập

- **Ở đâu:** hàm `validate_workout` trong `blueprints/workouts.py`.
- **Tự kiểm tra:** ở *Log workout*, xóa trống ô ngày, nhập số hiệp `0`, viết một ghi chú rồi bấm *Save*. Kết quả: flash đỏ
  *"Date is required."* và *"Sets must be greater than 0."*, các ô còn lại vẫn giữ giá trị vừa nhập (kể cả ghi chú).
  Ngày trong tương lai cũng bị từ chối (ASSUMPTIONS A.3).
- **Test:** `test_invalid_input_shows_flash_and_keeps_values` (nhiều trường hợp, kiểm tra cả flash, giá trị giữ lại và mã 400),
  `test_future_date_is_rejected`.

### A.3 ✅ Xóa bằng POST có hộp thoại xác nhận; id không tồn tại → 404

- **Ở đâu:** nút *Delete* là một form POST (`templates/macros.html`, `delete_button`); `static/js/app.js` hỏi xác nhận.
- **Tự kiểm tra:**
  1. Bấm *Delete* ở một dòng: hộp thoại hiện ra. Bấm *Cancel* thì không có gì xảy ra, bấm *OK* thì dòng biến mất.
  2. Mở `http://127.0.0.1:5000/workouts/999999/edit`: trang **404**.
  3. Mở `http://127.0.0.1:5000/workouts/1/delete` bằng thanh địa chỉ (tức là GET): **405**, không xóa gì.
- **Test:** `test_delete_only_accepts_post`, `test_unknown_id_returns_404`, `test_delete_form_has_confirmation`.

### A.4 ✅ Lọc theo bài tập và khoảng ngày; mới nhất ở trên cùng

- **Ở đâu:** `/workouts/?exercise_id=…&date_from=…&date_to=…`, 50 dòng mỗi trang.
- **Tự kiểm tra:** ở *All workouts*, chọn *Exercise = Pull-up*, *From* = ngày đầu tháng trước, *To* = hôm nay, rồi bấm *Filter*.
  Chỉ còn bản ghi Pull-up trong khoảng đó, ngày mới nhất ở trên.
- **Test:** `test_list_filters_by_exercise_and_date_newest_first`.

### A.5 ✅ Quản lý bài tập: thêm, sửa; không cho xóa bài đã có dữ liệu và báo rõ lý do

- **Ở đâu:** *Workouts → Exercises* (`/exercises/`). Code: `blueprints/exercises.py`.
- **Tự kiểm tra:**
  1. Bấm *New exercise*, tạo bài `Muscle-up` (nhóm *pull*, đơn vị *reps*), rồi sửa tên nó.
  2. Bấm *Delete* ở **Push-up**: flash *"Cannot delete 'Push-up': it has … workout records…"*, bài vẫn còn.
  3. Bấm *Delete* ở `Muscle-up` (chưa có dữ liệu): xóa được.
- **Test:** `test_cannot_delete_exercise_with_workouts`, `test_can_delete_unused_exercise`, `test_add_and_rename_exercise`,
  `test_duplicate_exercise_name_is_rejected_case_insensitive`, `test_cannot_change_unit_of_exercise_with_workouts`.

---

## B. Dashboard và thống kê

### B.1 ✅ Heatmap kiểu Anki: 7 hàng × khoảng 53 cột, 365 ngày gần nhất, chọn năm, 5 mức màu theo tổng số hiệp, rê chuột xem ngày + số hiệp

- **Ở đâu:** *Dashboard* (`/`, chọn năm bằng `?year=2026`). Code: `services/heatmap.py`, `templates/dashboard/index.html`.
- **Tự kiểm tra:** rê chuột lên một ô màu: dòng chữ dưới heatmap đổi thành dạng *"Tue 03 Nov 2026: 18 sets"* (ô không tập thì ghi
  *no training*), và tooltip của trình duyệt hiện *"2026-11-03: 18 sets"*. Ô *Period* có *Last 365 days* và từng năm có dữ liệu.
  Chú giải ghi 5 mức: *0, 1–5, 6–11, 12–17, 18+* (ngưỡng ở ASSUMPTIONS B.3).
- **Test:** `tests/test_heatmap.py` (`test_color_level_by_total_sets`, `test_last_365_days_grid_shape`,
  `test_selected_year_shows_whole_calendar_year`, `test_cells_carry_sets_and_level`, `test_dashboard_year_filter`…).

### B.2 ✅ Dòng thống kê: hiệp trung bình mỗi ngày có tập, % ngày có tập, streak hiện tại và dài nhất theo tuần, tổng số buổi

- **Ở đâu:** ngay dưới heatmap. Code: `services/heatmap.py` (`summary_stats`), `services/streaks.py`.
- **Tự kiểm tra:** đọc dòng thống kê. Vào *Body → Profile*, đổi *Weekly session target* từ 3 thành 4: streak trên dashboard giảm
  hẳn, vì tuần phải có 4 buổi mới được tính (khi viết tài liệu này, 19/12/2026: streak hiện tại từ 8 xuống 0, dài nhất từ
  8 xuống 3). Đặt lại 3.
- **Test:** `tests/test_streaks.py` (tuần đang dở không làm đứt streak, tuần thiếu buổi làm đứt streak, nhiều bản ghi trong một
  ngày chỉ là một buổi, qua năm mới…), `test_summary_stats` (`tests/test_heatmap.py`).

### B.3 ✅ Bảng kỷ lục (PR) kèm ngày đạt; flash "🏆 New PR" khi phá kỷ lục

- **Ở đâu:** bảng *Personal records* trên dashboard. Code: `services/records.py`, hàm `flash_if_new_pr` trong
  `blueprints/workouts.py`.
- **Tự kiểm tra:** xem kỷ lục Push-up trong bảng. Ghi một buổi Push-up 1 hiệp với số lần lớn hơn kỷ lục đó: flash vàng
  *"🏆 New PR: Push-up, … reps in one set (previous best: …)"*, và bảng PR cập nhật số mới cùng ngày mới.
- **Test:** `tests/test_records.py` (`test_beating_the_record_shows_new_pr`, `test_equal_or_lower_is_not_a_new_pr`,
  `test_pr_table_shows_best_and_first_date`…).

### B.4 ✅ Biểu đồ số hiệp mỗi tuần, chia màu theo nhóm bài

- **Ở đâu:** biểu đồ cột chồng *Sets per week by category* trên dashboard, có bảng số liệu ngay bên dưới. Code:
  `services/weekly_volume.py`, `static/js/charts.js`.
- **Tự kiểm tra:** mỗi cột là một tuần, mỗi màu là một nhóm (push, pull, legs…). Rê chuột lên cột để xem số hiệp từng nhóm.
- **Test:** `tests/test_weekly_volume.py` (cộng theo tuần bắt đầu từ thứ Hai, tuần trống = 0, màu cố định theo nhóm).

---

## C. Program

### C.1 ✅ Tạo program: tên, mục tiêu, ngày bắt đầu, thời lượng (tuần), số buổi mỗi tuần; ngày kết thúc tự tính

- **Ở đâu:** *Programs → New program* (`/programs/new`). Code: `blueprints/programs.py`, `services/program_report.py`
  (`end_date`).
- **Tự kiểm tra:** tạo program bắt đầu `2026-01-05`, 4 tuần: trang chi tiết ghi ngày kết thúc **2026-02-01**
  (= bắt đầu + 4 × 7 − 1 ngày, ASSUMPTIONS C.1).
- **Test:** `test_end_date_counts_start_day_as_day_one`, `test_create_program_and_end_date_is_calculated`,
  `test_invalid_program_is_rejected`.

### C.2 ✅ Trang chi tiết: thêm, sửa, xóa bài dự kiến kèm số hiệp, số lần mục tiêu (thêm từng bài một)

- **Ở đâu:** phần *Planned exercises* trên trang chi tiết (`/programs/<id>`): form *Add to plan*, link *Edit*
  (`/programs/<id>/exercises/<item_id>/edit`), nút *Remove*.
- **Tự kiểm tra:** ở program vừa tạo, thêm Pull-up 4 × 8 rồi Dips 3 × 10. Sửa số lần của Pull-up, sau đó *Remove* Dips.
  Thêm trùng một bài sẽ bị báo lỗi.
- **Test:** `test_add_edit_and_remove_planned_exercise`, `test_planned_exercise_of_another_program_is_404`.

### C.3 ✅ Ghi buổi tập ngay từ trang program (ô program được điền sẵn)

- **Ở đâu:** link *Log* (và *Log test*) ở mỗi bài dự kiến, mở `/workouts/new?program_id=…&exercise_id=…&sets=…&reps=…`.
- **Tự kiểm tra:** ở *Push Strength*, bấm *Log* cạnh Push-up: form đã chọn sẵn program, bài, số hiệp, số lần. Bấm *Save*: quay
  lại trang program, buổi tập mới nằm trong *Recent workouts in this program*.
- **Test:** `test_detail_page_links_to_prefilled_workout_form`, `test_prefill_from_query_string`.

### C.4 ✅ Thanh tiến độ "Day X of Y" kèm %; tỷ lệ tuân thủ tính đến hôm nay và cho toàn program

- **Ở đâu:** phần *Schedule and progress* và các thẻ *Adherence* trên trang chi tiết. Code: `services/program_report.py`
  (`progress`, `planned_sessions`, `adherence_pct`).
- **Tự kiểm tra:** *Push Strength* (đang chạy, 8 tuần, bắt đầu từ thứ Hai cách đây 3 tuần) hiện *"Day X of 56"* với X từ 22 đến 28
  tùy hôm nay là thứ mấy, kèm thanh %, tuân thủ đến hôm nay và tuân thủ toàn program (cách tính ở ASSUMPTIONS C.2).
- **Test:** `test_progress_day_x_of_y`, `test_planned_sessions_grow_in_proportion_to_days`, `test_adherence_pct`,
  `test_progress_and_adherence_on_detail_page`.

### C.5 ✅ Test day: bản ghi `is_test = 1`; lần đầu là mốc ban đầu, lần cuối là mốc kết thúc

- **Ở đâu:** link *Log test* (điền sẵn 1 hiệp và tích *Test day*), phần *Test days* trên trang chi tiết.
- **Tự kiểm tra:** *Pull-up Foundations* có test day ở đầu và cuối đợt. Phần *Test days* liệt kê chúng, và báo cáo lấy lần đầu
  làm mốc ban đầu, lần cuối làm mốc kết thúc (ASSUMPTIONS C.3).
- **Test:** `test_milestones_are_first_and_last_test_of_each_exercise`.

### C.6 ✅ Báo cáo cuối đợt (khi đã qua ngày kết thúc hoặc bấm "Finish program")

- **Ở đâu:** `/programs/<id>/report`, nút *Finish program* (POST `/programs/<id>/finish`), form *Your review* (POST
  `/programs/<id>/review`). Code: `templates/programs/report.html`.
- **Tự kiểm tra:**
  1. Mở báo cáo *Pull-up Foundations*. Bảng *Baseline vs final test* có cột mốc đầu, mốc cuối, chênh lệch và % (ví dụ Pull-up
     6 → 10, +66.7%). Có biểu đồ *Training volume per week*, tỷ lệ tuân thủ, form chấm 1–5, nhận xét, Keep / Adjust / Drop.
  2. Báo cáo *Handstand & Core Block* gần như không đổi (0% đến vài %).
  3. Ở *Push Strength* (chưa hết hạn), mở `/programs/<id>/report` bằng tay: app chuyển về trang chi tiết kèm thông báo. Bấm
     *Finish program* thì báo cáo hiện ra. Thao tác này đánh dấu program là đã xong; muốn có lại dữ liệu demo ban đầu thì
     chạy `python seed_demo.py --force`.
- **Test:** `test_improvement_percent`, `test_weekly_volume_counts_sets_per_program_week`,
  `test_report_is_hidden_until_finished_then_shows_comparison`, `test_report_opens_automatically_after_end_date`,
  `test_review_is_saved_and_validated`.

### C.7 ✅ Danh sách program: so sánh các program đã xong theo điểm, tuân thủ, mức cải thiện trung bình; sắp xếp được

- **Ở đâu:** `/programs/`, bảng *Completed* với các cột *Rating*, *Adherence*, *Avg improvement* (bấm tiêu đề cột để sắp xếp:
  `?sort=…&dir=…`).
- **Tự kiểm tra:** mặc định sắp theo *Avg improvement* giảm dần, nên *Pull-up Foundations* đứng đầu. Bấm *Rating* để sắp theo điểm,
  bấm lần nữa để đảo chiều.
- **Test:** `test_sort_summaries_keeps_empty_values_last`, `test_average_improvement_ignores_exercises_without_two_tests`,
  `test_completed_programs_can_be_sorted`.

---

## D. Chỉ số cơ thể

### D.1 ✅ Hồ sơ: chiều cao, năm sinh, giới tính, số buổi mục tiêu mỗi tuần

- **Ở đâu:** *Body → Profile* (`/profile`). Code: `blueprints/body.py`.
- **Tự kiểm tra:** đổi chiều cao rồi *Save profile*: BMI ở trang *Body metrics* đổi theo. Nhập chiều cao `20`: báo lỗi, các ô giữ
  giá trị vừa nhập.
- **Test:** `test_profile_is_saved_and_validated` (`tests/test_body.py`).

### D.2 ✅ CRUD chỉ số cơ thể (ngày, cân nặng, vòng eo, ghi chú), tự tính BMI

- **Ở đâu:** *Body → Body metrics* (`/body/`), nút *Add entry* (`/body/new`), *Edit*, *Delete*. Code: `services/body.py` (`bmi`).
- **Tự kiểm tra:** thêm một lần cân 70 kg, để trống vòng eo: lưu được, cột BMI hiện 23.7 (chiều cao demo 172 cm). Sửa thành `70,5`
  (dấu phẩy) cũng nhận. Xóa có hộp xác nhận.
- **Test:** `test_bmi`, `test_body_metric_crud_and_bmi`, `test_invalid_weight_is_rejected`.

### D.3 ✅ Biểu đồ cân nặng và vòng eo theo thời gian, lọc theo năm; bảng tổng hợp theo năm (trung bình, thấp nhất, cao nhất)

- **Ở đâu:** cùng trang `/body/` (`?year=2025`): 2 biểu đồ riêng *Weight* và *Waist*, bảng *Summary by year*.
- **Tự kiểm tra:** ô *Year* chọn 2025: 2 biểu đồ và bảng *Entries* chỉ còn năm 2025. Bảng *Summary by year* có một dòng cho mỗi
  năm của dữ liệu demo (2 năm cân hằng tuần).
- **Test:** `test_yearly_summary`, `test_year_filter_and_summary`.

---

## E. Ảnh thể trạng

### E.1 ✅ Upload ảnh kèm ngày và ghi chú; chỉ jpg, png, webp; kiểm tra nội dung thật (Pillow); tối đa 5 MB

- **Ở đâu:** *Body → Progress photos → Upload photo* (`/photos/upload`). Code: `blueprints/photos.py`, `services/images.py`.
  Pillow 13.0.0 cài được trên Python 3.14, nên app dùng Pillow (magic bytes chỉ là dự phòng).
- **Tự kiểm tra:**
  1. Tạo file `test.txt` có vài chữ, đổi tên thành `test.exe` rồi upload: *"Only JPG, PNG or WEBP images are accepted."*
  2. Đổi tên file đó thành `test.jpg` rồi upload: *"This file is not a valid JPG, PNG or WEBP image…"*. Ngày và ghi chú vẫn giữ.
  3. Chọn một ảnh lớn hơn 5 MB: trình duyệt báo ngay. Nếu vẫn gửi được (ví dụ tắt JavaScript), server trả trang
     *"File too large (413)"*.
  4. Upload một ảnh JPG thật: thành công.
- **Test:** `tests/test_uploads.py` (`.exe`, `.php` đổi đuôi `.jpg`, file chỉ có đầu giống JPEG, file > 5 MB, ảnh thật).

### E.2 ✅ Lưu tên ngẫu nhiên (uuid) trong `instance/uploads/`, không trong `static/`; chỉ xem qua route cần đăng nhập

- **Ở đâu:** `instance\uploads\`, route `/photos/<id>/file`.
- **Tự kiểm tra:** sau khi upload, mở thư mục `instance\uploads\`: file có tên dạng `3f2a…9c.jpg` (32 ký tự hex). Chuột phải vào ảnh,
  chọn *Open image in new tab*: URL là `/photos/<id>/file`. Đăng xuất rồi mở lại URL đó: bị chuyển tới trang đăng nhập.
- **Test:** `test_accepts_real_png_and_stores_it_outside_static`, `test_photo_file_requires_login` (`tests/test_auth.py`).

### E.3 ✅ Thư viện ảnh nhóm theo năm; trang so sánh 2 ảnh kèm ngày chụp và cân nặng gần nhất

- **Ở đâu:** `/photos/` (nhóm theo năm), `/photos/compare?a=…&b=…` (nút *Compare two photos*). Code: `services/body.py`
  (`nearest_metric`).
- **Tự kiểm tra:** upload 2 ảnh với ngày khác nhau (ví dụ một ảnh năm ngoái). Thư viện chia thành từng năm. Trang so sánh đặt 2 ảnh
  cạnh nhau, dưới mỗi ảnh có dòng dạng *"Weight: 70.8 kg (recorded 2026-12-06, 1 day apart)"*.
- **Test:** `test_compare_shows_nearest_weight`, `test_nearest_metric_before_or_after_and_ties`.

---

## F. Mức thể lực so với chuẩn

### F.1 ✅ 7 bài test có sẵn, mỗi bài có mô tả cách thực hiện

- **Ở đâu:** *Fitness tests* (`/benchmarks/`), bấm tên bài để xem *How to do the test* (`/benchmarks/<id>`). Dữ liệu nằm trong
  `reference_data.sql`, được tạo bởi `init_db.py` chứ không phải `seed_demo.py` (ASSUMPTIONS 1.2).
- **Tự kiểm tra:** đủ 7 bài: Max push-ups, Max pull-ups, Plank hold (s), Cooper 12-minute run (m), Sit-and-reach (cm),
  Deep squat hold (s), Knee-to-wall ankle mobility (cm).
- **Test:** `test_overview_without_results`, `test_project_standards_csv_is_complete`.

### F.2 ✅ Ghi kết quả; tổng quan có kết quả mới nhất, mức xếp loại, biểu đồ lịch sử từng bài, radar

- **Ở đâu:** *Add result* (`/benchmarks/results/new`), sửa và xóa kết quả ở trang từng bài. Tổng quan `/benchmarks/` (bảng
  *Latest result per test* và radar *Levels at a glance*). Biểu đồ *History* ở trang từng bài.
- **Tự kiểm tra:** thêm kết quả *Max pull-ups* = 16 với ngày hôm nay: tổng quan hiện 16 reps, mức đổi (theo ngưỡng tạm) và radar đổi
  theo. Trang *Max pull-ups* có biểu đồ lịch sử 4 điểm.
- **Test:** `tests/test_benchmarks.py`.

### F.3 ✅ Ngưỡng đọc từ `data/standards.csv` (test, sex, age_min, age_max, level, min_value, source); tuổi theo năm sinh

- **Ở đâu:** `data/standards.csv`, `services/standards.py`.
- **Tự kiểm tra:** ở *Profile*, đổi năm sinh thành 1990: mọi kết quả được xếp lại theo nhóm 30–39 tuổi (ngưỡng tạm thấp hơn một
  chút), và bảng
  *Reference values* ở trang từng bài đổi theo. Xóa giới tính trong hồ sơ: không còn mức nào, trang ghi rõ lý do.
- **Test:** `tests/test_standards.py` (chọn nhóm tuổi, giới, đúng ngưỡng là đạt, kết quả âm, file CSV đủ và hợp lệ).

### F.4 ✅ Không bịa số liệu: ngưỡng tạm ghi PLACEHOLDER; banner "Reference values not verified"; dòng "không phải tư vấn y tế"

- **Ở đâu:** **cả 224 dòng** trong `data/standards.csv` đều ghi `PLACEHOLDER - needs verification` (ASSUMPTIONS F.1). Banner và
  dòng ghi chú nằm trong macro `standards_notice` (`templates/macros.html`).
- **Tự kiểm tra:** trang tổng quan và trang từng bài đều có banner vàng **Reference values not verified** và dòng
  *"For reference only. Levels are not medical advice."*. Cột *Source* trong bảng ngưỡng hiện nhãn *Placeholder*.
- **Test:** `test_result_gets_level_and_placeholder_banner`, `test_detail_shows_banner_even_without_results`,
  `test_no_level_without_profile` (không có mức thì không có banner, nhưng dòng ghi chú vẫn còn).

---

## G. Thang kỹ năng (tùy chọn) ✅

- **Ở đâu:** *Skills* (`/skills/`). Code: `blueprints/skills.py`, `services/skills.py`.
- **Tự kiểm tra:** thang *Front lever* hiện *Current: Advanced tuck front lever*. Ở bậc *One-leg front lever* (bậc kế tiếp),
  chọn ngày rồi bấm *Mark achieved*: dòng *Current* đổi theo. Bấm *Undo* để bỏ đánh dấu.
- **Test:** `tests/test_skills.py`.

---

## H. Đăng nhập và bảo mật

### H.1 ✅ Một người dùng; setup lần đầu; hash mật khẩu; đăng nhập, đăng xuất; mọi trang cần đăng nhập trừ login và setup

- **Ở đâu:** `/setup`, `/login`, nút *Account → Log out* (POST `/logout`), `/account/password`. Code: `blueprints/auth.py`.
- **Tự kiểm tra:**
  1. Lần đầu: dừng app, đổi tên `instance\calilog.db` thành `calilog-demo.db`, chạy lại app. Mở bất kỳ trang nào đều bị chuyển tới
     **Setup**. Đặt mật khẩu 8 ký tự trở lên thì vào thẳng dashboard (database mới, trống). Muốn quay lại dữ liệu demo: dừng app,
     xóa `calilog.db` mới và đổi tên `calilog-demo.db` trở lại.
  2. *Account → Log out*, rồi mở `/workouts/`: bị chuyển tới `/login?next=/workouts/`. Đăng nhập xong thì quay về đúng trang đó.
  3. Đăng nhập sai mật khẩu: *"Wrong password."*.
  4. Đã có mật khẩu mà mở `/setup`: bị chuyển tới trang đăng nhập (không đặt lại được mật khẩu).
- **Test:** `tests/test_auth.py`, trong đó `test_every_route_requires_login` duyệt **mọi** route khi chưa đăng nhập.

### H.2 ✅ Chống CSRF cho mọi form POST (`CSRFProtect`)

- **Ở đâu:** `csrf = CSRFProtect()` trong `app.py`. Mọi form có ô ẩn `csrf_token`.
- **Tự kiểm tra:** mở một form, bấm F12 (DevTools), xóa thẻ `<input name="csrf_token">`, rồi gửi form: trang *"Form rejected (400)"*,
  không có gì được lưu.
- **Test:** `test_post_without_csrf_token_is_rejected` (`tests/test_security.py`, app bật CSRF như khi chạy thật).

### H.3 ✅ `SECRET_KEY` đọc từ biến môi trường hoặc file trong `instance/`

- **Ở đâu:** hàm `load_secret_key` trong `app.py`: đọc biến `CALILOG_SECRET_KEY`, nếu không có thì đọc `instance\secret_key` (lần đầu
  tự sinh ngẫu nhiên).
- **Tự kiểm tra:** mở `instance\secret_key`: có 64 ký tự hex. Tìm `SECRET_KEY` trong code: không có giá trị nào viết cứng (chỉ có
  khóa giả trong `tests/`).

### H.4 ✅ `.gitignore` có `.venv/`, `__pycache__/`, `*.db`, `instance/`, `backups/`

- **Ở đâu:** `.gitignore` (có thêm `.pytest_cache/`).
- **Tự kiểm tra:** `git status` không liệt kê `instance\`, `backups\` hay `.venv\`.

### H.5 ✅ `SECURITY.md`: SQL injection, CSRF, kiểm tra upload, hash mật khẩu, vì sao IDOR không áp dụng

- **Ở đâu:** `SECURITY.md`, các mục 1–5 (thêm mục 6 về XSS và header, mục 7 về các giới hạn đã biết).

---

## I. Dữ liệu

### I.1 ✅ Route xuất toàn bộ bản ghi tập ra CSV

- **Ở đâu:** *Workouts → Export CSV* (`/workouts/export.csv`). Code: `export_csv` trong `blueprints/workouts.py`.
- **Tự kiểm tra:** tải file về và mở bằng Excel: có đủ các cột `date, exercise, category, unit, sets, reps_or_seconds, is_test,
  program, note`, ghi chú tiếng Việt hiện đúng dấu.
- **Test:** `test_export_csv_contains_all_records`.

### I.2 ✅ `backup.py` dùng `backup()` của sqlite3 → `backups/calilog-YYYY-MM-DD-HHMM.db`

- **Ở đâu:** `backup.py`.
- **Tự kiểm tra:** chạy `python backup.py` (app đang chạy cũng được): thư mục `backups\` có file `calilog-2026-…-….db`.
- **Test:** `tests/test_backup.py`.

---

## Ngoài mục 3: dữ liệu demo (mục 4) và kiểm thử (mục 5)

| Yêu cầu | Ở đâu / kiểm tra |
|---|---|
| 8 tháng tập, 3–4 buổi/tuần, có khoảng nghỉ, tiến bộ không đều | Heatmap trên dashboard: có các tuần trống và các tuần nhạt màu (ASSUMPTIONS 4.1) |
| Khoảng 12 bài phổ biến | *Workouts → Exercises*: 13 bài |
| 2 program đã xong (một tiến bộ rõ, một gần như không), 1 đang chạy | `/programs/`: *Pull-up Foundations*, *Handstand & Core Block*, *Push Strength* |
| Cân nặng mỗi tuần trong 2 năm | `/body/`: 104 lần cân, bảng tổng hợp theo năm |
| Vài lần test thể lực | `/benchmarks/`: 3 đợt test, 20 kết quả |
| Không tạo ảnh | `/photos/` trống |
| Mật khẩu `demo`, in ra khi seed, có trong README | Dòng cuối khi chạy `python seed_demo.py`, `README.md` bước 8 |
| Test: streak, heatmap, tuân thủ, % cải thiện, xếp mức | `test_streaks.py`, `test_heatmap.py`, `test_program_report.py`, `test_standards.py` |
| Test upload `.exe`, `.php` → `.jpg`, > 5 MB | `test_uploads.py` |
| Test SQL injection trong ghi chú | `test_security.py::test_sql_injection_in_note_is_stored_verbatim` |
| Test POST thiếu CSRF token | `test_security.py::test_post_without_csrf_token_is_rejected` |
| Smoke test: đăng nhập rồi GET mọi trang | `test_smoke.py`: đăng nhập qua `/login`, GET **mọi** route GET. Tất cả trả về 200, **trừ** `/login` và `/setup` trả về 302 vì đã đăng nhập (ASSUMPTIONS 5.1) |
