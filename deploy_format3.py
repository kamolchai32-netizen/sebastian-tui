import requests
import json
import os

API_KEY = os.environ.get("RENDER_API_KEY", "")
if not API_KEY:
    print("ERROR: Set RENDER_API_KEY first")
    exit(1)

BASE = "https://api.render.com/v1"
HEADERS = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}

# Get existing service for reference
print("=== Existing Service Detail ===")
r0 = requests.get(f"{BASE}/services/srv-d7kucnu8bjmc73deinv0", headers=HEADERS)
if r0.status_code == 200:
    svc = r0.json()
    # Print full JSON keys at top level
    print(f"Top-level keys: {list(svc.keys())}")
    if "service" in svc:
        s = svc["service"]
        print(f"Service keys: {list(s.keys())}")
        for k in sorted(s.keys()):
            v = s[k]
            if isinstance(v, str) and len(v) > 200:
                v = v[:200] + "..."
            if isinstance(v, dict):
                v = json.dumps(v)[:300]
            print(f"  {k}: {v}")
else:
    print(f"Failed: {r0.status_code}")

# Try: serviceDetails with ownerId inside
print("\n=== Attempt: serviceDetails with ownerId ===")
payload = {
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
            {"key": "PYTHON_VERSION", "value": "3.11.15"},
            {"key": "SEBASTIAN_MODE", "value": "cloud"}
        ],
        "healthCheckPath": "/health"
    }
}
r1 = requests.post(f"{BASE}/services", headers=HEADERS, json=payload)
print(f"Status: {r1.status_code}")
if r1.status_code in [200, 201]:
    svc = r1.json().get("service", {})
    print(f"SUCCESS! name={svc.get('name')} id={svc.get('id')}")
else:
    print(f"Error: {r1.text[:500]}")

# Try: everything flat including ownerId + serviceDetails fields
print("\n=== Attempt: flat with all fields ===")
payload2 = {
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
    "healthCheckPath": "/health",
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
