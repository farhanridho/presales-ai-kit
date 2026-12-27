#!/usr/bin/env python3
"""Collect your local Kiro IDE / CLI assets into this folder so they can be added to the kit.

What it copies (read-only on your side, nothing is changed in ~/.kiro):
  ~/.kiro/skills/*        skills (skips node_modules, .git, files > 5 MB)
  ~/.kiro/steering/*      steering files
  ~/.kiro/hooks/*         hooks
  ~/.kiro/agents/*        custom agents
  ~/.kiro/powers/*        powers (names only, plus manifest files)
  ~/.kiro/settings/mcp.json   MCP server list, with every env value and header value MASKED

Output: from-laptop/collected-YYYYMMDD/  and an INVENTORY.md listing everything found.
Run:    python3 from-laptop/collect_kiro_assets.py            (add --workspace PATH to also collect PATH/.kiro)
Then:   open INVENTORY.md, delete anything private, and give the folder to the kit owner (or commit it on a branch).
"""
import argparse
import datetime
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MAX = 5 * 1024 * 1024
SKIP = {"node_modules", ".git", "__pycache__", ".venv", "venv", ".DS_Store"}


def copy_tree(src, dst):
    n = 0
    for d, dirs, files in os.walk(src):
        dirs[:] = [x for x in dirs if x not in SKIP]
        rel = os.path.relpath(d, src)
        os.makedirs(os.path.join(dst, rel), exist_ok=True)
        for f in files:
            sp = os.path.join(d, f)
            try:
                if os.path.islink(sp) or os.path.getsize(sp) > MAX or f in SKIP:
                    continue
                shutil.copy2(sp, os.path.join(dst, rel, f))
                n += 1
            except OSError:
                pass
    return n


def mask_mcp(path):
    data = json.load(open(path, encoding="utf-8"))
    servers = data.get("mcpServers", data)
    rows = []
    for name, cfg in servers.items():
        if not isinstance(cfg, dict):
            continue
        for key in ("env", "headers"):
            if isinstance(cfg.get(key), dict):
                cfg[key] = {k: "***MASKED***" for k in cfg[key]}
        args = cfg.get("args")
        if isinstance(args, list):
            cfg["args"] = [("***MASKED***" if isinstance(a, str) and len(a) > 30 and a.isalnum() else a) for a in args]
        rows.append((name, cfg.get("command") or cfg.get("url"), cfg.get("args")))
    return data, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", help="also collect PATH/.kiro")
    a = ap.parse_args()
    out = os.path.join(HERE, "collected-" + datetime.date.today().strftime("%Y%m%d"))
    os.makedirs(out, exist_ok=True)
    inv = ["# Collected Kiro assets", "", "Collected on %s from %s" % (datetime.datetime.now().isoformat(timespec="minutes"), os.path.expanduser("~")), ""]
    roots = [("global", os.path.expanduser("~/.kiro"))]
    if a.workspace:
        roots.append(("workspace", os.path.join(os.path.abspath(a.workspace), ".kiro")))
    for label, root in roots:
        for sub in ("skills", "steering", "hooks", "agents", "powers"):
            src = os.path.join(root, sub)
            if not os.path.isdir(src):
                continue
            dst = os.path.join(out, label, sub)
            n = copy_tree(src, dst)
            names = sorted(os.listdir(src))
            inv.append("## %s / %s  (%d files)" % (label, sub, n))
            inv += ["- " + x for x in names]
            inv.append("")
        mcp = os.path.join(root, "settings", "mcp.json")
        if os.path.isfile(mcp):
            try:
                data, rows = mask_mcp(mcp)
                os.makedirs(os.path.join(out, label, "settings"), exist_ok=True)
                json.dump(data, open(os.path.join(out, label, "settings", "mcp.masked.json"), "w", encoding="utf-8"), indent=2)
                inv.append("## %s / MCP servers (env and header values masked)" % label)
                inv += ["- `%s`: %s %s" % (n, c, " ".join(map(str, g or []))[:120]) for n, c, g in rows]
                inv.append("")
            except Exception as e:
                inv.append("(could not read %s: %s)" % (mcp, e))
    open(os.path.join(out, "INVENTORY.md"), "w", encoding="utf-8").write("\n".join(inv) + "\n")
    print("Collected into:", out)
    print("Open INVENTORY.md, remove anything private, then hand the folder over.")
    print("Reminder: env values in mcp.json are masked, but check skills and steering for customer data you do not want to share.")


if __name__ == "__main__":
    sys.exit(main())
