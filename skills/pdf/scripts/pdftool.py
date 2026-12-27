#!/usr/bin/env python3
"""pdftool: one CLI for PDF inspection, extraction, editing, comparison, redaction and QA.

Run `python3 pdftool.py <command> -h` for options. Page specs are 1-based: "1-3,5,8-".
Libraries: PyMuPDF (pymupdf), pdfplumber, pypdf, pypdfium2, Pillow, openpyxl.
"""
import argparse, difflib, glob, json, os, re, shlex, subprocess, sys

import pymupdf

pymupdf.TOOLS.mupdf_display_errors(False)


# ---------- helpers ----------
def pages_of(spec, n):
    """'1-3,5,8-' -> zero-based list, in the order given (duplicates allowed for reorder)."""
    if not spec:
        return list(range(n))
    out = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            a = int(a) if a else 1
            b = int(b) if b else n
            step = 1 if b >= a else -1
            out += [i - 1 for i in range(a, b + step, step)]
        else:
            out.append(int(part) - 1)
    bad = [i + 1 for i in out if i < 0 or i >= n]
    if bad:
        sys.exit(f"page(s) out of range 1..{n}: {bad}")
    return out


def emit(obj, out=None):
    s = json.dumps(obj, indent=2, ensure_ascii=False, default=str)
    if out:
        open(out, "w", encoding="utf-8").write(s)
        print(f"wrote {out}")
    else:
        print(s)


def save(doc, out):
    doc.save(out, garbage=3, deflate=True)
    print(f"wrote {out} ({doc.page_count} pages)")


def text_coverage(page):
    """Share of the page area covered by text blocks (0..1). Near 0 with images = scanned page."""
    area = abs(page.rect) or 1
    covered = sum(abs(pymupdf.Rect(b[:4])) for b in page.get_text("blocks") if b[6] == 0 and b[4].strip())
    return min(covered / area, 1.0)


# ---------- inspect ----------
def cmd_info(a):
    doc = pymupdf.open(a.file)
    pages = []
    for p in doc:
        pages.append({
            "page": p.number + 1,
            "size_pt": [round(p.rect.width, 1), round(p.rect.height, 1)],
            "rotation": p.rotation,
            "chars": len(p.get_text("text").strip()),
            "images": len(p.get_images()),
            "text_coverage": round(text_coverage(p), 3),
        })
    scanned = [x["page"] for x in pages if x["chars"] < 20 and x["images"] > 0]
    emit({
        "file": a.file, "pages": doc.page_count, "pdf_version": doc.metadata.get("format"),
        "encrypted": doc.is_encrypted, "needs_password": doc.needs_pass,
        "metadata": {k: v for k, v in doc.metadata.items() if v},
        "toc": doc.get_toc()[:50], "has_forms": bool(doc.is_form_pdf),
        "likely_scanned_pages": scanned,
        "page_detail": pages if a.pages_detail else f"{len(pages)} pages (use --pages-detail)",
    }, a.out)


def cmd_text(a):
    doc = pymupdf.open(a.file)
    idx = pages_of(a.pages, doc.page_count)
    if a.words:
        res = []
        for i in idx:
            p = doc[i]
            for w in p.get_text("words"):
                res.append({"page": i + 1, "x0": round(w[0], 1), "y0": round(w[1], 1),
                            "x1": round(w[2], 1), "y1": round(w[3], 1), "text": w[4],
                            "block": w[5], "line": w[6]})
        return emit(res, a.out)
    if a.blocks:
        res = []
        for i in idx:
            for b in doc[i].get_text("dict")["blocks"]:
                if b["type"] != 0:
                    continue
                for ln in b["lines"]:
                    for s in ln["spans"]:
                        if s["text"].strip():
                            res.append({"page": i + 1, "bbox": [round(v, 1) for v in s["bbox"]],
                                        "font": s["font"], "size": round(s["size"], 1),
                                        "color": f"#{s['color']:06x}", "text": s["text"]})
        return emit(res, a.out)
    chunks = []
    for i in idx:
        t = doc[i].get_text("text", sort=True)
        chunks.append(f"===== page {i + 1} =====\n{t}")
    txt = "\n".join(chunks)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(txt)
        print(f"wrote {a.out}")
    else:
        print(txt)


