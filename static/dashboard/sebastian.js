/* ============================================
   Sebastian Hub — Dashboard JavaScript v2
   Real-time data from FastAPI backend
   ============================================ */

document.addEventListener('DOMContentLoaded', () => {
  initTheme();
  initActivityChart();
  initActivityLog();
  initSystemStatus();
  initAgentCards();
  initDispatchPanel();
  updateSystemInfoPanel();
});

// ---- BASE URL (relative — works on any host/port) ----
const API = '';

// ---- FETCH HELPER ----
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

// ---- THEME ----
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

// ---- APEX CHART: Agent Activity ----
async function initActivityChart() {
  const chartEl = document.getElementById('activityChart');
  if (!chartEl) return;

  const taskData = await fetchJSON(`${API}/orchestrator/tasks?limit=100`);
  let daily = { Mon: 0, Tue: 0, Wed: 0, Thu: 0, Fri: 0, Sat: 0, Sun: 0 };
  if (taskData && Array.isArray(taskData)) {
    taskData.forEach(t => {
      const d = new Date(t.timestamp || Date.now());
      const day = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'][d.getUTCDay()];
      if (daily[day] !== undefined) daily[day]++;
    });
  }
  const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
  const taskCounts = days.map(d => daily[d]);

  const options = {
    series: [
      { name: 'Tasks Dispatched', data: taskCounts },
    ],
    chart: { type: 'area', height: 300, toolbar: { show: false }, fontFamily: 'Source Sans 3, sans-serif' },
    colors: ['#6366f1'],
    fill: { type: 'gradient', gradient: { shadeIntensity: 1, opacityFrom: 0.3, opacityTo: 0.05, stops: [0, 100] } },
    stroke: { curve: 'smooth', width: 2 },
    xaxis: { categories: days, labels: { style: { fontSize: '12px' } } },
    yaxis: { labels: { style: { fontSize: '12px' } } },
    legend: { position: 'top', horizontalAlign: 'right' },
    grid: { borderColor: 'rgba(0,0,0,0.05)' },
    tooltip: { theme: document.documentElement.getAttribute('data-bs-theme') || 'light' }
  };

  const chart = new ApexCharts(chartEl, options);
  chart.render();

  const themeBtn = document.getElementById('themeToggle');
  if (themeBtn) {
    themeBtn.addEventListener('click', () => {
      setTimeout(() => {
        chart.updateOptions({ tooltip: { theme: document.documentElement.getAttribute('data-bs-theme') } });
      }, 300);
    });
  }
}

// ---- ACTIVITY LOG (real) ----
function initActivityLog() {
  const tbody = document.getElementById('activityLogBody');
  if (!tbody) return;

  const loadLogs = async () => {
    const logs = await fetchJSON(`${API}/orchestrator/tasks?limit=50`);
    if (!Array.isArray(logs) || logs.length === 0) return;

    tbody.innerHTML = '';
    logs.slice().reverse().forEach(t => {
      const time = new Date(t.timestamp || Date.now()).toLocaleTimeString('en-US', { hour12: false });
      const agentIcon = t.agent_icon || '🤖';
      const agentName = t.agent_name || t.agent || 'System';
      const action = t.message || t.command || '---';
      const status = t.status || 'dispatched';
      const statusColor = status === 'dispatched' ? 'bg-info' : status === 'completed' ? 'bg-success' : 'bg-warning';

      const row = document.createElement('tr');
      row.innerHTML = `
        <td class="text-muted font-monospace">${time}</td>
        <td><span class="badge bg-secondary">${agentIcon} ${agentName}</span></td>
        <td>${action}</td>
        <td><span class="badge ${statusColor}">${status}</span></td>
      `;
      tbody.appendChild(row);
    });
  };

  loadLogs();
  setInterval(loadLogs, 10000); // refresh every 10s

  // Clear logs button
  const clearBtn = document.getElementById('clearLogs');
  if (clearBtn) {
    clearBtn.addEventListener('click', () => {
      tbody.innerHTML = '<tr><td colspan="4" class="text-muted text-center">Logs cleared</td></tr>';
    });
  }
}

