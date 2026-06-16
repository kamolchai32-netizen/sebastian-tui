import json, sys, subprocess

API_KEY = "rnd_b1xs4VVFeVakWhvIn2ZR8MQ4V30y"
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

# Step 1: Test key + list existing services
print("=== TEST API KEY ===")
r = requests.get(f"{BASE}/services?limit=20", headers=HEADERS, timeout=15)
print(f"Status: {r.status_code}")

if r.status_code == 200:
    data = r.json()
    print(f"Key works! Found {len(data)} services:")
    owner_id = None
    for item in data:
        svc = item.get('service', item)
        if not owner_id:
            owner_id = svc.get('ownerId', '')
        print(f"  ID: {svc.get('id')}  Name: {svc.get('name')}  Type: {svc.get('type')}  Repo: {svc.get('repo','?')}")
    print(f"\nOwnerId: {owner_id}")
    
    # Save for reference
    with open(r'C:\Users\Kamolchai\Desktop\SebastianWebUI\_services.json', 'w') as f:
        json.dump({"ownerId": owner_id, "services": data}, f, indent=2)
else:
    print(f"Error: {r.text[:500]}")
