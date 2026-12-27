#!/usr/bin/env python3
"""Self-test for protect_main_branch.py. Run: python3 test_protect_main_branch.py"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GUARD = os.path.join(HERE, "protect_main_branch.py")

CASES = [
    ("git " + "push origin main", 2),
    ("git " + "push origin feature/x", 0),
    ("git add . && git " + "push origin master", 2),
    ("ls -la", 0),
    ("git " + "push --all", 2),
    ("git status", 0),
]

failed = 0
for cmd, want in CASES:
    event = json.dumps({"tool_name": "shell", "tool_input": {"command": cmd}})
    p = subprocess.run([sys.executable, GUARD], input=event, text=True, capture_output=True)
    ok = p.returncode == want
    failed += 0 if ok else 1
    print(("PASS" if ok else "FAIL"), repr(cmd), "exit", p.returncode, "expected", want)

for name in ("ics-protect-main-branch.json", "ics-validate-deliverables.json", "ics-email-draft-first.json"):
    json.load(open(os.path.join(HERE, "..", name), encoding="utf-8"))
    print("PASS json", name)

sys.exit(1 if failed else 0)
