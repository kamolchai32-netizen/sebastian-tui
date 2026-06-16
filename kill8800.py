import subprocess, time

ps_script = """
$conns = Get-NetTCPConnection -LocalPort 8800 -ErrorAction SilentlyContinue
foreach ($c in $conns) {
    $p = $c.OwningProcess
    Stop-Process -Id $p -Force -ErrorAction SilentlyContinue
    Write-Host "Killed $p"
}
Start-Sleep -Seconds 3
$check = Get-NetTCPConnection -LocalPort 8800 -ErrorAction SilentlyContinue
Write-Host "Remaining on 8800: $($check.Count)"
"""

result = subprocess.run(['powershell', '-NoProfile', '-Command', ps_script], capture_output=True, text=True, timeout=15)
print(result.stdout)
if result.stderr:
    print("ERR:", result.stderr[:200])
