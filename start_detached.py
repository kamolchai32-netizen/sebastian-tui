"""Start main_app.py as a fully independent process, detached from Hermes."""
import subprocess, sys, time, socket

DETACHED = 0x00000008
CREATE_NEW_PROCESS_GROUP = 0x00000200

print("Starting main_app.py on port 8787 (detached)...")

proc = subprocess.Popen(
    [sys.executable, 'main_app.py'],
    cwd=r"C:\Users\Kamolchai\Desktop\SebastianWebUI",
    creationflags=DETACHED | CREATE_NEW_PROCESS_GROUP,
    stdout=open(r'C:\Users\Kamolchai\Desktop\SebastianWebUI\main_app.log', 'w'),
    stderr=subprocess.STDOUT,
    close_fds=True,
)

print(f"PID: {proc.pid}")
time.sleep(5)

# Verify
try:
    import requests
    r = requests.get('http://127.0.0.1:8787/api/system_status', timeout=5)
    d = r.json()
    if 'cpu' in d:
        print(f"OK! CPU: {d['cpu']['percent']}% | RAM: {d['memory']['percent']}%")
    else:
        print(f"Response: {d}")
except Exception as e:
    print(f"Error: {e}")
    # Show log
    try:
        with open(r'C:\Users\Kamolchai\Desktop\SebastianWebUI\main_app.log') as f:
            print("LOG:", f.read()[:500])
    except:
        pass
