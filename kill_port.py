import subprocess, time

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
print(result.stdout)
if result.stderr:
    print("STDERR:", result.stderr[:200])
