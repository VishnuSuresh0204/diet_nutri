// NutriPulse AI — Responsive Interactive Utilities

document.addEventListener('DOMContentLoaded', () => {
  // Highlight active top-nav link based on current pathname
  const currentPath = window.location.pathname.replace(/\/+$/, '') || '/';
  document.querySelectorAll('.neo-nav-link').forEach((link) => {
    const href = (link.getAttribute('href') || '').replace(/\/+$/, '') || '/';
    if (href === currentPath) {
      link.classList.add('active');
    }
  });

  // Auto-dismiss flash alerts after 5 seconds
  document.querySelectorAll('.neo-alert').forEach((alertEl) => {
    setTimeout(() => {
      if (window.bootstrap && bootstrap.Alert) {
        const bsAlert = bootstrap.Alert.getOrCreateInstance(alertEl);
        bsAlert.close();
      }
    }, 5500);
  });

  // Enforce end_date >= start_date on diet plan forms
  const startDateInput = document.getElementById('start_date');
  const endDateInput = document.getElementById('end_date');
  if (startDateInput && endDateInput) {
    const syncDateBounds = () => {
      if (startDateInput.value) {
        endDateInput.min = startDateInput.value;
        if (endDateInput.value && endDateInput.value < startDateInput.value) {
          endDateInput.value = startDateInput.value;
        }
      }
    };
    startDateInput.addEventListener('change', syncDateBounds);
    syncDateBounds();
  }
});
