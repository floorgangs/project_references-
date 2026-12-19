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
  const DAY = 24 * 60 * 60 * 1000;  // một ngày tính bằng mili giây (trục thời gian dùng đơn vị này)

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
  // Vạch chia ở ngày 1 của tháng, cách đều 1/2/3/4/6/12 tháng sao cho có khoảng 6 vạch
  function monthTicks(min, max) {
    const months = (max - min) / (30.44 * DAY);
    const step = [1, 2, 3, 4, 6, 12].find(function (s) { return months / s <= 6; }) || 12;
    const first = new Date(min);
    let month = first.getUTCMonth() + (first.getUTCDate() === 1 ? 0 : 1);
    while (month % step !== 0) month++;              // vd. step 3 → Jan, Apr, Jul, Oct
    const ticks = [];
    for (let t = Date.UTC(first.getUTCFullYear(), month, 1); t <= max;
         month += step, t = Date.UTC(first.getUTCFullYear(), month, 1)) {
      ticks.push({ value: t });
    }
    return ticks;
  }

  // Trục thời gian: trục số (mili giây) vừa khít khoảng dữ liệu, không có nửa năm trống ở hai đầu
  function timeAxis(xs) {
    let min = Math.min.apply(null, xs);
    let max = Math.max.apply(null, xs);
    const pad = Math.max((max - min) * 0.02, 2 * DAY);  // chừa chỗ để chấm ở mép không bị cắt
    min -= pad;
    max += pad;
    const short = max - min < 62 * DAY;                 // khoảng ngắn: nhãn ghi cả ngày
    return {
      type: "linear",
      min: min,
      max: max,
      grid: { display: false },
      border: { color: AXIS },
      afterBuildTicks: function (scale) {
        const ticks = monthTicks(min, max);
        if (!short && ticks.length >= 2) scale.ticks = ticks;
      },
      ticks: {
        color: INK_2,
        maxRotation: 0,
        maxTicksLimit: 6,
        callback: function (value) {
          return new Date(value).toLocaleDateString("en", short
            ? { month: "short", day: "numeric", timeZone: "UTC" }
            : { month: "short", year: "numeric", timeZone: "UTC" });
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
          x: timeAxis(data.map(function (p) { return p.x; })),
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

  // Radar: mức đạt được ở từng bài test. Giá trị 1–5 = vị trí của mức trong chart.levels
  // (1 = Below average ở vòng trong cùng, 5 = Elite ở vòng ngoài cùng); null = chưa có mức, bỏ qua.
  function radar(id, chart) {
    return new Chart(canvas(id), {
      type: "radar",
      data: {
        labels: chart.labels,
        datasets: [{
          label: "Level",
          data: chart.values,
          borderColor: ACCENT,
          backgroundColor: "rgba(37, 125, 224, 0.15)",
          borderWidth: 2,
          pointRadius: 4,
          pointHoverRadius: 6,
          pointBackgroundColor: ACCENT,
          pointBorderColor: SURFACE,
          pointBorderWidth: 2,
          spanGaps: true,
        }],
      },
      options: {
        scales: {
          r: {
            min: 0,
            max: chart.levels.length,
            grid: { color: GRID },
            angleLines: { color: GRID },
            pointLabels: { color: INK, font: { size: 12 } },
            // Nhãn vòng (tên mức) bị chấm dữ liệu ở trục đầu tiên che mất, nên ẩn đi;
            // template có chú giải tên các vòng ngay dưới biểu đồ.
            ticks: { stepSize: 1, display: false },
          },
        },
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              title: function (items) { return [].concat(chart.labels[items[0].dataIndex]).join(" "); },
              label: function (item) { return chart.details[item.dataIndex]; },
            },
          },
        },
      },
    });
  }

  window.CaliCharts = { stackedBar: stackedBar, bar: bar, timeLine: timeLine, radar: radar };
})();
