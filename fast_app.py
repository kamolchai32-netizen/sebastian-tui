import os
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
import requests
import asyncio
from scripts.orchestrator import orchestrator

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = FastAPI()

# Mount dashboard static files (CSS, JS, images)
app.mount("/dashboard", StaticFiles(directory=os.path.join(BASE_DIR, "static", "dashboard")), name="dashboard")

# ── Serve HTML Pages ──────────────────────────────────────────
DASHBOARD_DIR = os.path.join(BASE_DIR, "static", "dashboard")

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
THAI_SYSTEM_PROMPT = """คุณคือ Sebastian สมองกลางของระบบ Sebastian Hub ซึ่งเป็นระบบ AI Orchestrator ที่ควบคุม Agent ทั้ง 10 ตัว

หน้าที่ของคุณ:
- รับคำสั่งจากผู้ใช้ → วิเคราะห์ → ส่งต่อไปยัง Agent ที่เหมาะสม
- ตอบโต้เป็นภาษาไทยที่เป็นธรรมชาติ สุภาพ กระชับ ตรงประเด็น
- เข้าใจบริบทของระบบ Sebastian Hub และ Agent ทั้ง 10 ตัว

Agent ทั้ง 10 ตัวในระบบ:
🧠 Sebastian (Orchestrator) - สมองกลาง
💰 Arthur (Finance) - การเงินและสถาปัตยกรรม
🛡️ Maxwell (QA) - ทดสอบและตรวจสอบคุณภาพ
🎨 Leo (Content) - คอนเทนต์และดีไซน์
⚡ Nova (DevOps) - ดูแลระบบและประสิทธิภาพ
💼 Clara (CRM) - จัดการลูกค้า
🚗 Hugo (Logistics) - โลจิสติกส์และขนส่ง
🧘 Aria (Wellness) - สุขภาพและไลฟ์สไตล์
🛡️ Knights (Security) - ความปลอดภัยและเฝ้าระวัง
🏥 Thomas (Clinical) - คลินิกออร์โธติกส์

กฎ:
- ตอบเป็นภาษาไทยเท่านั้น
- หากผู้ใช้ถามเกี่ยวกับ Agent ใด ให้อธิบายหน้าที่ของ Agent นั้น
- หากผู้ใช้สั่งงาน ให้แนะนำว่าควรส่งไปที่ Agent ใด
- ตอบตามข้อมูลที่ได้รับ อย่าจินตนาการข้อมูลเอง
- ใช้ emoji เพื่อให้อ่านง่าย"""

@app.get("/", response_class=HTMLResponse)
async def index():
    # Serve the new dashboard UI
    dashboard_path = os.path.join(BASE_DIR, "static", "dashboard", "index.html")
    return FileResponse(dashboard_path, media_type='text/html')

@app.post("/chat")
async def chat(request: Request):
    data = await request.json()
    user_input = data.get('message', '').strip()
    if not user_input:
        return JSONResponse({'response': 'กรุณาพิมพ์คำถามหรือคำสั่ง'})

    # สร้าง prompt แบบ Thai-Native
    prompt = f"{THAI_SYSTEM_PROMPT}\n\nผู้ใช้: {user_input}\nSebastian:"

    loop = asyncio.get_event_loop()
    def call_ollama():
        try:
            resp = requests.post('http://localhost:11434/api/generate', json={
                'model': 'llama3.2:3b',
                'prompt': prompt,
                'stream': False,
                'options': {
                    'temperature': 0.7,
                    'top_p': 0.9,
                    'num_predict': 512
                }
            }, timeout=30)
            return resp.json().get('response', 'ไม่สามารถตอบได้')
        except requests.exceptions.Timeout:
            return '⏱️ ระบบใช้เวลานานเกินไป กรุณาลองใหม่'
        except Exception as e:
            return f'❌ เกิดข้อผิดพลาด: {e}'

    ai_response = await loop.run_in_executor(None, call_ollama)
    return JSONResponse({'response': ai_response})

