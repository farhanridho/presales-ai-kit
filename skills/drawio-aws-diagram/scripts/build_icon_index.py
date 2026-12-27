#!/usr/bin/env python3
"""Build references/aws-icon-index.json from the official AWS Architecture Icons package.

Usage:
    python3 build_icon_index.py [ICONS_ROOT] [OUT_JSON]

ICONS_ROOT defaults to the permanent copy of the package kept by Luna:
    ~/.kiro/ics-assets/aws-architecture-icons/icons
Run again after each quarterly release (Q1 end of January, Q2 end of April,
Q3 end of July; there is no Q4 release) and keep the old index until the new one is checked.
"""
import json
import os
import re
import sys
import collections

DEFAULT_ROOT = os.path.expanduser("~/.kiro/ics-assets/aws-architecture-icons/icons")
DEFAULT_OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "references", "aws-icon-index.json")

root = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_ROOT
out = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.abspath(DEFAULT_OUT)


def pretty(name):
    return name.replace("_", " / ").replace("-", " ")


def rel(p):
    return os.path.relpath(p, root).replace(os.sep, "/")


entries = {}      # key -> entry
cat_color = {}    # service category folder -> hex


def add(kind, category, name, size, svgpath, extra=None):
    key = (kind, category, name)
    e = entries.setdefault(key, {"kind": kind, "category": category, "name": name,
                                 "display": pretty(name), "svg": {}})
    e["svg"][str(size)] = rel(svgpath)
    if extra:
        e.update(extra)


for top in sorted(os.listdir(root)):
    tp = os.path.join(root, top)
    if not os.path.isdir(tp):
        continue

    if top.startswith("Architecture-Service-Icons"):
        for cat in sorted(os.listdir(tp)):
            cp = os.path.join(tp, cat)
            if not os.path.isdir(cp):
                continue
            category = cat[len("Arch_"):] if cat.startswith("Arch_") else cat
            for size in sorted(os.listdir(cp)):
                sp = os.path.join(cp, size)
                if not (os.path.isdir(sp) and size.isdigit()):
                    continue
                for f in sorted(os.listdir(sp)):
                    if not f.endswith(".svg"):
                        continue
                    m = re.match(r"Arch_(.+)_(\d+)\.svg$", f)
                    if not m:
                        continue
                    add("service", category, m.group(1), m.group(2), os.path.join(sp, f))
                    if size == "64" and category not in cat_color:
                        x = open(os.path.join(sp, f), encoding="utf8", errors="ignore").read()
                        c = re.search(r'Icon-Architecture-BG/\d+/[^"]+"\s+fill="(#[0-9A-Fa-f]{6})"', x)
                        if not c:  # some folders (End User Computing, General) have no named BG group
                            fills = [f for f in re.findall(r'fill="(#[0-9A-Fa-f]{6})"', x) if f.upper() != "#FFFFFF"]
                            c = re.match(r"(#[0-9A-Fa-f]{6})", fills[0]) if fills else None
                        if c:
                            cat_color[category] = c.group(1).upper()

    elif top.startswith("Resource-Icons"):
        for cat in sorted(os.listdir(tp)):
            cp = os.path.join(tp, cat)
            if not os.path.isdir(cp):
                continue
            category = cat[len("Res_"):] if cat.startswith("Res_") else cat
            files = []
            for dp, _dn, fn in os.walk(cp):
                for f in fn:
                    if f.endswith(".svg"):
                        files.append(os.path.join(dp, f))
            for fp in sorted(files):
                f = os.path.basename(fp)
                m = re.match(r"Res_(.+?)_48(?:_(Light|Dark))?\.svg$", f)
                if not m:
                    continue
                variant = m.group(2)
                name = m.group(1) + (("_" + variant) if variant else "")
                add("resource", category, name, 48, fp, {"variant": variant} if variant else None)

    elif top.startswith("Architecture-Group-Icons"):
        for f in sorted(os.listdir(tp)):
            m = re.match(r"(.+?)_32(_Dark)?\.svg$", f)
            if m:
                name = m.group(1) + ("_Dark" if m.group(2) else "")
                add("group", "Groups", name, 32, os.path.join(tp, f))

    elif top.startswith("Category-Icons"):
        for sub in sorted(os.listdir(tp)):
            sp = os.path.join(tp, sub)
            if not os.path.isdir(sp):
                continue
            for f in sorted(os.listdir(sp)):
                m = re.match(r"Arch-Category_(.+?)_(\d+)\.svg$", f)
                if m:
                    add("category", "Categories", m.group(1), m.group(2), os.path.join(sp, f))

items = sorted(entries.values(), key=lambda e: (e["kind"], e["category"], e["name"]))
by_kind = collections.Counter(e["kind"] for e in items)
doc = {
    "release": "24-2026.07.31",
    "source": "https://aws.amazon.com/architecture/icons/ (Icon-package_07312026)",
    "icons_root": root,
    "service_category_colors": cat_color,
    "counts": dict(by_kind),
    "entries": items,
}
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", encoding="utf8") as fh:
    json.dump(doc, fh, ensure_ascii=False, separators=(",", ":"))
print("wrote", out, "entries:", len(items), dict(by_kind))
print("category colors:", cat_color)
