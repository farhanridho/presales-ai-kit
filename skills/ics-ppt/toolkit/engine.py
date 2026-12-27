# Shared layout engine: builds slide specs into python-pptx AND a Pillow preview.
import copy, os
from PIL import Image, ImageDraw, ImageFont

FONT_PATH = "/usr/local/lib/python3.12/site-packages/kiro_crew/static/dist/assets/KaTeX_SansSerif-Regular-BNo7hRIc.ttf"
FONT_B_PATH = "/usr/local/lib/python3.12/site-packages/kiro_crew/static/dist/assets/KaTeX_SansSerif-Bold-CFMepnvq.ttf"
if not os.path.exists(FONT_PATH):  # fallback measuring font
    FONT_PATH = FONT_B_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
WIDTH_SAFETY = 1.10   # Instrument Sans vs measuring font, keep a margin
LINE = 1.22           # line height factor (em)
INSET = 0.05          # inch, text box inset on each side

BLACK, RED, GREY, LINEC, PAPER, WHITE = "000000", "EC1C24", "5A5852", "D8D5CE", "F3F0E9", "FFFFFF"
LIGHT, NUMG = "C9C7C2", "9A9892"

_fonts = {}
def font(size_pt, bold=False, scale=1.0):
    key = (round(size_pt * scale, 2), bold)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(FONT_B_PATH if bold else FONT_PATH, max(1, int(round(size_pt * scale))))
    return _fonts[key]

def text_w_pt(txt, size, bold=False):
    # measure at 10x for precision, return width in points
    f = font(size * 10, bold)
    return f.getlength(txt) / 10.0 * WIDTH_SAFETY

def wrap(runs, size, width_in, bold_default=False):
    """runs: list of (text, opts). Returns list of lines; each line list of (text, opts)."""
    max_pt = (width_in - 2 * INSET) * 72
    words = []
    for t, o in runs:
        for i, w in enumerate(t.split(" ")):
            words.append((w, o, i > 0 or (words and t.startswith(" "))))
    lines, cur, cur_w = [], [], 0.0
    for w, o, _ in words:
        sz = o.get("size", size)
        b = o.get("bold", bold_default)
        piece = (w if not cur else " " + w)
        pw = text_w_pt(piece, sz, b)
        if cur and cur_w + pw > max_pt:
            lines.append(cur); cur = [(w, o)]; cur_w = text_w_pt(w, sz, b)
        else:
            cur.append((piece if cur else w, o)); cur_w += pw
    if cur:
        lines.append(cur)
    return lines or [[("", {})]]

def para_height_pt(p, width_in):
    size = p.get("size", 10)
    indent = 0.16 if p.get("bullet") else 0
    lines = wrap(p["runs"], size, width_in - indent, p.get("bold", False))
    return len(lines) * size * LINE + p.get("after", 0), lines

def text_height_in(el):
    tot = 0
    for p in el["paras"]:
        h, _ = para_height_pt(p, el["w"])
        tot += h
    return tot / 72.0 + 2 * INSET

# ---------------- spec helpers ----------------
def P(text, size=10, color=BLACK, bold=False, align="l", after=0, bullet=False, runs=None):
    if runs is None:
        runs = [(text, {})]
    return {"runs": runs, "size": size, "color": color, "bold": bold, "align": align, "after": after, "bullet": bullet}

def T(x, y, w, h, paras, anchor="t", name=None):
    if isinstance(paras, dict):
        paras = [paras]
    return {"k": "text", "x": x, "y": y, "w": w, "h": h, "paras": paras, "anchor": anchor, "name": name}

def R(x, y, w, h, fill=WHITE, line=LINEC, rnd=True, lw=0.75):
    return {"k": "rect", "x": x, "y": y, "w": w, "h": h, "fill": fill, "line": line, "rnd": rnd, "lw": lw}

def TRI(x, y, w=0.18, h=0.2, fill=RED, rot=90):
    return {"k": "tri", "x": x, "y": y, "w": w, "h": h, "fill": fill, "rot": rot}

def PIC(path, x, y, w, h):
    return {"k": "pic", "path": path, "x": x, "y": y, "w": w, "h": h}

