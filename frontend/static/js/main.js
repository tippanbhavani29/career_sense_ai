// CareerSense AI – Main JS

// ─── Chart defaults ─────────────────────────────────────────────────────────
const CS_COLORS = {
  accent: '#4f8ef7',
  accent2: '#7c3aed',
  accent3: '#10b981',
  warn: '#f59e0b',
  danger: '#ef4444',
  surface2: '#181d2a',
  border: '#1e2640',
  text: '#e2e8f0',
  muted: '#64748b',
};

if (window.Chart) {
  Chart.defaults.color = CS_COLORS.muted;
  Chart.defaults.borderColor = CS_COLORS.border;
  Chart.defaults.font.family = "'Space Grotesk', sans-serif";
  Chart.defaults.plugins.legend.labels.boxWidth = 10;
  Chart.defaults.plugins.legend.labels.usePointStyle = true;
}

// ─── Toast helper ────────────────────────────────────────────────────────────
function showToast(msg, type = 'success') {
  const container = document.getElementById('toast-container') || (() => {
    const el = document.createElement('div');
    el.id = 'toast-container';
    el.className = 'position-fixed top-0 end-0 p-3';
    el.style.zIndex = '9999';
    document.body.appendChild(el);
    return el;
  })();
  const toast = document.createElement('div');
  toast.className = `alert alert-${type} alert-dismissible fade show shadow`;
  toast.innerHTML = `${msg}<button type="button" class="btn-close" data-bs-dismiss="alert"></button>`;
  container.appendChild(toast);
  setTimeout(() => toast.remove(), 4000);
}

// ─── API helper ─────────────────────────────────────────────────────────────
async function csApi(method, path, body = null) {
  const opts = {
    method: method.toUpperCase(),
    headers: { 'Content-Type': 'application/json' },
  };
  if (body) opts.body = JSON.stringify(body);
  const resp = await fetch(path, opts);
  const data = await resp.json().catch(() => ({}));
  return { data, ok: resp.ok, status: resp.status };
}

// ─── Chart builders ─────────────────────────────────────────────────────────
function buildLineChart(canvasId, labels, datasets, options = {}) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return null;
  return new Chart(ctx, {
    type: 'line',
    data: { labels, datasets },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: datasets.length > 1 } },
      scales: {
        x: { grid: { color: CS_COLORS.border } },
        y: { grid: { color: CS_COLORS.border }, beginAtZero: true },
      },
      ...options,
    },
  });
}

function buildBarChart(canvasId, labels, data, label = 'Score', color = CS_COLORS.accent) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return null;
  return new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label,
        data,
        backgroundColor: color + '33',
        borderColor: color,
        borderWidth: 2,
        borderRadius: 6,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { color: CS_COLORS.border } },
        y: { grid: { color: CS_COLORS.border }, beginAtZero: true, max: 100 },
      },
    },
  });
}

function buildDoughnutChart(canvasId, labels, data, colors) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return null;
  return new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels,
      datasets: [{
        data,
        backgroundColor: colors || [CS_COLORS.accent, CS_COLORS.accent2, CS_COLORS.accent3, CS_COLORS.warn, CS_COLORS.danger],
        borderWidth: 0,
        hoverOffset: 4,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '70%',
      plugins: { legend: { position: 'bottom' } },
    },
  });
}

function buildRadarChart(canvasId, labels, data) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return null;
  return new Chart(ctx, {
    type: 'radar',
    data: {
      labels,
      datasets: [{
        label: 'Feature Importance',
        data,
        borderColor: CS_COLORS.accent,
        backgroundColor: CS_COLORS.accent + '22',
        pointBackgroundColor: CS_COLORS.accent,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        r: {
          beginAtZero: true,
          grid: { color: CS_COLORS.border },
          angleLines: { color: CS_COLORS.border },
          ticks: { display: false },
        },
      },
    },
  });
}

// ─── Animate numbers ─────────────────────────────────────────────────────────
function animateNumber(el, target, suffix = '') {
  if (!el) return;
  let current = 0;
  const step = target / 40;
  const timer = setInterval(() => {
    current = Math.min(current + step, target);
    el.textContent = Math.round(current) + suffix;
    if (current >= target) clearInterval(timer);
  }, 20);
}

// ─── Init on load ─────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  // Animate all stat numbers
  document.querySelectorAll('[data-animate]').forEach(el => {
    const val = parseFloat(el.dataset.animate);
    const suffix = el.dataset.suffix || '';
    animateNumber(el, val, suffix);
  });
});
