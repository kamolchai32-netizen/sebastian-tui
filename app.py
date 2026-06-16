import os
import subprocess
import requests
from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

@app.route('/')
def index():
    return send_from_directory(BASE_DIR, 'dashboard.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_input = request.json.get('message')
    prompt = f"ตอบคำถามเป็นภาษาไทยเท่านั้น: {user_input}"
    try:
        resp = requests.post('http://localhost:11434/api/generate', json={
            'model': 'llama3.2:3b',
            'prompt': prompt,
            'stream': False
        })
        ai = resp.json().get('response', 'ไม่สามารถตอบได้')
    except Exception as e:
        ai = f"Error: {e}"
    return jsonify({'response': ai})

@app.route('/run', methods=['POST'])
def run_cmd():
    data = request.get_json()
    cmd = data.get('command')
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
        return result.stdout or result.stderr
    except Exception as e:
        return str(e)

@app.route('/api/obsidian/kanban')
def kanban():
    try:
        with open('D:/MyVault/Sebastian/Kanban.md', 'r', encoding='utf-8') as f:
            return f.read()
    except:
        return 'ไม่พบข้อมูล Kanban'

@app.route('/api/qc')
def qc():
    try:
        with open('D:/MyVault/Sebastian/QC-Logs.md', 'r', encoding='utf-8') as f:
            return ''.join(f.readlines()[-10:])
    except:
        return 'ไม่พบข้อมูล QC'

@app.route('/api/system_status')
def system_status():
    return jsonify({'status': 'operational', 'agents_active': True, 'ollama': 'connected'})


# ── Orchestrator Endpoints ──────────────────────────────────
from scripts.orchestrator import orchestrator

@app.route('/orchestrator/dispatch', methods=['POST'])
def orchestrator_dispatch():
    import asyncio
    data = request.get_json(silent=True) or {}
    cmd = data.get('command', '').strip()
    src = data.get('source', 'web')
    if not cmd: return jsonify({'error': 'no command'}), 400
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None
    if loop and loop.is_running():
        import concurrent.futures
        with concurrent.futures.ThreadPoolExecutor() as pool:
            result = pool.submit(lambda: asyncio.run(orchestrator.dispatch(cmd, source=src))).result()
    else:
        result = asyncio.run(orchestrator.dispatch(cmd, source=src))
    return jsonify(result)

@app.route('/orchestrator/agents', methods=['GET'])
def orchestrator_agents():
    return jsonify(orchestrator.get_all_agents())

@app.route('/orchestrator/tasks', methods=['GET'])
def orchestrator_tasks():
    limit = int(request.args.get('limit', 20))
    return jsonify(orchestrator.get_task_log(limit))


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8787)
