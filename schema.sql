-- schema.sql: cấu trúc database của CaliLog (SQLite).
-- init_db.py chạy file này trên một file database MỚI, sau đó nạp reference_data.sql.
-- Ngày luôn lưu dạng chuỗi ISO 'YYYY-MM-DD' (so sánh chuỗi = so sánh thời gian).

-- Hồ sơ người dùng: luôn có đúng 1 dòng (id = 1).
CREATE TABLE profile (
    id                    INTEGER PRIMARY KEY CHECK (id = 1),
    height_cm             REAL CHECK (height_cm IS NULL OR height_cm > 0),
    birth_year            INTEGER,
    sex                   TEXT CHECK (sex IS NULL OR sex IN ('male', 'female')),
    weekly_session_target INTEGER NOT NULL DEFAULT 3 CHECK (weekly_session_target BETWEEN 1 AND 7),
    password_hash         TEXT
);

-- Danh sách bài tập. Tên không phân biệt hoa thường ("Push-up" = "push-up").
CREATE TABLE exercises (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    name     TEXT NOT NULL UNIQUE COLLATE NOCASE,
    category TEXT NOT NULL CHECK (category IN ('push', 'pull', 'legs', 'core', 'skill', 'cardio', 'mobility')),
    unit     TEXT NOT NULL CHECK (unit IN ('reps', 'seconds'))
);

-- Program: một đợt tập có ngày bắt đầu và thời lượng (số tuần).
CREATE TABLE programs (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    name              TEXT NOT NULL,
    goal              TEXT,
    start_date        TEXT NOT NULL,
    duration_weeks    INTEGER NOT NULL CHECK (duration_weeks > 0),
    sessions_per_week INTEGER NOT NULL CHECK (sessions_per_week BETWEEN 1 AND 7),
    status            TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'completed')),
    finished_date     TEXT,  -- ngày bấm "Finish program" (cột thêm so với đề xuất)
    rating            INTEGER CHECK (rating IS NULL OR rating BETWEEN 1 AND 5),
    review            TEXT,
    decision          TEXT CHECK (decision IS NULL OR decision IN ('keep', 'adjust', 'drop'))
);

-- Bản ghi tập: một bài tập trong một ngày (mọi hiệp cùng số lần / số giây).
CREATE TABLE workouts (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    date        TEXT NOT NULL,
    exercise_id INTEGER NOT NULL REFERENCES exercises (id) ON DELETE RESTRICT,
    sets        INTEGER NOT NULL CHECK (sets > 0),
    reps        INTEGER NOT NULL CHECK (reps > 0),  -- là số giây nếu bài tính theo giây
    note        TEXT,
    program_id  INTEGER REFERENCES programs (id) ON DELETE SET NULL,
    is_test     INTEGER NOT NULL DEFAULT 0 CHECK (is_test IN (0, 1))
);
CREATE INDEX idx_workouts_date ON workouts (date);
CREATE INDEX idx_workouts_exercise ON workouts (exercise_id);
CREATE INDEX idx_workouts_program ON workouts (program_id);

-- Bài dự kiến của một program, kèm số hiệp và số lần mục tiêu.
CREATE TABLE program_exercises (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    program_id  INTEGER NOT NULL REFERENCES programs (id) ON DELETE CASCADE,
    exercise_id INTEGER NOT NULL REFERENCES exercises (id) ON DELETE RESTRICT,
    target_sets INTEGER NOT NULL CHECK (target_sets > 0),
    target_reps INTEGER NOT NULL CHECK (target_reps > 0),
    UNIQUE (program_id, exercise_id)
);

-- Chỉ số cơ thể. Vòng eo được để trống.
CREATE TABLE body_metrics (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    date      TEXT NOT NULL,
    weight_kg REAL NOT NULL CHECK (weight_kg > 0),
    waist_cm  REAL CHECK (waist_cm IS NULL OR waist_cm > 0),
    note      TEXT
);
CREATE INDEX idx_body_metrics_date ON body_metrics (date);

-- Ảnh thể trạng: chỉ lưu tên file (ngẫu nhiên); file nằm trong instance/uploads/.
CREATE TABLE photos (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    date            TEXT NOT NULL,
    stored_filename TEXT NOT NULL UNIQUE,
    note            TEXT
);

-- Bài test thể lực. Tên test khớp với cột `test` trong data/standards.csv.
CREATE TABLE benchmark_tests (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    name             TEXT NOT NULL UNIQUE,
    unit             TEXT NOT NULL,
    higher_is_better INTEGER NOT NULL DEFAULT 1 CHECK (higher_is_better IN (0, 1)),
    protocol         TEXT NOT NULL
);

-- Kết quả test thể lực.
CREATE TABLE benchmark_results (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    test_id INTEGER NOT NULL REFERENCES benchmark_tests (id) ON DELETE CASCADE,
    date    TEXT NOT NULL,
    value   REAL NOT NULL,
    note    TEXT
);

-- Thang tiến độ kỹ năng: mỗi thang gồm nhiều bậc (position 1, 2, 3...).
CREATE TABLE skill_ladders (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL UNIQUE,
    description TEXT
);

CREATE TABLE skill_steps (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    ladder_id INTEGER NOT NULL REFERENCES skill_ladders (id) ON DELETE CASCADE,
    position  INTEGER NOT NULL,
    name      TEXT NOT NULL,
    UNIQUE (ladder_id, position)
);

-- Bậc đã đạt (mỗi bậc nhiều nhất 1 dòng).
CREATE TABLE skill_progress (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    step_id       INTEGER NOT NULL UNIQUE REFERENCES skill_steps (id) ON DELETE CASCADE,
    achieved_date TEXT NOT NULL,
    note          TEXT
);

-- Tạo sẵn dòng hồ sơ duy nhất (chưa có mật khẩu → app sẽ mở trang setup).
INSERT INTO profile (id, weekly_session_target) VALUES (1, 3);
