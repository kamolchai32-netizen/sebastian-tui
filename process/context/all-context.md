# Sebastian Hub - Project Context

## Overview
Sebastian Hub is an AI Orchestrator system designed to manage specialized AI agents and automate workflow tasks. It acts as the central intelligence ("Sebastian") coordinating 10 specialized domain agents.

## Stack & Architecture
- **Backend:** FastAPI (port 8787).
- **AI Engine:** Ollama (model: `llama3.2:3b`) at `http://localhost:11434`.
- **Frontend:** HTML dashboard served at `/`.
- **Agent Orchestrator:** Manages 10 specialized roles:
  - 🧠 Sebastian (Orchestrator)
  - 💰 Arthur (Finance/Architect)
  - 🛡️ Maxwell (QA)
  - 🎨 Leo (Content/Design)
  - ⚡ Nova (DevOps)
  - 💼 Clara (CRM)
  - 🚗 Hugo (Logistics)
  - 🧘 Aria (Wellness)
  - 🛡️ Knights (Security)
  - 🏥 Thomas (Clinical)
- **Persistence/Knowledge Base:** Obsidian Vault at `D:/MyVault/Sebastian/`.

## Key Patterns
- **Task Dispatching:** Automatic routing via `AgentDispatcher` using keyword mapping (e.g., "money" -> Arthur, "deploy" -> Nova).
- **Communication:** Thai language responses are strictly enforced in the orchestrator prompts.
- **Integration:** Monitors real-world status via Kanban and QC logs stored in Obsidian.

## Routing
- `/orchestrator/dispatch`: Primary endpoint for task delegation.
- `/chat`: General interaction with Sebastian.
- `/api/system_status`: Health check for Ollama and agent availability.
