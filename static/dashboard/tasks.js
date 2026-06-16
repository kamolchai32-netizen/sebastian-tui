/* ============================================
   Tasks Page — Kanban board + task log
   ============================================ */

document.addEventListener('DOMContentLoaded', () => {
  initTheme();
  loadTasks();
  setInterval(loadTasks, 15000);
});

async function fetchJSON(url) {
  try {
    const r = await fetch(url);
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    return await r.json();
  } catch (e) { console.error(e); return null; }
}

function initTheme() {
  const btn = document.getElementById('themeToggle');
  const icon = document.getElementById('themeIcon');
  if (!btn) return;
  btn.addEventListener('click', () => {
    const html = document.documentElement;
    const next = html.getAttribute('data-bs-theme') === 'dark' ? 'light' : 'dark';
    html.setAttribute('data-bs-theme', next);
    localStorage.setItem('sebastian-theme', next);
    icon.className = next === 'dark' ? 'bi bi-sun' : 'bi bi-moon-stars';
  });
  if (icon) icon.className = document.documentElement.getAttribute('data-bs-theme') === 'dark' ? 'bi bi-sun' : 'bi bi-moon-stars';
}

async function loadTasks() {
  const tasks = await fetchJSON('/orchestrator/tasks?limit=100');
  if (!Array.isArray(tasks)) return;

  const colDispatched = document.getElementById('colDispatched');
  const colCompleted = document.getElementById('colCompleted');
  const allBody = document.getElementById('allTasksBody');

  // Separate by status
  const dispatched = tasks.filter(t => t.status === 'dispatched');
  const completed = tasks.filter(t => t.status === 'completed');

  document.getElementById('countDispatched').textContent = dispatched.length;
  document.getElementById('countCompleted').textContent = completed.length;
  document.getElementById('countAll').textContent = tasks.length;

  // Render dispatched column
  if (dispatched.length === 0) {
    colDispatched.innerHTML = '<div class="text-muted text-center py-3 small">No tasks</div>';
  } else {
    colDispatched.innerHTML = '';
    dispatched.slice().reverse().forEach(t => {
      colDispatched.innerHTML += taskCard(t, 'info');
    });
  }

  // Render completed column
  if (completed.length === 0) {
    colCompleted.innerHTML = '<div class="text-muted text-center py-3 small">No tasks</div>';
  } else {
    colCompleted.innerHTML = '';
    completed.slice().reverse().forEach(t => {
      colCompleted.innerHTML += taskCard(t, 'success');
    });
  }

  // Render all tasks table
  allBody.innerHTML = '';
  if (tasks.length === 0) {
    allBody.innerHTML = '<tr><td colspan="3" class="text-muted text-center">No tasks yet</td></tr>';
  } else {
    tasks.slice().reverse().forEach(t => {
      const time = t.timestamp ? t.timestamp.split(' ')[1] || t.timestamp : '--:--:--';
      allBody.innerHTML += `
        <tr>
          <td class="font-monospace small text-muted">${time}</td>
          <td><span class="badge bg-secondary">${t.agent_icon || ''} ${t.agent_name || t.agent || '?'}</span></td>
          <td class="small">${(t.command || t.message || '—').substring(0, 60)}</td>
        </tr>`;
    });
  }
}

function taskCard(t, color) {
  const time = t.timestamp ? t.timestamp.split(' ')[1]?.substring(0, 8) || '' : '';
  return `
    <div class="card mb-2 border-${color}" style="border-left:3px solid">
      <div class="card-body py-2 px-2">
        <div class="d-flex justify-content-between align-items-start">
          <span class="badge bg-${color}">${t.agent_icon || ''} ${t.agent_name || '?'}</span>
          <small class="text-muted font-monospace">${time}</small>
        </div>
        <p class="small mt-1 mb-0">${(t.command || t.message || '—').substring(0, 80)}</p>
      </div>
    </div>`;
}
