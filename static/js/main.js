/* ═══════════════════════════════════════════════════════════
   PHARMA GUIDE — Main JavaScript
═══════════════════════════════════════════════════════════ */

// ─── NAVBAR SCROLL EFFECT ────────────────────────────────
const navbar = document.getElementById('navbar');
let lastScroll = 0;

window.addEventListener('scroll', () => {
  const currentScroll = window.scrollY;
  if (currentScroll > 80) {
    navbar.style.boxShadow = 'var(--shadow)';
  } else {
    navbar.style.boxShadow = 'var(--shadow-sm)';
  }
  lastScroll = currentScroll;
}, { passive: true });

// ─── HAMBURGER MENU ──────────────────────────────────────
const hamburger = document.getElementById('hamburger');
const navLinks = document.getElementById('nav-links');

if (hamburger && navLinks) {
  hamburger.addEventListener('click', () => {
    const isOpen = navLinks.classList.toggle('open');
    hamburger.setAttribute('aria-expanded', isOpen);
    // Animate hamburger
    const spans = hamburger.querySelectorAll('span');
    if (isOpen) {
      spans[0].style.transform = 'rotate(45deg) translate(5px, 5px)';
      spans[1].style.opacity = '0';
      spans[2].style.transform = 'rotate(-45deg) translate(5px, -5px)';
    } else {
      spans[0].style.transform = '';
      spans[1].style.opacity = '';
      spans[2].style.transform = '';
    }
  });

  // Close on outside click
  document.addEventListener('click', (e) => {
    if (!navbar.contains(e.target)) {
      navLinks.classList.remove('open');
      const spans = hamburger.querySelectorAll('span');
      spans[0].style.transform = '';
      spans[1].style.opacity = '';
      spans[2].style.transform = '';
    }
  });

  // Close on nav link click
  navLinks.querySelectorAll('a').forEach(link => {
    link.addEventListener('click', () => navLinks.classList.remove('open'));
  });
}

// ─── INTERSECTION OBSERVER FOR ANIMATIONS ────────────────
const observerOptions = {
  threshold: 0.1,
  rootMargin: '0px 0px -50px 0px'
};

const observer = new IntersectionObserver((entries) => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      entry.target.style.animationPlayState = 'running';
      observer.unobserve(entry.target);
    }
  });
}, observerOptions);

// ─── TOAST NOTIFICATIONS ─────────────────────────────────
function showToast(message, type = 'success', duration = 4000) {
  const existing = document.querySelector('.toast');
  if (existing) existing.remove();

  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;
  toast.innerHTML = `
    <span class="toast-icon">${type === 'success' ? '✅' : type === 'error' ? '❌' : '⚠️'}</span>
    <span class="toast-msg">${message}</span>
    <button class="toast-close" onclick="this.parentElement.remove()">×</button>
  `;

  // Add toast styles if not already present
  if (!document.querySelector('#toast-styles')) {
    const style = document.createElement('style');
    style.id = 'toast-styles';
    style.textContent = `
      .toast {
        position: fixed;
        bottom: 2rem;
        right: 2rem;
        display: flex;
        align-items: center;
        gap: 0.75rem;
        padding: 0.9rem 1.25rem;
        border-radius: var(--radius);
        box-shadow: var(--shadow-lg);
        z-index: 9999;
        font-size: 0.88rem;
        font-weight: 500;
        animation: toastIn 0.3s ease forwards;
        max-width: 380px;
      }
      @keyframes toastIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
      }
      .toast-success { background: var(--success-light); color: #065f46; border: 1px solid rgba(16,185,129,0.3); }
      .toast-error { background: var(--danger-light); color: #991b1b; border: 1px solid rgba(239,68,68,0.3); }
      .toast-warning { background: var(--warning-light); color: #92400e; border: 1px solid rgba(245,158,11,0.3); }
      .toast-msg { flex: 1; }
      .toast-close { background: none; border: none; cursor: pointer; font-size: 1.2rem; opacity: 0.5; line-height: 1; }
      .toast-close:hover { opacity: 1; }
    `;
    document.head.appendChild(style);
  }

  document.body.appendChild(toast);
  setTimeout(() => {
    toast.style.animation = 'toastIn 0.3s ease reverse forwards';
    setTimeout(() => toast.remove(), 300);
  }, duration);
}

// ─── UTILITY FUNCTIONS ───────────────────────────────────
function formatDate(dateStr) {
  if (!dateStr) return 'N/A';
  const d = new Date(dateStr);
  return d.toLocaleDateString('fr-FR', { day: '2-digit', month: 'long', year: 'numeric' });
}

function truncate(str, max = 100) {
  if (!str || str.length <= max) return str;
  return str.substring(0, max) + '...';
}

function debounce(fn, delay = 300) {
  let timer;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), delay);
  };
}

// ─── CARD ANIMATION TRIGGER ──────────────────────────────
function observeCards() {
  document.querySelectorAll('.product-card, .pharmacy-card, .service-card, .feature-card').forEach(card => {
    card.style.animationPlayState = 'paused';
    observer.observe(card);
  });
}

// Run after dynamic content loads
document.addEventListener('DOMContentLoaded', () => {
  observeCards();

  // Add keyboard navigation
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      // Close mobile menu
      navLinks?.classList.remove('open');
      // Close suggestions
      document.querySelectorAll('.search-suggestions').forEach(s => s.classList.remove('visible'));
    }
  });
});

// Export for use in templates
window.PharmaGuide = {
  showToast,
  formatDate,
  truncate,
  debounce,
  observeCards
};
