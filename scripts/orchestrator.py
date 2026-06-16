"""
Sebastian Orchestrator v2.1 (Async Ready)
สมองกลาง: รับคำสั่ง → วิเคราะห์ → dispatch แบบไม่บล็อกงาน
"""
import os
import json
import time
import datetime
import asyncio
from pathlib import Path

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAULT_PATH = os.environ.get("VAULT_PATH", os.path.join(BASE_DIR, "data", "vault"))
AGENT_NOTES_PATH = VAULT_PATH

# ── Agent Definitions ──────────────────────────────────────────
AGENTS = {
    "sebastian": {"name": "Sebastian", "role": "Orchestrator", "icon": "🧠", "keywords": ["สรุป", "สถานะ", "ช่วย", "วางแผน", "สั่ง"]},
    "arthur":    {"name": "Arthur",   "role": "Finance & Architect", "icon": "💰", "keywords": ["การเงิน", "เงิน", "งบ", "ลงทุน", "finance", "money", "budget"]},
    "maxwell":   {"name": "Maxwell",  "role": "QA / Tester", "icon": "🛡️", "keywords": ["ทดสอบ", "test", "bug", "qc", "quality", "รีพอร์ต"]},
    "leo":       {"name": "Leo",      "role": "Content & Design", "icon": "🎨", "keywords": ["คอนเทนต์", "ดีไซน์", "รูป", "วิดีโอ", "content", "design", "image", "ui"]},
    "nova":      {"name": "Nova",     "role": "DevOps", "icon": "⚡", "keywords": ["devops", "deploy", "server", "docker", "ระบบ", "performance", "เซิร์ฟเวอร์"]},
    "clara":     {"name": "Clara",    "role": "CRM", "icon": "💼", "keywords": ["ลูกค้า", "crm", "customer", "sale", "ขาย"]},
    "hugo":      {"name": "Hugo",     "role": "Logistics", "icon": "🚗", "keywords": ["ขนส่ง", "logistics", "fleet", "delivery", "รถ"]},
    "aria":      {"name": "Aria",     "role": "Wellness", "icon": "🧘", "keywords": ["สุขภาพ", "wellness", "health", "fitness", "sleep"]},
    "knights":   {"name": "Knights",  "role": "Security & Monitoring", "icon": "🛡️", "keywords": ["ความปลอดภัย", "security", "monitor", "เฝ้าระวัง", "ตรวจสอบ"]},
    "thomas":    {"name": "Thomas",   "role": "Clinical Orthotics", "icon": "🏥", "keywords": ["คลินิก", "orthotics", "patient", "เท้า", "clinical", "scan"]},
}

class Orchestrator:
    def __init__(self):
        self.task_log = []
        self.agent_states = {aid: {"status": "idle", "last_task": "", "last_active": 0} for aid in AGENTS}

    async def dispatch(self, command: str, source: str = "web") -> dict:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        task_id = f"T{int(time.time())}"
        target_agent = self._select_agent(command)
        agent_info = AGENTS[target_agent]

        self.agent_states[target_agent]["status"] = "working"
        self.agent_states[target_agent]["last_task"] = command[:80]
        self.agent_states[target_agent]["last_active"] = time.time()

        result = {
            "task_id": task_id, "timestamp": timestamp, "source": source, "command": command,
            "agent_id": target_agent, "agent_name": agent_info["name"], "agent_icon": agent_info["icon"],
            "agent_role": agent_info["role"], "status": "dispatched",
            "message": f"{agent_info['icon']} {agent_info['name']} ({agent_info['role']}) → รับงาน: {command[:60]}"
        }
        self.task_log.append(result)

        # บันทึกแบบ async เพื่อไม่ให้เว็บค้าง
        await asyncio.to_thread(self._log_to_obsidian, result)
        await asyncio.to_thread(self._update_agent_note, target_agent, result)

        self.agent_states[target_agent]["status"] = "idle"
        return result

    def _select_agent(self, command: str) -> str:
        cmd_lower = command.lower()
        best_match = "sebastian"
        best_score = 0
        for aid, info in AGENTS.items():
            score = sum(1 for kw in info["keywords"] if kw in cmd_lower)
            if score > best_score:
                best_score = score
                best_match = aid
        return best_match

    def _log_to_obsidian(self, result: dict):
        try:
            os.makedirs(VAULT_PATH, exist_ok=True)
            kanban_path = Path(VAULT_PATH) / "Kanban.md"
            entry = (f"\n{result['agent_icon']} [{result['timestamp']}] **{result['agent_name']}** ← `{result['source']}`: {result['command']}")
            with open(kanban_path, "a", encoding="utf-8") as f: f.write(entry)
        except Exception as e: print(f"[Obsidian Log Error] {e}")

    def _update_agent_note(self, agent_id: str, result: dict):
        try:
            os.makedirs(AGENT_NOTES_PATH, exist_ok=True)
            note_path = Path(AGENT_NOTES_PATH) / f"{agent_id}-tasks.md"
            entry = f"\n- [{result['timestamp']}] `{result['source']}`: {result['command'][:80]}"
            if note_path.exists():
                with open(note_path, "a", encoding="utf-8") as f: f.write(entry)
            else:
                header = f"# {AGENTS[agent_id]['icon']} {AGENTS[agent_id]['name']} — Task Log\n\n## Tasks\n"
                with open(note_path, "w", encoding="utf-8") as f: f.write(header + entry.lstrip())
        except Exception as e: print(f"[Agent Note Error] {e}")

    def get_all_agents(self) -> list:
        return [{"id": aid, **info, **self.agent_states[aid]} for aid, info in AGENTS.items()]

    def get_task_log(self, limit: int = 20) -> list:
        return self.task_log[-limit:]

    def update_agent_status(self, agent_id: str, status: str, result_msg: str = ""):
        self.agent_states[agent_id]["status"] = status
        if result_msg:
            self.agent_states[agent_id]["last_task"] = result_msg[:80]
        self.agent_states[agent_id]["last_active"] = time.time()

orchestrator = Orchestrator()
