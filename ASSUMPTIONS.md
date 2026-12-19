# ASSUMPTIONS.md: những điểm mơ hồ và cách đã chọn

Mục đích của file này là để bạn tìm ra **những chỗ mình hiểu khác với ý bạn**.
Mỗi mục gồm 4 phần:

- **Yêu cầu gốc**: câu bạn đã viết trong prompt (trích nguyên văn hoặc tóm tắt sát)
- **Cách hiểu**: mình hiểu câu đó thế nào, và nó mơ hồ ở đâu
- **Lựa chọn**: mình đã làm gì trong code
- **Lý do**: vì sao chọn như vậy

Mục nào ảnh hưởng đến con số hiển thị trên màn hình (streak, tỷ lệ tuân thủ, mức xếp loại…) thì
có ghi thêm **file liên quan**, để bạn sửa đúng chỗ nếu muốn đổi.

## 5 điểm nên xem lại trước tiên

Nếu ít thời gian, hãy đọc 5 mục này trước. Đây là những chỗ mình đoán dễ khác ý bạn nhất,
và đổi lại thì con số hiện trên màn hình cũng đổi.

1. **F.1: mọi ngưỡng xếp loại thể lực đều là số tạm.** Mình không tìm được nguồn đã kiểm chứng cho ngưỡng theo tuổi và giới,
   nên cả 224 dòng trong `data/standards.csv` đều ghi `PLACEHOLDER - needs verification`, và trang *Fitness tests* luôn hiện
   banner cảnh báo. Các mức xếp loại hiện giờ **không có ý nghĩa** cho tới khi bạn thay bằng số có nguồn.
2. **C.2: tỷ lệ tuân thủ chỉ đếm những buổi có gắn program.** Tập đúng lịch mà quên chọn program thì buổi đó không được tính.
   "Dự kiến đến hôm nay" được chia theo số ngày đã qua nên có thể là số lẻ, và tỷ lệ có thể vượt 100%.
3. **C.3: mốc test đầu và cuối được tính riêng cho từng bài**, không lấy một ngày test chung cho cả program.
   Báo cáo chỉ so sánh các bài có trong kế hoạch của program.
4. **C.4: program đã qua ngày kết thúc thì xem được báo cáo, nhưng chỉ vào bảng so sánh sau khi bạn bấm *Finish* hoặc lưu
   phần tự đánh giá.** Trước đó nó vẫn nằm trong nhóm đang chạy, với trạng thái "Ended, review pending".
5. **B.5: streak tính theo tuần.** Tuần hiện tại chưa đủ buổi thì không làm đứt streak. Mọi tuần, kể cả tuần cũ, đều được so
   với số buổi mục tiêu *hiện tại* trong hồ sơ, nên đổi mục tiêu thì streak của các tuần cũ cũng đổi theo.

Sau 5 mục này, nên xem tiếp B.3 (ngưỡng màu của heatmap) và 1.2 (danh sách bài test và thang kỹ năng do `init_db.py` tạo,
không phải do `seed_demo.py`).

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

## A. Ghi buổi tập

### A.1 "Xem" bản ghi là trang danh sách

- **Yêu cầu gốc:** "Thêm, xem, sửa, xóa bản ghi tập."
- **Cách hiểu:** Một bản ghi chỉ có 7 trường, nên trang chi tiết riêng cho từng bản ghi không cho thêm thông tin gì.
- **Lựa chọn:** "Xem" là trang danh sách `/workouts/`: mỗi dòng hiện đủ mọi trường (ngày, bài, hiệp × lần, program,
  test, ghi chú). Muốn xem kỹ hay sửa thì bấm *Edit*.
- **Lý do:** Ít trang hơn mà không mất thông tin.

### A.2 Mọi hiệp của một bản ghi có cùng số lần

- **Yêu cầu gốc:** Bảng `workouts` có `sets` và `reps`.
- **Cách hiểu:** Một bản ghi "3 × 12" nghĩa là 3 hiệp, mỗi hiệp 12 lần. Không ghi được kiểu "12, 10, 8".
- **Lựa chọn:** Giữ đúng mô hình đề xuất. Muốn ghi các hiệp khác nhau thì thêm nhiều bản ghi cùng ngày.
- **Lý do:** Bám sát đề bài. Kỷ lục (PR) = `reps` lớn nhất (xem mục B).

### A.3 Không cho ghi ngày trong tương lai; có giới hạn trên

- **Yêu cầu gốc:** "số hiệp và số lần phải > 0, ngày là bắt buộc."
- **Cách hiểu:** Đề bài không nói tới ngày tương lai hay số quá lớn.
- **Lựa chọn:** Từ chối ngày sau hôm nay. Số hiệp tối đa 100, số lần/giây tối đa 10000 (số nguyên). Ghi chú tối đa 1000 ký tự.
- **Lý do:** Ghi buổi tập là ghi việc *đã làm*. Bản ghi ở tương lai sẽ làm sai heatmap và streak.
  Giới hạn trên giúp bắt lỗi gõ nhầm (vd. 300 hiệp thay vì 3).

### A.4 Kiểm tra dữ liệu ở server, không để trình duyệt chặn trước

- **Yêu cầu gốc:** "Báo lỗi bằng flash message."
- **Cách hiểu:** Nếu form có `required`/`min`, trình duyệt sẽ tự chặn và hiện bong bóng báo lỗi của nó, nên bạn sẽ
  không bao giờ thấy flash message khi thử bằng tay.
- **Lựa chọn:** Form có thuộc tính `novalidate`. Ô nhập vẫn là `type="number"`/`type="date"` cho tiện gõ,
  nhưng mọi kiểm tra là ở server, và lỗi hiện bằng flash.
- **Lý do:** Bạn kiểm tra được đúng tiêu chí "báo lỗi bằng flash, giữ lại dữ liệu đã nhập".

### A.5 Ô chọn program chỉ hiện program đang chạy

- **Yêu cầu gốc:** "program (tùy chọn)".
- **Lựa chọn:** Dropdown chỉ liệt kê program có `status = active`. Khi sửa một bản ghi cũ đã gắn với program đã xong,
  program đó vẫn hiện (kèm chữ "completed") để không bị mất liên kết.
- **Lý do:** Tránh gắn nhầm bản ghi mới vào program đã kết thúc.

### A.6 Danh sách: 50 dòng mỗi trang, bộ lọc sai thì bỏ qua