def cmd_tables(a):
    import pdfplumber
    found = []
    with pdfplumber.open(a.file) as pdf:
        idx = pages_of(a.pages, len(pdf.pages))
        settings = {"vertical_strategy": "text", "horizontal_strategy": "text"} if a.text_strategy else {}
        for i in idx:
            for t_i, tbl in enumerate(pdf.pages[i].extract_tables(settings)):
                rows = [[(c or "").strip() for c in r] for r in tbl if r and any(c for c in r)]
                if len(rows) >= 2:
                    found.append({"page": i + 1, "index": t_i + 1, "rows": rows})
    print(f"{len(found)} table(s) found")
    if not a.out:
        return emit(found)
    ext = os.path.splitext(a.out)[1].lower()
    if ext == ".json":
        return emit(found, a.out)
    if ext == ".csv":
        import csv
        base = a.out[:-4]
        for t in found:
            fn = f"{base}_p{t['page']}_t{t['index']}.csv"
            with open(fn, "w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerows(t["rows"])
            print(f"wrote {fn}")
        return
    from openpyxl import Workbook
    from openpyxl.styles import Font
    wb = Workbook()
    wb.remove(wb.active)
    for t in found:
        ws = wb.create_sheet(f"p{t['page']}_t{t['index']}"[:31])
        for r in t["rows"]:
            ws.append(r)
        for c in ws[1]:
            c.font = Font(bold=True)
    if not found:
        wb.create_sheet("no_tables")
    wb.save(a.out)
    print(f"wrote {a.out}")


def cmd_images(a):
    doc = pymupdf.open(a.file)
    os.makedirs(a.out, exist_ok=True)
    seen, n = set(), 0
    for i in pages_of(a.pages, doc.page_count):
        for img in doc[i].get_images(full=True):
            xref = img[0]
            if xref in seen:
                continue
            seen.add(xref)
            info = doc.extract_image(xref)
            if not info or min(info["width"], info["height"]) < a.min:
                continue
            fn = os.path.join(a.out, f"p{i + 1:03d}_x{xref}.{info['ext']}")
            open(fn, "wb").write(info["image"])
            n += 1
    print(f"extracted {n} image(s) to {a.out}")


def cmd_render(a):
    doc = pymupdf.open(a.file)
    os.makedirs(a.out, exist_ok=True)
    files = []
    for i in pages_of(a.pages, doc.page_count):
        clip = pymupdf.Rect([float(v) for v in a.clip.split(",")]) if a.clip else None
        pix = doc[i].get_pixmap(dpi=a.dpi, clip=clip)
        fn = os.path.join(a.out, f"p{i + 1:03d}.png")
        pix.save(fn)
        files.append(fn)
    print(f"rendered {len(files)} page(s) at {a.dpi} dpi to {a.out}")
    if a.sheet:
        contact_sheet(files, os.path.join(a.out, "contact_sheet.png"))


def contact_sheet(files, out, cols=4, width=360):
    from PIL import Image, ImageDraw
    thumbs = []
    for f in files:
        im = Image.open(f).convert("RGB")
        im.thumbnail((width, width * 2))
        thumbs.append((os.path.basename(f), im))
    if not thumbs:
        return
    h = max(t[1].height for t in thumbs) + 24
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (width + 12) + 12, rows * (h + 12) + 12), "white")
    d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(thumbs):
        x, y = 12 + (k % cols) * (width + 12), 12 + (k // cols) * (h + 12)
        sheet.paste(im, (x, y + 20))
        d.rectangle([x - 1, y + 19, x + im.width, y + 20 + im.height], outline="#999999")
        d.text((x, y + 2), name, fill="black")
    sheet.save(out)
    print(f"wrote {out}")


# ---------- edit ----------
def cmd_merge(a):
    out = pymupdf.open()
    for f in a.inputs:
        src = pymupdf.open(f)
        out.insert_pdf(src)
    if a.toc:
        toc, start = [], 1
        for f in a.inputs:
            toc.append([1, os.path.splitext(os.path.basename(f))[0], start])
            start += pymupdf.open(f).page_count
        out.set_toc(toc)
    save(out, a.out)


def cmd_split(a):
    doc = pymupdf.open(a.file)
    os.makedirs(a.out, exist_ok=True)
    stem = os.path.splitext(os.path.basename(a.file))[0]
    groups = [g for g in a.ranges.split(";")] if a.ranges else [str(i + 1) for i in range(doc.page_count)]
    for k, g in enumerate(groups, 1):
        new = pymupdf.open()
        for i in pages_of(g, doc.page_count):
            new.insert_pdf(doc, from_page=i, to_page=i)
        save(new, os.path.join(a.out, f"{stem}_{k:03d}.pdf"))


def cmd_select(a):
    """Keep/reorder pages: --pages '3,1,2,5-' (pages not listed are dropped)."""
    doc = pymupdf.open(a.file)
    doc.select(pages_of(a.pages, doc.page_count))
    save(doc, a.out)


def cmd_delete(a):
    doc = pymupdf.open(a.file)
    drop = set(pages_of(a.pages, doc.page_count))
    doc.select([i for i in range(doc.page_count) if i not in drop])
    save(doc, a.out)


def cmd_rotate(a):
    doc = pymupdf.open(a.file)
    for i in pages_of(a.pages, doc.page_count):
        doc[i].set_rotation((doc[i].rotation + a.deg) % 360)
    save(doc, a.out)


def cmd_crop(a):
    doc = pymupdf.open(a.file)
    l, t, r, b = [float(v) for v in a.margins.split(",")]
    for i in pages_of(a.pages, doc.page_count):
        p = doc[i]
        mb = p.mediabox
        p.set_cropbox(pymupdf.Rect(mb.x0 + l, mb.y0 + t, mb.x1 - r, mb.y1 - b))
    save(doc, a.out)


def cmd_watermark(a):
    """Diagonal text stamp, centred; --scale = share of the page diagonal it spans."""
    doc = pymupdf.open(a.file)
    fs = 100
    tw = pymupdf.get_text_length(a.text, fontname="helv", fontsize=fs)
    stamp = pymupdf.open()
    sp = stamp.new_page(width=tw + 10, height=fs * 1.1)
    sp.insert_text((5, fs * 0.85), a.text, fontsize=fs, fontname="helv", color=_rgb(a.color),
                   fill_opacity=a.opacity)
    for i in pages_of(a.pages, doc.page_count):
        p = doc[i]
        r = p.rect
        c = pymupdf.Point(r.width / 2, r.height / 2)
        half = pymupdf.Point(r.width * a.scale / 2, r.height * a.scale / 2)
        p.show_pdf_page(pymupdf.Rect(c - half, c + half), stamp, 0, rotate=a.angle, overlay=True)
    save(doc, a.out)


def cmd_paginate(a):
    doc = pymupdf.open(a.file)
    total = doc.page_count
    for i in range(total):
        if i < a.skip:
            continue
        p = doc[i]
        label = a.fmt.format(n=i + 1 - a.skip + a.start - 1, N=total - a.skip + a.start - 1)
        fs = a.size
        w = pymupdf.get_text_length(label, fontname="helv", fontsize=fs)
        r = p.rect
        x = {"right": r.width - a.margin - w, "center": (r.width - w) / 2, "left": a.margin}[a.align]
        p.insert_text((x, r.height - a.margin), label, fontsize=fs, fontname="helv", color=_rgb(a.color))
    save(doc, a.out)


def _rgb(hexs):
    hexs = hexs.lstrip("#")
    return tuple(int(hexs[k:k + 2], 16) / 255 for k in (0, 2, 4))


def cmd_encrypt(a):
    doc = pymupdf.open(a.file)
    doc.save(a.out, encryption=pymupdf.PDF_ENCRYPT_AES_256, user_pw=a.user, owner_pw=a.owner or a.user,
             permissions=pymupdf.PDF_PERM_PRINT | pymupdf.PDF_PERM_COPY)
    print(f"wrote {a.out} (AES-256)")


def cmd_decrypt(a):
    doc = pymupdf.open(a.file)
    if doc.needs_pass and not doc.authenticate(a.password):
        sys.exit("wrong password")
    doc.save(a.out, encryption=pymupdf.PDF_ENCRYPT_NONE)
    print(f"wrote {a.out}")


# ---------- compare ----------
def cmd_compare(a):
    from PIL import Image, ImageChops
    A, B = pymupdf.open(a.a), pymupdf.open(a.b)
    os.makedirs(a.out, exist_ok=True)
    n = max(A.page_count, B.page_count)
    report = {"a": a.a, "b": a.b, "pages_a": A.page_count, "pages_b": B.page_count, "pages": []}
    diff_txt = []
    for i in range(n):
        ta = A[i].get_text("text", sort=True) if i < A.page_count else ""
        tb = B[i].get_text("text", sort=True) if i < B.page_count else ""
        ud = list(difflib.unified_diff(ta.splitlines(), tb.splitlines(), f"a/p{i + 1}", f"b/p{i + 1}", lineterm="", n=1))
        entry = {"page": i + 1, "text_changed_lines": sum(1 for l in ud if l[:1] in "+-" and l[:3] not in ("+++", "---"))}
        if ud:
            diff_txt += ud
        if i < A.page_count and i < B.page_count:
            pa = A[i].get_pixmap(dpi=a.dpi)
            pb = B[i].get_pixmap(dpi=a.dpi)
            ia = Image.frombytes("RGB", (pa.width, pa.height), pa.samples)
            ib = Image.frombytes("RGB", (pb.width, pb.height), pb.samples).resize(ia.size)
            d = ImageChops.difference(ia, ib).convert("L").point(lambda v: 255 if v > 40 else 0)
            changed = sum(d.histogram()[255:]) / (d.width * d.height)
            entry["visual_changed_pct"] = round(changed * 100, 3)
            if changed > 0:
                box = d.getbbox()
                overlay = ia.copy()
                red = Image.new("RGB", ia.size, (236, 28, 36))
                overlay.paste(red, mask=d)
                fn = os.path.join(a.out, f"diff_p{i + 1:03d}.png")
                Image.blend(ia, overlay, 0.6).save(fn)
                entry["visual_diff_image"] = fn
                entry["changed_bbox_px"] = box
        else:
            entry["note"] = "page only in " + ("A" if i < A.page_count else "B")
        report["pages"].append(entry)
    open(os.path.join(a.out, "text_diff.patch"), "w", encoding="utf-8").write("\n".join(diff_txt))
    report["changed_pages"] = [p["page"] for p in report["pages"]
                               if p["text_changed_lines"] or p.get("visual_changed_pct", 0) > 0 or "note" in p]
    emit(report, os.path.join(a.out, "compare_report.json"))
    print(f"changed pages: {report['changed_pages']}")


# ---------- forms ----------
def cmd_forms(a):
    doc = pymupdf.open(a.file)
    if a.action == "list":
        fields = []
        for p in doc:
            for w in p.widgets():
                fields.append({"page": p.number + 1, "name": w.field_name, "type": w.field_type_string,
                               "value": w.field_value, "options": w.choice_values or None,
                               "on_state": w.on_state() if w.field_type in (2, 5) else None,
                               "rect": [round(v, 1) for v in w.rect]})
        if not fields:
            print("no fillable fields; for flat forms, place text with `stamp` using coordinates from `text --words`")
        return emit(fields, a.out)
    data = json.load(open(a.data))
    filled = 0
    for p in doc:
        for w in p.widgets():
            if w.field_name in data:
                v = data[w.field_name]
                if w.field_type in (2, 5):  # checkbox / radio
                    w.field_value = w.on_state() if v in (True, "true", "yes", "on", w.on_state()) else "Off"
                else:
                    w.field_value = str(v)
                w.update()
                filled += 1
    missing = set(data) - {w.field_name for p in doc for w in p.widgets()}
    if a.flatten:
        doc.bake()
    save(doc, a.out)
    print(f"filled {filled} field(s); unknown keys: {sorted(missing) or 'none'}")


def cmd_stamp(a):
    """Place text on a flat (non-fillable) PDF: --item 'page,x,y,text' (top-left origin, points)."""
    doc = pymupdf.open(a.file)
    for it in a.item:
        pg, x, y, txt = it.split(",", 3)
        doc[int(pg) - 1].insert_text((float(x), float(y)), txt, fontsize=a.size, fontname="helv", color=_rgb(a.color))
    save(doc, a.out)


# ---------- redaction ----------
PII = {
    "email": r"[\w.+-]+@[\w-]+\.[\w.-]+",
    "phone_id": r"(?:\+62|62|0)8\d{1,3}[-\s]?\d{3,4}[-\s]?\d{3,5}",
    "nik": r"\b\d{16}\b",
    "npwp": r"\b\d{2}\.\d{3}\.\d{3}\.\d-\d{3}\.\d{3}\b|\b\d{15,16}\b",
    "card": r"\b(?:\d[ -]?){13,16}\b",
}


def cmd_redact(a):
    doc = pymupdf.open(a.file)
    patterns = [re.escape(t) for t in a.term] + list(a.regex)
    for k in a.pii:
        patterns.append(PII[k])
    if not patterns and not a.area:
        sys.exit("give --term, --regex, --pii or --area")
    hits = []
    for p in doc:
        text = p.get_text("text")
        targets = set()
        for pat in patterns:
            for m in re.finditer(pat, text, flags=re.I):
                targets.add(m.group(0).strip())
        for t in targets:
            for r in p.search_for(t):
                p.add_redact_annot(r, fill=(0, 0, 0))
                hits.append({"page": p.number + 1, "text": t if a.show else "***", "rect": [round(v, 1) for v in r]})
        for ar in a.area:
            pg, x0, y0, x1, y1 = ar.split(",")
            if int(pg) == p.number + 1:
                p.add_redact_annot(pymupdf.Rect(float(x0), float(y0), float(x1), float(y1)), fill=(0, 0, 0))
                hits.append({"page": p.number + 1, "area": ar})
        p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_PIXELS, graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED)
    doc.set_metadata({})
    doc.del_xml_metadata()
    doc.save(a.out, garbage=4, deflate=True, clean=True)
    # verify: nothing matching survives in the text layer
    chk = pymupdf.open(a.out)
    left = []
    for p in chk:
        t = p.get_text("text")
        for pat in patterns:
            left += [(p.number + 1, m.group(0)) for m in re.finditer(pat, t, flags=re.I)]
    print(f"redacted {len(hits)} region(s); wrote {a.out}; metadata cleared")
    print("VERIFY: PASS, no matches left in text layer" if not left else f"VERIFY: FAIL, {len(left)} match(es) remain: {left[:5]}")
    if a.report:
        emit(hits, a.report)


