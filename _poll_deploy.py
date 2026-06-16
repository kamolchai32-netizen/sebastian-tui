import requests, json, time

API_KEY = "rnd_b1xs4VVFeVakWhvIn2ZR8MQ4V30y"
BASE = "https://api.render.com/v1"
H = {"Authorization": f"Bearer {API_KEY}", "Accept": "application/json"}
SERVICE_ID = "srv-d8of86ho3t8c73dk2qq0"

print("=== POLLING DEPLOY STATUS ===")
for i in range(40):
    r = requests.get(f"{BASE}/services/{SERVICE_ID}/deploys?limit=3", headers=H, timeout=15)
    deploys = r.json()
    if deploys:
        d = deploys[0].get("deploy", deploys[0])
        status = d.get("status", "?")
        created = d.get("createdAt", "")[:16]
        print(f"[{i*10}s] {status}  (created: {created})")
        if status in ("live", "build_failed", "canceled", "deactivated"):
            print(f"\nFinal: {status}")
            if status == "live":
                print("SERVICE IS LIVE!")
            break
    time.sleep(10)