- **Yêu cầu gốc:** "Danh sách lọc được theo bài tập và khoảng ngày, mới nhất nằm trên cùng."
- **Lựa chọn:** Sắp theo ngày giảm dần, cùng ngày thì bản ghi nhập sau nằm trên. Mỗi trang 50 dòng. Giá trị lọc sai định dạng
  (vd. ngày gõ sai) bị bỏ qua. "Từ ngày" sau "Đến ngày" thì hiện thông báo.
- **Lý do:** Dữ liệu demo có khoảng 470 bản ghi, hiện hết trên một trang sẽ rất dài.

### A.7 Quản lý bài tập

- **Yêu cầu gốc:** "thêm, sửa. Không cho xóa bài đã có dữ liệu tập, và báo rõ lý do."
- **Lựa chọn:**
  - Xóa **được** bài chưa có dữ liệu (đề bài chỉ cấm xóa bài *đã có* dữ liệu). Bài đang nằm trong một program
    cũng không xóa được, và có thông báo lý do riêng.
  - Tên bài không phân biệt hoa thường ("Push-up" trùng với "push-up").
  - **Không cho đổi đơn vị** (reps ↔ seconds) khi bài đã có dữ liệu, vì 30 "lần" cũ sẽ bị hiểu thành 30 "giây".
  - Database mới (không chạy demo) **không có sẵn bài tập nào**. Form ghi buổi tập sẽ nhắc bạn thêm bài trước.
- **Lý do:** Bảo toàn ý nghĩa của dữ liệu cũ. Danh sách bài tập là của riêng bạn nên không tạo sẵn.

---

## B. Dashboard và thống kê

File liên quan: `services/heatmap.py`, `services/streaks.py`, `services/records.py`, `services/weekly_volume.py`.

### B.1 "365 ngày gần nhất, có chọn năm"

- **Yêu cầu gốc:** "lưới 7 hàng × khoảng 53 cột cho 365 ngày gần nhất, có chọn năm."
- **Cách hiểu:** Hai chế độ xem: mặc định là 365 ngày tính đến hôm nay, và khi chọn một năm thì xem đúng năm dương lịch đó.
- **Lựa chọn:** Ô "Period" có lựa chọn *Last 365 days* và các năm có dữ liệu (luôn có năm hiện tại).
  Chọn năm thì hiện 1/1 → 31/12 của năm đó. Ngày trong tương lai để trống.
- **Lý do:** Giống heatmap của Anki/GitHub. Xem theo năm giúp so sánh các năm với nhau.

### B.2 Tuần bắt đầu từ thứ Hai

- **Yêu cầu gốc:** Không nói tuần bắt đầu ngày nào.
- **Lựa chọn:** Tuần tính từ **thứ Hai đến Chủ nhật** (theo chuẩn ISO), dùng chung cho cột heatmap, streak và biểu đồ tuần.
- **Lý do:** Ở Việt Nam thường coi thứ Hai là đầu tuần. Dùng chung một định nghĩa thì cột heatmap khớp với tuần của streak.

### B.3 5 mức màu = 1 mức "không tập" + 4 mức đậm dần, ngưỡng cố định

- **Yêu cầu gốc:** "Màu chia 5 mức theo tổng số hiệp trong ngày."
- **Cách hiểu:** Có thể là 5 mức *kể cả* ô trống (như GitHub), hoặc 5 mức màu *cộng thêm* ô trống. Ngưỡng có thể cố định
  hoặc tương đối (chia theo phân vị dữ liệu của bạn).
- **Lựa chọn:** 5 mức **kể cả** mức 0. Ngưỡng **cố định**: 0 hiệp → mức 0; 1–5 → 1; 6–11 → 2; 12–17 → 3; từ 18 → 4
  (hằng số `LEVEL_THRESHOLDS` trong `services/heatmap.py`). Chú thích dưới heatmap ghi rõ các ngưỡng này.
  Màu dùng thang **xanh dương** từ nhạt đến đậm, không dùng màu xanh lá như Anki.
- **Lý do:** Ngưỡng cố định thì dễ hiểu ("18 hiệp là ô đậm nhất") và dễ test. Ngưỡng tương đối sẽ đổi màu của ngày cũ mỗi khi
  có dữ liệu mới. Thang một tông màu theo hướng dẫn trực quan hóa dữ liệu thì đọc được cả với người mù màu.
  Muốn đổi thì chỉ cần sửa một dòng.

### B.4 Phạm vi của các con số dưới heatmap

- **Yêu cầu gốc:** "số hiệp trung bình mỗi ngày có tập, % số ngày có tập, streak…, tổng số buổi tập."
- **Cách hiểu:** Không nói tính trong khoảng nào.
- **Lựa chọn:**
  - *Số hiệp trung bình*, *% số ngày có tập* và *tổng số buổi* tính trong **khoảng đang xem** (365 ngày hoặc năm đã chọn),
    không tính ngày tương lai. Ví dụ xem năm 2026 vào ngày 19/12 thì mẫu số của "% ngày" là 353 ngày.
  - *Streak hiện tại* và *streak dài nhất* tính trên **toàn bộ lịch sử**, không phụ thuộc năm đang xem.
- **Lý do:** "Streak hiện tại" chỉ có nghĩa khi tính tới hôm nay. Các số còn lại đổi theo năm thì mới so sánh được giữa các năm.

### B.5 Streak theo tuần

- **Yêu cầu gốc:** "một tuần được tính khi có ít nhất `weekly_session_target` buổi."
- **Cách hiểu:** Hai chỗ chưa rõ là (1) tuần hiện tại đang dở thì sao, (2) đổi mục tiêu thì các tuần cũ tính theo mục tiêu nào.
- **Lựa chọn:**
  - Tuần hiện tại **đã đạt** thì được cộng vào streak. **Chưa đạt** thì *không* làm đứt streak, vì tuần chưa hết,
    và streak hiện tại được đếm từ tuần trước.
  - Mọi tuần, kể cả tuần cũ, đều so với mục tiêu **hiện tại** trong hồ sơ.
  - Bản ghi test (`is_test = 1`) vẫn tính là buổi tập.
- **Lý do:** Nếu sáng thứ Hai streak đã về 0 chỉ vì tuần mới chưa tập thì rất vô lý. Không lưu lịch sử mục tiêu cho đơn giản.

### B.6 Kỷ lục (PR) và flash "🏆 New PR"

- **Yêu cầu gốc:** "kết quả tốt nhất (số lần hoặc số giây trong một hiệp) của từng bài, kèm ngày đạt. Khi lưu một bản ghi
  phá kỷ lục cũ thì hiện flash."
