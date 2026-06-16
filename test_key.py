import requests
import json

API_KEY = "rnd_b1xs4VVFeVakWhvIn2ZR8MQ4V30y"
BASE = "https://api.render.com/v1"

# Test 1: List services (validates key + gets owner info)
print("=== Test: List Services ===")
r = requests.get(f"{BASE}/services", headers={"Authorization": f"Bearer {API_KEY}"})
print(f"Status: {r.status_code}")
if r.status_code == 200:
    data = r.json()
    for svc in data:
        s = svc.get("service", {})
        print(f"  Service: {s.get('name')} | id: {s.get('id')} | type: {s.get('type')}")
    # Get owner from first service
    if data:
        owner = data[0]["service"].get("ownerId", "N/A")
        print(f"  Owner ID: {owner}")
else:
    print(f"Error: {r.text}")

# Test 2: Get owner info
print("\n=== Test: Owner Info ===")
r2 = requests.get(f"{BASE}/owners", headers={"Authorization": f"Bearer {API_KEY}"})
print(f"Status: {r2.status_code}")
if r2.status_code == 200:
    print(f"Owners: {json.dumps(r2.json(), indent=2)}")
else:
    print(f"Error: {r2.text}")
