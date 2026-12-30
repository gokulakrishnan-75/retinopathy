/* ==========================================================================
   Retina AI Screening — Dashboard & Analytics Charts (dashboard.js)
   Uses Chart.js when available, with a crisp zero-dependency SVG fallback
   so every chart renders sharply even on offline / air-gapped clinical PCs.
   ========================================================================== */

(function (window) {
  'use strict';

  const chartInstances = {};

  function getPalette() {
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    return {
      isDark,
      text: isDark ? '#94A3B8' : '#64748B',
      textStrong: isDark ? '#F1F5F9' : '#0F172A',
      grid: isDark ? 'rgba(148, 163, 184, 0.14)' : 'rgba(15, 23, 42, 0.08)',
      surface: isDark ? '#0E1B2B' : '#FFFFFF',
      teal: '#0D9488',
      tealFill: isDark ? 'rgba(20, 184, 166, 0.18)' : 'rgba(13, 148, 136, 0.12)',
      cyan: '#0284C7',
      dr: ['#10B981', '#0EA5E9', '#F59E0B', '#F97316', '#EF4444']
    };
  }

  function destroyChart(id) {
    if (chartInstances[id]) {
      chartInstances[id].destroy();
      delete chartInstances[id];
    }
  }

  /* Lightweight Offline SVG Fallbacks */
  function renderFallbackLine(canvas, labels, series, p) {
    const host = canvas.parentElement;
    if (!host) return;
    const w = 600, h = 230, padL = 42, padR = 16, padT = 18, padB = 34;
    const maxV = Math.max(...series.flatMap(s => s.data), 10) * 1.15;
    const xPos = i => padL + (i / Math.max(labels.length - 1, 1)) * (w - padL - padR);
    const yPos = v => padT + (1 - v / maxV) * (h - padT - padB);

    let grid = '';
    for (let t = 0; t <= 4; t++) {
      const y = padT + (t / 4) * (h - padT - padB);
      const val = Math.round(maxV * (1 - t / 4));
      grid += `<line x1="${padL}" y1="${y}" x2="${w - padR}" y2="${y}" stroke="${p.grid}" stroke-width="1"/>`;
      grid += `<text x="${padL - 8}" y="${y + 4}" font-size="11" fill="${p.text}" text-anchor="end">${val}</text>`;
    }

    const xLabels = labels.map((l, i) => (
      `<text x="${xPos(i)}" y="${h - 10}" font-size="11" fill="${p.text}" text-anchor="middle">${l}</text>`
    )).join('');

    const paths = series.map(s => {
      const pts = s.data.map((v, i) => `${xPos(i)},${yPos(v)}`).join(' ');
      const areaPts = `${padL},${h - padB} ${pts} ${xPos(s.data.length - 1)},${h - padB}`;
      const dots = s.data.map((v, i) => (
        `<circle cx="${xPos(i)}" cy="${yPos(v)}" r="3.5" fill="${s.color}" stroke="${p.surface}" stroke-width="2"><title>${s.label} (${labels[i]}): ${v}</title></circle>`
      )).join('');
      return `
        ${s.fill ? `<polygon points="${areaPts}" fill="${s.fill}"/>` : ''}
        <polyline points="${pts}" fill="none" stroke="${s.color}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>
        ${dots}
      `;
    }).join('');

    host.innerHTML = `<svg viewBox="0 0 ${w} ${h}" style="width:100%;height:100%;" preserveAspectRatio="xMidYMid meet">${grid}${xLabels}${paths}</svg>`;
  }

  function renderFallbackDonut(canvas, labels, values, colors, p) {
    const host = canvas.parentElement;
    if (!host) return;
    const total = values.reduce((a, b) => a + b, 0);
    if (total === 0) {
      host.innerHTML = `<div style="display:flex;align-items:center;justify-content:center;height:100%;font-size:13px;color:${p.text};">No screening data yet</div>`;
      return;
    }
    const r = 74, cx = 105, cy = 105, circ = 2 * Math.PI * r;
    let offset = 0;
    const slices = values.map((v, i) => {
      const len = (v / total) * circ;
      const seg = `<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${colors[i]}" stroke-width="24" stroke-dasharray="${len} ${circ - len}" stroke-dashoffset="${-offset}" transform="rotate(-90 ${cx} ${cy})"><title>${labels[i]}: ${v} (${Math.round((v / total) * 100)}%)</title></circle>`;
      offset += len;
      return seg;
    }).join('');

    const legend = labels.map((l, i) => `
      <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;font-size:12px;color:${p.text};">
        <span style="display:flex;align-items:center;gap:7px;">
          <span style="width:9px;height:9px;border-radius:3px;background:${colors[i]};display:inline-block;"></span>
          ${l}
        </span>
        <strong style="color:${p.textStrong};font-family:var(--font-mono);">${values[i]}</strong>
      </div>
    `).join('');

    host.innerHTML = `
      <div style="display:flex;align-items:center;justify-content:center;gap:22px;height:100%;flex-wrap:wrap;">
        <svg viewBox="0 0 210 210" style="width:185px;height:185px;flex-shrink:0;">
          ${slices}
          <text x="${cx}" y="${cy - 4}" text-anchor="middle" font-size="24" font-weight="800" fill="${p.textStrong}">${total}</text>
          <text x="${cx}" y="${cy + 16}" text-anchor="middle" font-size="11" fill="${p.text}">Screenings</text>
        </svg>
        <div style="display:flex;flex-direction:column;gap:8px;min-width:140px;">${legend}</div>
      </div>
    `;
  }

  function renderFallbackBar(canvas, labels, values, colors, p) {
    const host = canvas.parentElement;
    if (!host) return;
    const w = 520, h = 220, padL = 40, padR = 14, padT = 18, padB = 34;
    const maxV = Math.max(...values, 1) * 1.18;
    const slot = (w - padL - padR) / labels.length;
    const bw = slot * 0.56;

    let grid = '';
    for (let t = 0; t <= 4; t++) {
      const y = padT + (t / 4) * (h - padT - padB);
      const val = Math.round(maxV * (1 - t / 4));
      grid += `<line x1="${padL}" y1="${y}" x2="${w - padR}" y2="${y}" stroke="${p.grid}"/>`;
      grid += `<text x="${padL - 6}" y="${y + 4}" font-size="11" fill="${p.text}" text-anchor="end">${val}</text>`;
    }

    const bars = values.map((v, i) => {
      const bh = (v / maxV) * (h - padT - padB);
      const x = padL + i * slot + (slot - bw) / 2;
      const y = h - padB - bh;
      const fill = Array.isArray(colors) ? colors[i % colors.length] : colors;
      return `
        <rect x="${x}" y="${y}" width="${bw}" height="${bh}" rx="6" fill="${fill}"><title>${labels[i]}: ${v}</title></rect>
        <text x="${x + bw / 2}" y="${h - 10}" font-size="11" fill="${p.text}" text-anchor="middle">${labels[i]}</text>
        <text x="${x + bw / 2}" y="${y - 6}" font-size="11" font-weight="700" fill="${p.textStrong}" text-anchor="middle">${v}</text>
      `;
    }).join('');

    host.innerHTML = `<svg viewBox="0 0 ${w} ${h}" style="width:100%;height:100%;">${grid}${bars}</svg>`;
  }

  /* Public Renderers */
  function renderScreeningVolumeChart(id = 'chartVolume', data) {
    const canvas = document.getElementById(id);
    if (!canvas) return;
    const p = getPalette();
    const labels = (data && data.labels) || ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
    const total = (data && data.total) || [24, 31, 29, 38, 42, 19, 14];
    const referable = (data && data.referable) || [6, 9, 7, 11, 13, 5, 4];

    if (!window.Chart) {
      renderFallbackLine(canvas, labels, [
        { label: 'Total Screenings', data: total, color: p.teal, fill: p.tealFill },
        { label: 'Referable DR', data: referable, color: '#F97316', fill: '' }
      ], p);
      return;
    }

    destroyChart(id);
    chartInstances[id] = new Chart(canvas, {
      type: 'line',
      data: {
        labels,
        datasets: [
          {
            label: 'Total Screenings',
            data: total,
            borderColor: p.teal,
            backgroundColor: p.tealFill,
            borderWidth: 2.5,
            fill: true,
            tension: 0.36,
            pointRadius: 3.5,
            pointHoverRadius: 5.5
          },
          {
            label: 'Referable DR (≥ Mod)',
            data: referable,
            borderColor: '#F97316',
            backgroundColor: 'transparent',
            borderWidth: 2,
            borderDash: [5, 4],
            tension: 0.36,
            pointRadius: 3
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { mode: 'index', intersect: false },
        plugins: {
          legend: { position: 'top', align: 'end', labels: { color: p.text, boxWidth: 10, usePointStyle: true } }
        },
        scales: {
          x: { grid: { display: false }, ticks: { color: p.text } },
          y: { beginAtZero: true, grid: { color: p.grid }, ticks: { color: p.text, precision: 0 } }
        }
      }
    });
  }

  function renderSeverityChart(id = 'chartSeverity', values) {
    const canvas = document.getElementById(id);
    if (!canvas) return;
    const p = getPalette();
    const labels = ['No DR', 'Mild DR', 'Moderate DR', 'Severe DR', 'Proliferative'];
    const vals = values || [112, 42, 28, 11, 6];

    if (!window.Chart) {
      renderFallbackDonut(canvas, labels, vals, p.dr, p);
      return;
    }

    destroyChart(id);
    chartInstances[id] = new Chart(canvas, {
      type: 'doughnut',
      data: {
        labels,
        datasets: [{
          data: vals,
          backgroundColor: p.dr,
          borderWidth: 2,
          borderColor: p.surface,
          hoverOffset: 6
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: '66%',
        plugins: {
          legend: { position: 'right', labels: { color: p.text, boxWidth: 11, padding: 12, font: { size: 12 } } }
        }
      }
    });
  }

  function renderConfidenceChart(id = 'chartConfidence', values) {
    const canvas = document.getElementById(id);
    if (!canvas) return;
    const p = getPalette();
    const labels = ['<60%', '60–69%', '70–79%', '80–89%', '90–95%', '96–100%'];
    const vals = values || [4, 11, 22, 34, 62, 66];
    const colors = ['#EF4444', '#F97316', '#F59E0B', '#0EA5E9', '#14B8A6', '#10B981'];

    if (!window.Chart) {
      renderFallbackBar(canvas, labels, vals, colors, p);
      return;
    }

    destroyChart(id);
    chartInstances[id] = new Chart(canvas, {
      type: 'bar',
      data: {
        labels,
        datasets: [{
          label: 'Predictions',
          data: vals,
          backgroundColor: colors,
          borderRadius: 7,
          barPercentage: 0.68
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          x: { grid: { display: false }, ticks: { color: p.text } },
          y: { beginAtZero: true, grid: { color: p.grid }, ticks: { color: p.text, precision: 0 } }
        }
      }
    });
  }

  function renderAgreementChart(id = 'chartAgreement', values) {
    const canvas = document.getElementById(id);
    if (!canvas) return;
    const p = getPalette();
    const labels = ['No DR', 'Mild', 'Moderate', 'Severe', 'PDR'];
    const vals = values || [98, 89, 91, 94, 96];

    if (!window.Chart) {
      renderFallbackBar(canvas, labels, vals, p.teal, p);
      return;
    }

    destroyChart(id);
    chartInstances[id] = new Chart(canvas, {
      type: 'bar',
      data: {
        labels,
        datasets: [{
          label: 'AI–Clinician Agreement (%)',
          data: vals,
          backgroundColor: p.dr,
          borderRadius: 7,
          barPercentage: 0.58
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          x: { grid: { display: false }, ticks: { color: p.text } },
          y: { beginAtZero: true, max: 100, grid: { color: p.grid }, ticks: { color: p.text, callback: v => `${v}%` } }
        }
      }
    });
  }

  function initAllCharts(customData) {
    renderScreeningVolumeChart('chartVolume', customData && customData.volume);
    renderSeverityChart('chartSeverity', customData && customData.severity);
    renderConfidenceChart('chartConfidence', customData && customData.confidence);
    renderAgreementChart('chartAgreement', customData && customData.agreement);
  }

  window.addEventListener('retina:themechange', () => {
    if (document.getElementById('chartVolume') || document.getElementById('chartSeverity') || document.getElementById('chartConfidence') || document.getElementById('chartAgreement')) {
      initAllCharts(window.RETINA_CHART_DATA);
    }
  });

  window.RetinaDashboard = {
    renderScreeningVolumeChart,
    renderSeverityChart,
    renderConfidenceChart,
    renderAgreementChart,
    initAllCharts
  };
})(window);
