#!/usr/bin/env python3
"""Summarise a .drawio AWS topology as plain facts for a Well-Architected review.

Usage: drawio_topology.py file.drawio [--json out.json]
Prints a markdown summary: containment tree, service placement, connections, derived facts and
what a diagram cannot show. It states facts only; it gives no advice and invents nothing.
Reads uncompressed XML; compressed <diagram> payloads (base64 + raw deflate) are decoded too.
Python 3 stdlib only. The AWS icon catalog of the team skill aws-drawio-topology is used for service
names and categories when present; otherwise ids are shown as they are.
"""
import base64
import html
import json
import os
import re
import sys
import urllib.parse
import xml.etree.ElementTree as ET
import zlib

CATALOG = os.path.expanduser("~/.kiro/skills/aws-drawio-topology/references/aws-catalog.json")

GROUP_KINDS = {
    "group_aws_cloud": "aws-cloud", "group_aws_cloud_alt": "aws-cloud",
    "group_region": "region", "group_vpc": "vpc", "group_vpc2": "vpc",
    "group_account": "account", "group_corporate_data_center": "on-prem",
    "group_on_premise": "on-prem", "group_auto_scaling_group": "auto-scaling-group",
    "group_security_group": "subnet", "group_availability_zone": "az",
    "group_subnet": "subnet", "group_elastic_load_balancing": "elb-group",
}

FILL_CATEGORY = {
    "#ED7100": "compute / containers", "#7AA116": "storage", "#C925D1": "database",
    "#8C4FFF": "networking or analytics", "#DD344C": "security / identity",
    "#E7157B": "management or app integration", "#01A88D": "AI/ML, IoT, business apps",
    "#232F3D": "general (users, on-prem)",
}

NOT_VISIBLE = [
    "encryption at rest / in transit settings and key policies",
    "IAM roles, policies and permission boundaries",
    "backup, retention and recovery settings (RPO / RTO)",
    "instance sizes, scaling policies, quotas and throttling",
    "monitoring thresholds, alarms, runbooks and on-call process",
    "CI/CD, deployment strategy and change management",
    "data volumes, traffic patterns and cost / usage figures",
    "security group rules, NACLs and route tables",
]


