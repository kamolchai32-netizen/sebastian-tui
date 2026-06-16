$procs = Get-Process -Name 'python','uvicorn','ollama','node' -ErrorAction SilentlyContinue
if ($procs) {
    $procs | Format-Table Id, ProcessName, @{N='MemMB';E={[math]::Round($_.WorkingSet64/1MB,1)}} -AutoSize
} else {
    print "No relevant processes running"
}
