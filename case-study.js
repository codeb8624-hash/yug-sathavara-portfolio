/* Case-study table of contents with a scroll-position scrollspy. */
(() => {
  'use strict';

  const links = Array.from(document.querySelectorAll('.toc-link[href^="#"]'));
  if (!links.length) return;

  const sections = links
    .map(link => {
      const id = link.getAttribute('href').slice(1);
      return id ? document.getElementById(id) : null;
    })
    .filter(Boolean);
  if (!sections.length) return;

  let frame = null;

  const update = () => {
    frame = null;
    const marker = window.innerHeight * 0.34;
    let current = sections[0];

    sections.forEach(section => {
      if (section.getBoundingClientRect().top <= marker) current = section;
    });

    if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 8) {
      current = sections[sections.length - 1];
    }

    links.forEach(link => {
      if (link.getAttribute('href') === `#${current.id}`) {
        link.setAttribute('aria-current', 'true');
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
})();