- **Lựa chọn:**
  - Kỷ lục = `reps` lớn nhất của bài (mọi hiệp trong một bản ghi bằng nhau, xem A.2). *Ngày đạt* = **lần đầu tiên**
    đạt con số đó (các lần bằng sau đó không đổi ngày).
  - Flash chỉ hiện khi kết quả **vượt hẳn** kỷ lục cũ. Bằng kỷ lục thì không tính. **Bản ghi đầu tiên** của một bài cũng không
    tính, vì chưa có "kỷ lục cũ" để phá.
  - Áp dụng cả khi **sửa** bản ghi (so với mọi bản ghi *khác* của bài đó).
  - So sánh với mọi bản ghi khác **bất kể ngày**: thêm một bản ghi cho ngày cũ mà cao hơn tất cả thì vẫn là PR mới.
  - Bản ghi test cũng được tính vào kỷ lục.
- **Lý do:** Đơn giản và đúng nghĩa đen của "phá kỷ lục cũ".

### B.7 Biểu đồ số hiệp mỗi tuần

- **Yêu cầu gốc:** "Biểu đồ số hiệp mỗi tuần, chia màu theo nhóm bài."
- **Lựa chọn:** Biểu đồ cột chồng, mỗi cột là một tuần (thứ Hai → Chủ nhật) trong khoảng đang xem. Mỗi nhóm bài có một màu
  **cố định**. Nhóm không có dữ liệu thì không hiện trong chú thích. Bên dưới có bảng số liệu (bấm để mở).
- **Lý do:** Màu gắn với nhóm chứ không gắn với thứ tự, nên lọc năm khác thì "push" vẫn là màu xanh dương.
  Bảng số liệu giúp đọc chính xác từng con số.

---

## C. Program

File liên quan: `services/program_report.py`, `blueprints/programs.py`.

### C.1 Ngày kết thúc và "Day X of Y"

- **Yêu cầu gốc:** "thời lượng (số tuần)… Ngày kết thúc tự tính." và "Thanh tiến độ dạng 'Day X of Y' kèm %."
- **Lựa chọn:**
  - Ngày kết thúc = ngày bắt đầu + số tuần × 7 **− 1**, vì ngày bắt đầu là *Day 1*. Ví dụ bắt đầu 5/1, 6 tuần → kết thúc 15/2.
  - Y = số tuần × 7. Chưa tới ngày bắt đầu thì *Day 0*. Đã qua ngày kết thúc thì *Day Y*.
    Bấm "Finish" sớm thì X dừng ở ngày bấm.
- **Lý do:** Một program 6 tuần bắt đầu thứ Hai thì nên kết thúc vào Chủ nhật của tuần thứ 6.

### C.2 Cách tính tỷ lệ tuân thủ

- **Yêu cầu gốc:** "Tỷ lệ tuân thủ = số buổi đã tập ÷ số buổi dự kiến, tính cả đến hôm nay và cho toàn bộ program."
- **Cách hiểu:** "Số buổi dự kiến đến hôm nay" có nhiều cách tính: theo tuần trọn, theo tuần đã bắt đầu, hay tỷ lệ theo ngày.
  "Buổi đã tập" có thể là mọi buổi trong khoảng thời gian đó, hoặc chỉ những buổi gắn với program.
- **Lựa chọn:**
  - *Buổi đã tập* = số **ngày khác nhau** có bản ghi **gắn với program này** (`program_id`) và nằm trong
    [ngày bắt đầu, ngày kết thúc]. Bản ghi không gắn program thì **không tính**, kể cả khi tập đúng thời gian đó.
  - *Dự kiến đến hôm nay* = số buổi/tuần × số ngày đã qua ÷ 7, **tỷ lệ theo ngày nên có thể là số lẻ**
    (trên màn hình ghi kiểu "~6.0").
  - *Dự kiến toàn program* = số buổi/tuần × số tuần.
  - **Không cắt ở 100%**: tập nhiều hơn dự kiến thì hiện ví dụ 104%.
- **Lý do:** Tỷ lệ theo ngày thì công bằng ở mọi thời điểm. Nếu tính theo tuần đã bắt đầu, sáng thứ Hai tỷ lệ sẽ tụt hẳn
  dù bạn chưa bỏ buổi nào. Chỉ tính bản ghi gắn program để đo đúng việc tập *theo program*.

### C.3 Mốc test đầu/cuối

- **Yêu cầu gốc:** "Lần test đầu tiên trong program là mốc ban đầu, lần test cuối cùng là mốc kết thúc."
- **Cách hiểu:** Chưa rõ "lần test" là theo cả program (một ngày test chung) hay theo từng bài.
- **Lựa chọn:**
  - Tính **theo từng bài**: với mỗi bài, bản ghi test (`is_test = 1`, gắn program) có ngày sớm nhất là mốc ban đầu,
    ngày muộn nhất là mốc kết thúc.
  - Cùng một ngày có nhiều bản ghi test của một bài thì lấy giá trị lớn nhất.
  - Mới test 1 ngày thì báo cáo ghi "needs a second test", không tính %.
  - Báo cáo chỉ so sánh **các bài dự kiến** của program.
  - Bản ghi test gắn program được tính **dù ngày nằm ngoài** khoảng của program (ví dụ test đầu vào hôm trước ngày bắt đầu).
  - % thay đổi = (cuối − đầu) ÷ đầu × 100, làm tròn 1 chữ số thập phân.
- **Lý do:** Tính theo từng bài thì vẫn chạy đúng khi bạn test các bài vào những ngày khác nhau.

### C.4 Khi nào có báo cáo cuối đợt; nút Finish

- **Yêu cầu gốc:** "hiện khi đã qua ngày kết thúc hoặc khi bấm 'Finish program'."
- **Lựa chọn:**
  - Bấm **Finish** → `status = completed`, `finished_date` = hôm nay (nếu đã qua ngày kết thúc thì lấy ngày kết thúc),
    rồi mở báo cáo. Program chưa bắt đầu thì không cho Finish.
  - Trang báo cáo `/programs/<id>/report` mở được khi `status = completed` **hoặc** hôm nay đã qua ngày kết thúc.
    Trước thời điểm đó, vào link báo cáo sẽ bị chuyển về trang chi tiết kèm thông báo.
  - Lưu form tự đánh giá cũng đánh dấu program là `completed`.
  - Program đã qua ngày kết thúc mà chưa đánh giá vẫn nằm ở mục "Running", với trạng thái "Ended, review pending".
