import sys
from engine import *
import deck

def finalize(slides):
    for i, s in enumerate(slides, 1):
        if s.get("num"):
            s["els"].append(T(9.0, 5.22, 0.6, 0.26, P("%02d" % i, 9.5, NUMG if s["dark"] else GREY, align="r")))
    return slides

slides = finalize(deck.slides)
iss = audit(slides)
print("slides:", len(slides))
print("\n".join(iss) if iss else "AUDIT OK")
if "--render" in sys.argv:
    paths = render(slides, "preview", deck.DARK_BG)
    for k in range(0, len(paths), 6):
        contact_sheet(paths[k:k + 6], "preview/sheet%d.png" % (k // 6 + 1), cols=2, scale=0.6)
    print("rendered", len(paths))