def load_catalog():
    if not os.path.exists(CATALOG):
        return {}
    try:
        data = json.load(open(CATALOG, encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    out = {}
    for e in data:
        if e.get("k") in ("icon", "shape") and e.get("id") and not e.get("legacy"):
            out.setdefault(e["id"], e)
    return out


def read_model(path):
    root = ET.parse(path).getroot()
    model = root.find(".//mxGraphModel")
    if model is not None:
        return model
    dia = root.find(".//diagram")
    if dia is not None and (dia.text or "").strip():
        raw = base64.b64decode(dia.text.strip())
        xml = urllib.parse.unquote(zlib.decompress(raw, -15).decode("utf-8"))
        return ET.fromstring(xml)
    sys.exit("no mxGraphModel found in " + path)


def clean(value):
    text = html.unescape(value or "")
    text = re.sub(r"<br\s*/?>", " ", text)
    text = re.sub(r"<[^>]+>", "", text)
    return re.sub(r"\s+", " ", text).strip()


def style_map(style):
    out = {}
    for part in (style or "").split(";"):
        if "=" in part:
            k, v = part.split("=", 1)
            out[k] = v
    return out


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    json_out = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    catalog = load_catalog()
    model = read_model(path)

    cells = {}
    for c in model.iter("mxCell"):
        cells[c.get("id")] = c

    nodes = {}
    edges = []
    for cid, c in cells.items():
        if cid in ("0", "1"):
            continue
        st = c.get("style") or ""
        sm = style_map(st)
        label = clean(c.get("value"))
        if c.get("edge") == "1":
            edges.append({"id": cid, "source": c.get("source"), "target": c.get("target"),
                          "label": label, "dashed": sm.get("dashed") == "1"})
            continue
        if c.get("vertex") != "1":
            continue
        node = {"id": cid, "label": label, "parent": c.get("parent"), "kind": "box", "service": None, "category": None}
        gr = re.search(r"grIcon=mxgraph\.aws4\.(\w+)", st)
        res = re.search(r"resIcon=mxgraph\.aws4\.(\w+)", st)
        shp = re.search(r"shape=mxgraph\.aws4\.(\w+)", st)
        if gr:
            kind = GROUP_KINDS.get(gr.group(1), gr.group(1))
            if kind == "subnet":
                stroke = sm.get("strokeColor", "").lower()
                kind = "subnet-public" if stroke == "#7aa116" else "subnet-private" if stroke == "#00a4a6" else "subnet"
            node["kind"] = kind
        elif sm.get("container") == "1":
            low = label.lower()
            node["kind"] = "az" if ("availability zone" in low or re.search(r"\baz\b", low)) else "group"
        elif res or (shp and shp.group(1) not in ("group", "groupCenter", "resourceIcon")):
            sid = res.group(1) if res else shp.group(1)
            node["kind"] = "service" if res else "resource"
            node["service"] = sid
            node["fill_cat"] = FILL_CATEGORY.get(sm.get("fillColor", "").upper(), "other / general")
            ent = catalog.get(sid)
            if ent:
                node["category"] = ent.get("cat")
                cat = (ent.get("cat") or "").strip()
                ttl = (ent.get("title") or "").strip()
                if ttl and cat.endswith(ttl):
                    cat = cat[: -len(ttl)].strip()
                cat = cat.replace("netowrk", "networking")
                if cat:
                    node["fill_cat"] = cat
                if not label:
                    node["label"] = ent.get("title", sid)
        elif st.startswith("text;") or sm.get("text") is not None or cid == "title":
            node["kind"] = "text"
        nodes[cid] = node

    def path_of(nid):
        chain, cur = [], nodes.get(nid)
        seen = set()
        while cur and cur["parent"] in nodes and cur["parent"] not in seen:
            seen.add(cur["parent"])
            cur = nodes[cur["parent"]]
            chain.append(cur)
        return list(reversed(chain))

    def root_of(nid):
        chain = path_of(nid)
        return chain[0]["id"] if chain else nid

    children = {}
    for n in nodes.values():
        children.setdefault(n["parent"], []).append(n)

    title = next((n["label"] for n in nodes.values() if n["kind"] == "text" and n["label"]), "")
    lines = ["# Topology summary" + (": " + title if title else ""), "", "Source: " + os.path.basename(path), "",
             "## Containment (who sits inside what)", ""]

    def tree(parent_id, depth):
        for n in children.get(parent_id, []):
            if n["kind"] == "text":
                continue
            tag = n["kind"] + (" " + n["service"] if n["service"] else "")
            lines.append("%s- %s [%s] (%s)" % ("  " * depth, n["label"] or n["id"], tag, n["id"]))
            tree(n["id"], depth + 1)

    tree("1", 0)

    lines += ["", "## Service placement", "", "| Service | Placement |", "|---|---|"]
    placement = {}
    for n in nodes.values():
        if n["kind"] in ("service", "resource"):
            where = " > ".join((p["label"] or p["kind"]) for p in path_of(n["id"])) or "(outside every group)"
            placement[n["id"]] = where
            lines.append("| %s (%s) | %s |" % (n["label"] or n["service"], n["service"], where))

    lines += ["", "## Connections", "", "| From | To | Label | Line | Crosses boundary |", "|---|---|---|---|---|"]
    cross = []
    for e in edges:
        s, t = nodes.get(e["source"]), nodes.get(e["target"])
        if not s or not t:
            continue
        crosses = root_of(s["id"]) != root_of(t["id"])
        if crosses:
            cross.append((s["label"], t["label"]))
        lines.append("| %s | %s | %s | %s | %s |" % (s["label"], t["label"], e["label"] or "-",
                                                    "dashed" if e["dashed"] else "solid", "yes" if crosses else "no"))

    kinds = [n["kind"] for n in nodes.values()]
    svc = [n for n in nodes.values() if n["kind"] in ("service", "resource")]
    regions = [n["label"] for n in nodes.values() if n["kind"] == "region"]
    outside_vpc = [n["label"] for n in svc if not any(p["kind"] == "vpc" for p in path_of(n["id"]))
                   and any(p["kind"] in ("aws-cloud", "region", "account") for p in path_of(n["id"]))]
    inside_vpc = [n["label"] for n in svc if any(p["kind"] == "vpc" for p in path_of(n["id"]))]
    onprem = [n["label"] for n in svc if any(p["kind"] == "on-prem" for p in path_of(n["id"]))]
    degree = {}
    for e in edges:
        for k in ("source", "target"):
            degree[e[k]] = degree.get(e[k], 0) + 1
    lonely = [n["label"] for n in svc if degree.get(n["id"], 0) == 0]
    cats = {}
    for n in svc:
        cats.setdefault(n.get("fill_cat") or "unknown", []).append(n["label"])

    lines += ["", "## Derived facts (counted from the file, no judgement)", "",
              "- Regions: %s" % (", ".join(regions) or "none drawn"),
              "- VPC groups: %d; availability-zone groups: %d; public subnets: %d; private subnets: %d"
              % (kinds.count("vpc"), kinds.count("az"), kinds.count("subnet-public"), kinds.count("subnet-private")),
              "- Services / resources drawn: %d (inside a VPC: %d; regional or global, outside any VPC: %d; on-premises: %d)"
              % (len(svc), len(inside_vpc), len(outside_vpc), len(onprem)),
              "- On-premises / customer-side items: %s" % (", ".join(onprem) or "none"),
              "- Inside a VPC: %s" % (", ".join(inside_vpc) or "none"),
              "- Outside any VPC (region / cloud level): %s" % (", ".join(outside_vpc) or "none"),
              "- Connections crossing a top-level boundary: %s" % ("; ".join("%s -> %s" % c for c in cross) or "none"),
              "- Drawn but not connected to anything: %s" % (", ".join(lonely) or "none"),
              "- Services by category: " + "; ".join("%s: %s" % (k, ", ".join(v)) for k, v in sorted(cats.items()))]

    lines += ["", "## Not visible in a diagram (answer 'Cannot Determine' unless the user supplies it)", ""]
    lines += ["- " + item for item in NOT_VISIBLE]
    print("\n".join(lines))

    if json_out:
        out = {"file": os.path.basename(path), "title": title, "nodes": list(nodes.values()), "edges": edges,
               "placement": placement}
        json.dump(out, open(json_out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
