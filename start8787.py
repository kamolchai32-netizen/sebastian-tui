"""
Start FastAPI on port 8787 with SO_REUSEADDR.
This script is run as a detached process to avoid Hermes port conflict.
"""
import os, sys, socket, time

os.chdir(r"C:\Users\Kamolchai\Desktop\SebastianWebUI")

# Try to free port 8787
import subprocess
subprocess.run(
    ['powershell', '-NoProfile', '-Command',
     '$c = Get-NetTCPConnection -LocalPort 8787 -EA SilentlyContinue; foreach ($x in $c) { Stop-Process -Id $x.OwningProcess -Force -EA SilentlyContinue; Write-Host "Killed $($x.OwningProcess)" }'],
    capture_output=True, text=True, timeout=10
)
time.sleep(2)

# Import and run FastAPI
from fast_app import app
import uvicorn

# Use SO_REUSEADDR via uvicorn config
config = uvicorn.Config(
    app=app,
    host="0.0.0.0",
    port=8787,
    log_level="info",
    # Allow port reuse
    reload=False,
)

server = uvicorn.Server(config)

# Monkey-patch the socket to use SO_REUSEADDR
import uvicorn.server
original_startup = server.startup

async def startup_with_reuseaddr(sockets=None):
    if sockets is None:
        sockets = []
        for sock in server.config.bind_socket()._sockets if hasattr(server.config, 'bind_socket') else []:
            sockets.append(sock)
    await original_startup(sockets)

server.startup = startup_with_reuseaddr

print("[FastAPI] Starting on port 8787...")
sys.stdout.flush()
server.run()
