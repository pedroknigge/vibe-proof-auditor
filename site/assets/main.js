(() => {
  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

  /* ---------- clipboard ---------- */

  const copyStatus = $('#copy-status');

  const copyText = async (text) => {
    if (navigator.clipboard && window.isSecureContext) {
      try {
        await navigator.clipboard.writeText(text);
        return;
      } catch {
        // Fall through to the selection-based copy for browsers that deny the API.
      }
    }
    const field = document.createElement('textarea');
    field.value = text;
    field.setAttribute('readonly', '');
    field.style.position = 'fixed';
    field.style.top = '-1000px';
    document.body.appendChild(field);
    field.select();
    document.execCommand('copy');
    field.remove();
  };

  const flashCopied = (button, label, original) => {
    button.classList.add('is-copied');
    if (label) label.textContent = 'Copied';
    clearTimeout(button._copyTimer);
    button._copyTimer = setTimeout(() => {
      button.classList.remove('is-copied');
      if (label) label.textContent = original;
    }, 1800);
  };

  $$('[data-copy]').forEach((button) => {
    const label = $('.copy-label', button);
    const original = label ? label.textContent : '';

    button.addEventListener('click', async () => {
      const value = button.getAttribute('data-copy') || '';
      try {
        await copyText(value);
      } catch {
        if (copyStatus) copyStatus.textContent = 'Copy failed. Select the command and copy it.';
        return;
      }
      flashCopied(button, label, original);
      if (copyStatus) copyStatus.textContent = 'Install command copied to the clipboard.';
    });
  });

  $$('.code-card').forEach((card) => {
    const bar = $('.card-bar', card);
    const code = $('pre code', card);
    if (!bar || !code) return;

    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'copy-btn';
    button.textContent = 'Copy';
    button.setAttribute('aria-label', 'Copy code');

    button.addEventListener('click', async () => {
      try {
        await copyText(code.textContent);
      } catch {
        if (copyStatus) copyStatus.textContent = 'Copy failed. Select the code and copy it.';
        return;
      }
      flashCopied(button, button, 'Copy');
      button.textContent = 'Copied';
      if (copyStatus) copyStatus.textContent = 'Code copied to the clipboard.';
    });

    bar.appendChild(button);
  });

  /* ---------- report panel: cycle Evidence / Why this dunks ---------- */

  const reportPanel = $('.report-panel');
  const reportEvidence = $('#view-evidence');
  const reportDunks = $('#view-dunks');

  if (reportPanel && reportEvidence && reportDunks) {
    const AUTO_SWITCH_MS = 6000;
    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
    let autoTimer = null;
    let userTookOver = false;
    let panelVisible = false;

    const canAutoSwitch = () =>
      panelVisible && !userTookOver && !document.hidden && !reducedMotion.matches;

    const stopAutoSwitch = () => {
      if (autoTimer === null) return;
      window.clearInterval(autoTimer);
      autoTimer = null;
    };

    const startAutoSwitch = () => {
      if (!canAutoSwitch() || autoTimer !== null) return;
      autoTimer = window.setInterval(() => {
        if (!canAutoSwitch()) {
          stopAutoSwitch();
          return;
        }
        if (reportDunks.checked) reportEvidence.checked = true;
        else reportDunks.checked = true;
      }, AUTO_SWITCH_MS);
    };

    const panelObserver = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          panelVisible = entry.isIntersecting;
          if (panelVisible) startAutoSwitch();
          else stopAutoSwitch();
        });
      },
      { threshold: 0.05 },
    );

    panelObserver.observe(reportPanel);

    [reportEvidence, reportDunks].forEach((input) => {
      input.addEventListener('change', () => {
        userTookOver = true;
        stopAutoSwitch();
      });
      input.addEventListener('focus', () => {
        userTookOver = true;
        stopAutoSwitch();
      });
    });

    document.addEventListener('visibilitychange', () => {
      if (document.hidden) stopAutoSwitch();
      else startAutoSwitch();
    });

    reducedMotion.addEventListener('change', () => {
      if (reducedMotion.matches) stopAutoSwitch();
      else startAutoSwitch();
    });
  }

  /* ---------- flow: light the four steps one by one ---------- */

  const flow = $('#flow');

  if (flow) {
    const flowCards = $$('.flow-card', flow);
    const flowArrows = $$('.flow-arrow', flow);
    const flowReduced = window.matchMedia('(prefers-reduced-motion: reduce)');
    const STEP_MS = 1600;
    const LOOP_PAUSE_MS = 1000;
    let flowTimer = null;
    let flowVisible = false;
    let flowStep = 0;

    const paintFlow = (index) => {
      flowCards.forEach((card, i) => card.classList.toggle('is-active', i === index));
      flowArrows.forEach((arrow, i) => arrow.classList.toggle('is-active', i === index));
    };

    const clearFlowTimer = () => {
      if (flowTimer !== null) {
        window.clearTimeout(flowTimer);
        flowTimer = null;
      }
    };

    const stopFlow = () => {
      clearFlowTimer();
      paintFlow(-1);
    };

    const tickFlow = () => {
      if (!flowVisible || document.hidden || flowReduced.matches) {
        stopFlow();
        return;
      }

      if (flowStep < flowCards.length) {
        paintFlow(flowStep);
        flowStep += 1;
        flowTimer = window.setTimeout(tickFlow, STEP_MS);
      } else {
        paintFlow(-1);
        flowStep = 0;
        flowTimer = window.setTimeout(tickFlow, LOOP_PAUSE_MS);
      }
    };

    const startFlow = () => {
      if (flowTimer !== null || !flowVisible || flowReduced.matches) return;
      flowStep = 0;
      tickFlow();
    };

    const flowObserver = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          flowVisible = entry.isIntersecting;
          if (flowVisible) startFlow();
          else stopFlow();
        });
      },
      { threshold: 0.15 },
    );

    flowObserver.observe(flow);

    document.addEventListener('visibilitychange', () => {
      if (document.hidden) stopFlow();
      else startFlow();
    });

    flowReduced.addEventListener('change', () => {
      if (flowReduced.matches) stopFlow();
      else startFlow();
    });
  }

  /* ---------- mobile menu ---------- */

  const menuButton = $('#menu-button');
  const mobileMenu = $('#mobile-menu');

  if (menuButton && mobileMenu) {
    const closeMenu = () => {
      mobileMenu.hidden = true;
      menuButton.setAttribute('aria-expanded', 'false');
      menuButton.setAttribute('aria-label', 'Open menu');
    };

    menuButton.addEventListener('click', () => {
      const open = mobileMenu.hidden;
      mobileMenu.hidden = !open;
      menuButton.setAttribute('aria-expanded', String(open));
      menuButton.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    });

    $$('a', mobileMenu).forEach((link) => link.addEventListener('click', closeMenu));

    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && !mobileMenu.hidden) {
        closeMenu();
        menuButton.focus();
      }
    });
  }

  /* ---------- active nav section ---------- */

  const navLinks = $$('.nav__links a');
  const sections = navLinks
    .map((link) => $(link.getAttribute('href')))
    .filter(Boolean);

  if ('IntersectionObserver' in window && sections.length) {
    const navObserver = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          navLinks.forEach((link) => {
            link.classList.toggle('is-active', link.getAttribute('href') === `#${entry.target.id}`);
          });
        });
      },
      { rootMargin: '-30% 0px -60% 0px', threshold: 0 },
    );

    sections.forEach((section) => navObserver.observe(section));
  }
})();