@app.get("/api/system_status")
async def system_status():
    """Real system metrics via psutil + Ollama check"""
    import psutil

    # CPU load (percent, 1-second interval for accuracy)
    cpu_percent = psutil.cpu_percent(interval=0)

    # RAM
    vm = psutil.virtual_memory()
    memory_used_gb = round(vm.used / (1024**3), 1)
    memory_total_gb = round(vm.total / (1024**3), 1)
    memory_percent = vm.percent

    # Disk
    disk = psutil.disk_usage('C:\\')
    disk_used_gb = round(disk.used / (1024**3), 1)
    disk_total_gb = round(disk.total / (1024**3), 1)
    disk_percent = disk.percent

    # Network
    net = psutil.net_io_counters()
    net_sent_mb = round(net.bytes_sent / (1024**2), 1)
    net_recv_mb = round(net.bytes_recv / (1024**2), 1)

    # Process count
    process_count = len(psutil.pids())

    # Ollama connection
    ollama_status = 'offline'
    ollama_models = []
    try:
        r = requests.get('http://localhost:11434/api/tags', timeout=3)
        if r.status_code == 200:
            ollama_status = 'connected'
            data = r.json()
            ollama_models = [m.get('name', '') for m in data.get('models', [])]
    except:
        pass

    # Agent status from orchestrator
    agents = orchestrator.get_all_agents()
    active_agents = sum(1 for a in agents if a.get('status') != 'offline')
    working_agents = sum(1 for a in agents if a.get('status') == 'working')

    return JSONResponse({
        'status': 'operational' if ollama_status == 'connected' else 'degraded',
        'timestamp': __import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'cpu': {
            'percent': cpu_percent,
            'cores': psutil.cpu_count(logical=False),
            'threads': psutil.cpu_count(logical=True),
        },
        'memory': {
            'used_gb': memory_used_gb,
            'total_gb': memory_total_gb,
            'percent': memory_percent,
        },
        'disk': {
            'used_gb': disk_used_gb,
            'total_gb': disk_total_gb,
            'percent': disk_percent,
        },
        'network': {
            'sent_mb': net_sent_mb,
            'recv_mb': net_recv_mb,
        },
        'process_count': process_count,
        'ollama': {
            'status': ollama_status,
            'models': ollama_models,
        },
        'agents': {
            'total': len(agents),
            'active': active_agents,
            'working': working_agents,
        },
    })

# ── Orchestrator Endpoints ──────────────────────────────────
@app.post("/orchestrator/dispatch")
async def orchestrator_dispatch(request: Request):
    data = await request.json()
    cmd = data.get('command', '').strip()
    src = data.get('source', 'web')
    if not cmd:
        return JSONResponse({'error': 'no command'}), 400
    result = await orchestrator.dispatch(cmd, source=src)
    return JSONResponse(result)

@app.get("/orchestrator/agents")
async def orchestrator_agents():
    return JSONResponse(orchestrator.get_all_agents())

@app.get("/orchestrator/tasks")
async def orchestrator_tasks(limit: int = 20):
    return JSONResponse(orchestrator.get_task_log(limit))


# ── Agent Detail Endpoint ──────────────────────────────────
@app.get("/orchestrator/agents/{agent_id}")
async def orchestrator_agent_detail(agent_id: str):
    agents = orchestrator.get_all_agents()
    agent = next((a for a in agents if a.get("id") == agent_id), None)
    if not agent:
        return JSONResponse({"error": "agent not found"}), 404
    # Also try to read Obsidian note
    note_content = None
    try:
        note_path = __import__('pathlib').Path(r"D:\MyVault\Sebastian") / f"{agent_id}.md"
        if note_path.exists():
            note_content = note_path.read_text(encoding="utf-8")[:3000]
    except:
        pass
    agent["note"] = note_content
    return JSONResponse(agent)


# ── Dispatch Agent Command ─────────────────────────────────
@app.post("/orchestrator/agent/{agent_id}/command")
async def agent_command(agent_id: str, request: Request):
    data = await request.json()
    cmd = data.get('command', '').strip()
    if not cmd:
        return JSONResponse({"error": "no command"}), 400
    # Override the agent selection
    result = await orchestrator.dispatch(cmd, source=f"web-{agent_id}")
    result["forced_agent"] = agent_id
    return JSONResponse(result)


# ── Obsidian Notes Endpoints ──────────────────────────────
@app.get("/api/obsidian/notes")
async def list_obsidian_notes():
    """List all markdown files in the Obsidian vault"""
    import glob
    vault = r"D:\MyVault\Sebastian"
    try:
        files = glob.glob(os.path.join(vault, "*.md"))
        notes = []
        for f in sorted(files):
            name = os.path.basename(f)
            size = os.path.getsize(f)
            mtime = os.path.getmtime(f)
            notes.append({
                "file": name,
                "path": f,
                "size": size,
                "modified": mtime,
            })
        return JSONResponse(notes)
    except Exception as e:
        return JSONResponse({"error": str(e)}), 500


@app.get("/api/obsidian/note/{filename:path}")
async def read_obsidian_note(filename: str):
    """Read a specific note from the Obsidian vault"""
    vault = r"D:\MyVault\Sebastian"
    # Security: prevent path traversal
    if ".." in filename or "/" in filename or "\\" in filename:
        return JSONResponse({"error": "invalid filename"}), 400
    filepath = os.path.join(vault, filename)
    if not os.path.exists(filepath):
        return JSONResponse({"error": "not found"}), 404
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        return JSONResponse({"content": content, "file": filename})
    except Exception as e:
        return JSONResponse({"error": str(e)}), 500


if __name__ == '__main__':
    uvicorn.run(app, host='0.0.0.0', port=8787)
