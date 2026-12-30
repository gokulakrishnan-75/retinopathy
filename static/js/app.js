/* ==========================================================================
   Retina AI Screening — Core Frontend Utilities (app.js)
   Handles theme persistence, sidebar toggle, modals, toasts, table filtering,
   and shared clinical constants aligned with config.py.
   ========================================================================== */

(function (window) {
  'use strict';

  const RETINA_CONFIG = {
    appName: 'Retina AI Screening',
    classNames: ['No DR', 'Mild DR', 'Moderate DR', 'Severe DR', 'Proliferative DR'],
    classColors: ['#10B981', '#0EA5E9', '#F59E0B', '#F97316', '#EF4444'],
    classAdvice: [
      'No diabetic retinopathy signs detected. Routine annual retinal screening recommended.',
      'Isolated microaneurysms possible. Monitor glycemic control and repeat screening in 12 months.',
      'Microaneurysms / exudates detected. Refer for dilated ophthalmic exam within 3–6 months.',
      'Extensive retinal hemorrhages detected. Urgent ophthalmology referral within 2–4 weeks.',
      'High-risk neovascular findings detected. Immediate ophthalmology referral required.'
    ],
    thresholds: { high: 0.90, medium: 0.70 },
    disclaimer: 'AI-assisted screening only. Final clinical decisions must be made by a qualified healthcare professional.'
  };

  /* Theme Management */
  const THEME_KEY = 'retina_ai_theme';

  function getPreferredTheme() {
    const saved = localStorage.getItem(THEME_KEY);
    if (saved === 'light' || saved === 'dark') return saved;
    return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem(THEME_KEY, theme);
    document.querySelectorAll('[data-theme-icon="sun"]').forEach(el => {
      el.classList.toggle('hidden', theme !== 'dark');
    });
    document.querySelectorAll('[data-theme-icon="moon"]').forEach(el => {
      el.classList.toggle('hidden', theme === 'dark');
    });
    const darkToggle = document.getElementById('settingDarkMode');
    if (darkToggle) darkToggle.checked = theme === 'dark';
    window.dispatchEvent(new CustomEvent('retina:themechange', { detail: { theme } }));
  }

  function toggleTheme() {
    const current = document.documentElement.getAttribute('data-theme') || 'light';
    applyTheme(current === 'dark' ? 'light' : 'dark');
  }

  /* Toast Notifications */
  function ensureToastContainer() {
    let container = document.getElementById('toastContainer');
    if (!container) {
      container = document.createElement('div');
      container.id = 'toastContainer';
      container.className = 'toast-container';
      document.body.appendChild(container);
    }
    return container;
  }

  function showToast(message, type = 'info', duration = 3600) {
    const container = ensureToastContainer();
    const icons = {
      success: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#10B981" stroke-width="2.2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>',
      warning: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#F59E0B" stroke-width="2.2"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>',
      error: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#EF4444" stroke-width="2.2"><circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/></svg>',
      info: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#0D9488" stroke-width="2.2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>'
    };
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `${icons[type] || icons.info}<div>${message}</div>`;
    container.appendChild(toast);
    setTimeout(() => {
      toast.style.opacity = '0';
      toast.style.transform = 'translateY(8px)';
      toast.style.transition = 'all 220ms ease';
      setTimeout(() => toast.remove(), 240);
    }, duration);
  }

  /* Modals */
  function openModal(id) {
    const el = document.getElementById(id);
    if (el) el.classList.add('open');
  }

  function closeModal(id) {
    const el = typeof id === 'string' ? document.getElementById(id) : id;
    if (el) el.classList.remove('open');
  }

  /* Sidebar Mobile Drawer */
  function toggleSidebar(forceOpen) {
    const sidebar = document.getElementById('sidebar');
    const backdrop = document.getElementById('sidebarBackdrop');
    if (!sidebar) return;
    const isOpen = typeof forceOpen === 'boolean' ? forceOpen : !sidebar.classList.contains('open');
    sidebar.classList.toggle('open', isOpen);
    if (backdrop) backdrop.classList.toggle('open', isOpen);
  }

  /* Confidence Tier Helper */
  function getReliabilityTier(confidence) {
    if (confidence >= RETINA_CONFIG.thresholds.high) return { label: 'High Reliability', key: 'high', cls: 'badge-high' };
    if (confidence >= RETINA_CONFIG.thresholds.medium) return { label: 'Moderate Reliability', key: 'medium', cls: 'badge-medium' };
    return { label: 'Low Reliability · Verify', key: 'low', cls: 'badge-low' };
  }

  /* CSV Export Helper */
  function exportTableToCSV(tableSelector, filename = 'retina-screening-export.csv') {
    const table = document.querySelector(tableSelector);
    if (!table) return showToast('No table data found to export.', 'warning');
    const rows = Array.from(table.querySelectorAll('tr'));
    const csv = rows.map(row => {
      const cells = Array.from(row.querySelectorAll('th, td'));
      return cells
        .slice(0, -1)
        .map(cell => `"${cell.innerText.replace(/\s+/g, ' ').trim().replace(/"/g, '""')}"`)
        .join(',');
    }).join('\n');
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
    showToast(`Exported ${filename}`, 'success');
  }

  /* Simple declarative table search/filter */
  function bindTableFilters() {
    document.querySelectorAll('[data-table-search]').forEach(input => {
      const targetId = input.getAttribute('data-table-search');
      const table = document.getElementById(targetId);
      if (!table) return;
      input.addEventListener('input', () => {
        const query = input.value.trim().toLowerCase();
        const rows = table.querySelectorAll('tbody tr');
        let visible = 0;
        rows.forEach(row => {
          const match = !query || row.innerText.toLowerCase().includes(query);
          row.classList.toggle('hidden', !match);
          if (match) visible++;
        });
        const counter = document.querySelector(`[data-table-count="${targetId}"]`);
        if (counter) counter.textContent = visible;
      });
    });
  }

  /* Settings Tabs */
  function bindSettingsTabs() {
    document.querySelectorAll('[data-settings-tab]').forEach(btn => {
      btn.addEventListener('click', () => {
        const target = btn.getAttribute('data-settings-tab');
        document.querySelectorAll('[data-settings-tab]').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        document.querySelectorAll('[data-settings-panel]').forEach(panel => {
          panel.classList.toggle('hidden', panel.getAttribute('data-settings-panel') !== target);
        });
      });
    });
  }

  /* Init */
  document.addEventListener('DOMContentLoaded', () => {
    applyTheme(getPreferredTheme());

    document.querySelectorAll('[data-action="toggle-theme"]').forEach(btn => {
      btn.addEventListener('click', toggleTheme);
    });
    document.querySelectorAll('[data-action="toggle-sidebar"]').forEach(btn => {
      btn.addEventListener('click', () => toggleSidebar());
    });
    document.querySelectorAll('[data-close-modal]').forEach(btn => {
      btn.addEventListener('click', () => {
        const backdrop = btn.closest('.modal-backdrop');
        if (backdrop) closeModal(backdrop);
      });
    });
    document.querySelectorAll('.modal-backdrop').forEach(backdrop => {
      backdrop.addEventListener('click', e => {
        if (e.target === backdrop) closeModal(backdrop);
      });
    });
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape') {
        document.querySelectorAll('.modal-backdrop.open').forEach(m => m.classList.remove('open'));
        toggleSidebar(false);
      }
    });

    const backdrop = document.getElementById('sidebarBackdrop');
    if (backdrop) backdrop.addEventListener('click', () => toggleSidebar(false));

    bindTableFilters();
    bindSettingsTabs();
  });

  window.RetinaApp = {
    config: RETINA_CONFIG,
    applyTheme,
    toggleTheme,
    showToast,
    openModal,
    closeModal,
    toggleSidebar,
    getReliabilityTier,
    exportTableToCSV
  };
})(window);
