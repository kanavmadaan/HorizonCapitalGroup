const menuButton = document.querySelector('.menu-toggle');
const menu = document.querySelector('.nav');
const compactLayout = window.matchMedia('(max-width: 61.25rem)');

function closeMenu(restoreFocus = false) {
  menuButton.setAttribute('aria-expanded', 'false');
  if (restoreFocus) menuButton.focus();
}

document.documentElement.classList.add('has-js');
menuButton.addEventListener('click', () => {
  const isOpen = menuButton.getAttribute('aria-expanded') === 'true';
  menuButton.setAttribute('aria-expanded', String(!isOpen));
});

menu.addEventListener('click', event => {
  const link = event.target.closest('a');
  if (!link || !compactLayout.matches) return;
  const href = link.getAttribute('href');
  const target = href.startsWith('#') ? document.getElementById(href.slice(1)) : null;
  if (target) {
    target.setAttribute('tabindex', '-1');
    target.focus({ preventScroll: true });
  }
  closeMenu();
});

document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && menuButton.getAttribute('aria-expanded') === 'true') {
    closeMenu(true);
  }
});
compactLayout.addEventListener('change', () => closeMenu());

if ('IntersectionObserver' in window) {
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      entry.target.classList.remove('awaiting-reveal');
      observer.unobserve(entry.target);
    }
  }, { rootMargin: '0px 0px -24px 0px' });

  for (const element of document.querySelectorAll('[data-reveal]')) {
    if (element.getBoundingClientRect().top < window.innerHeight - 24) continue;
    element.classList.add('awaiting-reveal');
    observer.observe(element);
  }
}

for (const carousel of document.querySelectorAll('.news-carousel')) {
  const track = carousel.querySelector('.news-track');
  const cards = [...track.children];
  const controls = carousel.querySelector('.news-controls');
  const play = controls.querySelector('[data-play]');
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  let playing = !motion.matches;
  let timer;
  let hovering = false;
  let visible = false;

  function move(step) {
    const positions = [...new Set(cards.map(card => Math.min(
      track.scrollWidth - track.clientWidth,
      Math.max(0, Math.round(card.getBoundingClientRect().left - cards[0].getBoundingClientRect().left))
    )))];
    const next = positions.find(x => x > track.scrollLeft + 3) ?? positions[0];
    const previous = positions.slice().reverse().find(x => x < track.scrollLeft - 3) ?? positions.at(-1);
    track.scrollTo({left: step > 0 ? next : previous, behavior: motion.matches ? 'auto' : 'smooth'});
  }
  function refresh() {
    clearInterval(timer);
    controls.hidden = track.scrollWidth <= track.clientWidth + 2;
    play.textContent = playing ? 'Pause' : 'Play';
    play.setAttribute('aria-label', playing ? 'Pause automatic scrolling' : 'Start automatic scrolling');
    if (!controls.hidden && playing && visible && !hovering && !document.hidden) {
      timer = setInterval(() => move(1), 7500);
    }
  }
  function pause() { playing = false; refresh(); }
  for (const button of controls.querySelectorAll('[data-step]')) {
    button.addEventListener('click', () => { pause(); move(Number(button.dataset.step)); });
  }
  play.addEventListener('click', () => { playing = !playing; refresh(); });
  carousel.addEventListener('focusin', e => { if (e.target !== play) pause(); });
  carousel.addEventListener('pointerenter', e => { hovering = e.pointerType === 'mouse'; refresh(); });
  carousel.addEventListener('pointerleave', () => { hovering = false; refresh(); });
  track.addEventListener('pointerdown', pause);
  track.addEventListener('wheel', pause, {passive: true});
  motion.addEventListener('change', pause);
  document.addEventListener('visibilitychange', refresh);
  window.addEventListener('resize', refresh);
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; refresh(); }).observe(carousel);
  } else { visible = true; }
  refresh();
}
