"""
Sebastian Hub — Main Application (Port 8787)
FastAPI + Telegram Webhook + Dashboard + All APIs
"""
import os
import sys
import asyncio
import logging
from pathlib import Path

# ── Setup ──────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DASHBOARD_DIR = os.path.join(BASE_DIR, "static", "dashboard")

# Load .env file
from dotenv import load_dotenv
load_dotenv(os.path.join(BASE_DIR, ".env"))

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
WEBHOOK_URL = os.getenv("WEBHOOK_URL", "")

# ── FastAPI App ─────────────────────────────────────────────
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import uvicorn

app = FastAPI(title="Sebastian Hub", version="2.1.0")

# ── Static Files (CSS, JS, images) ─────────────────────────
app.mount("/dashboard/static", StaticFiles(directory=DASHBOARD_DIR), name="static")

# Serve root-level assets (CSS, JS) referenced by dashboard HTML
from fastapi.responses import FileResponse as _FR
import os as _os

@app.get("/dashboard/sebastian.css", include_in_schema=False)
async def _css():
    return _FR(_os.path.join(DASHBOARD_DIR, "sebastian.css"))

@app.get("/dashboard/sebastian.js", include_in_schema=False)
async def _js():
    return _FR(_os.path.join(DASHBOARD_DIR, "sebastian.js"))

@app.get("/dashboard/agents.js", include_in_schema=False)
async def _agents_js():
    return _FR(_os.path.join(DASHBOARD_DIR, "agents.js"))

@app.get("/dashboard/tasks.js", include_in_schema=False)
async def _tasks_js():
    return _FR(_os.path.join(DASHBOARD_DIR, "tasks.js"))

@app.get("/dashboard/health.js", include_in_schema=False)
async def _health_js():
    return _FR(_os.path.join(DASHBOARD_DIR, "health.js"))

@app.get("/dashboard/memory.js", include_in_schema=False)
async def _memory_js():
    return _FR(_os.path.join(DASHBOARD_DIR, "memory.js"))

# ── Telegram imports ────────────────────────────────────────
from telegram import Update, Bot
from telegram.ext import (
    Application, CommandHandler, MessageHandler, ContextTypes,
    filters
)

# ── Import orchestrator ─────────────────────────────────────
sys.path.insert(0, BASE_DIR)
from scripts.orchestrator import orchestrator
from agent_dispatcher import dispatcher as agent_dispatcher

# ── Logging ─────────────────────────────────────────────────
logging.basicConfig(level=logging.INFO)
log = logging.getLogger("sebastian")

# ═══════════════════════════════════════════════════════════════
# TELEGRAM BOT HANDLERS
# ═══════════════════════════════════════════════════════════════

async def telegram_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    welcome = f"""🤖 ยินดีต้อนรับสู่ Sebastian Hub!

Dashboard: เปิด browser ไปที่ port 8787
สถานะ: /status
Agent ทั้งหมด: /agents
ช่วยเหลือ: /help"""
    await update.message.reply_text(welcome)

async def telegram_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command"""
    help_text = """📋 คำสั่งที่ใช้ได้:
/agents — ดูสถานะ Agent ทั้ง 10 ตัว
/status — ดูสถานะระบบ
/tasks — ดู task log
/dispatch <คำสั่ง> — ส่งงานไปยัง Agent
/chat <ข้อความ> — คุยกับ Sebastian"""
    await update.message.reply_text(help_text)

async def telegram_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /status command — real system metrics"""
    import psutil, os as _os
    cpu = psutil.cpu_percent(interval=0)
    vm = psutil.virtual_memory()
    disk_path = 'C:\\' if _os.name == 'nt' else '/'
    try:
        disk = psutil.disk_usage(disk_path)
        disk_pct = disk.percent
    except:
        disk_pct = 0
    agents = orchestrator.get_all_agents()
    active = sum(1 for a in agents if a.get('status') != 'offline')
    
    text = f"""📊 สถานะระบบ
🖥️ CPU: {cpu}%
💾 RAM: {vm.used/(1024**3):.1f}/{vm.total/(1024**3):.1f}GB ({vm.percent}%)
💿 Disk: {disk_pct}%
🤖 Agents: {active}/{len(agents)} active"""
    await update.message.reply_text(text)

