import sys, re, zipfile
from pptx import Presentation

DECK = sys.argv[1]
N = int(sys.argv[2])
prs = Presentation(DECK)
s = prs.slides[N - 1]

def walk(shapes, depth=0):
    for sh in shapes:
        yield depth, sh
        if sh.shape_type == 6:
            yield from walk(sh.shapes, depth + 1)

def ln_xml(sh):
    x = sh._element.xml
    m = re.search(r"<a:ln[^>]*>.*?</a:ln>", x, re.S)
    if not m:
        return ""
    t = m.group(0)
    head = re.search(r"<a:headEnd[^>]*/>", t)
    tail = re.search(r"<a:tailEnd[^>]*/>", t)
    w = re.search(r'<a:ln w="(\d+)"', t)
    col = re.search(r'srgbClr val="([0-9A-Fa-f]{6})"', t)
    sc = re.search(r'schemeClr val="(\w+)"', t)
    dash = re.search(r'prstDash val="(\w+)"', t)
    return "w=%s col=%s dash=%s head=%s tail=%s" % (
        round(int(w.group(1)) / 12700, 2) if w else None,
        col.group(1) if col else (sc.group(1) if sc else None),
        dash.group(1) if dash else None,
        head.group(0) if head else None,
        tail.group(0) if tail else None,
    )

for d, sh in walk(s.shapes):
    if sh.name.startswith(("Footer", "Slide Number", "Title")):
        continue
    t = sh.text_frame.text.replace("\n", " / ")[:46] if sh.has_text_frame else ""
    pic = ""
    if sh.shape_type == 13:
        try:
            pic = sh.image.filename or sh.image.content_type
        except Exception:
            pass
    ex = ln_xml(sh) if sh.shape_type in (9, 1) else ""
    print("%s%-14s %-30s x=%.2f y=%.2f w=%.2f h=%.2f %s '%s' %s" % (
        "  " * d, str(sh.shape_type)[:14], sh.name[:30],
        (sh.left or 0) / 914400, (sh.top or 0) / 914400, (sh.width or 0) / 914400, (sh.height or 0) / 914400, pic, t, ex))
