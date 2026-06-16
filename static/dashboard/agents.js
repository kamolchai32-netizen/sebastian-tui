/* ============================================
   Agents Page — Agent detail cards + command
   ============================================ */

document.addEventListener('DOMContentLoaded', () => {
  initTheme();
  loadAgentStats();
  loadAgentDetails();
});

async function fetchJSON(url) {
  try {
    const r = await fetch(url);
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    return await r.json();
  } catch (e) {
    console.error('Fetch error', url, e);
    return null;
  }
}

function initTheme() {
  const btn = document.getElementById('themeToggle');
  const icon = document.getElementById('themeIcon');
  if (!btn) return;
  btn.addEventListener('click', () => {
    const html = document.documentElement;
    const current = html.getAttribute('data-bs-theme');
    const next = current === 'dark' ? 'light' : 'dark';
    html.setAttribute('data-bs-theme', next);
    localStorage.setItem('sebastian-theme', next);
    icon.className = next === 'dark' ? 'bi bi-sun' : 'bi bi-moon-stars';
  });
  const current = document.documentElement.getAttribute('data-bs-theme');
  if (icon) icon.className = current === 'dark' ? 'bi bi-sun' : 'bi bi-moon-stars';
}

async function loadAgentStats() {
  const sys = await fetchJSON('/api/system_status');
  if (!sys || !sys.agents) return;
  document.getElementById('totalAgents').textContent = sys.agents.total;
  document.getElementById('activeAgents').textContent = sys.agents.active;
  document.getElementById('workingAgents').textContent = sys.agents.working;

  const tasks = await fetchJSON('/orchestrator/tasks?limit=100');
  document.getElementById('totalTasks').textContent = Array.isArray(tasks) ? tasks.length : 0;
}

async function loadAgentDetails() {
  const container = document.getElementById('agentDetailCards');
  const agents = await fetchJSON('/orchestrator/agents');
  if (!Array.isArray(agents)) {
    container.innerHTML = '<div class="col-12 text-center text-danger">Failed to load agents</div>';
    return;
  }

  container.innerHTML = '';
  for (const a of agents) {
    const statusColor = a.status === 'working' ? 'warning' : a.status === 'idle' ? 'success' : 'secondary';
    const statusLabel = a.status === 'working' ? 'Working' : a.status === 'idle' ? 'Idle' : a.status;
    const lastActive = a.last_active ? new Date(a.last_active * 1000).toLocaleString('en-GB') : 'Never';

    const col = document.createElement('div');
    col.className = 'col-lg-4 col-md-6 mb-3';
    col.innerHTML = `
      <div class="card h-100" style="border-top: 3px solid ${a.color || '#6366f1'}">
        <div class="card-body">
          <div class="d-flex align-items-center mb-3">
            <div class="flex-shrink-0" style="font-size:2.5rem; color:${a.color || '#6366f1'}">${a.icon || '🤖'}</div>
            <div class="flex-grow-1 ms-3">
              <h5 class="mb-0">${a.name}</h5>
              <small class="text-muted">${a.role}</small>
            </div>
            <span class="badge bg-${statusColor}">${statusLabel}</span>
          </div>
          ${a.last_task ? `<p class="small text-muted mb-2"><i class="bi bi-clock-history me-1"></i>Last: ${a.last_task}</p>` : '<p class="small text-muted mb-2">No recent tasks</p>'}
          <p class="small text-muted mb-0"><i class="bi bi-activity me-1"></i>Active: ${lastActive}</p>
        </div>
        <div class="card-footer bg-transparent p-2">
          <div class="input-group input-group-sm">
            <input type="text" class="form-control agent-cmd-input" placeholder="Send command..." data-agent="${a.id}">
            <button class="btn btn-primary agent-send-btn" type="button" data-agent="${a.id}"><i class="bi bi-send"></i></button>
          </div>
        </div>
      </div>`;
    container.appendChild(col);
  }

  // Bind command buttons
  document.querySelectorAll('.agent-send-btn').forEach(btn => {
    btn.addEventListener('click', async (e) => {
      const agentId = e.currentTarget.dataset.agent;
      const input = document.querySelector(`.agent-cmd-input[data-agent="${agentId}"]`);
      const cmd = input.value.trim();
      if (!cmd) return;

      btn.disabled = true;
      btn.innerHTML = '<i class="bi bi-hourglass-split"></i>';
      try {
        const resp = await fetch(`/orchestrator/agent/${agentId}/command`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ command: cmd })
        });
        const result = await resp.json();
        input.value = '';
        // Show toast
        const toast = document.createElement('div');
        toast.className = 'alert alert-success py-1 px-2 mb-0 mt-1 small';
        toast.innerHTML = `<i class="bi bi-check-circle me-1"></i>${result.message || 'Dispatched'}`;
        input.closest('.card-footer').appendChild(toast);
        setTimeout(() => toast.remove(), 3000);
      } catch (err) {
        const toast = document.createElement('div');
        toast.className = 'alert alert-danger py-1 px-2 mb-0 mt-1 small';
        toast.innerHTML = `<i class="bi bi-x-circle me-1"></i>${err.message}`;
        input.closest('.card-footer').appendChild(toast);
        setTimeout(() => toast.remove(), 3000);
      }
      btn.disabled = false;
      btn.innerHTML = '<i class="bi bi-send"></i>';
    });
  });

  // Enter key to send
  document.querySelectorAll('.agent-cmd-input').forEach(input => {
    input.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') {
        document.querySelector(`.agent-send-btn[data-agent="${input.dataset.agent}"]`).click();
      }
    });
  });
}
