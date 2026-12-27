#!/usr/bin/env python3
"""make_pdf: Markdown -> professional PDF (ICS Brand Kit 2026 by default) with ReportLab.

Usage:
  python3 make_pdf.py input.md output.pdf --title "Proposal" --subtitle "..." \
      [--client "PT X"] [--date "30 Nov 2026"] [--doc-type "Technical Proposal"] \
      [--no-cover] [--no-brand] [--confidential "Confidential"] [--toc] [--landscape]

Markdown supported: # ## ### headings, paragraphs, **bold**, *italic*, `code`, [link](url),
- bullets (2-space nesting), 1. numbered, > note, | pipe | tables |, ``` code blocks ```,
![caption](image.png), --- rule, <!-- pagebreak -->.
"""
import argparse, html, os, re, sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether, ListFlowable, ListItem,
                                NextPageTemplate, PageBreak, PageTemplate, Paragraph, Preformatted,
                                Spacer, Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")
RED, DARKRED, BLACK, GREY, PAPER = (colors.HexColor(h) for h in ("#EC1C24", "#BC1823", "#000000", "#5A5852", "#F3F0E9"))
LINE = colors.HexColor("#D9D6CF")
MONO = "Courier"


def register_fonts(brand):
    if not brand:
        return "Helvetica", "Helvetica-Bold", "Helvetica-Oblique", "Helvetica-Bold"
    f = os.path.join(ASSETS, "fonts")
    for name in ("Regular", "Medium", "SemiBold", "Regular-Italic"):
        pdfmetrics.registerFont(TTFont(f"IS-{name}", os.path.join(f, f"InstrumentSans-{name}.ttf")))
    pdfmetrics.registerFontFamily("IS", normal="IS-Regular", bold="IS-SemiBold", italic="IS-Regular-Italic", boldItalic="IS-SemiBold")
    pdfmetrics.registerFont(TTFont("Mono", os.path.join(f, "JetBrainsMono-Regular.ttf")))
    global MONO
    MONO = "Mono"
    return "IS-Regular", "IS-SemiBold", "IS-Regular-Italic", "IS-Medium"


def styles(reg, semi, ital, med):
    S = {}
    S["body"] = ParagraphStyle("body", fontName=reg, fontSize=10, leading=14.5, textColor=BLACK, spaceAfter=6, alignment=TA_LEFT)
    S["h1"] = ParagraphStyle("h1", fontName=med, fontSize=18, leading=23, textColor=BLACK, spaceBefore=14, spaceAfter=8)
    S["h2"] = ParagraphStyle("h2", fontName=med, fontSize=13.5, leading=18, textColor=BLACK, spaceBefore=12, spaceAfter=5)
    S["h3"] = ParagraphStyle("h3", fontName=semi, fontSize=11, leading=15, textColor=GREY, spaceBefore=9, spaceAfter=4)
    S["cell"] = ParagraphStyle("cell", parent=S["body"], fontSize=9, leading=12, spaceAfter=0)
    S["cellh"] = ParagraphStyle("cellh", parent=S["cell"], fontName=semi, textColor=colors.white)
    S["note"] = ParagraphStyle("note", parent=S["body"], textColor=GREY, leftIndent=10, borderPadding=(6, 8, 6, 8),
                               backColor=PAPER, spaceBefore=4, spaceAfter=10)
    S["code"] = ParagraphStyle("code", fontName=MONO, fontSize=8.3, leading=11, textColor=BLACK, backColor=PAPER,
                               borderPadding=6, spaceBefore=4, spaceAfter=10)
    S["caption"] = ParagraphStyle("caption", parent=S["body"], fontSize=8.5, textColor=GREY, spaceBefore=2)
    S["toc1"] = ParagraphStyle("toc1", parent=S["body"], fontName=med, leftIndent=0, spaceAfter=3)
    S["toc2"] = ParagraphStyle("toc2", parent=S["body"], leftIndent=14, fontSize=9.5, spaceAfter=2, textColor=GREY)
    return S


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r'<font face="%s">\1</font>' % MONO, t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?!\w)", r"<i>\1</i>", t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<link href="\2" color="#BC1823"><u>\1</u></link>', t)
    return t


class Doc(BaseDocTemplate):
    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and getattr(f, "_toc_level", None) is not None:
            key = f"h{id(f)}"
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(f.getPlainText(), key, level=f._toc_level, closed=f._toc_level > 0)
            self.notify("TOCEntry", (f._toc_level, f.getPlainText(), self.page, key))


