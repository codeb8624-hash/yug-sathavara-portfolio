/* Shared behaviour for every page. Page-specific API and form logic stays inline. */
(() => {
  'use strict';

  const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

  const yearEl = document.getElementById('currentYear');
  if (yearEl) yearEl.textContent = String(new Date().getFullYear());

  let toastTimeout;
  function showToast(message) {
    const toast = document.getElementById('toastNotification');
    const toastMessage = document.getElementById('toastMessage');
    if (!toast || !toastMessage) return;
    toastMessage.textContent = message;
    toast.classList.add('is-visible');
    clearTimeout(toastTimeout);
    toastTimeout = window.setTimeout(() => {
      toast.classList.remove('is-visible');
    }, 3600);
  }
  window.showToast = showToast;

  function initMobileMenu() {
    const button = document.getElementById('mobileMenuBtn');
    const drawer = document.getElementById('mobileMenuDrawer');
    if (!button || !drawer) return;

    const iconOpen = document.getElementById('menuIconOpen');
    const iconClose = document.getElementById('menuIconClose');

    function setOpen(open, returnFocus = false) {
      drawer.classList.toggle('hidden', !open);
      iconOpen?.classList.toggle('hidden', open);
      iconClose?.classList.toggle('hidden', !open);
      button.setAttribute('aria-expanded', String(open));
      button.setAttribute('aria-label', open ? 'Close navigation menu' : 'Open navigation menu');
      if (!open && returnFocus) button.focus();
    }

    button.addEventListener('click', () => {
      setOpen(button.getAttribute('aria-expanded') !== 'true');
    });

    drawer.querySelectorAll('a').forEach(link => {
      link.addEventListener('click', () => setOpen(false));
    });

    document.addEventListener('keydown', event => {
      if (event.key === 'Escape' && button.getAttribute('aria-expanded') === 'true') {
        setOpen(false, true);
      }
    });

    document.addEventListener('click', event => {
      if (button.getAttribute('aria-expanded') === 'true' && !event.target.closest('header')) {
        setOpen(false);
      }
    });

    window.matchMedia('(min-width: 768px)').addEventListener('change', event => {
      if (event.matches) setOpen(false);
    });
  }

  function initReveal() {
    const elements = Array.from(document.querySelectorAll('.reveal-up, .reveal-figure'));
    if (!elements.length) return;

    if (prefersReducedMotion.matches || !('IntersectionObserver' in window)) {
      elements.forEach(element => element.classList.add('is-visible'));
      return;
    }

    const hasExplicitDelay = element =>
      element.classList.contains('delay-100') ||
      element.classList.contains('delay-200') ||
      element.classList.contains('delay-300');

    const observer = new IntersectionObserver((entries, instance) => {
      const batch = entries
        .filter(entry => entry.isIntersecting)
        .sort((a, b) =>
          a.boundingClientRect.top - b.boundingClientRect.top ||
          a.boundingClientRect.left - b.boundingClientRect.left);

      batch.forEach((entry, index) => {
        const element = entry.target;
        if (batch.length > 1 && !hasExplicitDelay(element)) {
          const delay = Math.min(index * 55, 220);
          element.style.setProperty('--reveal-delay', `${delay}ms`);
        }
        element.classList.add('is-visible');
        instance.unobserve(element);
      });
    }, { threshold: 0.08, rootMargin: '0px 0px -6% 0px' });

    elements.forEach(element => observer.observe(element));
  }

  async function copyToClipboard(text, successMessage) {
    let copied = false;
    if (navigator.clipboard && window.isSecureContext) {
      try {
        await navigator.clipboard.writeText(text);
        copied = true;
      } catch {
        copied = false;
      }
    }
    if (!copied) {
      const input = Object.assign(document.createElement('textarea'), {
        value: text,
        readOnly: true
      });
      input.style.cssText = 'position:fixed;top:0;left:-9999px';
      document.body.appendChild(input);
      input.select();
      try {
        copied = document.execCommand('copy');
      } catch {
        copied = false;
      }
      input.remove();
    }
    showToast(copied ? successMessage : `Copy failed. Select and copy manually: ${text}`);
    return copied;
  }

  function initCopyButtons() {
    document.querySelectorAll('[data-copy]').forEach(button => {
      let resetTimer;
      button.addEventListener('click', async () => {
        const copied = await copyToClipboard(
          button.dataset.copy,
          button.dataset.copyMsg || 'Copied.'
        );
        if (!copied) return;

        window.clearTimeout(resetTimer);
        button.classList.remove('is-copied');
        void button.offsetWidth;
        button.classList.add('is-copied');
        resetTimer = window.setTimeout(() => button.classList.remove('is-copied'), 1200);
      });
    });
  }

  function initPrintButtons() {
    document.querySelectorAll('[data-print]').forEach(button => {
      button.addEventListener('click', () => window.print());
    });
  }

  function initLocalTime() {
    const nodes = document.querySelectorAll('[data-local-time]');
    if (!nodes.length) return;

    const formatter = new Intl.DateTimeFormat('en-IN', {
      timeZone: 'Asia/Kolkata',
      hour: '2-digit',
      minute: '2-digit',
      hour12: false
    });

    const update = () => {
      const value = formatter.format(new Date());
      nodes.forEach(node => {
        node.textContent = value;
        node.setAttribute('datetime', new Date().toISOString());
      });
    };

    update();
    window.setInterval(update, 30000);
  }

  function initActiveNav() {
    const links = Array.from(document.querySelectorAll('[data-nav-section]'));
    if (!links.length) return;

    const sections = links
      .map(link => document.getElementById(link.dataset.navSection))
      .filter(Boolean);
    if (!sections.length) return;

    let frame = null;

    const update = () => {
      frame = null;
      const marker = window.innerHeight * 0.32;
      let current = sections[0];

      sections.forEach(section => {
        if (section.getBoundingClientRect().top <= marker) current = section;
      });

      if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 8) {
        current = sections[sections.length - 1];
      }

      links.forEach(link => {
        if (link.dataset.navSection === current.id) {
          link.setAttribute('aria-current', 'location');
        } else {
          link.removeAttribute('aria-current');
        }
      });
    };

    const requestUpdate = () => {
      if (frame !== null) return;
      frame = window.requestAnimationFrame(update);
    };

    window.addEventListener('scroll', requestUpdate, { passive: true });
    window.addEventListener('resize', requestUpdate);
    update();
  }

  initMobileMenu();
  initReveal();
  initCopyButtons();
  initPrintButtons();
  initLocalTime();
  initActiveNav();
})();
