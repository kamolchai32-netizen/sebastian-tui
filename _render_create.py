import json, sys, subprocess, os

API_KEY = os.environ.get("RENDER_KEY", "")
if not API_KEY:
    print("ERROR: Set RENDER_KEY env var first")
    sys.exit(1)

BASE = "https://api.render.com/v1"
HEADERS = {
    "Accept": "application/json",
    "Content-Type": "application/json",
    "Authorization": f"Bearer {API_KEY}"
}

try:
    import requests
except ImportError:
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'requests', '-q'])
    import requests

OWNER_ID = "tea-d7ku98e7r5hc73ebk2pg"
OLD_SERVICE_ID = "srv-d8eo3bho3t8c73fm4v0g"
REPO = "https://github.com/kamolchai32-netizen/sebastian-tui"
BRANCH = "master"

# Step 1: Delete old service
print(f"=== DELETE OLD SERVICE: {OLD_SERVICE_ID} ===")
r = requests.delete(f"{BASE}/services/{OLD_SERVICE_ID}", headers=HEADERS, timeout=15)
print(f"Status: {r.status_code}")
if r.status_code in (200, 204):
    print("Old service deleted!")
else:
    print(f"Delete response: {r.text[:300]}")

# Step 2: Create new web service
print(f"\n=== CREATE NEW WEB SERVICE ===")
body = {
    "type": "web_service",
    "name": "sebastian-hub",
    "ownerId": OWNER_ID,
    "repo": REPO,
    "branch": BRANCH,
    "autoDeploy": "yes",
    "serviceDetails": {
        "buildCommand": "pip install -r requirements.txt",
        "startCommand": "uvicorn main_app:app --host 0.0.0.0 --port $PORT",
        "healthCheckPath": "/api/system_status",
        "plan": "free"
    },
    "envVars": [
        {"key": "PYTHON_VERSION", "value": "3.11.0"}
    ]
}

r = requests.post(f"{BASE}/services", headers=HEADERS, json=body, timeout=15)
print(f"Status: {r.status_code}")

if r.status_code in (200, 201):
    data = r.json()
    svc = data.get('service', data)
    slug = svc.get('slug', '')
    print(f"\nSERVICE CREATED!")
    print(f"  ID: {svc.get('id')}")
    print(f"  Name: {svc.get('name')}")
    print(f"  URL: https://{slug}.onrender.com")
    print(f"  Dashboard: {svc.get('dashboardUrl', '')}")
    details = svc.get('serviceDetails', {})
    print(f"  Build: {details.get('buildCommand', '')}")
    print(f"  Start: {details.get('startCommand', '')}")
    with open(r'C:\Users\Kamolchai\Desktop\SebastianWebUI\_new_service.json', 'w') as f:
        json.dump(data, f, indent=2)
    print(f"\nSaved to _new_service.json")
else:
    print(f"Error response: {r.text[:500]}")