// ---- SYSTEM STATUS (real) ----
function initSystemStatus() {
  const update = async () => {
    const sys = await fetchJSON(`${API}/api/system_status`);
    if (!sys) return;

    // Update stat cards
    const agentsOnline = document.getElementById('agentsOnline');
    const activeTasks = document.getElementById('activeTasks');
    const memoryUsed = document.getElementById('memoryUsed');
    const systemLoad = document.getElementById('systemLoad');

    if (agentsOnline && sys.agents) {
      agentsOnline.textContent = `${sys.agents.active}/${sys.agents.total}`;
    }

    if (activeTasks && sys.agents) {
      activeTasks.textContent = sys.agents.working || 0;
    }

    if (memoryUsed && sys.memory) {
      memoryUsed.innerHTML = `${sys.memory.used_gb}<small>GB / ${sys.memory.total_gb}GB</small>`;
    }

    if (systemLoad && sys.cpu) {
      const pct = sys.cpu.percent;
      systemLoad.innerHTML = `${Math.round(pct)}<small>%</small>`;
      const loadCard = systemLoad.closest('.small-box');
      if (loadCard) {
        loadCard.className = `small-box text-bg-${pct > 80 ? 'danger' : pct > 60 ? 'warning' : 'success'}`;
      }
    }

    // Update system status icon
    const statusIcon = document.getElementById('systemStatusIcon');
    const statusText = document.getElementById('systemStatusText');
    if (statusIcon) {
      statusIcon.className = `bi bi-circle-fill ${sys.status === 'operational' ? 'text-success' : 'text-warning'} pulse-live`;
    }
    if (statusText) {
      statusText.textContent = sys.status === 'operational' ? 'Online' : 'Degraded';
    }

    // Update system status card (right panel)
    updateSystemStatusCard(sys);
  };

  update();
  setInterval(update, 10000); // refresh every 10s
  setInterval(updateSystemInfoPanel, 10000);
}

function updateSystemStatusCard(sys) {
  // Find or create the system status progress bars
  const container = document.querySelector('.col-lg-4 .card-body');
  if (!container) return;

  const sections = [
    { label: 'FastAPI Server', pct: 100, color: 'success', icon: 'bi-server' },
    { label: 'Ollama LLM', pct: sys.ollama?.status === 'connected' ? 100 : 0, color: sys.ollama?.status === 'connected' ? 'success' : 'danger', icon: 'bi-cpu' },
    { label: 'CPU', pct: sys.cpu?.percent || 0, color: (sys.cpu?.percent || 0) > 80 ? 'danger' : (sys.cpu?.percent || 0) > 60 ? 'warning' : 'success', icon: 'bi-speedometer' },
    { label: 'RAM', pct: sys.memory?.percent || 0, color: (sys.memory?.percent || 0) > 80 ? 'danger' : (sys.memory?.percent || 0) > 60 ? 'warning' : 'success', icon: 'bi-memory' },
    { label: 'Disk (C:)', pct: sys.disk?.percent || 0, color: (sys.disk?.percent || 0) > 80 ? 'danger' : (sys.disk?.percent || 0) > 60 ? 'warning' : 'success', icon: 'bi-hdd' },
  ];

  let html = '';
  sections.forEach(s => {
    html += `
      <div class="mb-3">
        <span class="fw-bold"><i class="bi ${s.icon} me-1"></i>${s.label}</span>
        <span class="float-end badge bg-${s.color}">${Math.round(s.pct)}%</span>
        <div class="progress mt-1" style="height:6px">
          <div class="progress-bar bg-${s.color}" style="width:${s.pct}%"></div>
        </div>
      </div>`;
  });

  // Add Ollama models if connected
  if (sys.ollama?.models?.length > 0) {
    html += `<div class="mt-2 small text-muted"><i class="bi bi-box me-1"></i>Models: ${sys.ollama.models.slice(0, 3).join(', ')}</div>`;
  }

  // Add timestamp
  if (sys.timestamp) {
    html += `<div class="mt-2 small text-muted"><i class="bi bi-clock me-1"></i>Updated: ${sys.timestamp}</div>`;
  }

  container.innerHTML = html;
}

// ---- AGENT CARDS (real) ----
function initAgentCards() {
  const container = document.getElementById('agentCards');
  if (!container) return; // only on pages that have it

  const loadAgents = async () => {
    const agents = await fetchJSON(`${API}/orchestrator/agents`);
    if (!Array.isArray(agents)) return;

    container.innerHTML = '';
    agents.forEach(a => {
      const statusColor = a.status === 'working' ? 'warning' : a.status === 'idle' ? 'success' : 'secondary';
      const statusLabel = a.status === 'working' ? 'Working' : a.status === 'idle' ? 'Idle' : a.status;
      const lastActive = a.last_active ? new Date(a.last_active * 1000).toLocaleTimeString() : 'Never';

      const card = document.createElement('div');
      card.className = 'col-lg-3 col-md-4 col-sm-6 mb-3';
      card.innerHTML = `
        <div class="card h-100 agent-card" data-agent-id="${a.id}">
          <div class="card-body text-center">
            <div class="agent-icon" style="color:${a.color || '#6366f1'}">${a.icon || '🤖'}</div>
            <h5 class="card-title mb-1">${a.name}</h5>
            <p class="text-muted small mb-2">${a.role}</p>
            <span class="badge bg-${statusColor} mb-2">${statusLabel}</span>
            ${a.last_task ? `<p class="small text-muted mb-1" style="font-size:11px">${a.last_task}</p>` : ''}
            <p class="small text-muted mb-0" style="font-size:10px">Last: ${lastActive}</p>
          </div>
          <div class="card-footer p-2">
            <button class="btn btn-sm btn-outline-primary w-100 agent-cmd-btn" data-agent="${a.id}">
              <i class="bi bi-terminal me-1"></i>Command
            </button>
          </div>
        </div>
      `;
      container.appendChild(card);
    });

    // Bind command buttons
    document.querySelectorAll('.agent-cmd-btn').forEach(btn => {
      btn.addEventListener('click', (e) => {
        const agentId = e.currentTarget.dataset.agent;
        openAgentCommandModal(agentId);
      });
    });
  };

  loadAgents();
  setInterval(loadAgents, 15000);
}

