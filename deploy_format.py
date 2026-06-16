import requests
import json

API_KEY = "***YOUR***KEY***HERE***"
BASE = "https://api.render.com/v1"
HEADERS = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}

# Try creating with different formats
# Format 1: with serviceDetails
print("=== Attempt 1: with serviceDetails ===")
payload1 = {
    "type": "web_service",
    "name": "sebastian-hub",
    "ownerId": "tea-d7ku98e7r5hc73ebk2pg",
    "serviceDetails": {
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
    },
    "envVars": [
        {"key": "PYTHON_VERSION", "value": "3.11.15"}
    ]
}
r1 = requests.post(f"{BASE}/services", headers=HEADERS, json=payload1)
print(f"Status: {r1.status_code}")
if r1.status_code in [200, 201]:
    svc = r1.json().get("service", {})
    print(f"SUCCESS! name={svc.get('name')} id={svc.get('id')}")
else:
    print(f"Error: {r1.text[:500]}")

# Format 2: flat fields (like existing service)
print("\n=== Attempt 2: flat fields like existing service ===")
# First get existing service to see format
r0 = requests.get(f"{BASE}/services/srv-d7kucnu8bjmc73deinv0", headers=HEADERS)
if r0.status_code == 200:
    existing = r0.json().get("service", {})
    print(f"Existing service format: {json.dumps({k: type(v).__name__ for k, v in existing.items()}, indent=2)}")
    # Print non-sensitive fields
    for key in existing:
        if key not in ["id", "ownerId"]:
            val = existing[key]
            if isinstance(val, str) and len(val) > 100:
                val = val[:100] + "..."
            print(f"  {key}: {val}")

# Format 3: minimal
print("\n=== Attempt 3: minimal with serviceDetails ===")
payload3 = {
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
r3 = requests.post(f"{BASE}/services", headers=HEADERS, json=payload3)
print(f"Status: {r3.status_code}")
if r3.status_code in [200, 201]:
    svc = r3.json().get("service", {})
    print(f"SUCCESS! name={svc.get('name')} id={svc.get('id')}")
else:
    print(f"Error: {r3.text[:500]}")
