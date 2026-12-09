// Mobile menu
const burger = document.querySelector('.burger');
const nav = document.getElementById('nav');
if (burger && nav) {
  burger.addEventListener('click', () => {
    const open = nav.classList.toggle('open');
    burger.setAttribute('aria-expanded', String(open));
  });
  nav.addEventListener('click', (e) => {
    if (e.target.closest('a')) {
      nav.classList.remove('open');
      burger.setAttribute('aria-expanded', 'false');
    }
  });
}

// Booking form: without a form backend (form_action empty), open the visitor's email app.
const form = document.getElementById('booking');
if (form && form.dataset.mailto) {
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    const lines = [...form.elements]
      .filter((el) => el.name && el.value.trim())
      .map((el) => `${el.closest('label').firstChild.textContent.trim()}: ${el.value.trim()}`);
    const href = `mailto:${form.dataset.mailto}?subject=${encodeURIComponent(form.dataset.subject)}` +
      `&body=${encodeURIComponent(lines.join('\n'))}`;
    const status = form.querySelector('.form-status');
    status.textContent = form.dataset.sent;
    status.hidden = false;
    window.location.href = href;
  });
}
