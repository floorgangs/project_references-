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

### D.1 Cách `seed_demo.py` chạy

- **Lựa chọn:**
  - Nếu database đã có dữ liệu (bản ghi tập, program, cân nặng, kết quả test hoặc ảnh), script **từ chối chạy**.
    Thêm `--force` để xóa database và tạo lại.
  - Ngày tháng tính lùi từ hôm nay, nên chạy lúc nào cũng có dữ liệu "gần đây". Số ngẫu nhiên có hạt giống cố định (42).
  - Bản ghi tập kéo dài 35 tuần (khoảng 8 tháng), 3–4 buổi/tuần. Có 3 tuần nghỉ hẳn và 3 tuần chỉ tập 2 buổi,
    nên streak bị đứt vài lần.
  - Ba program demo được tạo **cùng lúc với bản ghi tập**, vì lịch tập (buổi nào thuộc program nào, ngày nào là test day)
    phụ thuộc vào chúng: *Pull-up Foundations* (đã xong, tiến bộ rõ), *Handstand & Core Block* (đã xong, gần như
    không tiến bộ) và *Push Strength* (đang chạy, bắt đầu 3 tuần trước).
- **Lý do:** Không vô tình trộn dữ liệu giả vào dữ liệu thật. Chạy lại cho cùng kết quả thì dễ đối chiếu.

---

<!-- Các mục B → H được bổ sung ở các giai đoạn sau. -->