- **Lý do:** Chỉ program đã được *bạn xác nhận xong* mới vào bảng so sánh. Như vậy không có dòng nào thiếu điểm tự chấm.

### C.5 "Khối lượng tập theo tuần" = tổng số hiệp

- **Yêu cầu gốc:** "biểu đồ khối lượng tập theo tuần."
- **Cách hiểu:** Khối lượng thường là số hiệp × số lần, nhưng bài tính theo giây (plank) không cộng được với bài tính theo lần.
- **Lựa chọn:** Khối lượng = **tổng số hiệp** của các bản ghi gắn program, theo tuần của program
  (W1 = 7 ngày đầu tính từ ngày bắt đầu, không phải tuần lịch).
- **Lý do:** Số hiệp cộng được giữa mọi bài, và khớp với biểu đồ ở dashboard.

### C.6 Bảng so sánh các program đã xong

- **Yêu cầu gốc:** "so sánh các program đã xong theo điểm tự chấm, tỷ lệ tuân thủ và mức cải thiện trung bình.
  Sắp xếp được."
- **Lựa chọn:**
  - Chỉ gồm program `completed`.
  - *Mức cải thiện trung bình* = trung bình % thay đổi của các bài dự kiến có đủ 2 mốc test.
  - *Tuân thủ* = tỷ lệ của toàn program.
  - Bấm tiêu đề cột để sắp xếp (`?sort=…&dir=…`), xử lý ở server, không cần JavaScript.
    **Mặc định sắp theo mức cải thiện, giảm dần.** Ô trống luôn nằm cuối.
- **Lý do:** "Program nào hiệu quả nhất" được trả lời rõ nhất bằng mức cải thiện đo được. Điểm tự chấm là cảm nhận chủ quan.

### C.7 Các điểm nhỏ khác

- Cho phép **nhiều program chạy cùng lúc**. Mỗi bản ghi tập gắn với tối đa 1 program.
- Ngày bắt đầu được phép ở tương lai (lên kế hoạch trước). Thời lượng từ 1 đến 52 tuần, số buổi mỗi tuần từ 1 đến 7.
- Trang chi tiết có link **Log** (điền sẵn bài, số hiệp, số lần mục tiêu) và **Log test** (điền sẵn bài, 1 hiệp, đánh dấu test)
  cho từng bài dự kiến. Lưu xong thì quay lại trang program.
- Xóa program thì các bản ghi tập vẫn còn (chỉ bỏ liên kết). Các bài dự kiến bị xóa theo.

---

## D. Hồ sơ và chỉ số cơ thể

### D.1 Hồ sơ cá nhân

- **Yêu cầu gốc:** "hồ sơ (chiều cao, năm sinh, giới tính, số buổi mục tiêu mỗi tuần)".
- **Lựa chọn:** Trang `/profile` (menu *Body → Profile*), chỉ có một dòng dữ liệu. Chiều cao 50–250 cm, năm sinh từ 1900
  đến năm nay, giới tính *Male / Female / Not set*, số buổi mục tiêu 1–7 (bắt buộc, mặc định 3). Ba ô đầu được để trống.
- **Lý do:** Giới tính chỉ có hai lựa chọn vì bảng tham chiếu test thể lực (mục F) chia theo hai nhóm này. Để trống thì app
  vẫn chạy, chỉ không xếp mức cho test thể lực.

### D.2 Ghi chỉ số cơ thể

- **Yêu cầu gốc:** "ghi cân nặng, vòng eo (CRUD)".
- **Lựa chọn:** Cân nặng bắt buộc (20–400 kg), vòng eo **không bắt buộc** (30–300 cm), ghi chú tối đa 500 ký tự, ngày không được
  ở tương lai. Nhận cả dấu phẩy thập phân (`70,5`). **Cho phép nhiều lần ghi trong cùng một ngày.**
- **Lý do:** Nhiều người cân hằng tuần nhưng ít khi đo eo. Bắt nhập cả hai thì sẽ có số đo bịa. Không chặn trùng ngày vì có
  người cân cả sáng lẫn tối.

### D.3 BMI tính từ chiều cao hiện tại trong hồ sơ

- **Yêu cầu gốc:** "tự tính BMI".
- **Lựa chọn:** BMI = cân nặng ÷ (chiều cao tính bằng mét)², làm tròn 1 chữ số. Tính lúc hiển thị, **không lưu** vào database,
  và luôn dùng chiều cao hiện tại trong hồ sơ. Chưa nhập chiều cao thì BMI hiện "—" kèm lời nhắc. **Chỉ hiện con số, không
  hiện nhãn** kiểu "bình thường / thừa cân".
- **Lý do:** Người trưởng thành gần như không đổi chiều cao, nên không cần lưu chiều cao theo từng lần cân. Không gắn nhãn vì
  BMI không tách được cơ và mỡ: người tập nhiều cơ dễ bị xếp "thừa cân" sai. Hơn nữa đề bài không yêu cầu nhãn.
- **File liên quan:** `services/body.py`.

### D.4 Biểu đồ và bộ lọc năm

- **Yêu cầu gốc:** "biểu đồ cân nặng/vòng eo theo thời gian, lọc theo năm".
- **Lựa chọn:**
  - **Hai biểu đồ riêng** (cân nặng, vòng eo), không gộp chung một biểu đồ hai trục.
  - Mặc định *All years*. Chọn một năm thì cả 2 biểu đồ và bảng danh sách chỉ còn năm đó.
  - Các thẻ "Latest" ở đầu trang luôn là số mới nhất, không phụ thuộc bộ lọc. "Latest waist" là **lần đo eo gần nhất**
    (có thể khác ngày với lần cân gần nhất).
  - Trục y không bắt đầu từ 0, để thấy rõ thay đổi nhỏ (cân nặng dao động vài kg).
- **Lý do:** Cân nặng (kg) và vòng eo (cm) khác đơn vị. Gộp vào một biểu đồ hai trục thì độ dốc của hai đường phụ thuộc vào cách
  chọn thang đo, rất dễ đọc sai.

### D.5 Bảng tổng hợp theo năm

- **Yêu cầu gốc:** "tổng hợp theo năm (trung bình, thấp nhất, cao nhất của cân nặng)".
- **Lựa chọn:** Mỗi năm một dòng: số lần ghi, cân nặng trung bình / thấp nhất / cao nhất, thêm cột **vòng eo trung bình**.
  Bảng luôn gồm mọi năm (không theo bộ lọc), năm mới nhất ở trên. Bấm vào năm để lọc.
