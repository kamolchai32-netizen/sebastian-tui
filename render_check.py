import json, urllib.request, urllib.error, os, sys

KEY = os.environ.get("RENDER_API_KEY", "")
if not KEY:
    # Read from command line arg
    if len(sys.argv) > 1:
        KEY = sys.argv[1]
    else:
        print("Usage: python render_check.py <API_KEY>")
        print("   or: set RENDER_API_KEY=xxx && python render_check.py")
        sys.exit(1)

API = "https://api.render.com/v1"

def call(method, path, data=None):
    url = f"{API}{path}"
    body = json.dumps(data).encode() if data else None
    headers = {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"}
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return {"error": True, "code": e.code, "body": e.read().decode()}

print("=== SERVICES ===")
print(json.dumps(call("GET", "/services"), indent=2))
print("=== OWNERS ===")
print(json.dumps(call("GET", "/owners"), indent=2))
