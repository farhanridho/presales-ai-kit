#!/usr/bin/env python3
"""Check a .drawio file against the AWS Architecture Icons guideline, Release 24 (2026.07.31).

    python3 brand_check.py diagram.drawio
    python3 brand_check.py diagram.drawio --fix diagram-r24.drawio [--black-labels] [--untint] [--open-arrows]

What it checks (rules come from the official AWS deck, see references/aws-brand-guideline-r24.md):
  GROUP    group border colour (and dotted Region) against the official value per group type
  ICON     service icon is square and 32/48/64; fill is one of the official category colours; no gradient
  ARROW    open arrowhead (the deck's "Open Arrow"), not a classic/block head
  LABEL    icon labels 12 pt, at most two lines, "AWS"/"Amazon" not alone on the first line
  CALLOUT  numbered callouts black circle, white bold digits

It never edits the input. --fix writes a NEW file and only touches group colours (and, if asked,
label colour and tint fill). It does not move or resize anything. The result is uncompressed XML.
Exit code: 0 = no errors, 1 = errors found (warnings never change the exit code).
It checks style, not layout: it cannot see overlaps, label collisions or crossed lines.
Run the team validate.py as well (legacy/retired icons, waypoints).
"""
import argparse
import base64
import re
import sys
import urllib.parse
import xml.etree.ElementTree as ET
import zlib

OFFICIAL_CATEGORY_FILLS = {"ED7100", "8C4FFF", "7AA116", "C925D1", "DD344C", "E7157B", "01A88D"}

# official group border colour per type (Release 24 deck, slide "Groups 1/5")
# key = grIcon suffix or label keyword -> (stroke, dotted?, dashed?)
GROUP_BY_ICON = {
    "group_aws_cloud": ("000000", False, False),
    "group_aws_cloud_alt": ("000000", False, False),
    "group_region": ("00A4A6", True, False),
    "group_vpc": ("8C4FFF", False, False),
    "group_vpc2": ("8C4FFF", False, False),
    "group_auto_scaling_group": ("ED7100", False, True),
    "group_account": ("E7157B", False, False),
    "group_corporate_data_center": ("7D8998", False, False),
    "group_on_premise": ("7D8998", False, False),
    "group_ec2_instance_contents": ("ED7100", False, False),
    "group_aws_step_functions_workflow": ("E7157B", False, False),
    "group_elastic_beanstalk_container": ("ED7100", False, False),
    "group_spot_fleet": ("ED7100", False, False),
    "group_iot_greengrass": ("7AA116", False, False),
    "group_iot_greengrass_deployment": ("7AA116", False, False),
}
# label keyword fallback (groups without an icon, or the shared security-group icon used for subnets)
GROUP_BY_LABEL = [
    ("public subnet", ("7AA116", False, False)),
    ("private subnet", ("00A4A6", False, False)),
    ("availability zone", ("00A4A6", False, True)),
    ("security group", ("DD344C", False, False)),
]
TOLERATED_CLOUD_STROKES = {"000000", "232F3E"}  # AWS squid ink is visually the same; info only


def load(path):
    raw = open(path, "rb").read().decode("utf8", "replace")
    root = ET.fromstring(raw)
    if root.tag == "mxfile":
        d = root.find("diagram")
        if d is not None and d.find("mxGraphModel") is None and (d.text or "").strip():
            data = base64.b64decode(d.text.strip())
            xml = urllib.parse.unquote(zlib.decompress(data, -15).decode("utf8"))
            model = ET.fromstring(xml)
            d.text = None
            d.append(model)
    return root


def parse_style(s):
    out = {}
    for part in (s or "").split(";"):
        if not part:
            continue
        if "=" in part:
            k, v = part.split("=", 1)
            out[k] = v
        else:
            out[part] = ""
    return out


def style_str(d):
    return ";".join(k if v == "" else "%s=%s" % (k, v) for k, v in d.items()) + ";"


def plain(value):
    v = re.sub(r"<br\s*/?>", "\n", value or "", flags=re.I)
    v = re.sub(r"&#xa;|&#10;", "\n", v, flags=re.I)
    v = re.sub(r"<[^>]+>", "", v)
    return v.replace("&nbsp;", " ").strip()


def hexn(c):
    c = (c or "").strip().lstrip("#").upper()
    return c if re.fullmatch(r"[0-9A-F]{6}", c) else c