def parse(md, S, base_dir, width):
    story, lines, i = [], md.splitlines(), 0
    para = []

    def flush():
        if para:
            story.append(Paragraph(inline(" ".join(para)), S["body"]))
            para.clear()

    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if s.startswith("```"):
            flush()
            buf = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            pre = Preformatted("\n".join(buf), ParagraphStyle("pre", parent=S["code"], backColor=None, borderPadding=0))
            box = Table([[pre]], colWidths=[width])
            box.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), PAPER), ("LEFTPADDING", (0, 0), (-1, -1), 8),
                                     ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
            box.hAlign = "LEFT"
            story += [box, Spacer(1, 8)]
        elif s == "<!-- pagebreak -->":
            flush()
            story.append(PageBreak())
        elif re.match(r"^#{1,3} ", s):
            flush()
            lvl = len(s.split(" ")[0])
            p = Paragraph(inline(s[lvl + 1:]), S[f"h{lvl}"])
            p._toc_level = lvl - 1 if lvl <= 2 else None
            story.append(p)
            if lvl == 1:
                story.append(_rule(RED, 28, 1.6))
        elif s in ("---", "***"):
            flush()
            story.append(_rule(LINE, width, 0.6))
        elif s.startswith(">"):
            flush()
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip())
                i += 1
            story.append(Paragraph(inline(" ".join(buf)), S["note"]))
            continue
        elif s.startswith("|") and i + 1 < len(lines) and re.match(r"^\|?\s*:?-{3,}", lines[i + 1].strip()):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                if not re.match(r"^\|?\s*:?-{3,}", lines[i].strip()):
                    rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            story.append(_table(rows, S, width))
            story.append(Spacer(1, 8))
            continue
        elif re.match(r"^\s*([-*]|\d+\.)\s+", ln):
            flush()
            items, numbered = [], bool(re.match(r"^\s*\d+\.", ln))
            while i < len(lines) and re.match(r"^\s*([-*]|\d+\.)\s+", lines[i]):
                indent = len(lines[i]) - len(lines[i].lstrip())
                txt = re.sub(r"^\s*([-*]|\d+\.)\s+", "", lines[i])
                items.append((indent // 2, txt))
                i += 1
            story.append(_list(items, numbered, S))
            continue
        elif re.match(r"^!\[.*\]\(.+\)$", s):
            flush()
            cap, path = re.match(r"^!\[(.*)\]\((.+)\)$", s).groups()
            path = path if os.path.isabs(path) else os.path.join(base_dir, path)
            story.append(_image(path, width, cap, S))
        elif not s:
            flush()
        else:
            para.append(s)
        i += 1
    flush()
    return story


def _rule(color, w, t):
    tb = Table([[""]], colWidths=[w], rowHeights=[t])
    tb.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, -1), t, color), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    tb.hAlign = "LEFT"
    return tb


def _table(rows, S, width):
    ncol = max(len(r) for r in rows)
    rows = [r + [""] * (ncol - len(r)) for r in rows]
    # proportional widths from content length, clamped
    lens = [max(min(len(re.sub(r"[*`]", "", r[c])), 60) for r in rows) + 4 for c in range(ncol)]
    tot = sum(lens)
    cw = [width * l / tot for l in lens]
    data = [[Paragraph(inline(c), S["cellh"] if k == 0 else S["cell"]) for c in r] for k, r in enumerate(rows)]
    t = Table(data, colWidths=cw, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLACK),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#FAF9F6")]),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    t.hAlign = "LEFT"
    return t


def _list(items, numbered, S):
    def build(level_items, start=0):
        out, k = [], start
        while k < len(level_items):
            lvl, txt = level_items[k]
            children = []
            j = k + 1
            while j < len(level_items) and level_items[j][0] > lvl:
                children.append(level_items[j])
                j += 1
            flow = [Paragraph(inline(txt), ParagraphStyle("li", parent=S["body"], spaceAfter=2))]
            if children:
                base = children[0][0]
                flow.append(ListFlowable(build([(c[0] - base + 0, c[1]) for c in children]), bulletType="bullet",
                                         start="–", leftIndent=12, bulletFontSize=8, bulletFontName=S["body"].fontName))
            out.append(ListItem(flow))
            k = j
        return out
    return ListFlowable(build(items), bulletType="1" if numbered else "bullet", start=None if numbered else "•",
                        bulletFontName=S["body"].fontName, leftIndent=14, bulletColor=RED if not numbered else BLACK, bulletFontSize=11 if not numbered else 9.5,
                        spaceAfter=6)


