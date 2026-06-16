import subprocess, time

# Step 1: Kill ALL processes on port 8787
ps_script = """
$conns = Get-NetTCPConnection -LocalPort 8787 -ErrorAction SilentlyContinue
$pids = $conns | Select-Object -ExpandProperty OwningProcess -Unique
$myPid = $PID
foreach ($p in $pids) {
    if ($p -ne $myPid) {
        Stop-Process -Id $p -Force -ErrorAction SilentlyContinue
        Write-Host "Killed $p"
    }
}
Start-Sleep -Seconds 3
$remaining = Get-NetTCPConnection -LocalPort 8787 -ErrorAction SilentlyContinue
Write-Host "Remaining on 8787: $($remaining.Count)"
"""

result = subprocess.run(['powershell', '-NoProfile', '-Command', ps_script], capture_output=True, text=True, timeout=20)
print("Step 1 - Kill old processes:")
print(result.stdout)
if result.stderr:
    print("STDERR:", result.stderr[:200])

# Step 2: Also kill any python processes running app.py or static_server.py
ps_script2 = """
$procs = Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'app\\.py|static_server\\.py|fast_app\\.py' }
foreach ($pr in $procs) {
    Stop-Process -Id $pr.ProcessId -Force -ErrorAction SilentlyContinue
    Write-Host "Killed $($pr.ProcessId): $($pr.CommandLine.Substring(0, [Math]::Min(80, $pr.CommandLine.Length)))"
}
"""
result2 = subprocess.run(['powershell', '-NoProfile', '-Command', ps_script2], capture_output=True, text=True, timeout=15)
print("Step 2 - Kill app.py/static_server.py:")
print(result2.stdout)
if result2.stderr:
    print("STDERR:", result2.stderr[:200])

time.sleep(2)

# Step 3: Verify port 8787 is free
result3 = subprocess.run(['netstat', '-ano'], capture_output=True, text=True)
remaining = [l for l in result3.stdout.splitlines() if '8787' in l and 'LISTENING' in l]
print(f"Step 3 - Port 8787 listeners: {len(remaining)}")
