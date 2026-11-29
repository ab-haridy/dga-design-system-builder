// Mobile menu for .dga-header. No dependencies. Without this file the menu links stay visible, stacked.
// Markup: <button class="dga-header__toggle" type="button" aria-expanded="false" aria-controls="NAV-ID" hidden>
document.querySelectorAll('.dga-header').forEach((header) => {
  const toggle = header.querySelector('.dga-header__toggle');
  if (!toggle) return;
  toggle.hidden = false;
  header.classList.add('is-enhanced');
  const setOpen = (open) => {
    header.classList.toggle('is-open', open);
    toggle.setAttribute('aria-expanded', String(open));
  };
  toggle.addEventListener('click', () => setOpen(!header.classList.contains('is-open')));
  header.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && header.classList.contains('is-open')) {
      setOpen(false);
      toggle.focus();
    }
  });
});
