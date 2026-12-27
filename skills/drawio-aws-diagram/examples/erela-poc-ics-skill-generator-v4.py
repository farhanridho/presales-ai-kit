"""Erela POC topology v4, built to the ICS team skill aws-drawio-topology (hand-laid, no layout engine).
Changes from v3 (Well-Architected review findings): VPC with private subnets, VGW attached inside the VPC,
S3 gateway endpoint, KMS connected to the S3 data lake, AWS Budgets in the cost-control group, legend.
CIDRs and AZ count are not drawn: they are open questions for the customer (nothing is invented).
Styles come from the skill catalog (references/aws-catalog.json)."""
import json
import os
import sys
from xml.sax.saxutils import escape

SKILL = os.environ.get("SKILL_DIR", os.path.expanduser("~/.kiro/skills/aws-drawio-topology"))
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


def attr(value):
    # escape XML specials first, then encode real line breaks as character references
    return escape(value, {'"': "&quot;"}).replace("\n", "&#xa;")


G = ("sketch=0;outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;fontSize=12;fontStyle=0;"
     "container=1;pointerEvents=0;collapsible=0;recursiveResize=0;")
ST_CLOUD = G + "shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_aws_cloud;strokeColor=#232F3E;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;fontColor=#232F3E;dashed=0;"
ST_REGION = G + "shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_region;strokeColor=#00A4A6;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;fontColor=#147EBA;dashed=1;"
ST_VPC = G + "shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_vpc2;strokeColor=#8C4FFF;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;fontColor=#AAB7B8;dashed=0;"
ST_PRIVATE = G + "shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_security_group;grStroke=0;strokeColor=#00A4A6;fillColor=#E6F6F7;verticalAlign=top;align=left;spacingLeft=30;fontColor=#147EBA;dashed=0;"
ST_DC = G + "shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_corporate_data_center;strokeColor=#7D8998;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;fontColor=#5A6C86;dashed=0;"
ST_GENERIC = "fillColor=none;strokeColor=#5A6C86;dashed=1;verticalAlign=top;fontStyle=0;fontColor=#5A6C86;whiteSpace=wrap;html=1;container=1;pointerEvents=0;collapsible=0;recursiveResize=0;"
ST_BOX = "rounded=0;whiteSpace=wrap;html=1;fillColor=#EFF0F3;strokeColor=#5A6C86;fontColor=#232F3D;fontSize=12;"
ST_TITLE = "text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;whiteSpace=wrap;fontSize=16;fontStyle=1;fontColor=#232F3E;"
ST_LEGEND = "text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=top;whiteSpace=wrap;fontSize=12;fontColor=#232F3E;"
EDGE = ("edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#232F3E;strokeWidth=2;endArrow=classic;"
        "endFill=1;jettySize=auto;orthogonalLoop=1;labelBackgroundColor=default;defaultLabelBackgroundColor=page;")

cells = []


def vertex(cid, value, style, parent, x, y, w, h):
    cells.append('<mxCell id="%s" value="%s" style="%s" vertex="1" parent="%s"><mxGeometry x="%s" y="%s" width="%s" height="%s" as="geometry"/></mxCell>'
                 % (cid, attr(value), style, parent, x, y, w, h))


def node(cid, label, eid, kind, parent, x, y):
    st, w, h = style_of(eid, kind)
    vertex(cid, label, st, parent, x, y, w, h)


def edge(cid, src, tgt, parent, label="", ports="", dashed=False):
    cells.append('<mxCell id="%s" value="%s" style="%s%s%s" edge="1" parent="%s" source="%s" target="%s"><mxGeometry relative="1" as="geometry"/></mxCell>'
                 % (cid, attr(label), EDGE, "dashed=1;" if dashed else "", ports, parent, src, tgt))


vertex("title", "Erela POC - data platform on AWS (on-premises to AWS, Jakarta)", ST_TITLE, "1", 40, 20, 700, 30)

# on-premises (same as v3)
vertex("onprem", "On-premises data center", ST_DC, "1", 40, 100, 300, 440)
node("ifs", "IFS ERP\n(supply chain)", "servers", "shape", "onprem", 40, 70)
node("ora", "Oracle database", "servers", "shape", "onprem", 40, 190)
node("prod", "Production\napplication", "servers", "shape", "onprem", 40, 310)
node("cgw", "Customer gateway", "customer_gateway", "shape", "onprem", 210, 190)

