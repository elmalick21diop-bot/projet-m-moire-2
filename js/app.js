/**
 * AgriSmart IA — app.js
 * El Hadji Malick Diop
 */

/* ── Sidebar mobile ─────────────────────────── */
function toggleSidebar() {
  document.getElementById('sidebar').classList.toggle('open');
  document.getElementById('overlay').classList.toggle('open');
}
function closeSidebar() {
  document.getElementById('sidebar').classList.remove('open');
  document.getElementById('overlay').classList.remove('open');
}

/* ── Navigation ─────────────────────────────── */
function setPage(page, el) {
  document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
  el.classList.add('active');
  if (window.innerWidth < 768) closeSidebar();
  // Future: load page content dynamically
  console.log('Page:', page);
}

/* ── Agent selection ────────────────────────── */
function selectAgent(el, name) {
  document.querySelectorAll('.agent-card').forEach(c => c.classList.remove('active'));
  el.classList.add('active');
  console.log('Agent sélectionné:', name);
}

/* ── Animate phase bars on load ─────────────── */
function animatePhaseBars() {
  document.querySelectorAll('.phase-fill').forEach(el => {
    const target = el.getAttribute('data-width') || '50';
    el.style.width = '0';
    setTimeout(() => { el.style.width = target + '%'; }, 400);
  });
}

/* ── Update clock in subtitle ───────────────── */
function updateTime() {
  const sub = document.querySelector('.page-subtitle');
  if (!sub) return;
  const now = new Date();
  const time = now.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
  sub.textContent = `Kaolack, Sénégal · ${time} · Hivernage 2025`;
}

/* ── Init ───────────────────────────────────── */
window.addEventListener('load', () => {
  animatePhaseBars();
  updateTime();
  setInterval(updateTime, 60000);
});

/* ── Close sidebar on ESC ───────────────────── */
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') closeSidebar();
});
