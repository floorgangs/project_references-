// app.js: một ít JavaScript cho toàn bộ app (không dùng framework).
// Trang vẫn chạy được khi tắt JavaScript; script này chỉ giúp dùng tiện hơn.

// 1) Hỏi xác nhận trước khi gửi form có thuộc tính data-confirm (ví dụ nút Delete).
document.addEventListener("submit", function (event) {
  const message = event.target.dataset.confirm;
  if (message && !window.confirm(message)) {
    event.preventDefault();
  }
});

// 2) Đổi nhãn ô "Reps" / "Seconds" theo đơn vị của bài tập đang chọn.
document.querySelectorAll("select[data-unit-label]").forEach(function (select) {
  const label = document.getElementById(select.dataset.unitLabel);
  const texts = { reps: "Reps (per set)", seconds: "Seconds (per set)" };
  function updateLabel() {
    const option = select.options[select.selectedIndex];
    label.textContent = texts[option.dataset.unit] || "Reps or seconds (per set)";
  }
  select.addEventListener("change", updateLabel);
  updateLabel();
});

// 3) Tự gửi form khi đổi lựa chọn trong ô có data-autosubmit (ví dụ chọn năm).
document.querySelectorAll("select[data-autosubmit]").forEach(function (select) {
  select.addEventListener("change", function () {
    select.form.submit();
  });
});