node("vpn", "Site-to-Site VPN", "site_to_site_vpn", "icon", "1", 410, 290)
vertex("legend", "Solid line: data flow\nDashed line: encryption / management", ST_LEGEND, "1", 40, 570, 300, 50)

# AWS cloud / region
vertex("cloud", "AWS Cloud (new account)", ST_CLOUD, "1", 520, 120, 1000, 810)
vertex("region", "Region ap-southeast-3 (Jakarta)", ST_REGION, "cloud", 20, 50, 960, 740)

# VPC: virtual private gateway, private subnets (Glue connection, Redshift Serverless), S3 gateway endpoint
vertex("vpc", "VPC", ST_VPC, "region", 20, 40, 760, 190)
node("vgw", "Virtual private\ngateway", "vpn_gateway", "shape", "vpc", 20, 80)
vertex("subg", "Private subnet", ST_PRIVATE, "vpc", 119, 30, 150, 150)
node("glue", "AWS Glue\n(VPC connection)", "glue", "icon", "subg", 51, 50)
node("s3ep", "S3 gateway\nendpoint", "endpoints", "shape", "vpc", 320, 80)
vertex("subr", "Private subnet", ST_PRIVATE, "vpc", 559, 30, 170, 150)
node("rs", "Redshift\nServerless", "redshift", "icon", "subr", 61, 50)

# regional services outside the VPC
node("qs", "Amazon QuickSight", "quick_suite", "icon", "region", 840, 120)
vertex("lake", "Amazon S3 data lake", ST_GENERIC, "region", 310, 290, 420, 250)
node("bronze", "Bronze\n(raw)", "s3", "icon", "lake", 30, 50)
node("silver", "Silver\n(cleaned)", "s3", "icon", "lake", 180, 50)
node("gold", "Gold\n(business-ready)", "s3", "icon", "lake", 330, 50)
vertex("mkt", "Marketing data\n(already on AWS)", ST_BOX, "region", 139, 350, 150, 50)

vertex("sec", "Security and cost control", ST_GENERIC, "region", 40, 560, 740, 150)
node("iam", "IAM", "identity_and_access_management", "icon", "sec", 30, 50)
node("ct", "CloudTrail", "cloudtrail", "icon", "sec", 172, 50)
node("cw", "CloudWatch", "cloudwatch_2", "icon", "sec", 314, 50)
node("kms", "KMS", "key_management_service", "icon", "sec", 456, 50)
node("bud", "AWS Budgets", "budgets_2", "icon", "sec", 598, 50)

# connectors
RIGHT = "exitX=1;exitY=0.5;exitDx=0;exitDy=0;"
edge("e1", "ifs", "cgw", "onprem", ports=RIGHT + "entryX=0;entryY=0.25;entryDx=0;entryDy=0;")
edge("e2", "ora", "cgw", "onprem", ports=RIGHT + "entryX=0;entryY=0.5;entryDx=0;entryDy=0;")
edge("e3", "prod", "cgw", "onprem", ports=RIGHT + "entryX=0;entryY=0.75;entryDx=0;entryDy=0;")
edge("e4", "cgw", "vpn", "1", label="IPsec tunnel")
edge("e5", "vpn", "vgw", "1")
edge("e6", "vgw", "glue", "vpc", ports="exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;")
edge("e7", "glue", "s3ep", "vpc")
edge("e8", "s3ep", "bronze", "region")
edge("e9", "bronze", "silver", "lake")
edge("e10", "silver", "gold", "lake")
edge("e11", "gold", "rs", "region")
edge("e12", "rs", "qs", "region")
edge("e13", "mkt", "glue", "region", ports="exitX=0.5;exitY=0;exitDx=0;exitDy=0;entryX=0.5;entryY=1;entryDx=0;entryDy=0;")
edge("e14", "kms", "lake", "region", label="encrypt", dashed=True)

xml = ('<mxfile host="app.diagrams.net"><diagram id="erela-4" name="Architecture">'
       '<mxGraphModel adaptiveColors="auto" dx="0" dy="0" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" '
       'arrows="1" fold="1" page="1" pageScale="1" pageWidth="1700" pageHeight="1000" math="0" shadow="0"><root>'
       '<mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(cells) + '</root></mxGraphModel></diagram></mxfile>')
open(OUT, "w", encoding="utf-8").write(xml)
print("wrote", OUT, len(cells), "cells")
