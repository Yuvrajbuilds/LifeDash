/**
 * charts.js — Life Dashboard
 * Renders the bar chart (monthly expenses) and pie chart (by category)
 * using Chart.js v4. Data is injected by Jinja via the CHART_DATA global.
 */

(function () {
  'use strict';

  // ── Detect dark mode ──────────────────────────────────────────────────────
  const isDark = () => document.documentElement.getAttribute('data-theme') === 'dark';

  // ── Shared colour palette (for pie chart slices) ──────────────────────────
  const PALETTE = [
    '#4f6ef7', '#10b981', '#f59e0b', '#ef4444',
    '#8b5cf6', '#06b6d4', '#ec4899', '#84cc16', '#f97316'
  ];

  // ── Resolve CSS variable colours ──────────────────────────────────────────
  function cssVar(name) {
    return getComputedStyle(document.documentElement)
      .getPropertyValue(name).trim();
  }

  // ── Bar chart — monthly spend ─────────────────────────────────────────────
  const barCtx = document.getElementById('barChart');
  if (barCtx && typeof CHART_DATA !== 'undefined') {
    new Chart(barCtx, {
      type: 'bar',
      data: {
        labels: CHART_DATA.monthly.labels,
        datasets: [{
          label: 'Total Spent (₹)',
          data:  CHART_DATA.monthly.amounts,
          backgroundColor: CHART_DATA.monthly.amounts.map((_, i) =>
            i === CHART_DATA.monthly.amounts.length - 1
              ? '#4f6ef7'          // current month highlighted
              : 'rgba(79,110,247,.35)'
          ),
          borderColor:     '#4f6ef7',
          borderWidth:     2,
          borderRadius:    8,
          borderSkipped:   false,
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: true,
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label: ctx => ` ₹${ctx.parsed.y.toLocaleString('en-IN', { maximumFractionDigits: 0 })}`
            }
          }
        },
        scales: {
          x: {
            grid: { display: false },
            ticks: { color: isDark() ? '#8892b0' : '#5a607a', font: { family: 'DM Sans', size: 12 } },
            border: { display: false },
          },
          y: {
            grid: { color: isDark() ? 'rgba(255,255,255,.05)' : 'rgba(0,0,0,.05)' },
            ticks: {
              color: isDark() ? '#8892b0' : '#5a607a',
              font: { family: 'DM Sans', size: 12 },
              callback: v => '₹' + v.toLocaleString('en-IN', { maximumFractionDigits: 0 })
            },
            border: { display: false },
          }
        }
      }
    });
  }

  // ── Pie chart — category breakdown ───────────────────────────────────────
  const pieCtx = document.getElementById('pieChart');
  if (pieCtx && typeof CHART_DATA !== 'undefined' && CHART_DATA.categories.labels.length > 0) {
    new Chart(pieCtx, {
      type: 'doughnut',
      data: {
        labels: CHART_DATA.categories.labels,
        datasets: [{
          data:            CHART_DATA.categories.amounts,
          backgroundColor: PALETTE.slice(0, CHART_DATA.categories.labels.length),
          borderColor:     isDark() ? '#181b2e' : '#ffffff',
          borderWidth:     3,
          hoverOffset:     6,
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: true,
        cutout: '62%',
        plugins: {
          legend: {
            position: 'bottom',
            labels: {
              color:    isDark() ? '#c8cde0' : '#5a607a',
              font:     { family: 'DM Sans', size: 12 },
              padding:  12,
              boxWidth: 12,
              boxHeight:12,
              usePointStyle: true,
              pointStyle: 'circle',
            }
          },
          tooltip: {
            callbacks: {
              label: ctx => {
                const val   = ctx.parsed;
                const total = ctx.dataset.data.reduce((a, b) => a + b, 0);
                const pct   = ((val / total) * 100).toFixed(1);
                return ` ₹${val.toLocaleString('en-IN', { maximumFractionDigits: 0 })} (${pct}%)`;
              }
            }
          }
        }
      }
    });
  }

})();
