/**
 * AgriHelper  ·  Shared JS utilities
 *  - API client (JWT-aware fetch wrapper)
 *  - Auth helpers (token storage, role-guard)
 *  - Toast notifications
 *  - Modal helpers
 *  - Chart helpers (wraps Chart.js CDN)
 */

const API_BASE = '';   // same-origin — FastAPI serves both

/* ══════════════════════════════════════════════════════════════
   AUTH HELPERS
══════════════════════════════════════════════════════════════ */
const Auth = {
  save(tokenData) {
    localStorage.setItem('agri_token',    tokenData.access_token);
    localStorage.setItem('agri_role',     tokenData.role);
    localStorage.setItem('agri_user_id',  String(tokenData.user_id));
    localStorage.setItem('agri_name',     tokenData.full_name);
  },
  clear() {
    ['agri_token','agri_role','agri_user_id','agri_name'].forEach(k => localStorage.removeItem(k));
  },
  token()  { return localStorage.getItem('agri_token'); },
  role()   { return localStorage.getItem('agri_role'); },
  userId() { return parseInt(localStorage.getItem('agri_user_id') || '0'); },
  name()   { return localStorage.getItem('agri_name') || 'User'; },

  /** Redirect to login if not authenticated or wrong role. */
  guard(expectedRole) {
    if (!this.token()) { window.location.href = '/'; return false; }
    if (expectedRole && this.role() !== expectedRole) {
      this.redirectToDashboard();
      return false;
    }
    return true;
  },

  redirectToDashboard() {
    const map = {
      learner:        '/dashboard/learner',
      farmer:         '/dashboard/farmer',
      premium_farmer: '/dashboard/premium_farmer',
      buyer:          '/dashboard/buyer',
    };
    window.location.href = map[this.role()] || '/';
  },

  logout() {
    this.clear();
    window.location.href = '/';
  },
};

/* ══════════════════════════════════════════════════════════════
   API CLIENT
══════════════════════════════════════════════════════════════ */
async function apiFetch(path, options = {}) {
  const token = Auth.token();
  const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) };
  if (token) headers['Authorization'] = `Bearer ${token}`;

  const res = await fetch(API_BASE + path, { ...options, headers });

  if (res.status === 401) {
    Auth.clear();
    window.location.href = '/';
    throw new Error('Unauthenticated');
  }

  const text = await res.text();
  let data;
  try { data = JSON.parse(text); } catch { data = text; }

  if (!res.ok) {
    const msg = data?.detail || data?.message || `HTTP ${res.status}`;
    throw new Error(Array.isArray(msg) ? msg.map(e => e.msg).join(', ') : msg);
  }
  return data;
}

/* ══════════════════════════════════════════════════════════════
   TOAST
══════════════════════════════════════════════════════════════ */
function ensureToastContainer() {
  let el = document.getElementById('toast-container');
  if (!el) {
    el = document.createElement('div');
    el.id = 'toast-container';
    document.body.appendChild(el);
  }
  return el;
}

function showToast(message, type = 'success', duration = 3500) {
  const container = ensureToastContainer();
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.textContent = message;
  container.appendChild(toast);
  setTimeout(() => toast.remove(), duration);
}

/* ══════════════════════════════════════════════════════════════
   MODAL
══════════════════════════════════════════════════════════════ */
function openModal(id)  {
  document.getElementById(id)?.classList.add('open');
}
function closeModal(id) {
  document.getElementById(id)?.classList.remove('open');
}

// Close modal on backdrop click
document.addEventListener('click', e => {
  if (e.target.classList.contains('modal-backdrop')) {
    e.target.classList.remove('open');
  }
});

/* ══════════════════════════════════════════════════════════════
   NAV TABS  (single-page section switching)
══════════════════════════════════════════════════════════════ */
function initNav() {
  document.querySelectorAll('[data-nav]').forEach(link => {
    link.addEventListener('click', e => {
      e.preventDefault();
      const target = link.dataset.nav;
      document.querySelectorAll('.page-section').forEach(s => s.classList.remove('active'));
      document.querySelectorAll('[data-nav]').forEach(l => l.classList.remove('active'));
      document.getElementById('section-' + target)?.classList.add('active');
      link.classList.add('active');
    });
  });
  // Activate first nav item
  const first = document.querySelector('[data-nav]');
  if (first) first.click();
}

/* ══════════════════════════════════════════════════════════════
   TOPBAR POPULATION
══════════════════════════════════════════════════════════════ */
function populateTopbar() {
  const nameEl  = document.getElementById('user-name');
  const roleEl  = document.getElementById('user-role');
  const avatarEl= document.getElementById('user-avatar');
  const name = Auth.name();
  const role = Auth.role();
  if (nameEl)   nameEl.textContent = name;
  if (roleEl)   roleEl.textContent = role.replace('_', ' ');
  if (avatarEl) avatarEl.textContent = name.slice(0,2).toUpperCase();
}

/* ══════════════════════════════════════════════════════════════
   CURRENCY FORMATTER
══════════════════════════════════════════════════════════════ */
function fmt(n) {
  return '₹' + (Number(n) || 0).toLocaleString('en-IN', { maximumFractionDigits: 0 });
}

function fmtDate(d) {
  if (!d) return '—';
  return new Date(d).toLocaleDateString('en-IN', { day:'2-digit', month:'short', year:'numeric' });
}
