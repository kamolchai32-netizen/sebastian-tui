"""
Fresh FastAPI starter - binds with SO_REUSEADDR to override old socket.
Then serves ALL new code including multi-page support.
"""
import os, sys, time
os.chdir(r"C:\Users\Kamolchai\Desktop\SebastianWebUI")

# Kill old port 8800 listener via kernel trick
import subprocess
subprocess.run(['powershell', '-NoProfile', '-Command', 
    '$c = Get-NetTCPConnection -LocalPort 8800 -EA SilentlyContinue; if ($c) { $c | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -EA SilentlyContinue } }'],
    capture_output=True, text=True, timeout=10)
time.sleep(3)

# Verify port is free
import socket
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
try:
    s.bind(('0.0.0.0', 8800))
    s.close()
    print("[OK] Port 8800 freed")
except Exception as e:
    print(f"[WARN] Port 8800 still busy: {e}")

# Start FastAPI with new code
import uvicorn
from fast_app import app
print("[OK] Starting FastAPI 2.1 on port 8800...")
sys.stdout.flush()
uvicorn.run(app, host='0.0.0.0', port=8800, log_level='info')
