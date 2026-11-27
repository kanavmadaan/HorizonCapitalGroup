const menuButton = document.querySelector('.menu-toggle');
const menu = document.querySelector('.nav');
const compactLayout = window.matchMedia('(max-width: 53.75rem)');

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
