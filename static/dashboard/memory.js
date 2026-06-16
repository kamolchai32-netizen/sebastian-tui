/* ============================================
   Memory & Logs Page — Obsidian notes browser
   ============================================ */

document.addEventListener('DOMContentLoaded', () => {
  initTheme();
  loadNotesList();

  document.getElementById('refreshNotes').addEventListener('click', loadNotesList);
  document.getElementById('noteSelector').addEventListener('change', loadNoteContent);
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

async function loadNotesList() {
  const notes = await fetchJSON('/api/obsidian/notes');
  const selector = document.getElementById('noteSelector');
  const fileList = document.getElementById('vaultFileList');

  if (Array.isArray(notes)) {
    selector.innerHTML = '<option value="">— Select agent note —</option>';
    notes.forEach(n => {
      const label = `${n.file} (${(n.size/1024).toFixed(1)}KB)`;
      selector.innerHTML += `<option value="${n.file}">${label}</option>`;
    });

    // File list
    if (notes.length === 0) {
      fileList.innerHTML = '<div class="text-muted small">No .md files found in vault</div>';
    } else {
      fileList.innerHTML = notes.map(n => {
        const date = new Date(n.modified * 1000).toLocaleDateString('en-GB');
        return `<span class="badge bg-secondary me-1 mb-1" style="cursor:pointer" onclick="document.getElementById('noteSelector').value='${n.file}';loadNoteContent()">${n.file}</span> <small class="text-muted">(${date})</small>`;
      }).join('<br>');
    }
  } else {
    selector.innerHTML = '<option value="">— Error loading —</option>';
    fileList.innerHTML = '<div class="text-danger small">Error loading vault notes</div>';
  }
}

async function loadNoteContent() {
  const selector = document.getElementById('noteSelector');
  const filename = selector.value;
  const contentDiv = document.getElementById('noteContent');
  const titleEl = document.getElementById('noteTitle');

  if (!filename) {
    contentDiv.innerHTML = '<div class="text-muted text-center py-4"><i class="bi bi-journal-text" style="font-size:2rem"></i><p class="mt-2">Select an agent note from the dropdown above</p></div>';
    titleEl.innerHTML = '<i class="bi bi-file-text me-1"></i>Note Content';
    return;
  }

  contentDiv.innerHTML = '<div class="text-center py-3"><i class="bi bi-hourglass-split"></i> Loading...</div>';
  titleEl.innerHTML = `<i class="bi bi-file-text me-1"></i>${filename}`;

  const data = await fetchJSON(`/api/obsidian/note/${filename}`);
  if (data && data.content) {
    // Simple markdown-like rendering
    let html = data.content
      .replace(/^### (.+)$/gm, '<h5>$1</h5>')
      .replace(/^## (.+)$/gm, '<h4>$1</h4>')
      .replace(/^# (.+)$/gm, '<h3>$1</h3>')
      .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
      .replace(/\*(.+?)\*/g, '<em>$1</em>')
      .replace(/^- (.+)$/gm, '<li>$1</li>')
      .replace(/(<li>.*<\/li>\n?)+/g, '<ul>$&</ul>')
      .replace(/\n\n/g, '</p><p>')
      .replace(/\n/g, '<br>');
    contentDiv.innerHTML = `<div class="note-content">${html}</div>`;
  } else {
    contentDiv.innerHTML = `<div class="text-danger text-center py-3">Error: ${data?.error || 'Failed to load'}</div>`;
  }
}
