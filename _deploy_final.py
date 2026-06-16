import json, sys, subprocess, os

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

OWNER_ID = "tea-d7ku98e7r5hc73ebk2pg"
REPO = "https://github.com/kamolchai32-netizen/sebastian-tui"
BRANCH = "master"

# Check if sebastian-hub already exists
print("=== CHECK EXISTING SERVICES ===")
r = requests.get(f"{BASE}/services?limit=20", headers=HEADERS, timeout=15)
existing = r.json()
sebastian_id = None
for item in existing:
    svc = item.get('service', item)
    name = svc.get('name', '')
    print(f"  {name} | id: {svc.get('id')} | suspended: {svc.get('suspended')}")
    if 'sebastian' in name.lower():
        sebastian_id = svc.get('id')

if sebastian_id:
    print(f"\nSebastian service already exists: {sebastian_id}")
    print("Triggering redeploy...")
    r2 = requests.post(f"{BASE}/services/{sebastian_id}/deploys", headers=HEADERS, timeout=15)
    print(f"Deploy status: {r2.status_code}")
    if r2.status_code in (200, 201):
        d = r2.json()
        print(f"Deploy ID: {d.get('id', 'N/A')}")
        print("Deploy triggered! Check dashboard for progress.")
    else:
        print(f"Deploy error: {r2.text[:300]}")
else:
    print("\n=== CREATE NEW WEB SERVICE ===")
    # Match the format from the existing service
    body = {
        "type": "web_service",
        "name": "sebastian-hub",
        "ownerId": OWNER_ID,
        "repo": REPO,
        "branch": BRANCH,
        "autoDeploy": "yes",
        "serviceDetails": {
            "env": "python",
            "envSpecificDetails": {
                "buildCommand": "pip install -r requirements.txt",
                "startCommand": "uvicorn main_app:app --host 0.0.0.0 --port $PORT"
            },
            "plan": "free",
            "region": "virginia",
            "healthCheckPath": "/api/system_status"
        }
    }
    
    r3 = requests.post(f"{BASE}/services", headers=HEADERS, json=body, timeout=15)
    print(f"Create status: {r3.status_code}")
    
    if r3.status_code in (200, 201):
        data = r3.json()
        svc = data.get('service', data)
        slug = svc.get('slug', '')
        sid = svc.get('id', '')
        print(f"\n✅ SERVICE CREATED!")
        print(f"  ID: {sid}")
        print(f"  Name: {svc.get('name')}")
        print(f"  URL: https://{slug}.onrender.com")
        print(f"  Dashboard: {svc.get('dashboardUrl', '')}")
        
        # Save service info
        with open(r'C:\Users\Kamolchai\Desktop\SebastianWebUI\_new_service.json', 'w') as f:
            json.dump(data, f, indent=2)
        print(f"\nSaved to _new_service.json")
        
        # Trigger first deploy
        print("\n=== TRIGGER FIRST DEPLOY ===")
        r4 = requests.post(f"{BASE}/services/{sid}/deploys", headers=HEADERS, timeout=15)
        print(f"Deploy status: {r4.status_code}")
        if r4.status_code in (200, 201):
            d = r4.json()
            print(f"Deploy ID: {d.get('id', 'N/A')}")
            print("Deploy triggered! Build will start shortly.")
        else:
            print(f"Deploy error: {r4.text[:300]}")
    else:
        print(f"Error response: {r3.text[:500]}")
        
        # Retry without serviceDetails.plan
        print("\nRetrying with minimal format...")
        body2 = {
            "type": "web_service",
            "name": "sebastian-hub",
            "ownerId": OWNER_ID,
            "repo": REPO,
            "branch": BRANCH,
            "autoDeploy": "yes",
            "serviceDetails": {
                "env": "python",
                "envSpecificDetails": {
                    "buildCommand": "pip install -r requirements.txt",
                    "startCommand": "uvicorn main_app:app --host 0.0.0.0 --port $PORT"
                }
            }
        }
        r5 = requests.post(f"{BASE}/services", headers=HEADERS, json=body2, timeout=15)
        print(f"Retry status: {r5.status_code}")
        if r5.status_code in (200, 201):
            data = r5.json()
            svc = data.get('service', data)
            print(f"\n✅ SERVICE CREATED!")
            print(f"  ID: {svc.get('id')}")
            print(f"  Name: {svc.get('name')}")
            print(f"  URL: https://{svc.get('slug', '')}.onrender.com")
        else:
            print(f"Retry error: {r5.text[:500]}")
