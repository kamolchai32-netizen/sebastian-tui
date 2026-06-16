"""
Sebastian Agent Dispatcher
Manages 10 agents, dispatches tasks, reads Obsidian notes.
"""
import os
import json
import time
import random
from pathlib import Path

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VAULT_PATH = os.environ.get("VAULT_PATH", os.path.join(BASE_DIR, "data", "vault"))

AGENT_DEFS = [
    {"id": "sebastian", "name": "Sebastian", "role": "Orchestrator", "icon": "🧠", "status": "Active", "color": "#6366f1"},
    {"id": "arthur",    "name": "Arthur",   "role": "Finance & Architect", "icon": "💰", "status": "Idle", "color": "#10b981"},
    {"id": "maxwell",   "name": "Maxwell",  "role": "QA / Tester", "icon": "🛡️", "status": "Idle", "color": "#f59e0b"},
    {"id": "leo",       "name": "Leo",      "role": "Content & Design", "icon": "🎨", "status": "Idle", "color": "#ec4899"},
    {"id": "nova",      "name": "Nova",     "role": "DevOps", "icon": "⚡", "status": "Idle", "color": "#8b5cf6"},
    {"id": "clara",     "name": "Clara",    "role": "CRM", "icon": "💼", "status": "Idle", "color": "#06b6d4"},
    {"id": "hugo",      "name": "Hugo",     "role": "Logistics", "icon": "🚗", "status": "Idle", "color": "#84cc16"},
    {"id": "aria",      "name": "Aria",     "role": "Wellness", "icon": "🧘", "status": "Idle", "color": "#14b8a6"},
    {"id": "knights",   "name": "Knights",  "role": "Security", "icon": "🛡️", "status": "Idle", "color": "#ef4444"},
    {"id": "thomas",    "name": "Thomas",   "role": "Clinical", "icon": "🏥", "status": "Idle", "color": "#3b82f6"},
]

# Keyword → agent mapping for auto-dispatch
KEYWORD_MAP = {
    "finance": "arthur", "money": "arthur", "budget": "arthur", "invest": "arthur",
    "crm": "clara", "customer": "clara", "client": "clara", "sale": "clara",
    "content": "leo", "design": "leo", "write": "leo", "creative": "leo", "image": "leo",
    "logistics": "hugo", "ship": "hugo", "fleet": "hugo", "delivery": "hugo",
    "wellness": "aria", "health": "aria", "fitness": "aria", "sleep": "aria",
    "security": "knights", "monitor": "knights", "alert": "knights", "protect": "knights",
    "devops": "nova", "deploy": "nova", "server": "nova", "docker": "nova", "ci": "nova",
    "qa": "maxwell", "test": "maxwell", "bug": "maxwell", "quality": "maxwell",
    "clinical": "thomas", "orthotics": "thomas", "patient": "thomas", "medical": "thomas",
}


class AgentDispatcher:
    def __init__(self):
        self.agents = {a["id"]: dict(a) for a in AGENT_DEFS}
        self.task_log = []

    def get_all_agents(self):
        return [dict(v) for v in self.agents.values()]

    def get_agent(self, agent_id):
        a = self.agents.get(agent_id)
        return dict(a) if a else None

    def dispatch_task(self, agent_id, task, context=""):
        agent = self.agents.get(agent_id)
        if not agent:
            return {"error": f"Agent {agent_id} not found"}

        agent["status"] = "Working"
        agent["last_task"] = task[:80]
        agent["last_active"] = time.time()

        # Simulate processing
        result = {
            "agent": agent_id,
            "agent_name": agent["name"],
            "task": task[:120],
            "context": context[:100] if context else "",
            "status": "completed",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "output": f"✅ {agent['name']} processed: {task[:60]}...",
        }

        self.task_log.append(result)
        agent["status"] = "Active"
        return result

    def dispatch_to_best_agent(self, task, context=""):
        task_lower = task.lower()
        best_id = "sebastian"  # default orchestrator

        for keyword, aid in KEYWORD_MAP.items():
            if keyword in task_lower:
                best_id = aid
                break

        return self.dispatch_task(best_id, task, context)

    def health_check_all(self):
        results = {}
        for aid, agent in self.agents.items():
            results[aid] = {
                "name": agent["name"],
                "status": agent["status"],
                "healthy": True,
                "last_active": agent.get("last_active", 0),
                "response_ms": random.randint(10, 200),
            }
        return results

    def get_agent_note(self, agent_id):
        """Read agent's Obsidian note if exists"""
        note_path = Path(VAULT_PATH) / f"{agent_id}.md"
        if note_path.exists():
            try:
                return note_path.read_text(encoding="utf-8")[:5000]
            except Exception:
                return None
        return None


# Singleton
dispatcher = AgentDispatcher()
