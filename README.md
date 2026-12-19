# CaliLog

Web app theo dõi tập calisthenics cho **một người dùng**: ghi buổi tập, heatmap kiểu Anki, streak theo tuần, kỷ lục,
program có báo cáo cuối đợt, chỉ số cơ thể, ảnh thể trạng, test thể lực và thang kỹ năng.

Đây là **prototype** viết bằng Flask + SQLite (`sqlite3`, không ORM), giao diện Pico.css + Chart.js tải qua CDN.

> Trước khi sửa code, nên đọc [`ASSUMPTIONS.md`](ASSUMPTIONS.md): nơi ghi mọi chỗ mình phải tự đoán ý bạn.

---

## 1. Chạy trên Windows (PowerShell), từng bước

**Cần có:** Python 3.14 (kiểm tra bằng `py -3.14 --version` hoặc `python --version`) và kết nối mạng (để cài thư viện, và để
trình duyệt tải Pico.css / Chart.js từ CDN).

1. Mở PowerShell và vào thư mục dự án:

   ```powershell
   cd D:\Projects\calilog
   ```

2. Tạo môi trường ảo `.venv`:

   ```powershell
   py -3.14 -m venv .venv
   ```

3. Kích hoạt môi trường ảo:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   Đầu dòng lệnh sẽ có `(.venv)`. Nếu PowerShell báo *"running scripts is disabled on this system"*, chạy lệnh dưới **một lần**
   rồi kích hoạt lại:

   ```powershell
   Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
   ```

   (Cách khác: bỏ qua bước kích hoạt, và ở các bước sau gõ `.\.venv\Scripts\python.exe` thay cho `python`.)

4. Cài thư viện:

   ```powershell
   python -m pip install -r requirements.txt
   ```

5. Tạo database mới (file `instance\calilog.db`):

   ```powershell
   python init_db.py
   ```

   Nếu đã có database, script sẽ dừng lại và không đụng vào dữ liệu. Thêm `--force` nếu thật sự muốn xóa để tạo lại.

6. Nạp dữ liệu demo (khoảng 8 tháng tập, 3 program, 2 năm cân nặng, kết quả test thể lực, vài bậc kỹ năng):

   ```powershell
   python seed_demo.py
   ```

   Cuối kết quả có dòng `password: 'demo' (log in with it)`.

7. Chạy app:

   ```powershell
   python app.py
   ```

   Mở trình duyệt tới **http://127.0.0.1:5000**. Dừng app bằng `Ctrl+C`.

8. Đăng nhập bằng mật khẩu demo: **`demo`**. Nên đổi mật khẩu ở menu **Account → Change password** (mật khẩu mới tối thiểu 8 ký tự).

> Muốn bắt đầu với database **trống** (dữ liệu thật của bạn), bỏ qua bước 6. Lần đầu mở app sẽ hiện trang **Setup** để tạo
> mật khẩu.

---

## 2. Các lệnh khác

