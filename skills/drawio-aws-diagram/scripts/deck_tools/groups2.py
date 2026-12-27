import sys, re
from pptx import Presentation

DECK = sys.argv[1]
N = int(sys.argv[2])
prs = Presentation(DECK)
s = prs.slides[N - 1]

def walk(shapes):
    for sh in shapes:
        if sh.shape_type == 6:
            yield from walk(sh.shapes)
        else:
            yield sh

for sh in walk(s.shapes):
    if not sh.has_text_frame or not sh.text_frame.text.strip():
        continue
    x = sh._element.xml
    if "<a:ln" not in x:
        continue
    name = sh.text_frame.text.replace("\n", " / ")[:32]
    spfill = re.search(r"<p:spPr>.*?</p:spPr>", x, re.S)
    sp = spfill.group(0) if spfill else ""
    fill = re.search(r"<a:solidFill>\s*<a:(srgbClr|schemeClr) val=\"(\w+)\"", sp)
    nofill = "<a:noFill/>" in sp.split("<a:ln")[0]
    alpha = re.search(r'<a:alpha val="(\d+)"', sp.split("<a:ln")[0])
    fcol = re.findall(r"<a:rPr[^>]*>.*?</a:rPr>", x, re.S)
    fc = None
    if fcol:
        m = re.search(r'(srgbClr|schemeClr) val="(\w+)"', fcol[0])
        fc = m.group(2) if m else None
    sz = re.search(r'<a:rPr[^>]*sz="(\d+)"', x)
    lat = re.search(r'<a:latin typeface="([^"]+)"', x)
    anchor = re.search(r'<a:bodyPr[^>]*anchor="(\w+)"', x)
    algn = re.search(r'<a:pPr[^>]*algn="(\w+)"', x)
    print("%-32s fill=%-14s alpha=%-6s labelcolor=%-10s size=%-5s font=%-8s anchor=%s algn=%s" % (
        name, ("none" if nofill else (fill.group(2) if fill else "-")), alpha.group(1) if alpha else "-", fc,
        (int(sz.group(1)) / 100 if sz else None), lat.group(1) if lat else None,
        anchor.group(1) if anchor else None, algn.group(1) if algn else None))