async def telegram_agents(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /agents command"""
    agents = orchestrator.get_all_agents()
    lines = ["🤖 Agent Fleet:"]
    for a in agents:
        status = "🟢" if a['status'] == 'idle' else "🟡" if a['status'] == 'working' else "🔴"
        lines.append(f"{status} {a['icon']} {a['name']} — {a['role']}")
    await update.message.reply_text("\n".join(lines))

async def telegram_tasks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /tasks command"""
    tasks = orchestrator.get_task_log(5)
    if not tasks:
        await update.message.reply_text("📋 ไม่มี tasks")
        return
    lines = ["📋 ล่าสุด:"]
    for t in tasks:
        lines.append(f"• {t.get('agent_icon','')} {t.get('agent_name','')}: {t.get('command','')[:40]}")
    await update.message.reply_text("\n".join(lines))

async def telegram_dispatch(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /dispatch <command>"""
    cmd = " ".join(context.args) if context.args else ""
    if not cmd:
        # Try to get text after /dispatch
        text = update.message.text.replace("/dispatch", "").strip()
        if text:
            cmd = text
        else:
            await update.message.reply_text("⚠️ ใช้: /dispatch <คำสั่ง>")
            return
    
    result = await orchestrator.dispatch(cmd, source="telegram")
    text = f"{result['agent_icon']} {result['agent_name']}: {result['message']}"
    await update.message.reply_text(text)

async def telegram_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle regular chat messages — dispatch to orchestrator"""
    text = update.message.text.strip()
    if not text:
        return
    
    # Send typing
    await update.message.chat.send_action(action="typing")
    
    # Dispatch to best agent
    result = await orchestrator.dispatch(text, source="telegram")
    
    # Try to get Ollama response
    try:
        import requests as req, os as _os
        ollama_url = _os.environ.get("OLLAMA_URL", "http://localhost:11434")
        prompt = f"คุณคือ Sebastian Orchestrator ของระบบ Sebastian Hub ใช้ข้อมูลนี้ตอบสั้นๆ: {result['message']}\n\nผู้ใช้ถาม: {text}\n\nตอบสั้นๆเป็นภาษาไทย:"
        resp = req.post(f'{ollama_url}/api/generate', json={
            'model': 'llama3.2:3b',
            'prompt': prompt,
            'stream': False,
            'options': {'num_predict': 256, 'temperature': 0.7}
        }, timeout=30)
        ai_text = resp.json().get('response', '').strip()
        if ai_text:
            await update.message.reply_text(ai_text)
            return
    except Exception as e:
        log.warning(f"Ollama error: {e}")
    
    # Fallback
    await update.message.reply_text(result['message'])

# ═══════════════════════════════════════════════════════════════
# FASTAPI ROUTES — Dashboard Pages
# ═══════════════════════════════════════════════════════════════

@app.get("/", response_class=HTMLResponse)
async def index():
    return FileResponse(os.path.join(DASHBOARD_DIR, "index.html"), media_type="text/html")

@app.get("/agents.html", response_class=HTMLResponse)
async def agents_page():
    return FileResponse(os.path.join(DASHBOARD_DIR, "agents.html"), media_type="text/html")

@app.get("/tasks.html", response_class=HTMLResponse)
async def tasks_page():
    return FileResponse(os.path.join(DASHBOARD_DIR, "tasks.html"), media_type="text/html")

@app.get("/memory.html", response_class=HTMLResponse)
async def memory_page():
    return FileResponse(os.path.join(DASHBOARD_DIR, "memory.html"), media_type="text/html")

@app.get("/health.html", response_class=HTMLResponse)
async def health_page():
    return FileResponse(os.path.join(DASHBOARD_DIR, "health.html"), media_type="text/html")

@app.get("/settings.html", response_class=HTMLResponse)
async def settings_page():
    return FileResponse(os.path.join(DASHBOARD_DIR, "settings.html"), media_type="text/html")

# ═══════════════════════════════════════════════════════════════
# API ENDPOINTS
# ═══════════════════════════════════════════════════════════════

@app.get("/api/system_status")
@app.get("/api/health")
async def system_status():
    """Real system metrics via psutil"""
    import datetime, os as _os
    
    try:
        import psutil
        cpu_percent = psutil.cpu_percent(interval=0)
        vm = psutil.virtual_memory()
        disk_path = 'C:\\' if _os.name == 'nt' else '/'
        try:
            disk = psutil.disk_usage(disk_path)
            disk_data = {'used_gb': round(disk.used/(1024**3),1), 'total_gb': round(disk.total/(1024**3),1), 'percent': disk.percent}
        except Exception:
            disk_data = {'used_gb': 0, 'total_gb': 0, 'percent': 0}
        net = psutil.net_io_counters()
        procs = len(psutil.pids())
        cpu_cores = psutil.cpu_count(False)
        cpu_threads = psutil.cpu_count(True)
    except Exception:
        cpu_percent = 0
        vm = type('obj', (object,), {'used': 0, 'total': 0, 'percent': 0})()
        disk_data = {'used_gb': 0, 'total_gb': 0, 'percent': 0}
        net = type('obj', (object,), {'bytes_sent': 0, 'bytes_recv': 0})()
        procs = 0
        cpu_cores = 0
        cpu_threads = 0
    
    ollama_status = 'offline'
    ollama_models = []
    ollama_url = _os.environ.get("OLLAMA_URL", "")
    if ollama_url:
        try:
            import requests as req
            r = req.get(f'{ollama_url}/api/tags', timeout=2)
            if r.status_code == 200:
                ollama_status = 'connected'
                ollama_models = [m.get('name', '') for m in r.json().get('models', [])]
        except:
            pass
    
    agents = orchestrator.get_all_agents()
    active = sum(1 for a in agents if a.get('status') != 'offline')
    working = sum(1 for a in agents if a.get('status') == 'working')
    
    return JSONResponse({
        'status': 'operational' if ollama_status == 'connected' else 'degraded',
        'timestamp': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'cpu': {'percent': cpu_percent, 'cores': cpu_cores, 'threads': cpu_threads},
        'memory': {'used_gb': round(vm.used/(1024**3),1), 'total_gb': round(vm.total/(1024**3),1), 'percent': vm.percent},
        'disk': disk_data,
        'network': {'sent_mb': round(net.bytes_sent/(1024**2),1), 'recv_mb': round(net.bytes_recv/(1024**2),1)},
        'process_count': procs,
        'ollama': {'status': ollama_status, 'models': ollama_models},
        'agents': {'total': len(agents), 'active': active, 'working': working},
    })

@app.get("/health")
async def health():
    """Simple health check for Render"""
    return JSONResponse({"status": "ok", "service": "sebastian-hub"})

@app.post("/orchestrator/dispatch")
async def dispatch_cmd(request: Request):
    data = await request.json()
    cmd = data.get('command', '').strip()
    if not cmd:
        return JSONResponse({'error': 'no command'}), 400
    result = await orchestrator.dispatch(cmd, source=data.get('source', 'web'))
    return JSONResponse(result)

@app.get("/orchestrator/agents")
async def get_agents():
    return JSONResponse(orchestrator.get_all_agents())

@app.get("/orchestrator/tasks")
async def get_tasks(limit: int = 20):
    return JSONResponse(orchestrator.get_task_log(limit))

@app.get("/orchestrator/agents/{agent_id}")
async def get_agent(agent_id: str):
    agents = orchestrator.get_all_agents()
    agent = next((a for a in agents if a.get('id') == agent_id), None)
    if not agent:
        return JSONResponse({'error': 'not found'}), 404
    return JSONResponse(agent)

@app.post("/orchestrator/agent/{agent_id}/command")
async def agent_cmd(agent_id: str, request: Request):
    data = await request.json()
    cmd = data.get('command', '').strip()
    if not cmd:
        return JSONResponse({'error': 'no command'}), 400
    result = await orchestrator.dispatch(cmd, source=f"web-{agent_id}")
    return JSONResponse(result)

@app.get("/api/obsidian/notes")
async def list_notes():
    import glob
    vault = os.environ.get("VAULT_PATH", os.path.join(BASE_DIR, "data", "vault"))
    try:
        files = sorted(glob.glob(os.path.join(vault, "*.md")))
        notes = [{"file": os.path.basename(f), "size": os.path.getsize(f),
                  "modified": os.path.getmtime(f)} for f in files]
        return JSONResponse(notes)
    except Exception as e:
        return JSONResponse({"error": str(e)}), 500

@app.get("/api/obsidian/note/{filename:path}")
async def read_note(filename: str):
    vault = os.environ.get("VAULT_PATH", os.path.join(BASE_DIR, "data", "vault"))
    if ".." in filename or "/" in filename or "\\" in filename:
        return JSONResponse({"error": "invalid"}), 400
    filepath = os.path.join(vault, filename)
    if not os.path.exists(filepath):
        return JSONResponse({"error": "not found"}), 404
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return JSONResponse({"content": f.read(), "file": filename})
    except Exception as e:
        return JSONResponse({"error": str(e)}), 500

# ═══════════════════════════════════════════════════════════════
# TELEGRAM WEBHOOK
# ═══════════════════════════════════════════════════════════════

telegram_app = None

@app.post("/webhook")
async def webhook(request: Request):
    """Receive Telegram updates via webhook"""
    global telegram_app
    if telegram_app is None:
        return JSONResponse({"error": "telegram not initialized"}), 503
    
    data = await request.json()
    update = Update.de_json(data, telegram_app.bot)
    await telegram_app.process_update(update)
    return JSONResponse({"ok": True})

@app.get("/webhook/info")
async def webhook_info():
    """Get webhook status"""
    try:
        import requests as req
        r = req.get(f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/getWebhookInfo")
        return JSONResponse(r.json())
    except:
        return JSONResponse({"error": "failed"})

@app.post("/webhook/setup")
async def setup_webhook():
    """Set Telegram webhook URL"""
    import requests as req
    if not WEBHOOK_URL:
        return JSONResponse({"error": "WEBHOOK_URL not set"}), 400
    webhook_endpoint = f"{WEBHOOK_URL.rstrip('/')}/webhook"
    r = req.post(f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/setWebhook", 
                 json={"url": webhook_endpoint, "allowed_updates": ["message"]})
    return JSONResponse(r.json())

@app.post("/webhook/remove")
async def remove_webhook():
    """Remove Telegram webhook"""
    import requests as req
    r = req.post(f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/deleteWebhook")
    return JSONResponse(r.json())

# ═══════════════════════════════════════════════════════════════
# STARTUP — Initialize Telegram bot with long polling
# ═══════════════════════════════════════════════════════════════

async def setup_telegram():
    """Initialize Telegram bot with long polling (works without public URL)"""
    global telegram_app
    
    if not TELEGRAM_TOKEN:
        log.warning("No Telegram token, skipping bot setup")
        return
    
    telegram_app = Application.builder().token(TELEGRAM_TOKEN).build()
    
    # Register handlers
    telegram_app.add_handler(CommandHandler("start", telegram_start))
    telegram_app.add_handler(CommandHandler("help", telegram_help))
    telegram_app.add_handler(CommandHandler("status", telegram_status))
    telegram_app.add_handler(CommandHandler("agents", telegram_agents))
    telegram_app.add_handler(CommandHandler("tasks", telegram_tasks))
    telegram_app.add_handler(CommandHandler("dispatch", telegram_dispatch))
    telegram_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, telegram_chat))
    
    await telegram_app.initialize()
    await telegram_app.start()
    
    # Start polling in background
    await telegram_app.updater.start_polling(drop_pending_updates=True)
    log.info("Telegram bot started with polling")

@app.on_event("startup")
async def startup():
    asyncio.create_task(setup_telegram())

@app.on_event("shutdown")
async def shutdown():
    if telegram_app:
        await telegram_app.updater.stop()
        await telegram_app.stop()
        await telegram_app.shutdown()

# ═══════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8787))
    log.info(f"Starting Sebastian Hub on port {port}...")
    uvicorn.run(app, host="0.0.0.0", port=port, log_level="info",
                reload=False, access_log=True)
