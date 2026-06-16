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

# List services
print("=== LIST SERVICES ===")
r = requests.get(f"{BASE}/services?limit=20", headers=HEADERS, timeout=15)
print(f"Status: {r.status_code}")
if r.status_code == 200:
    data = r.json()
    # Print key fields only
    for item in data:
        svc = item.get('service', item)
        print(f"  ID: {svc.get('id')}  Name: {svc.get('name')}  Type: {svc.get('type')}  Owner: {svc.get('ownerId','?')}")
    # Save full response for inspection\n    with open(r'C:\Users\Kamolchai\Desktop\SebastianWebUI\_services.json', 'w') as f:\n        json.dump(data, f, indent=2)\n    print(f"\nSaved full response to _services.json ({len(data)} services)")
else:
    print(f"Error: {r.text[:500]}")
