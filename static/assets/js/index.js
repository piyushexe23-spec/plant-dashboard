$(function () {
  "use strict";

  // --- CHART 1: Area moisture chart ---
  const dataElement = document.getElementById('moisture-data');
  const chartData = JSON.parse(dataElement.textContent);

  let avg = chartData.today_avg || 0;
  let hours = chartData.hours || [];
  let values = chartData.values || [];

  let color = "#02c27a";
  if (avg < 30) color = "#ff4d4f";
  else if (avg > 80) color = "#ffa500";

  let seriesData = hours.map((hour, i) => ({ x: hour + ":00", y: values[i] }));

  new ApexCharts(document.querySelector("#chart1"), {
    series: [{ name: "Moisture %", data: seriesData }],
    chart: { height: 105, type: 'area', sparkline: { enabled: true } },
    stroke: { width: 3, curve: 'smooth' },
    fill: { type: 'gradient', gradient: { shade: 'light', gradientToColors: [color], opacityFrom: 0.7, opacityTo: 0.1 } },
    colors: [color],
    yaxis: { min: 0, max: 100 },
    tooltip: { theme: "dark", y: { formatter: val => val + "%" }, x: { show: true } }
  }).render();


  // --- CHART 2: Plant health radial ---
  new ApexCharts(document.querySelector("#chart2"), {
    series: [healthScore],
    chart: { height: 230, type: 'radialBar', toolbar: { show: false } },
    plotOptions: {
      radialBar: {
        startAngle: -110, endAngle: 110,
        hollow: { margin: 0, size: '80%', background: 'transparent' },
        track: { background: 'rgba(0, 0, 0, 0.1)', strokeWidth: '67%' },
        dataLabels: {
          show: true, name: { show: false },
          value: { offsetY: 10, color: '#fff', fontSize: '24px', show: true, formatter: val => val + "%" }
        }
      }
    },
    fill: {
      type: 'gradient',
      gradient: { shade: 'dark', type: 'horizontal', shadeIntensity: 0.5, gradientToColors: ['#00c853'], inverseColors: true, opacityFrom: 1, opacityTo: 1, stops: [0, 100] }
    },
    colors: ["#fc185a"],
    stroke: { lineCap: 'round' },
    labels: ['Plant Health'],
  }).render();


  // --- CHART 3: 24H moisture bar ---
  const labels = todayHours.map(h => `${String(h).padStart(2, '0')}:00`);
  document.querySelector("#chart3").innerHTML = "";
  new ApexCharts(document.querySelector("#chart3"), {
    series: [{ name: "Avg Moisture %", data: todayValues }],
    chart: { type: 'bar', height: 150, sparkline: { enabled: true }, toolbar: { show: false } },
    plotOptions: { bar: { columnWidth: '35%', borderRadius: 6, borderRadiusApplication: 'end' } },
    fill: { type: 'gradient', gradient: { type: 'vertical', shadeIntensity: 0, gradientToColors: ['#ff7a18'], opacityFrom: 1, opacityTo: 1, stops: [0, 100] } },
    colors: ['#ff0066'],
    dataLabels: { enabled: false },
    tooltip: { enabled: true, y: { formatter: val => val + "%" }, x: { formatter: (_, { dataPointIndex }) => labels[dataPointIndex] } },
    grid: { show: false },
    xaxis: { labels: { show: false } },
    yaxis: { show: false }
  }).render();


  // --- CHART 4: Daily Average Moisture Bar ---
  const chart4El = document.getElementById('chart4-data');
  const chart4Data = JSON.parse(chart4El.textContent);

  new ApexCharts(document.querySelector("#chart4"), {
    series: [{
      name: "Avg Moisture %",
      data: chart4Data.values
    }],
    chart: {
      foreColor: "#9ba7b2",
      height: 260,
      type: 'bar',
      toolbar: { show: false },
      zoom: { enabled: false }
    },
    plotOptions: {
      bar: {
        horizontal: false,
        borderRadius: 6,
        columnWidth: '50%',
        distributed: true,       // ← allows per-bar color
      }
    },
    colors: chart4Data.colors,   // ← color-coded per bar
    dataLabels: {
      enabled: true,
      formatter: val => val + "%",
      style: { fontSize: '11px', colors: ['#fff'] }
    },
    legend: { show: false },
    grid: { show: false },
    stroke: {
      width: 2,
      colors: ['transparent']
    },
    xaxis: {
      categories: chart4Data.dates,
      labels: {
        style: { fontSize: '11px' }
      }
    },
    yaxis: {
      min: 0,
      max: 100,
      labels: {
        formatter: val => val + "%"
      }
    },
    tooltip: {
      theme: "dark",
      y: { formatter: val => val + "%" }
    }
  }).render();

});


