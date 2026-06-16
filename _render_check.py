import json, sys
try:
    import requests
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'requests', '-q'])
    import requests

API_KEY = "rnd_MqpYoPxoYc5gbLiin8mXCxRT42c9"
BASE = "https://api.render.com/v1"
HEADERS = {
    "Accept": "application/json",
    "Content-Type": "application/json",
    "Authorization": f"Bearer {API_KEY}"
}

# Step 1: List services to verify key works + find ownerId
print("=== LIST SERVICES ===")
r = requests.get(f"{BASE}/services?limit=5", headers=HEADERS, timeout=15)
print(f"Status: {r.status_code}")
if r.status_code == 200:
    data = r.json()
    print(json.dumps(data, indent=2)[:1000])
    # Extract ownerId from first service if available
    if data and len(data) > 0:
        svc = data[0].get('service', data[0])
        owner_id = svc.get('ownerId', '')
        print(f"\nOwnerId from existing service: {owner_id}")
else:
    print(f"Error: {r.text[:500]}")
    # Try listing owners
    print("\n=== TRY LIST OWNERS ===")
    r2 = requests.get(f"{BASE}/owners", headers=HEADERS, timeout=15)
    print(f"Status: {r2.status_code}")
    print(r2.text[:500])
