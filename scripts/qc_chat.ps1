$body = '{"message":"สวัสดี Sebastian คุณทำหน้าที่อะไรบ้าง"}'
$resp = Invoke-WebRequest -Uri 'http://localhost:8787/chat' -Method POST -Body ([System.Text.Encoding]::UTF8.GetBytes($body)) -ContentType 'application/json; charset=utf-8' -UseBasicParsing
$resp.Content
