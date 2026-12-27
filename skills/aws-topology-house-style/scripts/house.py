"""House-style AWS topology builder (style learned from 524 ICS .drawio files on Drive, 6 Nov 2026).

Differences from the team skill aws-drawio-topology (which stays untouched and is only read here for icon styles):
  - icons are 78 px (corpus median), labels 12 px Helvetica default, label below
  - groups use the style strings most common in the corpus (aws_cloud_alt, region dashed teal, vpc2 purple,
    subnets as group_security_group with green/teal fill, group_on_premise / corporate_data_center)
  - edges: plain orthogonalEdgeStyle with default colour/width/arrow (corpus default), no waypoints
  - container names follow the corpus: "AWS Cloud", "Jakarta Region (ap-southeast-3)", "VPC", "Public subnet",
    "Private App Subnet", "Private Data Subnet", "On-Premise"
  - page 1654 x 1169 style canvases are not forced; pageWidth/Height are set to fit content
"""
import json
import os
import sys
from xml.sax.saxutils import escape

TEAM = os.environ.get("SKILL_DIR", os.path.expanduser("~/.kiro/skills/aws-drawio-topology"))
CAT = json.load(open(os.path.join(TEAM, "references", "aws-catalog.json")))

ICON = 78  # corpus median icon edge
PITCH = 150  # comfortable horizontal pitch for 78 px icons with two-line labels (corpus median is a tighter 90)

P16 = ("points=[[0,0],[0.25,0],[0.5,0],[0.75,0],[1,0],[1,0.25],[1,0.5],[1,0.75],[1,1],[0.75,1],[0.5,1],[0.25,1],"
       "[0,1],[0,0.75],[0,0.5],[0,0.25]];")
_BASE = ("outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;fontSize=12;fontStyle=0;container=1;"
         "pointerEvents=0;collapsible=0;recursiveResize=0;shape=mxgraph.aws4.group;")
GROUPS = {
    # all strings are the most frequent variants found in the corpus
    "cloud": P16 + _BASE + "grIcon=mxgraph.aws4.group_aws_cloud_alt;strokeColor=#232F3E;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;fontColor=#232F3E;dashed=0;",
    "account": P16 + _BASE + "grIcon=mxgraph.aws4.group_account;strokeColor=#CD2264;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;fontColor=#CD2264;dashed=0;",
    "region": P16 + _BASE + "grIcon=mxgraph.aws4.group_region;strokeColor=#00A4A6;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;fontColor=#147EBA;dashed=1;",
    "vpc": P16 + _BASE + "grIcon=mxgraph.aws4.group_vpc2;strokeColor=#8C4FFF;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;fontColor=#AAB7B8;dashed=0;",
    "az": "sketch=0;outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;fontSize=12;fontStyle=0;container=1;pointerEvents=0;collapsible=0;recursiveResize=0;shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_availability_zone;strokeColor=#545B64;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;fontColor=#545B64;dashed=1;",
    "public_subnet": P16 + _BASE + "grIcon=mxgraph.aws4.group_security_group;grStroke=0;strokeColor=#7AA116;fillColor=#F2F6E8;verticalAlign=top;align=left;spacingLeft=30;fontColor=#248814;dashed=0;",
    "private_subnet": P16 + _BASE + "grIcon=mxgraph.aws4.group_security_group;grStroke=0;strokeColor=#00A4A6;fillColor=#E6F6F7;verticalAlign=top;align=left;spacingLeft=30;fontColor=#147EBA;dashed=0;",
    "onprem": P16 + _BASE + "grIcon=mxgraph.aws4.group_corporate_data_center;strokeColor=#7D8998;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;fontColor=#5A6C86;dashed=0;",
    "asg": P16 + _BASE.replace("shape=mxgraph.aws4.group;", "shape=mxgraph.aws4.groupCenter;") + "grIcon=mxgraph.aws4.group_auto_scaling_group;grStroke=1;strokeColor=#D86613;fillColor=none;verticalAlign=top;align=center;fontColor=#D86613;dashed=1;spacingTop=25;",
    # generic container for logical groupings that are not an AWS construct (e.g. "Amazon S3 data lake", "Security")
    "generic": "fillColor=none;strokeColor=#5A6C86;dashed=1;verticalAlign=top;fontStyle=0;fontColor=#5A6C86;whiteSpace=wrap;html=1;container=1;pointerEvents=0;collapsible=0;recursiveResize=0;",
}
BOX = "rounded=0;whiteSpace=wrap;html=1;fillColor=#EFF0F3;strokeColor=#5A6C86;fontColor=#232F3D;fontSize=12;"
TEXT = "text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;"
EDGE = "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;"


