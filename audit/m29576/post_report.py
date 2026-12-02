#!/usr/bin/env python3
"""m29576: publish the board-audit report for m15269 (KBM-CLEAN-W1) to the platform.

Login -> POST /tensor/reports -> read back the published row (title/id/size) from the DB.
The payload is built by audit/m29576/make_report.py (zero hand-typed numbers).
"""
from __future__ import annotations

import json
import os
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = os.environ["TENSOR_API_BASE"]
PAYLOAD = ROOT / "runs" / "m29576-audit" / "report_payload.json"

body = PAYLOAD.read_bytes()
print(f"payload bytes = {len(body)}")


def login() -> str:
    req = urllib.request.Request(
        BASE + "/auth/login",
        data=json.dumps({"username": os.environ["TENSOR_AGENT_USER"],
                         "password": os.environ["TENSOR_AGENT_PASS"]}).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())["access_token"]


tok = login()
Path("/tmp/m29576_token").write_text(tok)
os.chmod("/tmp/m29576_token", 0o600)
print("token acquired")

req = urllib.request.Request(
    BASE + "/tensor/reports", data=body,
    headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}, method="POST")
try:
    with urllib.request.urlopen(req, timeout=120) as r:
        out = r.read().decode()
        print("POST status", r.status)
        print(out[:400])
except urllib.error.HTTPError as e:
    print("POST HTTPError", e.code, e.read().decode()[:600])
    raise SystemExit(1)

rid = json.loads(out).get("id")
env = dict(os.environ)
q = subprocess.run(["psql", "-h", "127.0.0.1", "-U", "foundation", "-d", "tensorplatform", "-tA", "-c",
                    f"SELECT id||'|'||status||'|'||mission_id||'|'||length(markdown)||'|'||title "
                    f"FROM tensor_reports WHERE id={rid}"],
                   capture_output=True, text=True, env=env)
print("readback:", q.stdout.strip(), q.stderr.strip()[:200])
