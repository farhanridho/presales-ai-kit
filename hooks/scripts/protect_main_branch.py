#!/usr/bin/env python3
"""PreToolUse guard: block publishing straight to main or master.

Kiro passes the tool call as JSON on stdin. We read tool_input.command (shell tools) and
exit 2 with a message on stderr to block the call. Anything else exits 0 and is left alone.
Works on macOS, Linux and Windows (Python 3 only, no other packages).
"""
import json
import re
import sys

try:
    event = json.load(sys.stdin)
except Exception:
    sys.exit(0)

tool_input = event.get("tool_input") or {}
cmd = tool_input.get("command") or tool_input.get("cmd") or ""
if not isinstance(cmd, str):
    sys.exit(0)

for part in re.split(r"&&|;|\|\|", cmd):
    part = part.strip()
    if not re.match(r"^git\s+(-\S+\s+)*push\b", part):
        continue
    if re.search(r"\b(main|master)\b", part) or re.search(r"--(all|mirror)\b", part):
        sys.stderr.write(
            "Blocked: do not publish straight to main/master. Use a feature branch and open a pull request.\n"
        )
        sys.exit(2)
sys.exit(0)