# ---------------- fit audit ----------------
def audit(slides):
    issues = []
    for si, s in enumerate(slides, 1):
        for el in s["els"]:
            if el["x"] < -0.001 or el["y"] < -0.001 or el["x"] + el["w"] > 10.001 or el["y"] + el["h"] > 5.626:
                issues.append("S%d OOB %s at (%.2f,%.2f,%.2f,%.2f)" % (si, el["k"], el["x"], el["y"], el["w"], el["h"]))
            if el["k"] == "text":
                need = text_height_in(el)
                if need > el["h"] + 0.01:
                    first = el["paras"][0]["runs"][0][0][:40]
                    issues.append("S%d TEXT OVERFLOW need %.2f > box %.2f : %s" % (si, need, el["h"], first))
    return issues

# ---------------- preview renderer ----------------
def render(slides, outdir, dark_bg_path, dpi=96):
    os.makedirs(outdir, exist_ok=True)
    W, H = int(10 * dpi), int(5.625 * dpi)
    sc = dpi / 72.0
    bgimg = Image.open(dark_bg_path).convert("RGB").resize((W, H)) if dark_bg_path else None
    paths = []
    for si, s in enumerate(slides, 1):
        if s.get("dark") and bgimg is not None:
            im = bgimg.copy()
        else:
            im = Image.new("RGB", (W, H), "white")
        d = ImageDraw.Draw(im)
        for el in s["els"]:
            X, Y, Wd, Ht = [int(v * dpi) for v in (el["x"], el["y"], el["w"], el["h"])]
            if el["k"] == "rect":
                fill = "#" + el["fill"] if el["fill"] else None
                outl = "#" + el["line"] if el["line"] else None
                if el["rnd"]:
                    d.rounded_rectangle([X, Y, X + Wd, Y + Ht], radius=max(2, int(0.06 * dpi)), fill=fill, outline=outl)
                else:
                    d.rectangle([X, Y, X + Wd, Y + Ht], fill=fill, outline=outl)
            elif el["k"] == "tri":
                if el.get("rot", 90) == 180:
                    d.polygon([(X, Y), (X + Wd, Y), (X + Wd // 2, Y + Ht)], fill="#" + el["fill"])
                else:
                    d.polygon([(X, Y), (X + Wd, Y + Ht // 2), (X, Y + Ht)], fill="#" + el["fill"])
            elif el["k"] == "pic":
                try:
                    pi = Image.open(el["path"]).convert("RGBA").resize((max(1, Wd), max(1, Ht)))
                    im.paste(pi, (X, Y), pi)
                except Exception:
                    d.rectangle([X, Y, X + Wd, Y + Ht], outline="#999")
            elif el["k"] == "text":
                d.rectangle([X, Y, X + Wd, Y + Ht], outline="#e9d0d0")
                total = text_height_in(el) * dpi
                cy = Y + INSET * dpi
                if el["anchor"] == "ctr":
                    cy = Y + (Ht - total) / 2 + INSET * dpi
                elif el["anchor"] == "b":
                    cy = Y + Ht - total + INSET * dpi
                for p in el["paras"]:
                    size = p.get("size", 10)
                    ind = 0.16 if p.get("bullet") else 0
                    _, lines = para_height_pt(p, el["w"])
                    for li, line in enumerate(lines):
                        lw = sum(text_w_pt(t, o.get("size", size), o.get("bold", p.get("bold"))) / WIDTH_SAFETY for t, o in line) * sc
                        cx = X + (INSET + ind) * dpi
                        if p.get("align") == "c":
                            cx = X + (Wd - lw) / 2
                        elif p.get("align") == "r":
                            cx = X + Wd - INSET * dpi - lw
                        if p.get("bullet") and li == 0:
                            d.text((X + INSET * dpi, cy), "•", font=font(size, False, sc), fill="#" + p.get("color", BLACK))
                        for t, o in line:
                            f = font(o.get("size", size), o.get("bold", p.get("bold")), sc)
                            d.text((cx, cy), t, font=f, fill="#" + o.get("color", p.get("color", BLACK)))
                            cx += f.getlength(t)
                        cy += size * LINE * sc
                    cy += p.get("after", 0) * sc
        pth = os.path.join(outdir, "s%02d.png" % si)
        im.save(pth)
        paths.append(pth)
    return paths

def contact_sheet(paths, out, cols=2, scale=0.5):
    ims = [Image.open(p) for p in paths]
    w, h = int(ims[0].width * scale), int(ims[0].height * scale)
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w + (cols + 1) * 6, rows * h + (rows + 1) * 6), "#888")
    for i, im in enumerate(ims):
        sheet.paste(im.resize((w, h)), (6 + (i % cols) * (w + 6), 6 + (i // cols) * (h + 6)))
    sheet.save(out)