# ---------- preflight / repair / qa ----------
def cmd_preflight(a):
    import pypdf
    issues, notes = [], []
    try:
        r = pypdf.PdfReader(a.file, strict=True)
        notes.append(f"pypdf strict parse OK ({len(r.pages)} pages)")
    except Exception as e:
        issues.append(f"strict parse failed: {e}")
    doc = pymupdf.open(a.file)
    if doc.is_repaired:
        issues.append("xref table was broken and repaired on open (run --repair)")
    if doc.needs_pass:
        issues.append("password protected")
    fonts, used = {}, set()
    for p in doc:
        for b in p.get_text("dict")["blocks"]:
            for ln in b.get("lines", []):
                used |= {s["font"] for s in ln["spans"] if s["text"].strip()}
        for f in p.get_fonts():
            fonts.setdefault(f[3], {"type": f[2], "embedded": f[1] != "n/a" and bool(f[1]), "pages": set()})["pages"].add(p.number + 1)
    for k, v in fonts.items():
        v["used"] = k.split("+", 1)[-1] in used
    not_emb = [k for k, v in fonts.items() if not v["embedded"] and v["used"]]
    if not_emb:
        issues.append(f"fonts not embedded: {not_emb}")
    sizes = {(round(p.rect.width), round(p.rect.height)) for p in doc}
    if len(sizes) > 1:
        notes.append(f"mixed page sizes: {sorted(sizes)}")
    low_dpi = []
    for p in doc:
        for img in p.get_images(full=True):
            for rect in p.get_image_rects(img[0]):
                if rect.width > 0:
                    dpi = img[2] / (rect.width / 72)
                    if dpi < 150:
                        low_dpi.append((p.number + 1, int(dpi)))
    if low_dpi:
        notes.append(f"images below 150 dpi (page, dpi): {low_dpi[:10]}")
    scanned = [p.number + 1 for p in doc if len(p.get_text().strip()) < 20 and p.get_images()]
    if scanned:
        notes.append(f"pages without text layer (scanned?): {scanned[:20]} -> OCR needed for search")
    blank = [p.number + 1 for p in doc if not p.get_text().strip() and not p.get_images() and not p.get_drawings()]
    if blank:
        notes.append(f"blank pages: {blank}")
    md = doc.metadata
    for k in ("title", "author"):
        if not md.get(k):
            notes.append(f"metadata '{k}' empty")
    res = {"file": a.file, "pdf_version": md.get("format"), "pages": doc.page_count,
           "issues": issues, "notes": notes,
           "fonts": {k: {"type": v["type"], "embedded": v["embedded"], "used": v["used"], "pages": sorted(v["pages"])[:10]} for k, v in fonts.items()}}
    emit(res, a.out)
    if a.repair:
        doc.save(a.repair, garbage=4, deflate=True, clean=True)
        print(f"repaired copy written: {a.repair}")