// chart 4

// async function loadChart4Data() {
//   const response = await fetch("/static/data.csv");
//   const text = await response.text();

//   const rows = text.trim().split("\n");
//   rows.shift(); // remove header

//   // Map both columns: Dust (Index 0) and Accel_Z (Index 3)
//   let dustValues = rows.map(r => parseFloat(r.split(",")[0]));
//   let vibrationValues = rows.map(r => Math.abs(parseFloat(r.split(",")[3])) / 1000); // Normalized for chart

//   // 🔥 Reduce data to 9 points to match the 'Jan' to 'Sep' categories
//   let step = Math.floor(rows.length / 9);
//   let reducedDust = [];
//   let reducedVibration = [];

//   for (let i = 0; i < rows.length; i += step) {
//     reducedDust.push(dustValues[i]);
//     reducedVibration.push(reducedVibration.length === 0 ? vibrationValues[i] : vibrationValues[i].toFixed(1));
//     if (reducedDust.length === 9) break;
//   }

//   drawChart4(reducedDust, reducedVibration);
// }

// function drawChart4(dustData, vibData) {
//   var options = {
//     series: [{
//       name: "Vibration",
//       data: vibData
//     },
//     {
//       name: "Dust Value",
//       data: dustData
//     }],
//     chart: {
//       foreColor: "#9ba7b2",
//       height: 260,
//       type: 'bar',
//       toolbar: { show: false },
//       zoom: { enabled: false }
//     },
//     dataLabels: { enabled: false },
//     stroke: {
//       width: 4,
//       colors: ['transparent']
//     },
//     fill: {
//       type: 'solid', // Simplified for reliability
//       opacity: [1, 0.35]
//     },
//     colors: ['#0d6efd', "#0d6efd"], // Blue and Light Blue
//     plotOptions: {
//       bar: {
//         horizontal: false,
//         borderRadius: 4,
//         columnWidth: '55%',
//       }
//     },
//     grid: {
//       show: false
//     },
//     tooltip: {
//       theme: "dark",
//     },
//     xaxis: {
//       categories: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep'],
//     }
//   };

//   var chart = new ApexCharts(document.querySelector("#chart4"), options);
//   chart.render();
// }

// // Initialize the chart load
// loadChart4Data();





// chart 5

// var options = {
//   series: [{
//     name: "Net Sales",
//     data: [4, 10, 25, 12, 25, 18, 40, 22, 7]
//   }],
//   chart: {
//     //width:150,
//     height: 115,
//     type: 'area',
//     sparkline: {
//       enabled: !0
//     },
//     zoom: {
//       enabled: false
//     }
//   },
//   dataLabels: {
//     enabled: false
//   },
//   stroke: {
//     width: 1.7,
//     curve: 'smooth'
//   },
//   fill: {
//     type: 'gradient',
//     gradient: {
//       shade: 'dark',
//       gradientToColors: ['#6610f2'],
//       shadeIntensity: 1,
//       type: 'vertical',
//       opacityFrom: 0.5,
//       opacityTo: 0.0,
//       //stops: [0, 100, 100, 100]
//     },
//   },

//   colors: ["#6610f2"],
//   tooltip: {
//     theme: "dark",
//     fixed: {
//       enabled: !1
//     },
//     x: {
//       show: !1
//     },
//     y: {
//       title: {
//         formatter: function (e) {
//           return ""
//         }
//       }
//     },
//     marker: {
//       show: !1
//     }
//   },
//   xaxis: {
//     categories: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep'],
//   }
// };

// var chart = new ApexCharts(document.querySelector("#chart5"), options);
// chart.render();





