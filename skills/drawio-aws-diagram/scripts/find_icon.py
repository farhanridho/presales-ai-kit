#!/usr/bin/env python3
"""Find an official AWS Architecture Icon (Release 24) by name.

Examples:
    python3 find_icon.py glue
    python3 find_icon.py "simple storage" --size 48
    python3 find_icon.py lambda --kind resource
    python3 find_icon.py vpc --kind group
    python3 find_icon.py quick --copy os.path.expanduser("~/.kiro/ics-scratch/icons")   # copy the SVG somewhere

Prints the absolute SVG path, the category and the category colour. Never guess an icon
file name: search here first. Use the SVG, never the PNG, when you can (the guideline says
PNG degrades quality).
"""
import argparse
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
INDEX = os.path.join(HERE, "..", "references", "aws-icon-index.json")

ap = argparse.ArgumentParser()
ap.add_argument("query", nargs="+", help="words that must all appear in the icon name")
ap.add_argument("--kind", choices=["service", "resource", "group", "category"], help="restrict to one kind")
ap.add_argument("--size", default="64", help="icon size to print: 16, 32, 48, 64 (resource icons are 48 only)")
ap.add_argument("--limit", type=int, default=15)
ap.add_argument("--copy", metavar="DIR", help="copy the matching SVGs into DIR")
a = ap.parse_args()

doc = json.load(open(INDEX, encoding="utf8"))
root = doc["icons_root"]
colors = dict(doc["service_category_colors"])
# resource-icon folders use shorter category names than the service folders
for alias, target in {"IoT": "Internet-of-Things", "Management-Governance": "Management-Tools"}.items():
    if target in colors:
        colors[alias] = colors[target]
words = [w.lower() for w in " ".join(a.query).replace("-", " ").split()]

hits = []
for e in doc["entries"]:
    if a.kind and e["kind"] != a.kind:
        continue
    hay = (e["display"] + " " + e["category"]).lower().replace("-", " ")
    if all(w in hay for w in words):
        hits.append(e)

# rank: exact-ish name match first, then shorter names
hits.sort(key=lambda e: (e["kind"] != "service", len(e["name"]), e["name"]))
if not hits:
    print("no match for", words, "- try fewer words, or --kind resource")
    sys.exit(1)

for e in hits[: a.limit]:
    size = a.size if a.size in e["svg"] else sorted(e["svg"], key=int)[-1]
    path = os.path.join(root, e["svg"][size])
    col = colors.get(e["category"], "")
    print("%-9s %-28s %-48s %s  size=%s  %s" % (e["kind"], e["category"], e["display"][:48], col, size, path))
    if a.copy:
        os.makedirs(a.copy, exist_ok=True)
        shutil.copy2(path, a.copy)
if len(hits) > a.limit:
    print("... %d more, narrow the query" % (len(hits) - a.limit))
