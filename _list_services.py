import subprocess, json, sys

# List services to find ownerId
result = subprocess.run(
    ['powershell', '-NoProfile', '-Command',
     '$headers = @{ "Accept" = "application/json"; "Authorization" = "Bearer rnd_MqpYoPxoYc5gbLiin8mXCxRT42c9" }; '
     '$resp = Invoke-RestMethod -Uri "https://api.render.com/v1/services?limit=1" -Method GET -Headers $headers; '
     '$resp | ConvertToJson -Depth 5'],
    capture_output=True, text=True
)
print("STDOUT:", result.stdout[:2000])
print("STDERR:", result.stderr[:500])
print("RC:", result.returncode)