| Việc cần làm | Lệnh / cách làm |
|---|---|
| Chạy toàn bộ test | `python -m pytest` (172 test, mất khoảng 20 giây) |
| Sao lưu database | `python backup.py` → tạo `backups\calilog-YYYY-MM-DD-HHMM.db` |
| Khôi phục bản sao lưu | Dừng app, chép file trong `backups\` đè lên `instance\calilog.db` |
| Xuất bản ghi tập ra CSV | Menu **Workouts → Export CSV** (route `/workouts/export.csv`) |
| Làm lại dữ liệu demo từ đầu | `python seed_demo.py --force` (**xóa toàn bộ dữ liệu hiện có**) |
| Dùng SECRET_KEY của riêng bạn | `$env:CALILOG_SECRET_KEY = "một-chuỗi-ngẫu-nhiên-dài"` rồi chạy `python app.py`. Không đặt thì app tự sinh khóa và lưu ở `instance\secret_key` |

**Lưu ý về sao lưu:** `backup.py` chỉ sao lưu database. Ảnh nằm trong `instance\uploads\`, muốn giữ thì chép thêm thư mục đó.

**Quên mật khẩu:** dừng app rồi chạy lệnh sau. Lệnh chỉ xóa mật khẩu, **dữ liệu vẫn còn nguyên**. Mở app lại sẽ thấy trang Setup.

```powershell
python -c "import sqlite3; c = sqlite3.connect('instance/calilog.db'); c.execute('UPDATE profile SET password_hash = NULL'); c.commit()"
```

---

## 3. Tính năng

| Menu | Trang | Có gì |
|---|---|---|
| **Dashboard** | `/` | Heatmap 7 × 53 kiểu Anki (365 ngày gần nhất hoặc một năm), 5 mức màu theo tổng số hiệp, rê chuột xem ngày + số hiệp; dòng thống kê (hiệp trung bình mỗi ngày tập, % ngày có tập, streak hiện tại / dài nhất **theo tuần**, tổng số buổi); biểu đồ số hiệp mỗi tuần chia màu theo nhóm bài; bảng kỷ lục (PR) |
| **Workouts** | `/workouts/` | Ghi buổi tập (nhãn *Reps / Seconds* đổi theo bài, chọn program, đánh dấu test day), danh sách lọc theo bài và khoảng ngày, sửa, xóa có hộp xác nhận, flash "🏆 New PR" khi phá kỷ lục |
| | `/exercises/` | Thêm, sửa bài tập; không cho xóa bài đã có dữ liệu (báo rõ lý do) |
| | `/workouts/export.csv` | Tải toàn bộ bản ghi tập dạng CSV (UTF-8 có BOM để Excel đọc đúng tiếng Việt) |
| **Programs** | `/programs/` | Tạo program (ngày kết thúc tự tính), bài dự kiến, ghi buổi tập từ trang program, thanh "Day X of Y", tỷ lệ tuân thủ, test day, nút *Finish program*, báo cáo cuối đợt (so sánh mốc đầu và cuối, khối lượng theo tuần, tự chấm điểm, Keep / Adjust / Drop), bảng so sánh các program đã xong (sắp xếp được) |
| **Fitness tests** | `/benchmarks/` | 7 bài test có hướng dẫn cách làm, ghi kết quả, mức xếp loại 5 bậc, mức kế tiếp, biểu đồ lịch sử từng bài, radar tổng hợp. ⚠ **Mọi ngưỡng đều là số tạm (PLACEHOLDER)**, nên hễ có mức xếp loại là trang hiện banner "Reference values not verified" |
| **Skills** | `/skills/` | 4 thang kỹ năng (Front lever, Planche, Handstand, Muscle-up), đánh dấu bậc đã đạt kèm ngày, hiện bậc hiện tại |
| **Body** | `/body/` | Cân nặng, vòng eo, BMI, 2 biểu đồ lọc theo năm, bảng tổng hợp theo năm |
| | `/photos/` | Upload ảnh (chỉ JPG / PNG / WEBP thật, tối đa 5 MB), thư viện theo năm, so sánh 2 ảnh kèm cân nặng gần ngày chụp nhất |
| | `/profile` | Chiều cao, năm sinh, giới tính, số buổi mục tiêu mỗi tuần |
| **Account** | `/account/password` | Đổi mật khẩu, đăng xuất |

Bảo mật (đăng nhập, CSRF, kiểm tra upload, hash mật khẩu…): xem [`SECURITY.md`](SECURITY.md).

---

## 4. Sơ đồ thư mục

```text
calilog/
├── app.py                  # tạo app Flask, cấu hình, đăng ký blueprint, trang lỗi, header bảo mật
├── db.py                   # kết nối SQLite (PRAGMA foreign_keys = ON), tạo database từ schema.sql
├── constants.py            # danh sách nhóm bài, đơn vị, màu biểu đồ theo nhóm
├── schema.sql              # cấu trúc mọi bảng
├── reference_data.sql      # dữ liệu tham chiếu: 7 bài test thể lực + 4 thang kỹ năng
├── init_db.py              # script: tạo database mới
├── seed_demo.py            # script: nạp dữ liệu demo (mật khẩu demo)
├── backup.py               # script: sao lưu database vào backups/
├── requirements.txt        # thư viện cần cài
├── pytest.ini              # cấu hình pytest
├── data/
│   └── standards.csv       # ngưỡng xếp mức test thể lực (toàn bộ là PLACEHOLDER)
├── blueprints/             # route, mỗi file một chức năng
│   ├── auth.py             #   setup, đăng nhập, đăng xuất, đổi mật khẩu, bắt buộc đăng nhập
│   ├── dashboard.py        #   trang chủ: heatmap, thống kê, PR, biểu đồ tuần
│   ├── workouts.py         #   CRUD bản ghi tập, lọc, xuất CSV
│   ├── exercises.py        #   danh sách bài tập
│   ├── programs.py         #   program, bài dự kiến, báo cáo cuối đợt, đánh giá
│   ├── body.py             #   hồ sơ, chỉ số cơ thể
│   ├── photos.py           #   upload, xem, so sánh ảnh
│   ├── benchmarks.py       #   test thể lực
│   ├── skills.py           #   thang kỹ năng
│   └── helpers.py          #   hàm dùng chung: đọc / kiểm tra dữ liệu form, chuyển hướng an toàn
├── services/               # logic tính toán, không phụ thuộc Flask (dễ test)
│   ├── heatmap.py          #   lưới heatmap, mức màu, dòng thống kê
│   ├── streaks.py          #   streak theo tuần
│   ├── records.py          #   kỷ lục (PR)
│   ├── weekly_volume.py    #   số hiệp mỗi tuần theo nhóm bài
│   ├── program_report.py   #   tiến độ, tuân thủ, mốc test, báo cáo program
│   ├── body.py             #   BMI, tổng hợp theo năm, cân nặng gần một ngày nhất
│   ├── images.py           #   kiểm tra file ảnh (Pillow, dự phòng magic bytes)
│   ├── standards.py        #   đọc standards.csv, xếp mức
│   └── skills.py           #   bậc hiện tại của thang kỹ năng
├── templates/              # giao diện Jinja2, chia thư mục theo chức năng
│   ├── base.html, macros.html
│   ├── auth/  benchmarks/  body/  dashboard/  errors/  exercises/
│   └── photos/  programs/  skills/  workouts/
├── static/
│   ├── css/app.css         # CSS bổ sung cho Pico.css
│   └── js/app.js, js/charts.js   # JS tối thiểu: hộp xác nhận, đổi nhãn, biểu đồ Chart.js
├── tests/                  # pytest (172 test)
├── instance/               # KHÔNG đưa lên git: calilog.db, secret_key, uploads/ (ảnh)
├── backups/                # KHÔNG đưa lên git: bản sao lưu
├── PLAN.md                 # các giai đoạn và tiến độ
├── ASSUMPTIONS.md          # các điểm mơ hồ và lựa chọn đã làm
├── REQUIREMENTS_CHECKLIST.md   # tiêu chí nào nằm ở đâu, kiểm tra bằng tay thế nào
└── SECURITY.md             # các biện pháp bảo mật
```

---

## 5. Lưu ý

- `python app.py` chạy server phát triển của Flask ở chế độ debug và **chỉ nghe trên máy này** (`127.0.0.1`). Đừng mở ra mạng
  ngoài (xem `SECURITY.md`).
- Ngưỡng xếp mức test thể lực trong `data/standards.csv` là **số tạm, chưa có nguồn**. Đừng dựa vào các mức đó cho tới khi bạn
  thay bằng số có nguồn thật (cách thay: `ASSUMPTIONS.md`, mục F.1).
- Dữ liệu demo là số liệu giả. Ngày tháng tính lùi từ hôm nay, nên chạy lúc nào cũng có dữ liệu "gần đây".