def group_rule(style, label):
    icon = style.get("grIcon", "").replace("mxgraph.aws4.", "")
    low = label.lower()
    if icon == "group_security_group" or not icon:
        for kw, rule in GROUP_BY_LABEL:
            if kw in low:
                return rule, kw
        if not icon:
            return None, None
    if icon in GROUP_BY_ICON:
        return GROUP_BY_ICON[icon], icon
    return None, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--fix", metavar="OUT", help="write a corrected COPY with official group colours")
    ap.add_argument("--black-labels", action="store_true", help="with --fix: set group label colour to black (deck rule)")
    ap.add_argument("--untint", action="store_true", help="with --fix: remove the tint fill of groups (deck groups are unfilled)")
    ap.add_argument("--open-arrows", action="store_true", help="with --fix: switch arrowheads to the deck's open arrow (changes how lines look)")
    a = ap.parse_args()

    root = load(a.file)
    cells = list(root.iter("mxCell"))
    errors, warns, info = [], [], []
    n_groups = n_icons = n_edges = 0
    changed = 0

    for c in cells:
        cid = c.get("id")
        st = parse_style(c.get("style"))
        label = plain(c.get("value"))
        is_vertex = c.get("vertex") == "1"
        is_edge = c.get("edge") == "1"

        # ---- groups
        if is_vertex and (st.get("container") == "1") and ("grIcon" in st or "group" in st.get("shape", "") or "dashed" in st or "strokeColor" in st):
            rule, why = group_rule(st, label)
            if rule is None and st.get("container") == "1" and "grIcon" not in st:
                # generic group: dashed or filled grey
                if st.get("strokeColor", "").upper().lstrip("#") not in ("", "NONE"):
                    rule, why = ("7D8998", False, st.get("dashed") == "1"), "generic group"
            if rule:
                n_groups += 1
                want, dotted, dashed = rule
                have = hexn(st.get("strokeColor"))
                name = label or why
                if why in ("group_aws_cloud", "group_aws_cloud_alt"):
                    if have not in TOLERATED_CLOUD_STROKES:
                        errors.append("GROUP   %s '%s': border %s, deck uses 000000" % (cid, name, have))
                elif have != want:
                    errors.append("GROUP   %s '%s': border %s, deck uses %s" % (cid, name, have or "none", want))
                    if a.fix:
                        st["strokeColor"] = "#" + want
                        changed += 1
                if dotted and st.get("dashed") != "1":
                    warns.append("GROUP   %s '%s': Region should be dotted (square dot)" % (cid, name))
                    if a.fix:
                        st["dashed"] = "1"
                        st["dashPattern"] = "1 1"
                        changed += 1
                fc = hexn(st.get("fontColor"))
                if fc and fc not in ("000000",):
                    info.append("GROUP   %s '%s': label colour %s, deck labels are black" % (cid, name, fc))
                    if a.fix and a.black_labels:
                        st["fontColor"] = "#000000"
                        changed += 1
                fill = st.get("fillColor", "none")
                if fill.lower() not in ("none", "") and fill.lower() != "default":
                    info.append("GROUP   %s '%s': fill %s, deck groups are unfilled" % (cid, name, fill))
                    if a.fix and a.untint:
                        st["fillColor"] = "none"
                        changed += 1
                if a.fix:
                    c.set("style", style_str(st))
            continue

        # ---- icons
        shape = st.get("shape", "")
        if is_vertex and ("resourceIcon" in shape or shape.startswith("mxgraph.aws4.")) and st.get("container") != "1":
            n_icons += 1
            g = c.find("mxGeometry")
            w = float(g.get("width", 0)) if g is not None else 0
            h = float(g.get("height", 0)) if g is not None else 0
            nm = label.replace("\n", " ")[:40] or st.get("resIcon", "")
            if w and h and (abs(w - h) > 0.5 or int(round(w)) not in (32, 48, 64)):
                warns.append("ICON    %s '%s': %gx%g, use square 32/48/64 (do not resize icons)" % (cid, nm, w, h))
            if "resourceIcon" in shape:
                fc = hexn(st.get("fillColor"))
                if fc and fc not in OFFICIAL_CATEGORY_FILLS and fc not in ("FFFFFF", "NONE"):
                    errors.append("ICON    %s '%s': fill %s is not an official category colour" % (cid, nm, fc))
                if st.get("gradientColor", "none") not in ("none", ""):
                    warns.append("ICON    %s '%s': gradient fill, Release 24 icons are flat" % (cid, nm))
            fs = st.get("fontSize")
            if fs and fs != "12":
                warns.append("LABEL   %s '%s': font size %s, deck uses 12" % (cid, nm, fs))
            lines = [l for l in label.split("\n") if l.strip()]
            if len(lines) > 2:
                warns.append("LABEL   %s '%s': %d lines, service names fit on two lines max" % (cid, nm, len(lines)))
            if lines and lines[0].strip() in ("AWS", "Amazon") and len(lines) > 1:
                warns.append("LABEL   %s '%s': 'AWS'/'Amazon' sits alone on the first line, keep it with the first word" % (cid, nm))
            continue

        # ---- callouts
        if is_vertex and "ellipse" in shape and re.fullmatch(r"\d{1,2}", label or ""):
            if hexn(st.get("fillColor")) not in ("000000", "") or hexn(st.get("fontColor")) not in ("FFFFFF",):
                warns.append("CALLOUT %s '%s': callouts are black circles with white digits" % (cid, label))
            if st.get("fontStyle") not in ("1", "3"):
                info.append("CALLOUT %s '%s': digits are bold in the deck" % (cid, label))
            continue

        # ---- edges
        if is_edge:
            n_edges += 1
            ea = st.get("endArrow", "classic")  # draw.io draws a classic head when endArrow is absent
            if ea not in ("open", "none", "openThin"):
                warns.append("ARROW   %s: endArrow=%s, deck presets use the open arrow (endArrow=open)" % (cid, ea))
                if a.fix and a.open_arrows:
                    st["endArrow"] = "open"
                    c.set("style", style_str(st))
                    changed += 1

    print("file: %s" % a.file)
    print("checked: %d groups, %d icons, %d edges" % (n_groups, n_icons, n_edges))
    for title, items in (("ERRORS", errors), ("WARNINGS", warns), ("INFO", info)):
        print("\n%s (%d)" % (title, len(items)))
        for i in items:
            print("  " + i)
    if a.fix:
        ET.ElementTree(root).write(a.fix, encoding="utf8", xml_declaration=False)
        print("\nwrote corrected copy: %s (%d style changes)" % (a.fix, changed))
    print("\nNot checked: layout, overlaps, label collisions, crossed lines, legacy/retired icons (use validate.py and a screenshot).")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
