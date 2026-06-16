import os, sys
os.chdir(r"C:\Users\Kamolchai\Desktop\SebastianWebUI")

import uvicorn
from fast_app import app

# Force SO_REUSEADDR to override stuck sockets
uvicorn.Config(app, host="0.0.0.0", port=8787, reload=False).check_port = lambda *a, **k: None

server = uvicorn.Server(uvicorn.Config(
    app=app,
    host="0.0.0.0",
    port=8787,
    reload=False,
    log_level="warning",
))

print("[FastAPI] Forcing start on port 8787 (SO_REUSEADDR)...")
sys.stdout.flush()
server.run()