// ---- DISPATCH PANEL ----
function initDispatchPanel() {
  const form = document.getElementById('dispatchForm');
  if (!form) return;

  const input = document.getElementById('dispatchInput');
  const agentSelect = document.getElementById('dispatchAgent');
  const resultBox = document.getElementById('dispatchResult');

  // Populate agent dropdown
  fetchJSON(`${API}/orchestrator/agents`).then(agents => {
    if (!Array.isArray(agents)) return;
    agentSelect.innerHTML = '<option value="auto">🤖 Auto-dispatch</option>';
    agents.forEach(a => {
      agentSelect.innerHTML += `<option value="${a.id}">${a.icon} ${a.name} — ${a.role}</option>`;
    });
  });

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const cmd = input.value.trim();
    if (!cmd) return;

    const selectedAgent = agentSelect.value;
    let url = `${API}/orchestrator/dispatch`;
    let body = { command: cmd, source: 'web-dashboard' };

    if (selectedAgent !== 'auto') {
      url = `${API}/orchestrator/agent/${selectedAgent}/command`;
      body = { command: cmd };
    }

    resultBox.innerHTML = '<div class="text-info"><i class="bi bi-hourglass-split me-1"></i>Dispatching...</div>';

    try {
      const resp = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body)
      });
      const result = await resp.json();

      if (result.error) {
        resultBox.innerHTML = `<div class="text-danger"><i class="bi bi-x-circle me-1"></i>${result.error}</div>`;
      } else {
        resultBox.innerHTML = `
          <div class="alert alert-success py-2 mb-0">
            <i class="bi bi-check-circle me-1"></i>
            <strong>${result.agent_icon || ''} ${result.agent_name || 'Agent'}</strong> → ${result.message || 'Dispatched'}
            <br><small class="text-muted">${result.timestamp || ''}</small>
          </div>`;
      }
      input.value = '';
    } catch (err) {
      resultBox.innerHTML = `<div class="text-danger"><i class="bi bi-x-circle me-1"></i>Error: ${err.message}</div>`;
    }
  });
}

// ---- AGENT COMMAND MODAL ----
function openAgentCommandModal(agentId) {
  const modalId = 'agentCmdModal';
  let modal = document.getElementById(modalId);

  // Create modal if not exists
  if (!modal) {
    const div = document.createElement('div');
    div.innerHTML = `
      <div class="modal fade" id="${modalId}" tabindex="-1">
        <div class="modal-dialog">
          <div class="modal-content">
            <div class="modal-header">
              <h5 class="modal-title"><i class="bi bi-terminal me-1"></i>Agent Command</h5>
              <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
            </div>
            <div class="modal-body">
              <div class="mb-3">
                <label class="form-label">Command for <span id="modalAgentName"></span></label>
                <input type="text" class="form-control" id="modalCmdInput" placeholder="Enter command...">
              </div>
              <div id="modalCmdResult"></div>
            </div>
            <div class="modal-footer">
              <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
              <button type="button" class="btn btn-primary" id="modalSendCmd">
                <i class="bi bi-send me-1"></i>Send
              </button>
            </div>
          </div>
        </div>
      </div>`;
    document.body.appendChild(div.firstElementChild);
    modal = document.getElementById(modalId);

    document.getElementById('modalSendCmd').addEventListener('click', async () => {
      const cmd = document.getElementById('modalCmdInput').value.trim();
      const targetAgent = modal.dataset.agentId;
      if (!cmd) return;

      document.getElementById('modalCmdResult').innerHTML = '<div class="text-info">Sending...</div>';
      try {
        const resp = await fetch(`${API}/orchestrator/agent/${targetAgent}/command`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ command: cmd })
        });
        const result = await resp.json();
        document.getElementById('modalCmdResult').innerHTML = `
          <div class="alert alert-success py-2">${result.message || 'Dispatched'}</div>`;
        document.getElementById('modalCmdInput').value = '';
      } catch (e) {
        document.getElementById('modalCmdResult').innerHTML = `<div class="text-danger">${e.message}</div>`;
      }
    });
  }

  modal.dataset.agentId = agentId;
  document.getElementById('modalAgentName').textContent = agentId;
  document.getElementById('modalCmdInput').value = '';
  document.getElementById('modalCmdResult').innerHTML = '';
  new bootstrap.Modal(modal).show();
}
