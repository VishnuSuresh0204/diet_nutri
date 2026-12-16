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
});
