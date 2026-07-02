/* ════════════════════════════════════════════════
   NoticeSphere — Student Notice Board JS
════════════════════════════════════════════════ */

const state = {
  notices: [],
  filtered: [],
  debounceTimer: null,
};

const CATEGORY_ICONS = {
  Exam:      'fa-file-alt',
  Event:     'fa-calendar-alt',
  Holiday:   'fa-umbrella-beach',
  Placement: 'fa-briefcase',
  General:   'fa-thumbtack',
};

// ── Fetch Notices ──────────────────────────────────
async function fetchNotices() {
  const params = new URLSearchParams();

  const search   = document.getElementById('searchInput').value.trim();
  const category = document.getElementById('categoryFilter').value;
  const dateFrom = document.getElementById('dateFrom').value;
  const dateTo   = document.getElementById('dateTo').value;
  const sort     = document.getElementById('sortOrder').value;

  if (search)   params.set('search', search);
  if (category) params.set('category', category);
  if (dateFrom) params.set('date_from', dateFrom);
  if (dateTo)   params.set('date_to', dateTo);
  if (sort)     params.set('sort', sort);

  const res = await fetch(`/notices?${params.toString()}`);
  const data = await res.json();

  state.notices = data;
  renderNotices(data);
}

// ── Render ─────────────────────────────────────────
function renderNotices(notices) {
  const pinned  = notices.filter(n => n.is_pinned);
  const regular = notices.filter(n => !n.is_pinned);

  // Stats
  document.getElementById('totalCount').textContent  = notices.length;
  document.getElementById('pinnedCount').textContent = pinned.length;

  const search   = document.getElementById('searchInput').value.trim();
  const category = document.getElementById('categoryFilter').value;
  const hasFilter = search || category ||
    document.getElementById('dateFrom').value ||
    document.getElementById('dateTo').value;

  document.getElementById('filterStatus').textContent = hasFilter
    ? `Showing ${notices.length} result${notices.length !== 1 ? 's' : ''}`
    : 'Showing all notices';

  // Pinned section
  const pinnedSection = document.getElementById('pinnedSection');
  const pinnedGrid    = document.getElementById('pinnedGrid');

  if (pinned.length > 0) {
    pinnedSection.style.display = 'block';
    pinnedGrid.innerHTML = pinned.map((n, i) => buildCard(n, i)).join('');
  } else {
    pinnedSection.style.display = 'none';
  }

  // All section
  const noticesGrid = document.getElementById('noticesGrid');
  const emptyState  = document.getElementById('emptyState');
  const allLabel    = document.getElementById('allLabel');

  if (regular.length > 0) {
    noticesGrid.innerHTML = regular.map((n, i) => buildCard(n, pinned.length + i)).join('');
    emptyState.style.display   = 'none';
    noticesGrid.style.display  = 'grid';
    allLabel.textContent = hasFilter ? `Results (${regular.length})` : 'All Notices';
  } else if (pinned.length === 0) {
    noticesGrid.innerHTML      = '';
    emptyState.style.display   = 'block';
    noticesGrid.style.display  = 'none';
  } else {
    noticesGrid.innerHTML = '<p style="color:var(--text-light);font-size:14px;padding:12px 0;">No additional notices.</p>';
    emptyState.style.display  = 'none';
    noticesGrid.style.display = 'block';
  }
}

// ── Build Card ─────────────────────────────────────
function buildCard(notice, idx) {
  const catClass = notice.category.toLowerCase();
  const icon     = CATEGORY_ICONS[notice.category] || 'fa-tag';
  const desc     = notice.description.length > 160
    ? notice.description.slice(0, 160) + '…'
    : notice.description;
  const dateStr  = formatDate(notice.date);
  const delay    = Math.min(idx * 50, 400);

  return `
    <article class="notice-card ${notice.is_pinned ? 'is-pinned' : ''}"
             style="animation-delay: ${delay}ms"
             onclick="location.href='/notice/${notice.id}'">
      <div class="card-top">
        <div class="card-badges">
          <span class="category-badge cat-${catClass}">
            <i class="fas ${icon}"></i> ${notice.category}
          </span>
          ${notice.is_pinned ? '<span class="pin-flag"><i class="fas fa-thumbtack"></i> Pinned</span>' : ''}
        </div>
        <span class="card-date">
          <i class="fas fa-calendar"></i> ${dateStr}
        </span>
      </div>

      <h2 class="card-title">${escapeHtml(notice.title)}</h2>
      <p class="card-desc">${escapeHtml(desc)}</p>

      <div class="card-footer">
        <span class="attachment-hint">
          ${notice.attachment_url ? '<i class="fas fa-paperclip"></i> Has attachment' : ''}
        </span>
        <a href="/notice/${notice.id}" class="btn-view" onclick="event.stopPropagation()">
          Read More <i class="fas fa-arrow-right"></i>
        </a>
      </div>
    </article>
  `;
}

// ── Helpers ────────────────────────────────────────
function escapeHtml(str) {
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function formatDate(dateStr) {
  if (!dateStr) return '';
  const d = new Date(dateStr + 'T00:00:00');
  return d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
}

function resetFilters() {
  document.getElementById('searchInput').value   = '';
  document.getElementById('categoryFilter').value = '';
  document.getElementById('dateFrom').value       = '';
  document.getElementById('dateTo').value         = '';
  document.getElementById('sortOrder').value      = 'latest';
  document.getElementById('searchClear').style.display = 'none';
  fetchNotices();
}

// ── Event Listeners ────────────────────────────────
document.getElementById('searchInput').addEventListener('input', function () {
  clearTimeout(state.debounceTimer);
  document.getElementById('searchClear').style.display = this.value ? 'block' : 'none';
  state.debounceTimer = setTimeout(fetchNotices, 280);
});

document.getElementById('searchClear').addEventListener('click', function () {
  document.getElementById('searchInput').value = '';
  this.style.display = 'none';
  fetchNotices();
});

['categoryFilter', 'dateFrom', 'dateTo', 'sortOrder'].forEach(id => {
  document.getElementById(id).addEventListener('change', fetchNotices);
});

// ── Init ───────────────────────────────────────────
fetchNotices();