def cmd_qa(a):
    """Layout QA for a PDF you generated: overflow, overlaps, tiny text, unembedded fonts; plus renders."""
    doc = pymupdf.open(a.file)
    problems = []
    m = a.margin
    for p in doc:
        r = p.rect
        safe = pymupdf.Rect(r.x0 + m, r.y0 + m, r.x1 - m, r.y1 - m)
        lines, used = [], set()
        for b in p.get_text("dict")["blocks"]:
            if b["type"] != 0:
                continue
            for ln in b["lines"]:
                used |= {s["font"] for s in ln["spans"] if s["text"].strip()}
                txt = "".join(s["text"] for s in ln["spans"]).strip()
                if not txt:
                    continue
                bb = pymupdf.Rect(ln["bbox"])
                lines.append((bb, txt))
                if not r.contains(bb):
                    problems.append({"page": p.number + 1, "type": "outside_page", "text": txt[:60]})
                elif m and not safe.contains(bb):
                    problems.append({"page": p.number + 1, "type": "outside_margin", "text": txt[:60]})
                for s in ln["spans"]:
                    if s["text"].strip() and s["size"] < a.min_size:
                        problems.append({"page": p.number + 1, "type": "tiny_text", "size": round(s["size"], 1), "text": s["text"][:40]})
        for i in range(len(lines)):
            for j in range(i + 1, len(lines)):
                inter = lines[i][0] & lines[j][0]
                if inter.is_valid and not inter.is_empty and abs(inter) > 0.25 * min(abs(lines[i][0]), abs(lines[j][0])):
                    problems.append({"page": p.number + 1, "type": "overlap", "a": lines[i][1][:40], "b": lines[j][1][:40]})
        if not p.get_text().strip() and not p.get_images() and not p.get_drawings():
            problems.append({"page": p.number + 1, "type": "blank_page"})
        for f in p.get_fonts():
            base = f[3].split("+", 1)[-1]
            if (not f[1] or f[1] == "n/a") and base in used:  # ReportLab lists unused Helvetica; ignore those
                problems.append({"page": p.number + 1, "type": "font_not_embedded", "font": f[3]})
    seen, uniq = set(), []
    for x in problems:
        k = json.dumps(x, sort_keys=True)
        if k not in seen:
            seen.add(k)
            uniq.append(x)
    print(f"QA: {len(uniq)} issue(s) on {doc.page_count} page(s)")
    emit(uniq[:200])
    if a.render:
        ns = argparse.Namespace(file=a.file, out=a.render, pages=None, dpi=80, clip=None, sheet=True)
        cmd_render(ns)
        print("Now LOOK at the contact sheet and any suspicious page PNG before delivering.")
    sys.exit(1 if any(x["type"] in ("outside_page", "overlap", "font_not_embedded") for x in uniq) else 0)


