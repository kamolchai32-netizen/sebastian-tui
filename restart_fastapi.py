import subprocess, time, os

# Kill old FastAPI on 8800
os.system('powershell -NoProfile -Command "Get-NetTCPConnection -LocalPort 8800 -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }"')

time.sleep(3)

# Start new FastAPI as a detached process (not child of this session)
# Using CREATE_NEW_PROCESS_GROUP + DETACHED_PROCESS
startupinfo = subprocess.STARTUPINFO()
startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW

proc = subprocess.Popen(
    ['python', '-c', 
     'from fast_app import app; import uvicorn; uvicorn.run(app, host="0.0.0.0", port=8800, log_level="warning")'],
    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS,
    stdout=open(r'C:\Users\Kamolchai\Desktop\SebastianWebUI\fastapi_new.log', 'w'),
    stderr=subprocess.STDOUT,
    startupinfo=startupinfo
)

print(f"Started FastAPI PID: {proc.pid}")
time.sleep(3)

# Verify
import requests
try:
    r = requests.get('http://127.0.0.1:8800/api/system_status', timeout=5)
    d = r.json()
    if 'cpu' in d:
        print(f"FastAPI OK - CPU: {d['cpu']['percent']}%")
    else:
        print(f"Response: {d}")
except Exception as e:
    print(f"Error: {e}")
