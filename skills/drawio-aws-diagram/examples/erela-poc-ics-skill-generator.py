"""Erela POC topology built to the ICS team skill aws-drawio-topology (hand-laid, no layout engine).
Styles come straight from the skill catalog (references/aws-catalog.json)."""
import json
import os
import sys
from xml.sax.saxutils import escape

SKILL = os.environ["SKILL_DIR"]
OUT = sys.argv[1]
CAT = json.load(open(os.path.join(SKILL, "references", "aws-catalog.json")))


def entry(eid, kind):
    for e in CAT:
        if e.get("id") == eid and e["k"] == kind and not e.get("legacy") and not e.get("retired"):
            return e
    sys.exit("missing catalog entry: %s (%s)" % (eid, kind))


def style_of(eid, kind):
    e = entry(eid, kind)
    w, h = e.get("w", 130), e.get("h", 130)
    if kind == "icon":
        w, h = 48, 48
    else:
        w, h = round(48 * w / max(w, h)), round(48 * h / max(w, h))
    return e["style"] + "labelPerimeter=1;", w, h


G = ("sketch=0;outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;fontSize=12;fontStyle=0;"
     "container=1;pointerEvents=0;collapsible=0;recursiveResize=0;")
ST_CLOUD = G + "shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_aws_cloud;strokeColor=#232F3E;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;fontColor=#232F3E;dashed=0;"
ST_REGION = G + "shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_region;strokeColor=#00A4A6;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;fontColor=#147EBA;dashed=1;"
ST_DC = G + "shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_corporate_data_center;strokeColor=#7D8998;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;fontColor=#5A6C86;dashed=0;"
ST_GENERIC = "fillColor=none;strokeColor=#5A6C86;dashed=1;verticalAlign=top;fontStyle=0;fontColor=#5A6C86;whiteSpace=wrap;html=1;container=1;pointerEvents=0;collapsible=0;recursiveResize=0;"
ST_BOX = "rounded=0;whiteSpace=wrap;html=1;fillColor=#EFF0F3;strokeColor=#5A6C86;fontColor=#232F3D;fontSize=12;"
ST_TITLE = "text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;whiteSpace=wrap;fontSize=16;fontStyle=1;fontColor=#232F3E;"
EDGE = ("edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#232F3E;strokeWidth=2;endArrow=classic;"
        "endFill=1;jettySize=auto;orthogonalLoop=1;labelBackgroundColor=default;defaultLabelBackgroundColor=page;")

cells = []


def vertex(cid, value, style, parent, x, y, w, h):
    cells.append('<mxCell id="%s" value="%s" style="%s" vertex="1" parent="%s"><mxGeometry x="%s" y="%s" width="%s" height="%s" as="geometry"/></mxCell>'
                 % (cid, escape(value, {'"': "&quot;"}), style, parent, x, y, w, h))


def node(cid, label, eid, kind, parent, x, y):
    st, w, h = style_of(eid, kind)
    vertex(cid, label, st, parent, x, y, w, h)


def edge(cid, src, tgt, parent, label="", ports=""):
    cells.append('<mxCell id="%s" value="%s" style="%s%s" edge="1" parent="%s" source="%s" target="%s"><mxGeometry relative="1" as="geometry"/></mxCell>'
                 % (cid, escape(label), EDGE, ports, parent, src, tgt))


NL = "&#xa;"

# title
vertex("title", "Erela POC - data platform on AWS (on-premises to AWS, Jakarta)", ST_TITLE, "1", 40, 20, 700, 30)

# on-premises
vertex("onprem", "On-premises data center", ST_DC, "1", 40, 100, 300, 440)
node("ifs", "IFS ERP" + NL + "(supply chain)", "servers", "shape", "onprem", 40, 70)
node("ora", "Oracle database", "servers", "shape", "onprem", 40, 190)
node("prod", "Production" + NL + "application", "servers", "shape", "onprem", 40, 310)
node("cgw", "Customer gateway", "customer_gateway", "shape", "onprem", 210, 190)

# connectivity (AWS-side VPN connection, drawn between the two environments)
node("vpn", "Site-to-Site VPN", "site_to_site_vpn", "icon", "1", 410, 290)

# AWS cloud / region
vertex("cloud", "AWS Cloud (new account)", ST_CLOUD, "1", 520, 40, 1100, 720)
vertex("region", "Region ap-southeast-3 (Jakarta)", ST_REGION, "cloud", 20, 50, 1060, 650)
node("vgw", "Virtual private" + NL + "gateway", "vpn_gateway", "shape", "region", 40, 200)
node("glue", "AWS Glue" + NL + "ingestion and ETL", "glue", "icon", "region", 190, 200)
vertex("lake", "Amazon S3 data lake", ST_GENERIC, "region", 300, 130, 400, 210)
node("bronze", "Bronze" + NL + "(raw)", "s3", "icon", "lake", 20, 70)
node("silver", "Silver" + NL + "(cleaned)", "s3", "icon", "lake", 160, 70)
node("gold", "Gold" + NL + "(business-ready)", "s3", "icon", "lake", 300, 70)
node("rs", "Redshift Serverless", "redshift", "icon", "region", 760, 200)
node("qs", "Amazon QuickSight", "quick_suite", "icon", "region", 900, 200)
vertex("mkt", "Marketing data" + NL + "(already on AWS)", ST_BOX, "region", 139, 350, 150, 50)

vertex("sec", "Security and cost control", ST_GENERIC, "region", 40, 470, 620, 150)
node("kms", "KMS", "key_management_service", "icon", "sec", 30, 50)
node("iam", "IAM", "identity_and_access_management", "icon", "sec", 180, 50)
node("ct", "CloudTrail", "cloudtrail", "icon", "sec", 330, 50)
node("cw", "CloudWatch", "cloudwatch_2", "icon", "sec", 480, 50)

# connectors
RIGHT = "exitX=1;exitY=0.5;exitDx=0;exitDy=0;"
edge("e1", "ifs", "cgw", "onprem", ports=RIGHT + "entryX=0;entryY=0.25;entryDx=0;entryDy=0;")
edge("e2", "ora", "cgw", "onprem", ports=RIGHT + "entryX=0;entryY=0.5;entryDx=0;entryDy=0;")
edge("e3", "prod", "cgw", "onprem", ports=RIGHT + "entryX=0;entryY=0.75;entryDx=0;entryDy=0;")
edge("e4", "cgw", "vpn", "1", label="IPsec tunnel")
edge("e5", "vpn", "vgw", "1")
edge("e6", "vgw", "glue", "region")
edge("e7", "mkt", "glue", "region")
edge("e8", "glue", "bronze", "region")
edge("e9", "bronze", "silver", "lake")
edge("e10", "silver", "gold", "lake")
edge("e11", "gold", "rs", "region")
edge("e12", "rs", "qs", "region")

xml = ('<mxfile host="app.diagrams.net"><diagram id="erela-1" name="Architecture">'
       '<mxGraphModel adaptiveColors="auto" dx="0" dy="0" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" '
       'arrows="1" fold="1" page="1" pageScale="1" pageWidth="1700" pageHeight="800" math="0" shadow="0"><root>'
       '<mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(cells) + '</root></mxGraphModel></diagram></mxfile>')
open(OUT, "w", encoding="utf-8").write(xml)
print("wrote", OUT, len(cells), "cells")
