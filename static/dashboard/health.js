/* ============================================
   Health Page — System health dashboard
   ============================================ */

document.addEventListener('DOMContentLoaded', () => {
  initTheme();
  loadHealth();
  setInterval(loadHealth, 10000);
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

let healthChart = null;
let cpuHistory = [];
let ramHistory = [];
const MAX_POINTS = 20;

async function loadHealth() {
  const sys = await fetchJSON('/api/system_status');
  if (!sys) return;

  // Update stat cards
  const cpuPct = sys.cpu?.percent || 0;
  const ramPct = sys.memory?.percent || 0;
  const diskPct = sys.disk?.percent || 0;

  document.getElementById('hCpu').innerHTML = `${Math.round(cpuPct)}<small>%</small>`;
  document.getElementById('hRam').innerHTML = `${Math.round(ramPct)}<small>%</small>`;
  document.getElementById('hDisk').innerHTML = `${Math.round(diskPct)}<small>%</small>`;
  document.getElementById('hProcs').textContent = sys.process_count || '—';

  // Color-code stat cards
  document.getElementById('hCpu').closest('.small-box').className = `small-box text-bg-${cpuPct > 80 ? 'danger' : cpuPct > 60 ? 'warning' : 'primary'}`;
  document.getElementById('hRam').closest('.small-box').className = `small-box text-bg-${ramPct > 80 ? 'danger' : ramPct > 60 ? 'warning' : 'success'}`;
  document.getElementById('hDisk').closest('.small-box').className = `small-box text-bg-${diskPct > 90 ? 'danger' : diskPct > 70 ? 'warning' : 'info'}`;

  // System info panel
  const infoHtml = `
    <table class="table table-sm mb-0">
      <tr><td><i class="bi bi-cpu me-1"></i>Cores</td><td>${sys.cpu?.cores || '—'}C / ${sys.cpu?.threads || '—'}T</td></tr>
      <tr><td><i class="bi bi-memory me-1"></i>RAM</td><td>${sys.memory?.used_gb || '—'} / ${sys.memory?.total_gb || '—'} GB</td></tr>
      <tr><td><i class="bi bi-hdd me-1"></i>Disk</td><td>${sys.disk?.used_gb || '—'} / ${sys.disk?.total_gb || '—'} GB</td></tr>
      <tr><td><i class="bi bi-arrow-down-up me-1"></i>Net ↑</td><td>${sys.network?.sent_mb || '—'} MB</td></tr>
      <tr><td><i class="bi bi-arrow-down-up me-1"></i>Net ↓</td><td>${sys.network?.recv_mb || '—'} MB</td></tr>
      <tr><td><i class="bi bi-robot me-1"></i>Agents</td><td>${sys.agents?.active || 0} / ${sys.agents?.total || 0} active</td></tr>
      <tr><td><i class="bi bi-box me-1"></i>Ollama</td><td>${sys.ollama?.status || 'offline'}</td></tr>
      ${sys.ollama?.models?.length ? `<tr><td colspan="2"><small class="text-muted">${sys.ollama.models.join(', ')}</small></td></tr>` : ''}
    </table>
    <div class="mt-2 small text-muted"><i class="bi bi-clock me-1"></i>Updated: ${sys.timestamp || '—'}</div>
  `;
  document.getElementById('sysInfo').innerHTML = infoHtml;

  // Services
  const services = [
    { name: 'FastAPI Server', status: 'running', icon: 'bi-server', color: 'success' },
    { name: 'Ollama LLM', status: sys.ollama?.status === 'connected' ? 'running' : 'offline', icon: 'bi-cpu', color: sys.ollama?.status === 'connected' ? 'success' : 'danger' },
    { name: 'Orchestrator', status: sys.agents?.active > 0 ? 'running' : 'degraded', icon: 'bi-diagram-3', color: sys.agents?.active > 0 ? 'success' : 'warning' },
    { name: 'Obsidian Vault', status: 'running', icon: 'bi-journal-text', color: 'success' },
  ];
  document.getElementById('servicesList').innerHTML = services.map(s => `
    <div class="col-md-3 col-sm-6 mb-2">
      <div class="d-flex align-items-center">
        <i class="bi ${s.icon} text-${s.color} me-2" style="font-size:1.5rem"></i>
        <div>
          <strong>${s.name}</strong><br>
          <span class="badge bg-${s.color}">${s.status}</span>
        </div>
      </div>
    </div>
  `).join('');

  // Update chart
  cpuHistory.push(cpuPct);
  ramHistory.push(ramPct);
  if (cpuHistory.length > MAX_POINTS) cpuHistory.shift();
  if (ramHistory.length > MAX_POINTS) ramHistory.shift();

  const categories = cpuHistory.map((_, i) => `${i * 10}s`);

  if (healthChart) {
    healthChart.updateOptions({
      series: [
        { name: 'CPU %', data: cpuHistory },
        { name: 'RAM %', data: ramHistory },
      ],
      xaxis: { categories }
    });
  } else {
    const options = {
      series: [
        { name: 'CPU %', data: cpuHistory },
        { name: 'RAM %', data: ramHistory },
      ],
      chart: { type: 'line', height: 280, toolbar: { show: false } },
      colors: ['#6366f1', '#22c55e'],
      stroke: { curve: 'smooth', width: 2 },
      xaxis: { categories, labels: { style: { fontSize: '10px' } } },
      yaxis: { min: 0, max: 100, labels: { style: { fontSize: '10px' } } },
      legend: { position: 'top' },
      grid: { borderColor: 'rgba(0,0,0,0.05)' },
    };
    healthChart = new ApexCharts(document.getElementById('healthChart'), options);
    healthChart.render();
  }
}