# ---------- OCR ----------
def cmd_ocr(a):
    """Add an invisible text layer to scanned pages. Engines: rapidocr_onnxruntime or pytesseract."""
    engine = None
    try:
        from rapidocr_onnxruntime import RapidOCR
        ocr = RapidOCR()
        engine = "rapidocr"
    except Exception:
        try:
            import pytesseract
            pytesseract.get_tesseract_version()
            engine = "tesseract"
        except Exception:
            pass
    if not engine:
        sys.exit("No OCR engine installed. Options:\n"
                 "  1) python3 -m pip install --user rapidocr_onnxruntime   (no root needed, ~60 MB)\n"
                 "  2) apt install tesseract-ocr tesseract-ocr-ind + pip install pytesseract (needs root)\n"
                 "  3) Vision fallback: `render` the pages and read the PNGs with the agent's own vision.")
    from PIL import Image
    doc = pymupdf.open(a.file)
    done = 0
    for i in pages_of(a.pages, doc.page_count):
        p = doc[i]
        if len(p.get_text().strip()) > 20 and not a.force:
            continue
        pix = p.get_pixmap(dpi=a.dpi)
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        scale = 72 / a.dpi
        items = []
        if engine == "rapidocr":
            import numpy as np
            res, _ = ocr(np.array(img))
            for box, txt, conf in res or []:
                xs, ys = [pt[0] for pt in box], [pt[1] for pt in box]
                items.append((min(xs), min(ys), max(xs), max(ys), txt))
        else:
            import pytesseract
            d = pytesseract.image_to_data(img, lang=a.lang, output_type=pytesseract.Output.DICT)
            for k, txt in enumerate(d["text"]):
                if txt.strip():
                    items.append((d["left"][k], d["top"][k], d["left"][k] + d["width"][k], d["top"][k] + d["height"][k], txt))
        for x0, y0, x1, y1, txt in items:
            h = (y1 - y0) * scale
            fs = max(h * 0.8, 4)
            w = pymupdf.get_text_length(txt, fontname="helv", fontsize=fs) or 1
            rect_w = (x1 - x0) * scale
            p.insert_text((x0 * scale, y1 * scale - h * 0.2), txt, fontsize=fs, fontname="helv", render_mode=3,
                          morph=(pymupdf.Point(x0 * scale, y1 * scale), pymupdf.Matrix(rect_w / w, 1)))
        done += 1
    save(doc, a.out)
    print(f"OCR ({engine}) added text layer to {done} page(s)")


