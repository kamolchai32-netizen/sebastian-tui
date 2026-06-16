# -*- coding: utf-8 -*-
"""Generate kanban summary JSON for Sebastian WebUI.
Reads Kanban.md from the Obsidian vault (D:\MyVault\Sebastian\Kanban.md)
and writes dashboard_kanban.json under data/.
"""
import os, json, datetime, re

KANBAN_MD = r'D:/MyVault/Sebastian/Kanban.md'
OUTPUT_JSON = r'C:/Users/Kamolchai/Desktop/SebastianWebUI/data/dashboard_kanban.json'

if not os.path.exists(KANBAN_MD):
    raise FileNotFoundError(f"Kanban file not found: {KANBAN_MD}")

with open(KANBAN_MD, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Mapping headings to columns
heading_to_col = {
    'IN PROGRESS': 'running',
    'REVIEW': 'ready',
    'DONE': 'done',
    'BLOCKED': 'blocked',
    'TODO': 'todo',
    'TRIAGE': 'triage',
    'ARCHIVED': 'archived',
}
# Initialize columns
columns = {key: [] for key in heading_to_col.values()}
current_heading = None
for line in lines:
    line = line.rstrip('\n')
    m = re.match(r'^## \[(.+?)\]', line)
    if m:
        current_heading = m.group(1).strip().upper()
        continue
    task_match = re.match(r'^- \[([ xX])\] (.+)', line)
    if task_match:
        status_char, content = task_match.groups()
        col = heading_to_col.get(current_heading, 'todo')
        # Store raw content (including checkbox status if needed)
        # We'll keep text without checkbox markers
        content = content.strip()
        columns[col].append(content)

# Compute totals
total_tasks = sum(len(v) for v in columns.values())
active_tasks = sum(len(v) for k, v in columns.items() if k not in ('done', 'archived'))

summary = {
    "kanban_summary": {
        "generated_at": datetime.datetime.utcnow().replace(microsecond=0).isoformat() + 'Z',
        "generated_at_unix": int(datetime.datetime.utcnow().timestamp()),
        "boards": {
            "default": {
                "total": total_tasks,
                "active": active_tasks,
                "columns": columns,
                "by_status": {},
                "by_assignee": {}
            }
        },
        "error": None,
        "total_tasks": total_tasks,
        "active_tasks": active_tasks,
        "by_status": {},
        "by_assignee": {}
    }
}

# Write JSON pretty
os.makedirs(os.path.dirname(OUTPUT_JSON), exist_ok=True)
with open(OUTPUT_JSON, 'w', encoding='utf-8') as out:
    json.dump(summary, out, ensure_ascii=False, indent=2)
print('Kanban summary written to', OUTPUT_JSON)