- **Lý do:** Bảng này dùng để so các năm với nhau, nên lọc còn một năm thì mất ý nghĩa.

---

## E. Ảnh thể trạng

### E.1 Kiểm tra file: đuôi file trước, nội dung sau

- **Yêu cầu gốc:** "Chỉ nhận jpg, png, webp. Kiểm tra nội dung file có thật sự là ảnh không… dùng Pillow nếu cài được trên
  Python 3.14, nếu không thì kiểm tra magic bytes."
- **Lựa chọn:**
  1. Tên file phải có đuôi `.jpg`, `.jpeg`, `.png` hoặc `.webp`.
  2. **Pillow 13.0.0 cài được trên Python 3.14**, nên app mở file bằng Pillow (`Image.open` rồi `verify()`) và chỉ nhận khi
     định dạng thật là JPEG, PNG hoặc WEBP. Code kiểm tra magic bytes vẫn được giữ làm phương án dự phòng (chỉ chạy nếu
     không import được Pillow), và có test riêng.
  3. Đuôi file khi lưu **lấy theo nội dung thật**: file PNG đặt tên `.jpg` sẽ được lưu thành `.png`.
- **Lý do:** Chỉ xem đuôi file thì một file `.php` đổi tên thành `.jpg` vẫn lọt. Chỉ xem vài byte đầu (magic bytes) thì
  một file có 4 byte đầu giống JPEG rồi nối thêm mã khác vẫn lọt. Pillow phải đọc được cấu trúc ảnh nên chặt hơn.
- **Lưu ý:** Khi upload lỗi, ngày và ghi chú được giữ lại, nhưng **phải chọn lại file** vì trình duyệt không cho trang web
  điền sẵn ô chọn file.

### E.2 Giới hạn 5 MB trả về trang lỗi 413, không phải flash trên form

- **Yêu cầu gốc:** "Giới hạn 5 MB (`MAX_CONTENT_LENGTH`)."
- **Lựa chọn:** `MAX_CONTENT_LENGTH = 5 MB` áp dụng cho **cả request** (file + các ô khác). Vượt quá thì Flask từ chối trước khi
  vào route, app hiện trang lỗi 413 có link quay lại. Trang upload có thêm một đoạn JavaScript nhỏ báo ngay khi chọn file
  quá 5 MB.
- **Lý do:** Flask cắt request quá lớn trước khi code của route chạy, nên không render lại form với flash được. JavaScript
  chỉ để tiện cho người dùng, việc kiểm tra thật vẫn ở server.

### E.3 Lưu trữ, xem, sửa, xóa ảnh

- **Lựa chọn:**
  - File lưu ở `instance/uploads/<uuid4>.<đuôi>`, ví dụ `instance/uploads/3f2a…9c.png`. Tên gốc của file **không được dùng**.
  - Ảnh chỉ xem được qua route `/photos/<id>/file` (dùng `send_from_directory`), route này cần đăng nhập như mọi trang khác.
    Header `Cache-Control: private` để chỉ trình duyệt của bạn lưu đệm.
  - Sửa ảnh = sửa ngày chụp và ghi chú. Muốn thay ảnh khác thì xóa rồi upload lại. Xóa ảnh thì xóa cả file trên đĩa.
- **Hạn chế đã biết:**
  - Không tạo ảnh thu nhỏ: thư viện ảnh tải ảnh gốc rồi thu nhỏ bằng CSS, nên sẽ chậm nếu có rất nhiều ảnh lớn.
  - Ảnh **không bị chuyển mã lại**, nên thông tin EXIF trong file (có thể gồm vị trí GPS nếu chụp bằng điện thoại) vẫn còn
    nguyên. Ảnh chỉ bạn xem được nên rủi ro thấp, nhưng nếu muốn chia sẻ file ra ngoài thì nên xóa EXIF trước.

### E.4 So sánh 2 ảnh

- **Yêu cầu gốc:** "so sánh 2 ảnh cạnh nhau, kèm ngày và cân nặng gần nhất".
- **Lựa chọn:** Trang `/photos/compare` có 2 ô chọn ảnh, **mặc định ảnh cũ nhất bên trái, mới nhất bên phải**. Dưới mỗi ảnh
  là ngày chụp và **lần cân gần ngày chụp nhất, trước hoặc sau đều được**, kèm số ngày chênh lệch. Hai lần cân cách đều thì lấy
  lần trước. Không giới hạn khoảng cách, nhưng luôn ghi rõ "N days apart" để bạn tự đánh giá.
- **Lý do:** Ít khi cân đúng ngày chụp ảnh. Ghi số ngày chênh lệch thì không ai hiểu nhầm đó là cân nặng đúng ngày hôm đó.
- **File liên quan:** `services/body.py` (`nearest_metric`).

---

## F. Test thể lực

### F.1 ⚠ Mọi ngưỡng trong `data/standards.csv` đều là số tạm (PLACEHOLDER)

- **Yêu cầu gốc:** "Không được bịa số liệu rồi trình bày như sự thật. Nếu không chắc một ngưỡng có nguồn thật, điền giá trị
  tạm và ghi `source = PLACEHOLDER - needs verification`."
- **Cách hiểu:** Mình chỉ được ghi một nguồn thật khi chắc chắn con số khớp với nguồn đó. Ở đây mình **không chắc với bất kỳ
  ngưỡng nào**, vì:
  1. Thang 5 mức của đề bài (Below average / Average / Good / Athlete / Elite) không trùng với thang trong các bảng chuẩn
     thường gặp (các bảng đó có tên mức và số mức khác), nên không chép thẳng được.
  2. Cách đo khác nhau: ví dụ sit-and-reach ở app này lấy mũi chân làm mốc 0, còn nhiều bảng chuẩn dùng hộp đo có mốc khác,
     nên con số không so trực tiếp được.
  3. Deep squat hold và knee-to-wall không có bảng chuẩn theo tuổi và giới tính mà mình biết chắc.
  4. Mình không thể mở sách hay bài báo gốc để đối chiếu từng con số.
- **Lựa chọn:** Cả **224 dòng** (7 bài × 2 giới × 4 nhóm tuổi × 4 mức) đều do mình **tự đặt** cho app chạy được và cho dữ liệu
  demo trông hợp lý, và **dòng nào cũng ghi** `PLACEHOLDER - needs verification`. Vì vậy hễ trang test thể lực hiện mức xếp loại
  hoặc bảng ngưỡng là có banner **"Reference values not verified"** (xem F.4). Cho tới khi thay bằng số có nguồn thật, đừng dựa vào bất kỳ mức xếp loại nào.