# ---------- batch ----------
def cmd_batch(a):
    """Run any pdftool command over many files: --glob 'in/*.pdf' -- info --out out/{stem}.json"""
    files = sorted(glob.glob(a.glob))
    if not files:
        sys.exit("no files match")
    ok = fail = 0
    for f in files:
        stem = os.path.splitext(os.path.basename(f))[0]
        args = [x.replace("{file}", f).replace("{stem}", stem) for x in a.rest]
        if "{file}" not in " ".join(a.rest):
            args.insert(1, f)
        print(f"--- {f}")
        rc = subprocess.call([sys.executable, os.path.abspath(__file__)] + args)
        ok, fail = (ok + 1, fail) if rc == 0 else (ok, fail + 1)
    print(f"batch done: {ok} ok, {fail} failed, {len(files)} files")


# ---------- CLI ----------
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)

    def add(name, fn, *args):
        p = sp.add_parser(name, help=(fn.__doc__ or "").strip().split("\n")[0] or None)
        p.set_defaults(fn=fn)
        for a_ in args:
            a_(p)
        return p

    F = lambda p: p.add_argument("file")
    O = lambda p: p.add_argument("out")
    Oo = lambda p: p.add_argument("--out")
    P = lambda p: p.add_argument("--pages", help="1-based, e.g. 1-3,5,8-")

    add("info", cmd_info, F, Oo, lambda p: p.add_argument("--pages-detail", action="store_true"))
    add("text", cmd_text, F, Oo, P, lambda p: p.add_argument("--words", action="store_true", help="JSON words with coordinates"),
        lambda p: p.add_argument("--blocks", action="store_true", help="JSON spans with font/size/color/bbox"))
    add("tables", cmd_tables, F, P, lambda p: p.add_argument("--out", help=".xlsx | .csv | .json"),
        lambda p: p.add_argument("--text-strategy", action="store_true", help="for tables without ruling lines"))
    add("images", cmd_images, F, P, lambda p: p.add_argument("--out", required=True),
        lambda p: p.add_argument("--min", type=int, default=40, help="skip images smaller than N px"))
    add("render", cmd_render, F, P, lambda p: p.add_argument("--out", required=True),
        lambda p: p.add_argument("--dpi", type=int, default=110), lambda p: p.add_argument("--clip", help="x0,y0,x1,y1 points"),
        lambda p: p.add_argument("--sheet", action="store_true", help="also write contact_sheet.png"))
    add("merge", cmd_merge, O, lambda p: p.add_argument("inputs", nargs="+"),
        lambda p: p.add_argument("--toc", action="store_true", help="bookmark per input file"))
    add("split", cmd_split, F, lambda p: p.add_argument("--out", required=True),
        lambda p: p.add_argument("--ranges", help="groups separated by ';', e.g. '1-3;4-6;7-'"))
    add("select", cmd_select, F, O, lambda p: p.add_argument("--pages", required=True))
    add("delete", cmd_delete, F, O, lambda p: p.add_argument("--pages", required=True))
    add("rotate", cmd_rotate, F, O, P, lambda p: p.add_argument("--deg", type=int, default=90))
    add("crop", cmd_crop, F, O, P, lambda p: p.add_argument("--margins", required=True, help="left,top,right,bottom points"))
    add("watermark", cmd_watermark, F, O, P, lambda p: p.add_argument("--text", required=True),
        lambda p: p.add_argument("--opacity", type=float, default=0.15), lambda p: p.add_argument("--angle", type=float, default=45),
        lambda p: p.add_argument("--scale", type=float, default=0.8), lambda p: p.add_argument("--color", default="#EC1C24"))
    add("paginate", cmd_paginate, F, O, lambda p: p.add_argument("--fmt", default="{n} / {N}"),
        lambda p: p.add_argument("--skip", type=int, default=0, help="leave first N pages unnumbered"),
        lambda p: p.add_argument("--start", type=int, default=1), lambda p: p.add_argument("--size", type=float, default=9),
        lambda p: p.add_argument("--margin", type=float, default=28), lambda p: p.add_argument("--color", default="#5A5852"),
        lambda p: p.add_argument("--align", choices=["right", "center", "left"], default="right"))
    add("encrypt", cmd_encrypt, F, O, lambda p: p.add_argument("--user", required=True), lambda p: p.add_argument("--owner"))
    add("decrypt", cmd_decrypt, F, O, lambda p: p.add_argument("--password", required=True))
    add("compare", cmd_compare, lambda p: p.add_argument("a"), lambda p: p.add_argument("b"),
        lambda p: p.add_argument("--out", required=True), lambda p: p.add_argument("--dpi", type=int, default=72))
    add("forms", cmd_forms, lambda p: p.add_argument("action", choices=["list", "fill"]), F,
        lambda p: p.add_argument("--out"), lambda p: p.add_argument("--data", help="JSON {field_name: value}"),
        lambda p: p.add_argument("--flatten", action="store_true"))
    add("stamp", cmd_stamp, F, O, lambda p: p.add_argument("--item", action="append", required=True, help="page,x,y,text"),
        lambda p: p.add_argument("--size", type=float, default=10), lambda p: p.add_argument("--color", default="#000000"))
    add("redact", cmd_redact, F, O, lambda p: p.add_argument("--term", action="append", default=[]),
        lambda p: p.add_argument("--regex", action="append", default=[]),
        lambda p: p.add_argument("--pii", action="append", default=[], choices=list(PII)),
        lambda p: p.add_argument("--area", action="append", default=[], help="page,x0,y0,x1,y1"),
        lambda p: p.add_argument("--report"), lambda p: p.add_argument("--show", action="store_true"))
    add("preflight", cmd_preflight, F, Oo, lambda p: p.add_argument("--repair", metavar="OUT"))
    add("qa", cmd_qa, F, lambda p: p.add_argument("--margin", type=float, default=0),
        lambda p: p.add_argument("--min-size", type=float, default=6), lambda p: p.add_argument("--render", metavar="DIR"))
    add("ocr", cmd_ocr, F, O, P, lambda p: p.add_argument("--dpi", type=int, default=300),
        lambda p: p.add_argument("--lang", default="eng+ind"), lambda p: p.add_argument("--force", action="store_true"))
    b = add("batch", cmd_batch, lambda p: p.add_argument("--glob", required=True))
    b.add_argument("rest", nargs=argparse.REMAINDER, help="-- <command> [args]; use {stem} / {file}")
    a = ap.parse_args()
    if a.cmd == "batch" and a.rest and a.rest[0] == "--":
        a.rest = a.rest[1:]
    a.fn(a)


if __name__ == "__main__":
    main()