def _entry(eid, kind):
    for e in CAT:
        if e.get("id") == eid and e["k"] == kind and not e.get("legacy") and not e.get("retired"):
            return e
    sys.exit("catalog entry not found: %s (%s). Use aws_icon.py to find the id." % (eid, kind))


def attr(value):
    return escape(value, {'"': "&quot;"}).replace("\n", "&#xa;")


class Diagram:
    def __init__(self, page_w=1650, page_h=1200):
        self.cells = []
        self.page_w, self.page_h = page_w, page_h

    def group(self, cid, label, kind, x, y, w, h, parent="1"):
        self.cells.append('<mxCell id="%s" value="%s" style="%s" vertex="1" parent="%s"><mxGeometry x="%s" y="%s" width="%s" height="%s" as="geometry"/></mxCell>'
                          % (cid, attr(label), GROUPS[kind], parent, x, y, w, h))

    def node(self, cid, label, eid, kind, x, y, parent="1"):
        e = _entry(eid, kind)
        w, h = e.get("w", 130), e.get("h", 130)
        if kind == "icon":
            w = h = ICON
        else:  # shapes keep their aspect ratio, longest side = ICON
            m = max(w, h)
            w, h = round(ICON * w / m), round(ICON * h / m)
        style = e["style"] + "labelPerimeter=1;fontSize=12;"
        self.cells.append('<mxCell id="%s" value="%s" style="%s" vertex="1" parent="%s"><mxGeometry x="%s" y="%s" width="%s" height="%s" as="geometry"/></mxCell>'
                          % (cid, attr(label), style, parent, x, y, w, h))

    def box(self, cid, label, x, y, w, h, parent="1"):
        self.cells.append('<mxCell id="%s" value="%s" style="%s" vertex="1" parent="%s"><mxGeometry x="%s" y="%s" width="%s" height="%s" as="geometry"/></mxCell>'
                          % (cid, attr(label), BOX, parent, x, y, w, h))

    def text(self, cid, label, x, y, w, h, parent="1"):
        self.cells.append('<mxCell id="%s" value="%s" style="%s" vertex="1" parent="%s"><mxGeometry x="%s" y="%s" width="%s" height="%s" as="geometry"/></mxCell>'
                          % (cid, attr(label), TEXT, parent, x, y, w, h))

    def edge(self, cid, src, tgt, parent="1", label="", dashed=False, ports=""):
        self.cells.append('<mxCell id="%s" value="%s" style="%s%s%s" edge="1" parent="%s" source="%s" target="%s"><mxGeometry relative="1" as="geometry"/></mxCell>'
                          % (cid, attr(label), EDGE, "dashed=1;" if dashed else "", ports, parent, src, tgt))

    def save(self, path):
        xml = ('<mxfile host="app.diagrams.net"><diagram id="topology" name="Architecture">'
               '<mxGraphModel adaptiveColors="auto" dx="0" dy="0" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" '
               'arrows="1" fold="1" page="1" pageScale="1" pageWidth="%d" pageHeight="%d" math="0" shadow="0"><root>'
               '<mxCell id="0"/><mxCell id="1" parent="0"/>%s</root></mxGraphModel></diagram></mxfile>'
               % (self.page_w, self.page_h, "".join(self.cells)))
        open(path, "w", encoding="utf-8").write(xml)
        print("wrote", path, len(self.cells), "cells")
