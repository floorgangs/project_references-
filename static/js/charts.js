// charts.js: các hàm vẽ biểu đồ dùng chung (Chart.js). Template chỉ cần gọi một dòng, ví dụ:
//   CaliCharts.stackedBar("weekly-chart", {labels: [...], datasets: [{label, data, color}]}, "Sets");
// Mọi biểu đồ dùng chung một bộ màu chữ, lưới và trục để trông thống nhất.
(function () {
  "use strict";

  const INK = "#191919";      // chữ chính
  const INK_2 = "#666666";    // chữ phụ: số trên trục, chú thích
  const GRID = "#e7e7e7";     // đường lưới mảnh
  const AXIS = "#c2c2c2";     // đường trục
  const SURFACE = "#ffffff";  // màu nền, dùng làm khe hở giữa các khối và viền quanh chấm
  const ACCENT = "#257de0";   // màu cho biểu đồ chỉ có một chuỗi số liệu

  Chart.defaults.font.family = 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif';
  Chart.defaults.font.size = 12;
  Chart.defaults.color = INK_2;
  Chart.defaults.borderColor = GRID;
  Chart.defaults.maintainAspectRatio = false;  // chiều cao do khung .chart-box quyết định
  Chart.defaults.animation = false;
  Chart.defaults.plugins.tooltip.backgroundColor = INK;

  function canvas(id) {
    return document.getElementById(id);
  }

  // Trục giá trị (trục y): lưới mảnh, không vẽ đường trục.
  function valueAxis(title) {
    return {
      beginAtZero: true,
      grid: { color: GRID },
      border: { display: false },
      ticks: { color: INK_2 },
      title: { display: Boolean(title), text: title || "", color: INK_2 },
    };
  }

  // Trục danh mục (trục x): không lưới dọc, có đường trục, tự bỏ bớt nhãn khi chật.
  function categoryAxis() {
    return {
      grid: { display: false },
      border: { color: AXIS },
      ticks: { color: INK_2, maxRotation: 0, autoSkip: true, autoSkipPadding: 16 },
    };
  }

  // Trục thời gian (trục x) không cần thư viện ngày tháng: giá trị là mili-giây, nhãn đổi lại thành ngày.
  function timeAxis() {
    return {
      type: "linear",
      grid: { display: false },
      border: { color: AXIS },
      ticks: {
        color: INK_2,
        maxRotation: 0,
        maxTicksLimit: 6,
        callback: function (value) {
          return new Date(value).toLocaleDateString("en", { month: "short", year: "numeric", timeZone: "UTC" });
        },
      },
    };
  }

  function isoDate(ms) {
    return new Date(ms).toISOString().slice(0, 10);
  }

  // Cột chồng: nhiều nhóm, mỗi nhóm một màu cố định; có chú thích và tooltip liệt kê mọi nhóm của cột.
  function stackedBar(id, chart, yTitle) {
    return new Chart(canvas(id), {
      type: "bar",
      data: {
        labels: chart.labels,
        datasets: chart.datasets.map(function (ds) {
          return {
            label: ds.label,
            data: ds.data,
            backgroundColor: ds.color,
            borderColor: SURFACE,
            borderWidth: { top: 2, right: 0, bottom: 0, left: 0 },  // khe 2px màu nền giữa các khối
            borderRadius: 4,
            maxBarThickness: 24,
          };
        }),
      },
      options: {
        interaction: { mode: "index", intersect: false },
        scales: {
          x: Object.assign(categoryAxis(), { stacked: true }),
          y: Object.assign(valueAxis(yTitle), { stacked: true }),
        },
        plugins: {
          legend: { position: "top", align: "start", labels: { boxWidth: 12, boxHeight: 12, color: INK_2 } },
          tooltip: {
            filter: function (item) { return item.parsed.y > 0; },
          },
        },
      },
    });
  }

  // Cột đơn: một chuỗi số liệu nên không cần chú thích (tiêu đề đã nói đang vẽ gì).
  function bar(id, chart, yTitle) {
    return new Chart(canvas(id), {
      type: "bar",
      data: {
        labels: chart.labels,
        datasets: [{
          label: chart.label,
          data: chart.data,
          backgroundColor: ACCENT,
          borderRadius: 4,
          maxBarThickness: 24,
        }],
      },
      options: {
        scales: { x: categoryAxis(), y: valueAxis(yTitle) },
        plugins: { legend: { display: false } },
      },
    });
  }

  // Đường theo thời gian: points = [{x: "YYYY-MM-DD", y: số}]. Khoảng cách trên trục x đúng theo ngày.
  function timeLine(id, chart, yTitle) {
    const data = chart.points.map(function (p) { return { x: Date.parse(p.x), y: p.y }; });
    const last = data.length - 1;
    return new Chart(canvas(id), {
      type: "line",
      data: {
        datasets: [{
          label: chart.label,
          data: data,
          borderColor: ACCENT,
          backgroundColor: ACCENT,
          borderWidth: 2,
          // Ít điểm thì vẽ chấm mọi điểm; nhiều điểm thì chỉ chấm điểm cuối
          pointRadius: function (ctx) { return ctx.dataIndex === last || data.length <= 20 ? 4 : 0; },
          pointHoverRadius: 6,
          pointBorderColor: SURFACE,
          pointBorderWidth: 2,
        }],
      },
      options: {
        interaction: { mode: "nearest", axis: "x", intersect: false },
        scales: {
          x: timeAxis(),
          y: Object.assign(valueAxis(yTitle), { beginAtZero: Boolean(chart.beginAtZero) }),
        },
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              title: function (items) { return isoDate(items[0].parsed.x); },
              label: function (item) { return item.parsed.y + " " + (chart.unit || ""); },
            },
          },
        },
      },
    });
  }

  window.CaliCharts = { stackedBar: stackedBar, bar: bar, timeLine: timeLine };
})();
