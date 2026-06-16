import subprocess, time, socket

# Kill all on port 8787
result = subprocess.run(['powershell', '-NoProfile', '-Command',
    '$c = Get-NetTCPConnection -LocalPort 8787 -EA SilentlyContinue; foreach ($x in $c) { Stop-Process -Id $x.OwningProcess -Force -EA SilentlyContinue; Write-Host "Killed $($x.OwningProcess)" }'],
    capture_output=True, text=True, timeout=10)
print(result.stdout)

time.sleep(3)

# Check
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
try:
    s.bind(('0.0.0.0', 8787))
    s.close()
    print("Port 8787 is FREE")
except Exception as e:
    print(f"Port 8787 still busy: {e}")
    # Show what's holding it
    result2 = subprocess.run(['netstat', '-ano'], capture_output=True, text=True)
    for l in result2.stdout.splitlines():
        if '8787' in l and 'LISTENING' in l:
            print(f"  {l.strip()}")
