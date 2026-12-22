document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('[data-toggle-password]').forEach((button) => {
    button.addEventListener('click', () => {
      const input = document.getElementById(button.dataset.togglePassword);
      const icon = button.querySelector('i');
      input.type = input.type === 'password' ? 'text' : 'password';
      icon.classList.toggle('bi-eye');
      icon.classList.toggle('bi-eye-slash');
      button.setAttribute('aria-label', input.type === 'password' ? 'Show password' : 'Hide password');
    });
  });
  const password = document.getElementById('password');
  const confirm = document.getElementById('confirm_password');
  const bar = document.getElementById('strength-bar');
  const label = document.getElementById('strength-label');
  const updatePassword = () => {
    if (!password) return;
    const value = password.value;
    const rules = {length: value.length >= 8, upper: /[A-Z]/.test(value), number: /\d/.test(value), special: /[^A-Za-z0-9]/.test(value)};
    Object.entries(rules).forEach(([rule, valid]) => document.querySelector(`[data-rule="${rule}"]`)?.classList.toggle('valid', valid));
    const score = Object.values(rules).filter(Boolean).length;
    bar.style.width = `${score * 25}%`;
    bar.style.background = score < 2 ? '#ef6c72' : score < 4 ? '#ef9b4b' : '#2ca781';
    label.textContent = value ? (score < 2 ? 'Needs more strength' : score < 4 ? 'Almost there' : 'Strong password') : 'Password strength';
  };
  const updateMatch = () => {
    const message = document.getElementById('match-message');
    if (!message || !confirm.value) { if (message) message.textContent = ''; return; }
    message.textContent = password.value === confirm.value ? 'Passwords match.' : 'Passwords do not match yet.';
    message.className = `form-text ${password.value === confirm.value ? 'text-success' : 'text-danger'}`;
  };
  password?.addEventListener('input', () => { updatePassword(); updateMatch(); });
  confirm?.addEventListener('input', updateMatch);
  document.querySelectorAll('form').forEach((form) => form.addEventListener('submit', () => {
    const button = form.querySelector('.submit-btn');
    if (button && form.checkValidity()) { button.disabled = true; button.querySelector('.button-label')?.classList.add('d-none'); button.querySelector('.spinner-border')?.classList.remove('d-none'); }
  }));
});
