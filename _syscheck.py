import subprocess, json, sys

# Processes
ps_cmd = r"Get-Process -Name python,uvicorn,node,ollama -ErrorAction SilentlyContinue | Select-Object Id, ProcessName, @{N='MemMB';E={[math]::Round($_.WorkingSet64/1MB,1)}} | ConvertTo-Json"
result = subprocess.run(['powershell', '-NoProfile', '-Command', ps_cmd], capture_output=True, text=True)
print("=== Processes ===")
if result.returncode == 0 and result.stdout.strip():
    try:
        procs = json.loads(result.stdout)
        if isinstance(procs, dict):
            procs = [procs]
        for p in procs:
            print(f"  PID {p['Id']}: {p['ProcessName']} ({p['MemMB']} MB)")
    except:
        print(f"  Parse error: {result.stdout[:200]}")
else:
    print("  No matching processes or error")
    if result.stderr:
        print(f"  stderr: {result.stderr[:200]}")

# Disk
ps_cmd2 = r"Get-CimInstance Win32_LogicalDisk -Filter 'DriveType=3' | Select-Object DeviceID, @{N='FreeGB';E={[math]::Round($_.FreeSpace/1GB,1)}}, @{N='TotalGB';E={[math]::Round($_.Size/1GB,1)}} | ConvertTo-Json"
result2 = subprocess.run(['powershell', '-NoProfile', '-Command', ps_cmd2], capture_output=True, text=True)
print("\n=== Disk ===")
if result2.returncode == 0 and result2.stdout.strip():
    try:
        disks = json.loads(result2.stdout)
        if isinstance(disks, dict):
            disks = [disks]
        for d in disks:
            print(f"  {d['DeviceID']} Free: {d['FreeGB']}GB / {d['TotalGB']}GB ({round(d['FreeGB']/d['TotalGB']*100)}% free)")
    except:
        print(f"  Parse error: {result2.stdout[:200]}")

# RAM
ps_cmd3 = r"Get-CimInstance Win32_OperatingSystem | Select-Object @{N='TotalGB';E={[math]::Round($_.TotalVisibleMemorySize/1MB,1)}}, @{N='FreeGB';E={[math]::Round($_.FreePhysicalMemory/1MB,1)}} | ConvertTo-Json"
result3 = subprocess.run(['powershell', '-NoProfile', '-Command', ps_cmd3], capture_output=True, text=True)
print("\n=== RAM ===")
if result3.returncode == 0 and result3.stdout.strip():
    try:
        ram = json.loads(result3.stdout)
        used = round(ram['TotalGB'] - ram['FreeGB'], 1)
        pct = round(used / ram['TotalGB'] * 100)
        print(f"  Used: {used}GB / {ram['TotalGB']}GB ({pct}%) | Free: {ram['FreeGB']}GB")
    except:
        print(f"  Parse error: {result3.stdout[:200]}")

# CPU
result4 = subprocess.run(['powershell', '-NoProfile', '-Command', r"(Get-CimInstance Win32_Processor).LoadPercentage"], capture_output=True, text=True)
print(f"\n=== CPU ===\n  Load: {result4.stdout.strip()}%")
