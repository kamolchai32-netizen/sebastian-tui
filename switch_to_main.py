"""
Switch from Hermes gateway to main_app.py on port 8787.
This stops the old Hermes gateway and starts the new unified app.
"""
import subprocess, time, os, sys, signal

print("=" * 60)
print("Sebastian Hub — Switching to unified port 8787")
print("=" * 60)

# Step 1: Stop Hermes gateway
print("\n[1/4] Stopping Hermes gateway...")
result = subprocess.run(
    ['powershell', '-NoProfile', '-Command',
     'Get-Process -Name "python" -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -match "hermes" } | ForEach-Object { Stop-Process -Id $_.Id -Force; Write-Host "Killed $($_.Id)" }'],
    capture_output=True, text=True, timeout=15
)
print(result.stdout or "No Hermes processes found")
time.sleep(3)

# Step 2: Kill anything else on port 8787
print("\n[2/4] Freeing port 8787...")
result = subprocess.run(
    ['powershell', '-NoProfile', '-Command',
     '$c = Get-NetTCPConnection -LocalPort 8787 -EA SilentlyContinue; foreach ($x in $c) { Stop-Process -Id $x.OwningProcess -Force -EA SilentlyContinue; Write-Host "Killed $($x.OwningProcess)" }'],
    capture_output=True, text=True, timeout=10
)
print(result.stdout or "Port 8787 cleared")
time.sleep(2)

# Step 3: Verify port is free
import socket
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
try:
    s.bind(('0.0.0.0', 8787))
    s.close()
    print("  ✓ Port 8787 is free")
except:
    print("  ✗ Port 8787 still busy!")
    sys.exit(1)

# Step 4: Start main_app.py
print("\n[3/4] Starting main_app.py on port 8787...")
proc = subprocess.Popen(
    ['python', 'main_app.py'],
    cwd=r"C:\Users\Kamolchai\Desktop\SebastianWebUI",
    stdout=open(r'C:\Users\Kamolchai\Desktop\SebastianWebUI\main_app.log', 'w'),
    stderr=subprocess.STDOUT,
    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS
)
print(f"  Started PID: {proc.pid}")
time.sleep(4)

# Step 5: Verify
print("\n[4/4] Verifying...")
try:
    import requests
    r = requests.get('http://127.0.0.1:8787/api/system_status', timeout=5)
    d = r.json()
    if 'cpu' in d:
        print(f"  ✓ Dashboard OK — CPU: {d['cpu']['percent']}%")
    else:
        print(f"  ? Response: {d}")
except Exception as e:
    print(f"  ✗ Error: {e}")

print("\n" + "=" * 60)
print("Done! Access:")
print("  Dashboard: http://10.40.0.228:8787")
print("  Telegram:  Bot should respond to /start")
print("=" * 60)
