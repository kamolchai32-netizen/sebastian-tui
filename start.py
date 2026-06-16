"""
Sebastian AI — Simple Launcher v3
Ollama check → Start WebUI → Open browser → Keep alive
"""
import subprocess
import sys
import os
import time
import socket
import webbrowser

DIR = os.path.dirname(os.path.abspath(__file__))
PORT = 8787
URL = f"http://localhost:{PORT}"
PYTHON = sys.executable


def is_port_open(port):
    try:
        s = socket.socket()
        s.settimeout(1)
        r = s.connect_ex(("127.0.0.1", port))
        s.close()
        return r == 0
    except:
        return False


def kill_port(port):
    os.system(f'cmd /c "taskkill /F /IM python.exe /FI \"WINDOWTITLE eq webui-*\" 2>nul"')
    try:
        subprocess.run(
            ["powershell", "-Command",
             f"Get-NetTCPConnection -LocalPort {port} -ErrorAction SilentlyContinue "
             f"| ForEach-Object {{ Stop-Process -Id $_.OwningProcess -Force }}"],
            capture_output=True, timeout=8
        )
    except:
        pass
    time.sleep(1)


def check_ollama():
    try:
        import urllib.request
        req = urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=3)
        return req.status == 200
    except:
        return False


def main():
    print("=" * 50)
    print("  Sebastian AI — Launcher v3")
    print("=" * 50)

    # Check Ollama
    print("\n[1/4] Checking Ollama...")
    if check_ollama():
        print("  Ollama: Online ✓")
    else:
        print("  Ollama: Offline (starting...)")
        subprocess.Popen(
            ["cmd", "/c", "start", "/B", "ollama", "serve"],
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
        )
        time.sleep(3)
        if check_ollama():
            print("  Ollama: Started ✓")
        else:
            print("  Ollama: Still offline (optional, continuing...)")

    # Clean old
    print(f"\n[2/4] Cleaning port {PORT}...")
    if is_port_open(PORT):
        kill_port(PORT)
        print("  Killed old process")
    else:
        print("  Port clear")

    # Start WebUI
    print(f"\n[3/4] Starting WebUI on port {PORT}...")
    log_file = os.path.join(DIR, "logs", "webui_latest.log")
    os.makedirs(os.path.join(DIR, "logs"), exist_ok=True)
    log = open(log_file, "w", encoding="utf-8")

    proc = subprocess.Popen(
        [PYTHON, "app.py", str(PORT)],
        cwd=DIR, stdout=log, stderr=subprocess.STDOUT,
        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
    )
    print(f"  PID: {proc.pid}")

    # Wait
    for i in range(20):
        time.sleep(1)
        if is_port_open(PORT):
            print(f"  WebUI ready in {i + 1}s ✓")
            break
        if proc.poll() is not None:
            print(f"  WebUI exited early! Check {log_file}")
            log.close()
            return
        print(f"  Waiting... ({i + 1}s)")
    else:
        print("  TIMEOUT — check logs")
        log.close()
        return

    # Open browser
    print(f"\n[4/4] Opening browser → {URL}")
    webbrowser.open(URL)

    print("\n" + "=" * 50)
    print(f"  ✅ Sebastian AI is running at {URL}")
    print("  Press Ctrl+C to stop")
    print("=" * 50)

    try:
        proc.wait()
    except KeyboardInterrupt:
        print("\nShutting down...")
        proc.terminate()
        proc.wait(timeout=5)
    finally:
        log.close()


if __name__ == "__main__":
    main()