- **Cách thay bằng số thật:** sửa `min_value` của dòng đó, và ghi nguồn cụ thể vào cột `source` (tên sách hoặc bài báo, lần xuất
  bản, số bảng). Khi mọi ngưỡng dùng trên một trang đều có nguồn thật thì banner trên trang đó tự biến mất. Một vài nơi nên tìm
  (mình **chưa kiểm chứng** con số nào ở đó): bộ *ACSM's Guidelines for Exercise Testing and Prescription* (có bảng chuẩn hít đất,
  sit-and-reach theo tuổi và giới), các bảng chuẩn của test Cooper 12 phút, tài liệu vật lý trị liệu về test knee-to-wall.
- **File liên quan:** `data/standards.csv`, `services/standards.py`.

### F.2 Cách đọc ngưỡng

- **Yêu cầu gốc:** CSV có các cột `test, sex, age_min, age_max, level, min_value, source`.
- **Lựa chọn:**
  - Mỗi nhóm (bài test, giới, khoảng tuổi) có 4 dòng cho **Average, Good, Athlete, Elite**. **Below average không có dòng riêng**:
    dưới ngưỡng Average là Below average.
  - `min_value` là ngưỡng để **đạt** mức đó: kết quả ≥ ngưỡng (**đúng bằng ngưỡng cũng tính là đạt**). Cột `higher_is_better`
    trong bảng `benchmark_tests` đã sẵn cho bài "càng thấp càng tốt" (ví dụ chạy tính giờ: kết quả ≤ ngưỡng), nhưng cả 7 bài hiện
    tại đều là càng cao càng tốt.
  - Cột `test` khớp với **tên** bài test trong database (`benchmark_tests.name` là UNIQUE).
  - App đọc lại file CSV ở mỗi request, nên sửa file xong chỉ cần tải lại trang. File sai định dạng thì báo lỗi kèm số dòng.
- **Lý do:** Chỉ cần 4 ngưỡng là chia được 5 mức. Một dòng "Below average = 0" sẽ thừa, lại vô nghĩa với bài có kết quả âm
  (sit-and-reach).

### F.3 Tuổi, giới tính và nhóm tuổi

- **Yêu cầu gốc:** "tuổi tính từ năm sinh".
- **Lựa chọn:**
  - Tuổi = **năm làm test − năm sinh**. Mỗi kết quả được xếp theo tuổi của bạn **trong năm làm test đó**, không theo tuổi hôm nay.
  - Nhóm tuổi: 18–29, 30–39, 40–49, 50–99 (cũng là lựa chọn tạm).
  - Chưa nhập giới tính hoặc năm sinh, hoặc dưới 18 tuổi: **không xếp mức**, trang ghi rõ lý do.
- **Lý do:** Không có ngày sinh nên không tính được tuổi chính xác (có thể lệch 1 tuổi trước sinh nhật). Xếp theo tuổi lúc làm test
  thì kết quả cũ không bị đổi mức chỉ vì bạn sang nhóm tuổi mới.

### F.4 Banner cảnh báo và dòng ghi chú

- **Yêu cầu gốc:** "Khi trang có dùng bất kỳ ngưỡng tạm nào, phải hiện banner cảnh báo 'Reference values not verified'. Luôn có
  dòng ghi chú rằng đây chỉ để tham khảo, không phải tư vấn y tế."
- **Lựa chọn:**
  - "Dùng ngưỡng" = có ít nhất một mức được tính từ ngưỡng đó, **hoặc** ngưỡng đó hiện trong bảng "Reference values". Ngưỡng tạm =
    cột `source` bắt đầu bằng `PLACEHOLDER` **hoặc để trống** (không ghi nguồn cũng coi là chưa kiểm chứng).
  - Dòng ghi chú "For reference only. Levels are not medical advice." **luôn hiện** trên trang tổng quan và trang từng bài test,
    kể cả khi chưa có kết quả nào.
  - Chưa có mức nào được tính (chưa có kết quả, hoặc hồ sơ thiếu giới tính / năm sinh) thì **không có banner**, vì trang không dùng
    ngưỡng nào.

### F.5 Biểu đồ radar dùng mức, không dùng số đo

- **Yêu cầu gốc:** "biểu đồ radar".
- **Lựa chọn:** Mỗi trục là một bài test. Giá trị là **mức** của kết quả mới nhất (vòng 1 = Below average ở trong cùng, vòng 5 = Elite
  ở ngoài cùng). Bài chưa có mức thì bỏ qua. Tên các vòng ghi ở chú giải ngay dưới biểu đồ, bảng phía trên chứa cùng dữ liệu.
- **Lý do:** 7 bài khác đơn vị (lần, giây, mét, cm), vẽ số đo thô lên cùng một radar thì vô nghĩa. Lưu ý: vì mức dựa trên ngưỡng
  tạm, hình dạng radar cũng chỉ là tạm.

### F.6 Ghi kết quả

- **Lựa chọn:**
  - Danh sách 7 bài test là **cố định** (tạo bởi `init_db.py`), giao diện không có chỗ thêm hay xóa bài test.
  - Mỗi kết quả là một con số theo đơn vị của bài. Giới hạn: lần 0–1000, giây 0–7200, mét 0–6000, cm từ −50 đến 100.
    **Cho phép 0** (ví dụ chưa kéo được cái xà nào), nhận dấu phẩy thập phân, cho phép nhiều kết quả trong một ngày.
  - "Kết quả mới nhất" = ngày mới nhất. Cùng ngày thì lấy kết quả ghi sau.
  - Trang từng bài test có cách làm (protocol), biểu đồ lịch sử, bảng ngưỡng cho nhóm của bạn, và danh sách kết quả kèm mức.
- **Lý do:** Đề bài chỉ yêu cầu 7 bài có sẵn. Cho thêm bài thì phải có giao diện nhập ngưỡng, quá phạm vi prototype.

---

## G. Thang kỹ năng (tùy chọn)

### G.1 Bậc hiện tại là bậc cao nhất đã đánh dấu

