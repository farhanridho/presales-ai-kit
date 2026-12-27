import copy
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.oxml.ns import qn
from lxml import etree
from engine import INSET
import run  # builds + audits the spec
import deck

import os
# Source of the 3 mandatory ICS template slides (About ICS, Customers, Thank You) = its LAST 3 slides
BASE = getattr(deck, "TEMPLATE_PPTX", os.path.expanduser("~/.kiro/ics-assets/ics-brand/presentation-kit/ics-template-slides-source.pptx"))
OUT = deck.OUT
FONT = "Instrument Sans"

prs = Presentation(BASE)
# keep only the 3 template slides (last 3), drop the rest
sldIdLst = prs.slides._sldIdLst
ids = list(sldIdLst)
for sid in ids[:-3]:
    rid = sid.get(qn("r:id"))
    sldIdLst.remove(sid)
    prs.part.drop_rel(rid)
template_ids = list(sldIdLst)
from pptx.opc.packuri import PackURI
for k, sid in enumerate(template_ids):
    part = prs.part.related_part(sid.get(qn("r:id")))
    part.partname = PackURI("/ppt/slides/slide%d.xml" % (901 + k))

blank = [l for l in prs.slide_masters[0].slide_layouts if l.name == "BLANK"][0]

def rgb(h):
    return RGBColor.from_string(h)

def strip_style(shape):
    st = shape._element.find(qn("p:style"))
    if st is not None:
        shape._element.remove(st)

def add_rect(sl, el):
    shp = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if el["rnd"] else MSO_SHAPE.RECTANGLE,
                              Inches(el["x"]), Inches(el["y"]), Inches(el["w"]), Inches(el["h"]))
    strip_style(shp)
    if el["rnd"]:
        shp.adjustments[0] = 0.04
    if el["fill"]:
        shp.fill.solid(); shp.fill.fore_color.rgb = rgb(el["fill"])
    else:
        shp.fill.background()
    if el["line"]:
        shp.line.color.rgb = rgb(el["line"]); shp.line.width = Pt(el.get("lw", 0.75))
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False

def add_tri(sl, el):
    cx, cy = el["x"] + el["w"] / 2, el["y"] + el["h"] / 2
    rot = el.get("rot", 90)
    ow, oh = (el["h"], el["w"]) if rot in (90, 270) else (el["w"], el["h"])
    shp = sl.shapes.add_shape(MSO_SHAPE.ISOSCELES_TRIANGLE, Inches(cx - ow / 2), Inches(cy - oh / 2), Inches(ow), Inches(oh))
    strip_style(shp)
    shp.rotation = rot
    shp.fill.solid(); shp.fill.fore_color.rgb = rgb(el["fill"])
    shp.line.fill.background()
    shp.shadow.inherit = False

def set_bullet(p):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(Inches(0.16)))
    pPr.set("indent", str(-Inches(0.16)))
    for tag in ("a:buNone", "a:buChar", "a:buFont"):
        for e in pPr.findall(qn(tag)):
            pPr.remove(e)
    buFont = etree.SubElement(pPr, qn("a:buFont")); buFont.set("typeface", "Arial")
    buChar = etree.SubElement(pPr, qn("a:buChar")); buChar.set("char", "•")

def add_text(sl, el):
    tb = sl.shapes.add_textbox(Inches(el["x"]), Inches(el["y"]), Inches(el["w"]), Inches(el["h"]))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, side, Inches(INSET))
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "ctr": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[el["anchor"]]
    for i, pd in enumerate(el["paras"]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[pd.get("align", "l")]
        if pd.get("after"):
            p.space_after = Pt(pd["after"])
        if pd.get("bullet"):
            set_bullet(p)
        for txt, o in pd["runs"]:
            if txt == "":
                continue
            r = p.add_run(); r.text = txt
            f = r.font
            f.name = FONT
            f.size = Pt(o.get("size", pd.get("size", 10)))
            f.bold = bool(o.get("bold", pd.get("bold", False)))
            f.color.rgb = rgb(o.get("color", pd.get("color", "000000")))
            rPr = r._r.get_or_add_rPr()
            for tag in ("a:ea", "a:cs"):
                e = etree.SubElement(rPr, qn(tag)); e.set("typeface", FONT)

def add_pic(sl, el):
    sl.shapes.add_picture(el["path"], Inches(el["x"]), Inches(el["y"]), Inches(el["w"]), Inches(el["h"]))

new_ids = []
for spec in run.slides:
    sl = prs.slides.add_slide(blank)
    for ph in list(sl.placeholders):
        ph._element.getparent().remove(ph._element)
    if spec.get("dark"):
        sl.shapes.add_picture(deck.DARK_BG, 0, 0, prs.slide_width, prs.slide_height)
    for el in spec["els"]:
        {"rect": add_rect, "tri": add_tri, "text": add_text, "pic": add_pic}[el["k"]](sl, el)
    new_ids.append(sldIdLst[-1])

# order: content first, then the 3 template slides
for sid in list(sldIdLst):
    sldIdLst.remove(sid)
for sid in new_ids + template_ids:
    sldIdLst.append(sid)

prs.core_properties.title = getattr(deck, "TITLE", OUT)
prs.core_properties.author = getattr(deck, "AUTHOR", "ICS Compute")
prs.save(OUT)
print("saved", OUT)
