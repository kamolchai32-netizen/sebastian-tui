"""Final QC — verify all endpoints on both local and cloud"""
import requests, json, sys

LOCAL = "http://localhost:8787"
CLOUD = "https://sebastian-hub.onrender.com"

def test_base(url, name):
    print(f"\n{'='*50}")
    print(f"  {name}: {url}")
    print(f"{'='*50}")
    
    tests = []
    
    # 1. Root
    try:
        r = requests.get(f"{url}/", timeout=10)
        tests.append(("GET /", r.status_code, "OK" if r.status_code == 200 else f"FAIL: {r.status_code}"))
    except Exception as e:
        tests.append(("GET /", "ERR", str(e)[:50]))
    
    # 2. Health
    try:
        r = requests.get(f"{url}/health", timeout=10)
        tests.append(("GET /health", r.status_code, "OK" if r.status_code == 200 else f"FAIL: {r.status_code}"))
    except Exception as e:
        tests.append(("GET /health", "ERR", str(e)[:50]))
    
    # 3. API system_status
    try:
        r = requests.get(f"{url}/api/system_status", timeout=10)
        tests.append(("GET /api/system_status", r.status_code, "OK" if r.status_code == 200 else f"FAIL: {r.status_code}"))
    except Exception as e:
        tests.append(("GET /api/system_status", "ERR", str(e)[:50]))
    
    # 4. Agents list
    try:
        r = requests.get(f"{url}/orchestrator/agents", timeout=10)
        data = r.json()
        count = len(data) if isinstance(data, list) else 0
        tests.append(("GET /orchestrator/agents", r.status_code, f"OK ({count} agents)" if count == 10 else f"FAIL: {count} agents"))
    except Exception as e:
        tests.append(("GET /orchestrator/agents", "ERR", str(e)[:50]))
    
    # 5. Tasks list
    try:
        r = requests.get(f"{url}/orchestrator/tasks", timeout=10)
        tests.append(("GET /orchestrator/tasks", r.status_code, "OK" if r.status_code == 200 else f"FAIL: {r.status_code}"))
    except Exception as e:
        tests.append(("GET /orchestrator/tasks", "ERR", str(e)[:50]))
    
    # 6. Dispatch
    try:
        r = requests.post(f"{url}/orchestrator/dispatch", json={"command": "สถานะระบบ", "source": "qc"}, timeout=10)
        data = r.json()
        has_agent = 'agent_name' in data
        tests.append(("POST /orchestrator/dispatch", r.status_code, "OK" if has_agent else f"FAIL: {data}"))
    except Exception as e:
        tests.append(("POST /orchestrator/dispatch", "ERR", str(e)[:50]))
    
    # 7. Static files (CSS)
    try:
        r = requests.get(f"{url}/dashboard/sebastian.css", timeout=10)
        tests.append(("GET /dashboard/sebastian.css", r.status_code, "OK" if r.status_code == 200 else f"FAIL: {r.status_code}"))
    except Exception as e:
        tests.append(("GET /dashboard/sebastian.css", "ERR", str(e)[:50]))
    
    # 8. Dashboard pages
    for page in ["agents.html", "tasks.html", "memory.html", "health.html", "settings.html"]:
        try:
            r = requests.get(f"{url}/{page}", timeout=10)
            tests.append((f"GET /{page}", r.status_code, "OK" if r.status_code == 200 else f"FAIL: {r.status_code}"))
        except Exception as e:
            tests.append((f"GET /{page}", "ERR", str(e)[:50]))
    
    # Print results
    passed = sum(1 for _, code, msg in tests if "OK" in msg)
    failed = len(tests) - passed
    
    for endpoint, code, msg in tests:
        icon = "✅" if "OK" in msg else "❌"
        print(f"  {icon} {endpoint}: {code} — {msg}")
    
    print(f"\n  Result: {passed}/{len(tests)} passed")
    return passed, len(tests)

# Run tests
print("🔍 SEBASTIAN HUB — FINAL QC")
print("=" * 50)

local_pass, local_total = test_base(LOCAL, "LOCAL")
cloud_pass, cloud_total = test_base(CLOUD, "CLOUD (Render)")

print(f"\n{'='*50}")
print(f"  TOTAL: {local_pass + cloud_pass}/{local_total + cloud_total} passed")
if local_pass + cloud_pass == local_total + cloud_total:
    print("  🎉 ALL TESTS PASSED!")
else:
    print(f"  ⚠️  {local_total + cloud_total - local_pass - cloud_pass} test(s) failed")
print(f"{'='*50}")
