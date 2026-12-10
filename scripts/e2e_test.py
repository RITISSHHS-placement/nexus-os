#!/usr/bin/env python3
"""NEXUS OS — End-to-end feature verification suite.

Drives the live API through every feature using only the standard library
(urllib for HTTP + multipart, raw socket for the WebSocket handshake + frames).
Usage:  python3 scripts/e2e_test.py [BASE_URL]      (default http://localhost:8000)
"""
import base64
import io
import json
import os
import secrets
import socket
import struct
import sys
import time
import urllib.error
import urllib.request
import uuid

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"

PASS, FAIL = [], []


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    mark = "\033[32m✓\033[0m" if cond else "\033[31m✗\033[0m"
    print(f"  {mark} {name}" + (f"  — {detail}" if detail and not cond else ""))


def req(method, path, token=None, json_body=None, data=None, headers=None, expect_json=True):
    url = BASE + path
    hdrs = dict(headers or {})
    body = None
    if json_body is not None:
        body = json.dumps(json_body).encode()
        hdrs["Content-Type"] = "application/json"
    elif data is not None:
        body = data
    if token:
        hdrs["Authorization"] = f"Bearer {token}"
    r = urllib.request.Request(url, data=body, method=method, headers=hdrs)
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            raw = resp.read()
            return resp.status, (json.loads(raw) if expect_json and raw else raw)
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, raw


def multipart_upload(path, token, files):
    """files: list of (fieldname, filename, content_bytes, mime)"""
    boundary = uuid.uuid4().hex
    buf = io.BytesIO()
    for field, fname, content, mime in files:
        buf.write(f"--{boundary}\r\n".encode())
        buf.write(
            f'Content-Disposition: form-data; name="{field}"; filename="{fname}"\r\n'.encode()
        )
        buf.write(f"Content-Type: {mime}\r\n\r\n".encode())
        buf.write(content)
        buf.write(b"\r\n")
    buf.write(f"--{boundary}--\r\n".encode())
    payload = buf.getvalue()
    return req(
        "POST", path, token=token, data=payload,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )


# ── WebSocket test via raw socket (RFC 6455 handshake + one text frame) ──
def ws_test(token, mission_uuid, timeout=10):
    host = BASE.split("//")[1].split(":")[0]
    port = int(BASE.split(":")[-1] or 80)
    try:
        s = socket.create_connection((host, port), timeout=timeout)
    except Exception as e:
        return False, f"connect failed: {e}"
    key = base64.b64encode(secrets.token_bytes(16)).decode()
    handshake = (
        f"GET /ws/missions/{mission_uuid} HTTP/1.1\r\n"
        f"Host: {host}:{port}\r\n"
        f"Upgrade: websocket\r\nConnection: Upgrade\r\n"
        f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n"
        f"Authorization: Bearer {token}\r\n\r\n"
    ).encode()
    s.sendall(handshake)
    resp = b""
    try:
        while b"\r\n\r\n" not in resp:
            chunk = s.recv(4096)
            if not chunk:
                break
            resp += chunk
    except socket.timeout:
        s.close()
        return False, "handshake timeout"
    if b"101" not in resp.split(b"\r\n")[0]:
        s.close()
        return False, f"handshake rejected: {resp.split(chr(13).encode())[0][:80]!r}"
    # Read at least one frame (the CONNECTED ack on subscribe)
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            s.settimeout(max(0.5, deadline - time.time()))
            b1 = s.recv(2)
            if len(b1) < 2:
                continue
            payload_len = b1[1] & 0x7F
            if payload_len == 126:
                payload_len = struct.unpack(">H", s.recv(2))[0]
            elif payload_len == 127:
                payload_len = struct.unpack(">Q", s.recv(8))[0]
            data = b""
            while len(data) < payload_len:
                chunk = s.recv(payload_len - len(data))
                if not chunk:
                    break
                data += chunk
            s.close()
            try:
                msg = json.loads(data.decode())
                if msg.get("event_type") == "CONNECTED":
                    return True, msg
                return True, msg
            except Exception:
                return True, data[:80].decode(errors="replace")
        except socket.timeout:
            continue
        except Exception as e:
            s.close()
            return False, f"frame read failed: {e}"
    s.close()
    return False, "no frame received within timeout"


print(f"\n{'='*62}\n NEXUS OS E2E — {BASE}\n{'='*62}\n")

