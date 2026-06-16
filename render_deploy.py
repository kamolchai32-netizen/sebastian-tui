"""
Render Deploy Script — Sebastian Hub
Usage: set RENDER_API_KEY=your_key && python render_deploy.py
"""
import os
import sys
import json
import urllib.request
import urllib.error

RENDER_API_KEY = os.environ.get("RENDER_API_KEY", "")
RENDER_API = "https://api.render.com/v1"

if not RENDER_API_KEY:
    print("❌ ERROR: Set RENDER_API_KEY environment variable first")
    print("   PowerShell: $env:RENDER_API_KEY='rnd_xxx'")
    print("   CMD: set RENDER_API_KEY=rnd_xxx")
    sys.exit(1)

def api(method, path, data=None):
    url = f"{RENDER_API}{path}"
    body = json.dumps(data).encode() if data else None
    headers = {
        "Authorization": f"Bearer {RENDER_API_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        err_body = e.read().decode()
        print(f"❌ HTTP {e.code}: {err_body}")
        return None

def main():
    print("🔍 Step 1: Verify API key — list existing services")
    services = api("GET", "/services")
    if services is None:
        sys.exit(1)
    
    print(f"   Found {len(services)} service(s)")
    for s in services:
        svc_id = s.get("service", {}).get("id", "?")
        svc_name = s.get("service", {}).get("name", "?")
        svc_type = s.get("service", {}).get("type", "?")
        print(f"   - [{svc_type}] {svc_name} (id: {svc_id})")

    # Check if sebastian-hub already exists
    existing = [s for s in services if s.get("service", {}).get("name") == "sebastian-hub"]
    if existing:
        print("\n⚠️  'sebastian-hub' already exists — skipping creation")
        svc = existing[0]["service"]
        print(f"   ID: {svc['id']}")
        print(f"   URL: {svc.get('url', 'N/A')}")
        return

    print("\n🚀 Step 2: Create new Web Service")
    payload = {
        "type": "web_service",
        "name": "sebastian-hub",
        "ownerId": "",  # Will be filled from account
        "repo": "",     # Will use manual deploy
        "branch": "main",
        "runtime": "python",
        "buildCommand": "pip install -r requirements.txt",
        "startCommand": "uvicorn main_app:app --host 0.0.0.0 --port $PORT",
        "plan": "free",
        "region": "singapore",
        "envVars": [
            {"key": "PYTHON_VERSION", "value": "3.11.0"}
        ],
        "serviceDetails": {
            "pullRequestPreviewsEnabled": False,
            "healthCheckPath": "/api/health"
        }
    }

    # First, get owner info
    print("   Getting account info...")
    account = api("GET", "/owners")
    if account and len(account) > 0:
        owner_id = account[0].get("id", "")
        payload["ownerId"] = owner_id
        print(f"   Owner: {account[0].get('name', '?')} (id: {owner_id})")

    result = api("POST", "/services", payload)
    if result:
        svc = result.get("service", result)
        print(f"\n✅ Service created!")
        print(f"   ID: {svc.get('id', '?')}")
        print(f"   Name: {svc.get('name', '?')}")
        print(f"   URL: {svc.get('url', '?')}")
        print(f"\n📋 Next steps:")
        print(f"   1. Connect GitHub repo in Render dashboard")
        print(f"   2. Or use 'Deploy a repository' with your repo URL")
    else:
        print("\n❌ Failed to create service — check errors above")

if __name__ == "__main__":
    main()