def _image(path, width, cap, S):
    from PIL import Image as PI
    w, h = PI.open(path).size
    dw = min(width, w * 0.75)
    img = Image(path, width=dw, height=dw * h / w)
    img.hAlign = "LEFT"
    parts = [img] + ([Paragraph(inline(cap), S["caption"])] if cap else [])
    return KeepTogether(parts)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--title", default="")
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--client", default="")
    ap.add_argument("--date", default="")
    ap.add_argument("--doc-type", default="")
    ap.add_argument("--author", default="PT Innovation Cloud Services (ICS Compute)")
    ap.add_argument("--confidential", default="Confidential")
    ap.add_argument("--no-cover", action="store_true")
    ap.add_argument("--no-brand", action="store_true", help="plain Helvetica, no ICS logo")
    ap.add_argument("--toc", action="store_true")
    ap.add_argument("--landscape", action="store_true")
    a = ap.parse_args()

    brand = not a.no_brand
    reg, semi, ital, med = register_fonts(brand)
    S = styles(reg, semi, ital, med)
    size = landscape(A4) if a.landscape else A4
    W, H = size
    M = 20 * mm
    logo = os.path.join(ASSETS, "ics-logo-primary-red.png")
    md = open(a.input, encoding="utf-8").read()
    title = a.title or (re.search(r"^# (.+)$", md, re.M).group(1) if re.search(r"^# (.+)$", md, re.M) else "Document")

    def content_page(c, d):
        c.saveState()
        if brand and os.path.exists(logo):
            c.drawImage(logo, W - M - 22 * mm, H - 14 * mm, width=22 * mm, height=7 * mm, preserveAspectRatio=True, mask="auto", anchor="ne")
        c.setFont(reg, 7.5)
        c.setFillColor(GREY)
        c.drawString(M, H - 12 * mm, title[:90])
        c.setStrokeColor(LINE)
        c.setLineWidth(0.5)
        c.line(M, 14 * mm, W - M, 14 * mm)
        foot = " · ".join(x for x in (a.confidential, a.client) if x)
        c.drawString(M, 9.5 * mm, foot)
        c.setFont(med, 8.5)
        c.setFillColor(BLACK)
        c.drawRightString(W - M, 9.5 * mm, f"{d.page:02d}")
        c.restoreState()

    def cover_page(c, d):
        c.saveState()
        if brand:
            sec = os.path.join(ASSETS, "ics-logo-secondary-red.png")
            lg = sec if os.path.exists(sec) else logo
            c.drawImage(lg, M, H - 34 * mm, width=45 * mm, height=16 * mm, preserveAspectRatio=True, mask="auto", anchor="nw")
        c.setFillColor(RED)
        c.rect(M, H * 0.52, 28, 2.2, stroke=0, fill=1)
        y = H * 0.52 - 16
        c.setFillColor(GREY)
        c.setFont(semi, 9.5)
        if a.doc_type:
            c.drawString(M, H * 0.52 + 14, a.doc_type.upper())
        c.setFillColor(BLACK)
        c.setFont(med, 26)
        for line in _wrap(title, med, 26, W - 2 * M):
            y -= 30
            c.drawString(M, y, line)
        if a.subtitle:
            c.setFont(reg, 12.5)
            c.setFillColor(GREY)
            y -= 10
            for line in _wrap(a.subtitle, reg, 12.5, W - 2 * M):
                y -= 17
                c.drawString(M, y, line)
        c.setFont(reg, 9.5)
        c.setFillColor(BLACK)
        yy = 40 * mm
        for lbl, val in (("Prepared for", a.client), ("Prepared by", a.author), ("Date", a.date)):
            if val:
                c.setFillColor(GREY)
                c.drawString(M, yy, lbl)
                c.setFillColor(BLACK)
                c.drawString(M + 30 * mm, yy, val)
                yy -= 6 * mm
        c.restoreState()

    doc = Doc(a.output, pagesize=size, leftMargin=M, rightMargin=M, topMargin=22 * mm, bottomMargin=20 * mm,
              initialFontName=reg, title=title, author=a.author, subject=a.subtitle or a.doc_type, creator="ICS pdf skill (ReportLab)")
    frame = Frame(M, 20 * mm, W - 2 * M, H - 42 * mm, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    templates = [PageTemplate("content", [frame], onPage=content_page)]
    story = []
    if not a.no_cover:
        templates.insert(0, PageTemplate("cover", [Frame(M, M, W - 2 * M, H - 2 * M, id="c")], onPage=cover_page))
        story += [NextPageTemplate("content"), PageBreak()]
    doc.addPageTemplates(templates)
    if a.toc:
        toc = TableOfContents()
        toc.levelStyles = [S["toc1"], S["toc2"]]
        story += [Paragraph("Contents", S["h1"]), _rule(RED, 28, 1.6), Spacer(1, 6), toc, PageBreak()]
    story += parse(md, S, os.path.dirname(os.path.abspath(a.input)), W - 2 * M)
    doc.multiBuild(story) if a.toc else doc.build(story)
    print(f"wrote {a.output}")


def _wrap(text, font, size, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if pdfmetrics.stringWidth(t, font, size) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + ([cur] if cur else [])


if __name__ == "__main__":
    main()
