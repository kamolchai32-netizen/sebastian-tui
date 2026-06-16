import requests, json

BASE = "http://localhost:8787"

# QC 1: System Status
print("=== QC 1: System Status ===")
r = requests.get(f"{BASE}/api/system_status")
print(f"Status: {r.status_code}")
print(f"Body: {r.text}")
print()

# QC 2: Agents
print("=== QC 2: Agents ===")
r = requests.get(f"{BASE}/orchestrator/agents")
data = r.json()
print(f"Status: {r.status_code} | Count: {len(data)} agents")
for a in data:
    print(f"  {a['icon']} {a['name']} ({a['role']}) - {a['status']}")
print()

# QC 3: Dispatch
print("=== QC 3: Dispatch ===")
r = requests.post(f"{BASE}/orchestrator/dispatch", json={"command": "ทดสอบระบบ QC", "source": "full_test"})
print(f"Status: {r.status_code}")
print(f"Body: {r.text}")
print()

# QC 4: Tasks (after dispatch)
print("=== QC 4: Tasks ===")
r = requests.get(f"{BASE}/orchestrator/tasks?limit=5")
print(f"Status: {r.status_code}")
print(f"Body: {r.text}")
print()

# QC 5: Chat
print("=== QC 5: Chat ===")
r = requests.post(f"{BASE}/chat", json={"message": "สวัสดี Sebastian คุณทำหน้าที่อะไรบ้าง"})
print(f"Status: {r.status_code}")
print(f"Body: {r.text[:500]}")
print()

# QC 6: Chat with Agent routing
print("=== QC 6: Chat Agent Routing ===")
r = requests.post(f"{BASE}/chat", json={"command": "ช่วยตรวจสอบ bug ในระบบ"})
print(f"Status: {r.status_code}")
print(f"Body: {r.text[:500]}")
print()

print("=== ALL QC COMPLETE ===")
