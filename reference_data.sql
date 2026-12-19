-- reference_data.sql: dữ liệu tham chiếu, cần có cả khi KHÔNG chạy demo.
-- init_db.py nạp file này ngay sau schema.sql.
-- Đây là mô tả cách thực hiện test và các bậc kỹ năng, KHÔNG phải số liệu chuẩn.
-- Ngưỡng xếp loại nằm riêng trong data/standards.csv.

-- 7 bài test thể lực. Tên test phải khớp với cột `test` trong data/standards.csv.
INSERT INTO benchmark_tests (name, unit, higher_is_better, protocol) VALUES
('Max push-ups', 'reps', 1,
 'Standard push-up: hands slightly wider than shoulders, body in a straight line from head to heels. Lower until the chest is about a fist above the floor, then push back to straight arms. Do as many continuous reps as possible without resting on the floor; stop when form breaks (hips sag or pike). Record the number of good reps.'),
('Max pull-ups', 'reps', 1,
 'Start from a dead hang with straight arms, overhand grip about shoulder-width apart. Pull until the chin clears the bar, then lower all the way to straight arms on every rep. No kipping or swinging. Record the number of full reps.'),
('Plank hold', 's', 1,
 'Forearm plank: elbows under the shoulders, body in a straight line, glutes and abs tight. Start the timer once in position; stop when the hips sag or rise noticeably or a knee touches the floor. Record the time in seconds.'),
('Cooper 12-minute run', 'm', 1,
 'After a warm-up, run (or run and walk) as far as possible in exactly 12 minutes on a flat, measured course such as a 400 m track. Record the total distance in metres.'),
('Sit-and-reach', 'cm', 1,
 'Sit on the floor with legs straight and the soles of both feet flat against a box or step. Keep the knees straight, put one hand on top of the other and reach forward slowly as far as possible; hold the furthest point for 2 seconds. Measure from the toes to the fingertips: 0 = fingertips at the toes, positive = beyond the toes, negative = short of the toes. Record the best of 2 to 3 tries.'),
('Deep squat hold', 's', 1,
 'Feet about shoulder-width apart, heels flat on the floor, hips below knee height, chest as upright as possible. Start the timer in the bottom position; stop when a heel lifts, you lose balance or you have to stand up. Record the time in seconds.'),
('Knee-to-wall ankle mobility', 'cm', 1,
 'Half-kneel facing a wall with the front foot pointing straight at it. Keeping the heel down, push the knee forward until it touches the wall. Move the foot back little by little until the knee can only just touch the wall with the heel still flat. Measure from the big toe to the wall. Test both sides and record the smaller (worse) value.');

-- 4 thang kỹ năng.
INSERT INTO skill_ladders (id, name, description) VALUES
(1, 'Front lever', 'Hold the body horizontal and face-up under the bar with straight arms.'),
(2, 'Planche', 'Hold the body horizontal and face-down above the floor, supported only by straight arms.'),
(3, 'Handstand', 'Balance upside down on straight arms, body stacked in a line.'),
(4, 'Muscle-up', 'Go from a hang below the bar to a support above it in one movement.');

-- Các bậc của từng thang, từ dễ (position 1) đến khó.
INSERT INTO skill_steps (ladder_id, position, name) VALUES
(1, 1, 'Tuck front lever'),
(1, 2, 'Advanced tuck front lever'),
(1, 3, 'One-leg front lever'),
(1, 4, 'Straddle front lever'),
(1, 5, 'Full front lever'),
(2, 1, 'Planche lean'),
(2, 2, 'Tuck planche'),
(2, 3, 'Advanced tuck planche'),
(2, 4, 'Straddle planche'),
(2, 5, 'Full planche'),
(3, 1, 'Wall handstand, back to wall (30 s)'),
(3, 2, 'Chest-to-wall handstand (60 s)'),
(3, 3, 'Freestanding handstand (10 s)'),
(3, 4, 'Freestanding handstand (30 s)'),
(3, 5, 'Freestanding handstand (60 s)'),
(4, 1, 'Chest-to-bar pull-up'),
(4, 2, 'Straight bar dip'),
(4, 3, 'Negative muscle-up'),
(4, 4, 'Kipping muscle-up'),
(4, 5, 'Strict muscle-up');
