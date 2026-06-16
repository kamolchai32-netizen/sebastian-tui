$json = Get-Content 'C:\Users\Kamolchai\Desktop\SebastianWebUI\render_deploy.json' -Raw
$body = $json | ConvertFrom-Json
$body | Add-Member -NotePropertyName 'ownerId' -NotePropertyValue 'tea-d7ku98e7r5hc73ebk2pg'
$bodyJson = $body | ConvertTo-Json -Depth 5

$headers = @{
    'Accept' = 'application/json'
    'Content-Type' = 'application/json'
    'Authorization' = 'Bearer rnd_MqpYoPxoYc5gbLiin8mXCxRT42c9'
}

try {
    $resp = Invoke-RestMethod -Uri 'https://api.render.com/v1/services' -Method POST -Headers $headers -Body ([System.Text.Encoding]::UTF8.GetBytes($bodyJson))
    $resp | ConvertTo-Json -Depth 5
} catch {
    $stream = $_.Exception.Response.GetResponseStream()
    $reader = New-Object System.IO.StreamReader($stream)
    $errorBody = $reader.ReadToEnd()
    Write-Output "Status: $($_.Exception.Response.StatusCode)"
    Write-Output "Error: $errorBody"
}