- **Yêu cầu gốc:** "thang kỹ năng: Front lever, Planche, Handstand, Muscle-up" (phần tùy chọn).
- **Lựa chọn:**
  - Mỗi thang có 5 bậc cố định, tạo bởi `init_db.py` (`reference_data.sql`), từ dễ (1) đến khó (5). Tên các bậc là cách chia phổ
    biến trong cộng đồng calisthenics, **không phải một chuẩn chính thức**.
  - Đánh dấu một bậc = ghi **ngày đạt** (không được ở tương lai) và ghi chú tùy chọn. Đánh dấu lại một bậc đã đạt thì **cập nhật**
    ngày, không thêm dòng mới. Có nút *Undo* để bỏ đánh dấu.
  - **Bậc hiện tại = bậc cao nhất đã đánh dấu.** Đánh dấu bậc 4 thì app **không tự đánh dấu** bậc 1–3.
  - Một trang duy nhất `/skills/`. Bậc kế tiếp hiện form sẵn, các bậc chưa đạt khác được thu gọn.
- **Lý do:** Có người tập thẳng bậc cao mà bỏ qua bậc thấp. Tự đánh dấu các bậc thấp sẽ tạo ra ngày đạt không có thật.

---

## H. Đăng nhập và bảo mật

### H.1 Chỉ có mật khẩu, không có tên đăng nhập

- **Yêu cầu gốc:** "một người dùng, trang setup lần đầu, mật khẩu hash, đăng nhập/đăng xuất".
- **Lựa chọn:** Form đăng nhập chỉ có một ô mật khẩu. Hash lưu ở cột `profile.password_hash` (bảng `profile` chỉ có một dòng).
- **Lý do:** App chỉ có một người dùng, nên tên đăng nhập không giúp phân biệt ai cả.

### H.2 Trang setup và độ dài mật khẩu

- **Lựa chọn:**
  - Chưa có mật khẩu thì **mọi trang** chuyển tới `/setup`. Đặt mật khẩu xong thì app đăng nhập luôn, và `/setup` **bị khóa vĩnh
    viễn** (chuyển tới trang đăng nhập).
  - Mật khẩu mới: **8 đến 128 ký tự**, phải gõ lại 2 lần. Không cắt khoảng trắng ở hai đầu.
  - **Ngoại lệ:** mật khẩu demo `demo` (4 ký tự) do `seed_demo.py` đặt thẳng vào database, vì đề bài yêu cầu đúng mật khẩu này.
    `seed_demo.py` chỉ đặt `demo` khi **chưa có mật khẩu nào**, không ghi đè mật khẩu bạn đã tự đặt.
- **Lý do:** Khóa trang setup thì người khác không thể vào đó để đặt lại mật khẩu. Tối thiểu 8 ký tự là mức phổ biến, đủ cho app
  chạy trên máy cá nhân.

### H.3 Phạm vi "mọi trang đều yêu cầu đăng nhập"

- **Lựa chọn:**
  - Kiểm tra ở một hàm `before_app_request` duy nhất (`require_login` trong `blueprints/auth.py`), áp dụng cho mọi route trừ
    `/login`, `/setup` và file tĩnh (`/static/...` chỉ chứa CSS và JS của app, không có dữ liệu cá nhân).
  - Chưa đăng nhập mà mở một trang (GET) thì được chuyển tới `/login?next=<trang đó>`, đăng nhập xong quay về đúng trang.
    Với POST thì chỉ chuyển về trang đăng nhập (dữ liệu form đã gửi không được giữ lại).
  - Sai mật khẩu: flash "Wrong password." và mã **400** (giống cách xử lý lỗi nhập liệu ở mục 0.4). **Không khóa tài khoản** sau
    nhiều lần sai.
  - Đã đăng nhập mà mở `/login` thì được chuyển về dashboard.
- **Lý do:** Kiểm tra ở một chỗ thì không sợ quên bảo vệ route mới. Có test duyệt mọi route để chắc chắn điều này.

### H.4 Phiên đăng nhập và đăng xuất

- **Lựa chọn:**
  - Phiên dùng cookie mặc định của Flask: **đóng trình duyệt là hết phiên**, không có "Remember me". Khi đăng nhập, phiên cũ bị xóa.
  - Đăng xuất bằng **nút POST** trong menu *Account* (kèm token CSRF), không dùng link GET.
- **Lý do:** Link GET thì trang web khác chỉ cần nhúng một thẻ `<img src="/logout">` là đăng xuất được bạn. Dùng POST kèm token thì
  không làm vậy được.

### H.5 Phần thêm ngoài đề bài

- Trang **đổi mật khẩu** (`/account/password`, menu *Account*): phải nhập đúng mật khẩu hiện tại. Có trang này thì bạn đổi được
  mật khẩu demo `demo`.
