$body = '{"command":"ทดสอบระบบ QC","source":"full_test"}'
$resp = Invoke-WebRequest -Uri 'http://localhost:8787/orchestrator/dispatch' -Method POST -Body ([System.Text.Encoding]::UTF8.GetBytes($body)) -ContentType 'application/json; charset=utf-8' -UseBasicParsing
$resp.Content
