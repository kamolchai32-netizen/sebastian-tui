import requests
import json
import sys

API_KEY = "rnd_b1xs4VVFeVakWhvIn2ZR8MQ4V30y"
BASE = "https://api.render.com/v1"
HEADERS = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}

# Step 1: Validate key — list services
print("=== Step 1: Validate Key ===")
r = requests.get(f"{BASE}/services", headers=HEADERS)
print(f"Status: {r.status_code}")
if r.status_code != 200:
    print(f"FAILED: {r.text}")
    sys.exit(1)

data = r.json()
print(f"Services found: {len(data)}")
for svc in data:
    s = svc.get("service", {})
    print(f"  - {s.get('name')} | id: {s.get('id')} | type: {s.get('type')} | suspended: {s.get('suspended')}")

# Get ownerId
owner_id = None
if data:
    owner_id = data[0]["service"].get("ownerId")
    print(f"\nOwner ID: {owner_id}")

# Step 2: Delete old sebastian-tui service
print("\n=== Step 2: Delete Old Service ===")
old_service_id = None
for svc in data:
    s = svc.get("service", {})
    if "sebastian" in s.get("name", "").lower():
        old_service_id = s.get("id")
        print(f"Found old service: {s.get('name')} ({old_service_id})")
        break

if old_service_id:
    r2 = requests.delete(f"{BASE}/services/{old_service_id}", headers=HEADERS)
    print(f"Delete status: {r2.status_code}")
    if r2.status_code in [200, 204]:
        print("Old service deleted!")
    else:
        print(f"Delete error: {r2.text}")
else:
    print("No old sebastian service found — skipping delete")

# Step 3: Create new Web Service
print("\n=== Step 3: Create New Web Service ===")
payload = {
    "type": "web_service",
    "name": "sebastian-hub",
    "ownerId": owner_id,
    "repo": "https://github.com/kamolchai32-netizen/sebastian-tui",
    "branch": "main",
    "runtime": "python",
    "buildCommand": "pip install -r requirements.txt",
    "startCommand": "uvicorn main_app:app --host 0.0.0.0 --port $PORT",
    "plan": "starter",
    "envVars": [
        {"key": "PYTHON_VERSION", "value": "3.11.15"},
        {"key": "OLLAMA_URL", "value": "http://localhost:11434"},
        {"key": "SEBASTIAN_MODE", "value": "cloud"}
    ],
    "healthCheckPath": "/health"
}

r3 = requests.post(f"{BASE}/services", headers=HEADERS, json=payload)
print(f"Create status: {r3.status_code}")
if r3.status_code in [200, 201]:
    new_svc = r3.json().get("service", {})
    print(f"SUCCESS! New service:")
    print(f"  Name: {new_svc.get('name')}")
    print(f"  ID: {new_svc.get('id')}")
    print(f"  URL: https://{new_svc.get('serviceDetails', {}).get('url', 'N/A')}")
else:
    print(f"Create error: {r3.text}")
    # Try without envVars
    print("\nRetrying without envVars...")
    payload.pop("envVars", None)
    payload.pop("plan", None)
    r4 = requests.post(f"{BASE}/services", headers=HEADERS, json=payload)
    print(f"Retry status: {r4.status_code}")
    if r4.status_code in [200, 201]:
        new_svc = r4.json().get("service", {})
        print(f"SUCCESS! New service:")
        print(f"  Name: {new_svc.get('name')}")
        print(f"  ID: {new_svc.get('id')}")
    else:
        print(f"Retry error: {r4.text}")