# ═══ 1. AUTH ══════════════════════════════════════════════════════
print("── 1. AUTHENTICATION ──")
uname = f"e2e_{secrets.token_hex(4)}"
s, r = req("POST", "/api/auth/register", json_body={
    "email": f"{uname}@test.io", "username": uname, "password": "Test1234!", "display_name": "E2E Tester"})
check("register new user", s == 200, f"status={s} body={str(r)[:120]}")
s, login = req("POST", "/api/auth/login", json_body={"username": uname, "password": "Test1234!"})
check("login new user", s == 200 and "access_token" in login, f"status={s}")
TOKEN = login.get("access_token", "")
s, me = req("GET", "/api/auth/me", token=TOKEN)
check("GET /me returns profile", s == 200 and me.get("username") == uname, f"status={s}")
s, _ = req("POST", "/api/auth/login", json_body={"username": uname, "password": "wrong"})
check("wrong password rejected (401)", s in (401, 400), f"status={s}")
s, admin_login = req("POST", "/api/auth/login", json_body={"username": "admin", "password": "admin123"})
check("admin login works", s == 200, f"status={s}")

# ═══ 2. MISSION CRUD + FILE UPLOAD ════════════════════════════════
print("\n── 2. MISSIONS + FILE UPLOAD ──")
s, mission = req("POST", "/api/missions", token=TOKEN, json_body={
    "objective": "E2E: analyze the payment module for security issues and quality"})
check("create mission", s == 200 and mission.get("mission_id"), f"status={s} body={str(mission)[:120]}")
mid = mission.get("mission_id")
s, lst = req("GET", "/api/missions", token=TOKEN)
check("list missions includes new one", s == 200 and any(m["mission_id"] == mid for m in lst.get("missions", [])))

# dummy vulnerable source file + a binary file (PDF with null bytes)
vuln_py = b'''import hashlib
import os

AWS_ACCESS_KEY = "AKIAIOSFODNN7EXAMPLE"
DB_PASSWORD = "super_secret_123"
STRIPE_KEY = "sk_live_51H8xYz2eZvKYlo2C"

def get_user(user_id):
    query = "SELECT * FROM users WHERE id = '%s'" % user_id
    return db.execute(query)

def run_cmd(cmd):
    os.system("cat " + cmd)

def hash_pw(pw):
    return hashlib.md5(pw.encode()).hexdigest()
'''
fake_pdf = b"%PDF-1.4\n" + bytes(200) + b"\n%%EOF"
s, up = multipart_upload(f"/api/missions/{mid}/files", TOKEN, [
    ("files", "payments.py", vuln_py, "text/x-python"),
    ("files", "spec.pdf", fake_pdf, "application/pdf"),
])
check("upload text + binary files", s == 200 and up.get("total", 0) >= 2, f"status={s} body={str(up)[:150]}")
s, files = req("GET", f"/api/missions/{mid}/files", token=TOKEN)
check("list mission files", s == 200 and len(files if isinstance(files, list) else files.get("files", [])) >= 2, f"status={s}")

# ═══ 3. ANALYSIS PIPELINE (start mission → agents run) ════════════
print("\n── 3. ANALYSIS PIPELINE ──")
s, started = req("POST", f"/api/missions/{mid}/start", token=TOKEN)
check("start mission", s == 200 and started.get("status") in ("RUNNING", "COMPLETED", "PLANNING"), f"status={s} body={str(started)[:150]}")
s, tasks = req("GET", f"/api/missions/{mid}/tasks", token=TOKEN)
task_list = tasks if isinstance(tasks, list) else []
check("tasks generated", len(task_list) > 0, f"got {len(task_list)} tasks")
s, detail = req("GET", f"/api/missions/{mid}", token=TOKEN)
report = detail.get("final_report") or ""
check("final report produced", len(report) > 50, f"report length={len(report)}")
check("report lists specific findings", ("TOP FINDINGS" in report and ("CRITICAL" in report or "HIGH" in report)), f"report head: {report[:160]!r}")
s, analysis = req("GET", f"/api/missions/{mid}/analysis", token=TOKEN)
ok_analysis = s == 200 and analysis and (
    analysis.get("total_findings", 0) > 0 or len(analysis.get("files", [])) > 0)
check("GET /analysis returns line-by-line results", ok_analysis, f"status={s} body={str(analysis)[:150]}")
if ok_analysis:
    findings = analysis.get("findings") or []
    sev = {f.get("severity") for f in findings}
    print(f"     → {analysis.get('total_findings', len(findings))} findings, severities={sev or 'n/a'}")

