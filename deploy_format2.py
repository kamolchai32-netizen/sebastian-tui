import requests
import json
import os

API_KEY = os.environ.get("RENDER_API_KEY", "")
if not API_KEY:
    print("ERROR: Set RENDER_API_KEY environment variable first")
    exit(1)

BASE = "https://api.render.com/v1"
HEADERS = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}

# First: get existing service to see exact format
print("=== Inspect Existing Service ===")
r0 = requests.get(f"{BASE}/services/srv-d7kucnu8bjmc73deinv0", headers=HEADERS)
if r0.status_code == 200:
    existing = r0.json().get("service", {})
    print(f"Keys: {list(existing.keys())}")
    for key in sorted(existing.keys()):
        val = existing[key]
        if isinstance(val, str) and len(val) > 150:
            val = val[:150] + "..."
        if isinstance(val, dict):
            val = json.dumps(val, indent=2)[:300]
        print(f"  {key}: {val}")
else:
    print(f"Failed: {r0.status_code} {r0.text[:300]}")

# Try: exact format from existing service
print("\n=== Attempt: mimic existing service format ===")
payload = {
    "type": "web_service",
    "name": "sebastian-hub",
    "ownerId": "tea-d7ku98e7r5hc73ebk2pg",
    "repo": "https://github.com/kamolchai32-netizen/sebastian-tui",
    "branch": "main",
    "runtime": "python",
    "buildCommand": "pip install -r requirements.txt",
    "startCommand": "uvicorn main_app:app --host 0.0.0.0 --port $PORT",
    "plan": "starter",
    "envVars": [
        {"key": "PYTHON_VERSION", "value": "3.11.15"},
        {"key": "SEBASTIAN_MODE", "value": "cloud"}
    ],
    "healthCheckPath": "/health"
}

r1 = requests.post(f"{BASE}/services", headers=HEADERS, json=payload)
print(f"Status: {r1.status_code}")
if r1.status_code in [200, 201]:
    svc = r1.json().get("service", {})
    print(f"SUCCESS! name={svc.get('name')} id={svc.get('id')}")
else:
    print(f"Error: {r1.text[:500]}")

# Try with serviceDetails wrapper
print("\n=== Attempt: serviceDetails wrapper ===")
payload2 = {
    "serviceDetails": {
        "type": "web_service",
        "name": "sebastian-hub",
        "ownerId": "tea-d7ku98e7r5hc73ebk2pg",
        "repo": "https://github.com/kamolchai32-netizen/sebastian-tui",
        "branch": "main",
        "runtime": "python",
        "buildCommand": "pip install -r requirements.txt",
        "startCommand": "uvicorn main_app:app --host 0.0.0.0 --port $PORT",
        "plan": "starter",
        "envVars": [
            {"key": "PYTHON_VERSION", "value": "3.11.15"}
        ],
        "healthCheckPath": "/health"
    }
}
r2 = requests.post(f"{BASE}/services", headers=HEADERS, json=payload2)
print(f"Status: {r2.status_code}")
if r2.status_code in [200, 201]:
    svc = r2.json().get("service", {})
    print(f"SUCCESS! name={svc.get('name')} id={svc.get('id')}")
else:
    print(f"Error: {r2.text[:500]}")