- **Header bảo mật** cho mọi response: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: same-origin`.
- **Quên mật khẩu:** không có trang lấy lại mật khẩu (app không có email). `README.md` có lệnh xóa hash mật khẩu, sau đó app quay về
  trang setup, **dữ liệu vẫn giữ nguyên**.
- Lý do và các giới hạn còn lại (không có HTTPS, không giới hạn số lần đăng nhập sai…): xem `SECURITY.md`.

---

## I. Dữ liệu

### I.1 File CSV xuất ra

- **Yêu cầu gốc:** "route xuất toàn bộ bản ghi tập ra file CSV."
- **Lựa chọn:** `/workouts/export.csv`, theo thứ tự thời gian tăng dần. Các cột: `date, exercise, category, unit, sets,
  reps_or_seconds, is_test, program, note`. File mã hóa **UTF-8 có BOM**.
- **Lý do:** Có BOM thì Excel trên Windows mới hiện đúng tiếng Việt trong ghi chú. Không có BOM, Excel đọc file theo bảng mã
  ANSI và chữ có dấu sẽ bị lỗi.

### I.2 Sao lưu chỉ gồm database

- **Yêu cầu gốc:** "`backup.py`: sao lưu bằng hàm `backup()` của sqlite3, lưu vào `backups/calilog-YYYY-MM-DD-HHMM.db`."
- **Lựa chọn:** Làm đúng như vậy. Hai lần chạy trong cùng một phút sẽ ghi đè lên cùng một file.
  **Ảnh trong `instance/uploads/` không được sao lưu.**
- **Lý do:** Hàm `backup()` của sqlite3 chỉ chép database. Muốn giữ cả ảnh thì chép thêm thư mục `instance/uploads/`.

---

## Dữ liệu demo (mục 4)

### 4.1 Cách `seed_demo.py` chạy

- **Lựa chọn:**
  - Nếu database đã có dữ liệu (bản ghi tập, program, cân nặng, kết quả test, ảnh hoặc bậc kỹ năng), script **từ chối chạy**.
    Thêm `--force` để xóa database và tạo lại.
  - Ngày tháng tính lùi từ hôm nay, nên chạy lúc nào cũng có dữ liệu "gần đây". Số ngẫu nhiên có hạt giống cố định (42).
  - Bản ghi tập kéo dài 35 tuần (khoảng 8 tháng), 3–4 buổi/tuần. Có 3 tuần nghỉ hẳn và 3 tuần chỉ tập 2 buổi,
    nên streak bị đứt vài lần.
  - Ba program demo được tạo **cùng lúc với bản ghi tập**, vì lịch tập (buổi nào thuộc program nào, ngày nào là test day)
    phụ thuộc vào chúng: *Pull-up Foundations* (đã xong, tiến bộ rõ), *Handstand & Core Block* (đã xong, gần như
    không tiến bộ) và *Push Strength* (đang chạy, bắt đầu 3 tuần trước).
- **Lý do:** Không vô tình trộn dữ liệu giả vào dữ liệu thật. Chạy lại cho cùng kết quả thì dễ đối chiếu.

### 4.2 Hồ sơ và chỉ số cơ thể demo

- **Yêu cầu gốc:** "2 năm cân nặng mỗi tuần", "không có ảnh".
- **Lựa chọn:**
  - Hồ sơ: cao 172 cm, nam, 23 tuổi (năm sinh = năm nay − 23), mục tiêu 3 buổi/tuần.
  - **104 lần cân**, mỗi Chủ nhật trong 2 năm gần nhất, tính lùi từ hôm nay. Vòng eo đo 2 tuần một lần.
  - Cân nặng đi theo một đường cong dựng sẵn: giảm từ khoảng 72,4 xuống 68,6 kg trong 8 tháng đầu, rồi tăng chậm lên khoảng
    70,6 kg, cộng nhiễu ngẫu nhiên khoảng ±0,3 kg mỗi lần cân. Khoảng 5% lần cân có ghi chú.
  - Không tạo ảnh, đúng như đề bài.
- **Lý do:** Biểu đồ có hình dạng dễ nhận ra (giảm rồi tăng), và năm nào cũng có dữ liệu để thử bộ lọc năm và bảng tổng hợp.
  Đây là số liệu giả, không mô phỏng một người thật nào.

### 4.3 Kết quả test thể lực demo

- **Yêu cầu gốc:** "vài kết quả test thể lực".
- **Lựa chọn:** 20 kết quả trong **3 đợt test** (thứ Bảy của tuần 1, 17 và 33 tính từ ngày bắt đầu dữ liệu demo). Riêng Cooper
  chỉ làm 2 đợt. Số hít đất, kéo xà, plank, deep squat khớp với mức năng lực trong bản ghi tập demo. Theo ngưỡng tạm, phần lớn bài
  đang ở mức Good, Cooper và sit-and-reach ở mức Average, và sit-and-reach đi lên từ Below average.
- **Lý do:** Có đủ điểm để vẽ biểu đồ lịch sử và radar, và thấy được một lần lên mức.

### 4.4 Bậc kỹ năng và mật khẩu demo

- **Lựa chọn:** 6 bậc kỹ năng đã đạt: Front lever 2 bậc, Planche 1, Handstand 1, Muscle-up 2. Mật khẩu demo `demo` (xem H.2),
  được in ra cuối lệnh `python seed_demo.py`.

---

## Kiểm thử (mục 5)

### 5.1 Smoke test: `/login` và `/setup` trả về 302, không phải 200

- **Yêu cầu gốc:** "smoke test: đăng nhập bằng test client, rồi GET mọi trang, tất cả đều phải trả về 200."
- **Cách hiểu:** Khi đã đăng nhập, `/login` chuyển về dashboard (không cần hiện form nữa), còn `/setup` đã bị khóa vì
  mật khẩu đã được đặt. Hai route này vì vậy trả về 302 chứ không phải 200. "Mọi trang" gồm cả các trang cần id
  (sửa bản ghi, chi tiết program, xem ảnh…).
- **Lựa chọn:** `tests/test_smoke.py` duyệt **mọi** route GET lấy tự động từ `app.url_map`, nên route thêm sau này cũng được
  kiểm tra. Trước đó test nạp dữ liệu demo, đăng nhập qua form `/login` thật, và upload 2 ảnh để trang nào cũng có id thật.
  Mọi route phải trả về 200, **trừ** `/login` và `/setup` phải trả về 302 (biến `EXPECTED_REDIRECTS`). Cuối test có thêm
  kiểm tra "đã duyệt ít nhất 30 route", để test không pass nhầm khi danh sách route rỗng.
- **Lý do:** Muốn hai trang này trả về 200 thì phải bỏ việc chuyển hướng khi đã đăng nhập, hoặc mở lại trang setup. Mở lại
  trang setup là lỗ hổng: ai vào được trang đó cũng đặt lại được mật khẩu.

### 5.2 Phần lớn test tắt CSRF, riêng test CSRF bật nó lên

- **Yêu cầu gốc:** "POST không có CSRF token bị từ chối."
- **Lựa chọn:** App trong test mặc định tắt CSRF (`WTF_CSRF_ENABLED = False`) để code gửi form ngắn gọn.
  `test_post_without_csrf_token_is_rejected` (`tests/test_security.py`) tạo một app **bật** CSRF như khi chạy thật và kiểm tra:
  thiếu token → 400, token giả → 400 và không có gì được lưu, đăng xuất không có token → 400, token đúng → thành công.
  Mật khẩu trong test được hash bằng `pbkdf2:sha256` với ít vòng lặp để test chạy nhanh. App thật vẫn dùng thuật toán mặc định
  của Werkzeug (scrypt).
- **Lý do:** Đây là cách test Flask-WTF phổ biến. Điều quan trọng là test CSRF chạy trên đúng cấu hình như khi dùng thật.

### 5.3 File "`.php` đổi tên thành `.jpg`" trong test là một đoạn PHP vô hại

- **Yêu cầu gốc:** "upload từ chối file `.php` đổi tên thành `.jpg`."
- **Lựa chọn:** Nội dung file là `<?php echo "hello from php"; ?>`, không phải webshell.
- **Lý do:** Bản đầu tiên dùng một chuỗi giống webshell thật và bị Windows Defender chặn ghi file (nhận nhầm là mã độc).
  Test chỉ cần một file có đuôi `.jpg` mà nội dung không phải ảnh, nên đoạn PHP vô hại kiểm tra đúng điều cần kiểm tra.