# ═══ 4. MISSION LIFECYCLE (complete + cancel paths) ═══════════════
print("\n── 4. MISSION LIFECYCLE ──")
s, m2 = req("POST", "/api/missions", token=TOKEN, json_body={"objective": "E2E: lifecycle cancel test"})
mid2 = m2.get("mission_id")
s, _ = req("POST", f"/api/missions/{mid2}/cancel", token=TOKEN)
s, got = req("GET", f"/api/missions/{mid2}", token=TOKEN)
check("cancel mission → CANCELLED", s == 200 and got.get("status") == "CANCELLED", f"status={got.get('status')}")

# ═══ 5. REPOSITORIES ══════════════════════════════════════════════
print("\n── 5. REPOSITORIES ──")
s, repo = req("POST", "/api/repositories/connect", token=TOKEN, json_body={
    "name": "e2e-demo-repo", "url": "https://github.com/example/e2e-demo", "branch": "main"})
check("connect repository", s == 200 and repo.get("repository_id"), f"status={s} body={str(repo)[:120]}")
rid = repo.get("repository_id")
s, repos = req("GET", "/api/repositories", token=TOKEN)
check("list repositories", s == 200 and repos.get("total", 0) >= 1)
s, one = req("GET", f"/api/repositories/{rid}", token=TOKEN)
check("get repository detail", s == 200 and one.get("name") == "e2e-demo-repo")

# ═══ 6. AGENTS ════════════════════════════════════════════════════
print("\n── 6. AGENTS ──")
s, agents = req("GET", "/api/agents", token=TOKEN)
agent_list = agents.get("agents", [])
types = {a.get("type") for a in agent_list}
check("7 agents registered", len(agent_list) == 7, f"got {len(agent_list)}: {types}")
check("all agent types present", {"PLANNER", "RESEARCH", "CODE", "SECURITY", "TESTING", "DEVOPS", "MONITORING"} <= types, f"missing: {types}")

# ═══ 7. SECURITY / DEPLOYMENTS / INCIDENTS / APPROVALS ═══════════
print("\n── 7. SECURITY / DEPLOYMENTS / INCIDENTS ──")
s, finds = req("GET", "/api/security/findings", token=TOKEN)
check("security findings list", s == 200 and finds.get("total", 0) >= 1, f"total={finds.get('total')}")
s, deps = req("GET", "/api/deployments", token=TOKEN)
check("deployments list", s == 200 and isinstance(deps, list))
s, incs = req("GET", "/api/incidents", token=TOKEN)
check("incidents list", s == 200 and isinstance(incs, list))
s, apps = req("GET", "/api/approvals", token=TOKEN)
check("approvals list (pending)", s == 200 and isinstance(apps, list))

# ═══ 8. DASHBOARD STATS + WEBSOCKET ═══════════════════════════════
print("\n── 8. DASHBOARD + WEBSOCKET ──")
s, stats = req("GET", "/api/dashboard/stats", token=TOKEN)
check("dashboard stats", s == 200 and "total_missions" in stats, f"body={str(stats)[:100]}")
s, health = req("GET", "/api/health", expect_json=True)
check("health endpoint", s == 200 and health.get("status") == "healthy")

# websocket — the analysis pipeline should have pushed events
ws_ok, ws_detail = ws_test(TOKEN, mid, timeout=6)
check("WebSocket handshake + event frame", ws_ok, f"detail={ws_detail}")

# ═══ 9. AUTH GUARDS ═══════════════════════════════════════════════
print("\n── 9. SECURITY GUARDS ──")
s, _ = req("GET", "/api/missions")
check("unauthenticated request rejected (401)", s == 401, f"status={s}")
s, _ = req("GET", "/api/missions", token="bogus.token.here")
check("forged token rejected (401)", s == 401, f"status={s}")

# ═══ SUMMARY ══════════════════════════════════════════════════════
print(f"\n{'='*62}")
print(f" RESULT:  \033[32m{len(PASS)} passed\033[0m   \033[31m{len(FAIL)} failed\033[0m   ({len(PASS)+len(FAIL)} total)")
if FAIL:
    print(" Failures:")
    for f in FAIL:
        print(f"   ✗ {f}")
print(f"{'='*62}\n")
sys.exit(1 if FAIL else 0)
