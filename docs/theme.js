(() => {
  const STORAGE_KEY = 'color-scheme';
  const meta = document.querySelector('meta[name="color-scheme"]');
  const toggleBtn = document.getElementById('theme-toggle');
  const darkMedia = window.matchMedia('(prefers-color-scheme: dark)');

  function getStoredScheme() {
    try {
      const value = localStorage.getItem(STORAGE_KEY);
      return value === 'light' || value === 'dark' ? value : null;
    } catch (_) {
      return null;
    }
  }

  function applyScheme(scheme) {
    if (!meta) return;
    meta.content = scheme === 'light' || scheme === 'dark' ? scheme : 'light dark';
  }

  if (toggleBtn && meta) {
    toggleBtn.addEventListener('click', () => {
      const systemScheme = darkMedia.matches ? 'dark' : 'light';
      const currentScheme = getStoredScheme() ?? systemScheme;
      const targetScheme = currentScheme === 'dark' ? 'light' : 'dark';

      if (targetScheme === systemScheme) {
        try {
          localStorage.removeItem(STORAGE_KEY);
        } catch (_) {}
        applyScheme(null);
      } else {
        try {
          localStorage.setItem(STORAGE_KEY, targetScheme);
        } catch (_) {}
        applyScheme(targetScheme);
      }
    });

    window.addEventListener('storage', (event) => {
      if (event.key === STORAGE_KEY) {
        applyScheme(event.newValue);
      }
    });
  }

  // Copy-to-clipboard for code blocks
  document.querySelectorAll('[data-copy-code]').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const block = btn.closest('.code-block');
      const code = block ? block.querySelector('pre code') : null;
      if (!code) return;

      const original = btn.textContent;
      try {
        await navigator.clipboard.writeText(code.textContent || '');
        btn.textContent = 'Copied';
      } catch (_) {
        btn.textContent = 'Failed';
      }
      window.setTimeout(() => {
        btn.textContent = original;
      }, 1600);
    });
  });

  // Catalog live search
  const searchInput = document.getElementById('guide-search');
  const sections = [...document.querySelectorAll('[data-category-section]')];
  const emptyState = document.getElementById('catalog-empty');

  if (sections.length > 0 && searchInput) {
    function updateCatalog() {
      const query = searchInput.value.trim().toLowerCase();
      let visibleTotal = 0;

      sections.forEach((section) => {
        const rows = [...section.querySelectorAll('.guide-row')];
        let visibleInSection = 0;

        rows.forEach((row) => {
          const haystack = (row.dataset.search || '').toLowerCase();
          const show = !query || haystack.includes(query);
          row.hidden = !show;
          if (show) visibleInSection += 1;
        });

        section.hidden = visibleInSection === 0;
        visibleTotal += visibleInSection;
      });

      if (emptyState) {
        emptyState.hidden = visibleTotal > 0;
      }
    }

    searchInput.addEventListener('input', updateCatalog);
  }
})();
