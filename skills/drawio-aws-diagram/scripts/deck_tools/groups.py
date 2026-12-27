import sys
from pptx import Presentation

DECK = sys.argv[1]
N = int(sys.argv[2])
prs = Presentation(DECK)
s = prs.slides[N - 1]

def walk(shapes, depth=0):
    for sh in shapes:
        if sh.shape_type == 6:
            yield from walk(sh.shapes, depth + 1)
        else:
            yield sh

seen = []
for sh in walk(s.shapes):
    try:
        ln = sh.line
        if ln.width is None or ln.width == 0:
            continue
        col = None
        try:
            if ln.color.type == 1:
                col = str(ln.color.rgb)
            else:
                col = str(ln.color.theme_color)
        except Exception:
            pass
        dash = None
        try:
            dash = str(ln.dash_style)
        except Exception:
            pass
        txt = sh.text_frame.text.replace("\n", " / ")[:40] if sh.has_text_frame else ""
        if not txt.strip():
            continue
        seen.append((txt, col, dash, round(ln.width / 12700, 2), round(sh.width / 914400, 2), round(sh.height / 914400, 2)))
    except Exception:
        pass

for t in seen:
    print("%-34s color=%-10s dash=%-12s w=%spt box=%sx%s in" % t)
