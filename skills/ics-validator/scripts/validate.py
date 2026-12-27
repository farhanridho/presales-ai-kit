#!/usr/bin/env python3
"""ICS deliverable validator: automated checks for .xlsx .docx .pptx .drawio .pdf files.

    python3 validate.py FILE [FILE ...] [--out DIR] [--profile auto|timeline|sow|deck|topology|generic]
                        [--no-render] [--customer-facing | --internal]
    python3 validate.py --skip FILE --reason "intermediate build file"     # stamp without checking
    python3 validate.py --status FILE                                      # show the stamp

What it does per file:
  1. Runs the automated checks below and writes findings.json + report.md into --out.
  2. Renders pages/slides to PNG (docx/pptx/xlsx through Google Drive, pdf locally, drawio as a
     wireframe) so the reviewing agent can LOOK at the layout. Render needs network + the
     KiroCrew service account; --no-render skips it.
  3. Writes a stamp (path + mtime + size + verdict) to ~/.kiro/ics-state/validator/stamps.json, which the
     Stop-hook gate reads.

Automated checks cover structure, ICS template rules and obvious layout faults. They do NOT judge
whether the content is right. The ics-validator agent does that part (see SKILL.md).
Exit code: 0 = PASS or PASS_WITH_NOTES, 1 = FAIL, 2 = usage error.
"""
import argparse, base64, collections, datetime as dt, hashlib, json, os, re, shutil, subprocess, sys, tempfile, urllib.parse, zipfile, zlib
from xml.etree import ElementTree as ET

HOME = os.path.expanduser("~")
STATE = os.path.join(HOME, ".kiro/ics-state/validator")
STAMPS = os.path.join(STATE, "stamps.json")
SKILLS = os.path.join(HOME, ".kiro/crew/skills")
PDFTOOL = os.path.join(SKILLS, "pdf/scripts/pdftool.py")
CONVERT = os.path.join(SKILLS, "pdf/scripts/convert_to_pdf.py")
FONT_DIR = os.path.join(SKILLS, "pdf/assets/fonts")
EXTS = (".xlsx", ".docx", ".pptx", ".drawio", ".pdf")

RED = "EC1C24"
BRAND = {"EC1C24", "BC1823", "000000", "5A5852", "F3F0E9", "FFFFFF"}
OLD_BRAND = {"13151F": "old ICS navy", "D0021B": "old ICS red"}
BANNED = ["applied ai", "governed", "frontier", "agentic era", "accelerator", "sovereign-ready", "upskill",
          "exit gate", "ics consulting", "delve", "leverage", "robust", "landscape", "pivotal", "foster",
          "seamless", "cutting-edge", "game-changer", "unlock the power", "fully compliant"]
PLACEHOLDER = [r"lorem ipsum", r"\bTBC\b", r"\bTBD\b", r"\bXXX+\b", r"\bTODO\b", r"\{\{.*?\}\}", r"\[(?:placeholder|insert|nama|name|x)\]",
               r"<\s*(?:customer|client|project) name\s*>"]
SOW_H1 = ["document control", "confidentiality notice", "about pt innovation cloud services", "about our principal",
          "cloud adoption framework", "introduction", "project overview", "scope of work", "solution architecture",
          "cost estimated", "milestone & deliverables"]


# ------------------------------------------------------------------ findings
class Report:
    def __init__(self, path, kind, profile):
        self.path, self.kind, self.profile = path, kind, profile
        self.findings, self.renders, self.facts = [], [], {}

    def add(self, sev, area, msg, where=""):
        self.findings.append({"severity": sev, "area": area, "message": msg, "where": str(where)})

    def err(self, *a): self.add("error", *a)
    def warn(self, *a): self.add("warning", *a)
    def info(self, *a): self.add("info", *a)

    @property
    def verdict(self):
        if any(f["severity"] == "error" for f in self.findings):
            return "FAIL"
        if any(f["severity"] == "warning" for f in self.findings):
            return "PASS_WITH_NOTES"
        return "PASS"


def text_rules(rep, chunks, customer_facing):
    """chunks: list of (where, text). Placeholders, banned words, em-dash chains, internal labels."""
    ph_hits, banned_hits, dash = collections.defaultdict(list), collections.defaultdict(list), 0
    for where, t in chunks:
        if not t:
            continue
        for pat in PLACEHOLDER:
            for m in re.finditer(pat, t, flags=re.I):
                ph_hits[m.group(0)].append(where)
        low = t.lower()
        for w in BANNED:
            if re.search(r"\b" + re.escape(w) + r"\b", low):
                banned_hits[w].append(where)
        dash += t.count("\u2014")
        if customer_facing and re.search(r"\b(internal ics|squad|sales/presales|do not distribute)\b", low):
            rep.warn("content", f"internal wording in a customer-facing file: {t.strip()[:80]!r}", where)
    for k, v in ph_hits.items():
        # Lorem/template tokens are always wrong; TBC/TBD are flagged, and become errors only in cost cells
        # (checked by the timeline and SOW profiles).
        sev = rep.err if "lorem" in k.lower() or k.startswith("{{") else rep.warn
        sev("content", f"placeholder/leftover {k!r} appears {len(v)}x", ", ".join(sorted(set(v))[:8]))
    for k, v in banned_hits.items():
        rep.warn("writing", f"word on the ICS avoid-list: {k!r} ({len(v)}x)", ", ".join(sorted(set(v))[:6]))
    if dash > 5:
        rep.warn("writing", f"{dash} em-dashes; ICS writing rules prefer commas and full stops")


# ------------------------------------------------------------------ render helpers
def run(cmd, timeout=600):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout + r.stderr)


def pdf_pages_to_png(pdf, outdir, rep, dpi=80, label="page"):
    os.makedirs(outdir, exist_ok=True)
    rc, out = run([sys.executable, PDFTOOL, "render", pdf, "--out", outdir, "--dpi", str(dpi), "--sheet"])
    if rc:
        rep.warn("render", f"render failed: {out[-200:]}")
        return
    pngs = sorted(f for f in os.listdir(outdir) if f.startswith("p") and f.endswith(".png"))
    rep.renders += [os.path.join(outdir, f) for f in pngs]
    if os.path.exists(os.path.join(outdir, "contact_sheet.png")):
        rep.renders.insert(0, os.path.join(outdir, "contact_sheet.png"))
    rep.facts[f"rendered_{label}s"] = len(pngs)


def pdf_layout_qa(pdf, rep, margin=0, label="page"):
    rc, out = run([sys.executable, PDFTOOL, "qa", pdf, "--margin", str(margin), "--min-size", "6"])
    m = re.search(r"(\[.*\])", out, re.S)
    issues = json.loads(m.group(1)) if m else []
    agg = collections.defaultdict(list)
    for x in issues:
        agg[x["type"]].append(x)
    for t, xs in agg.items():
        pages = sorted({x["page"] for x in xs})
        sample = "; ".join((x.get("text") or x.get("a") or x.get("font") or "")[:40] for x in xs[:3])
        if t == "outside_page":
            rep.err("layout", f"text runs off the {label} ({len(xs)}x): {sample}", f"{label}s {pages[:12]}")
        elif t == "overlap":
            rep.warn("layout", f"text lines overlap ({len(xs)}x): {sample}", f"{label}s {pages[:12]}")
        elif t == "outside_margin":
            rep.warn("layout", f"text inside the safe margin ({len(xs)}x): {sample}", f"{label}s {pages[:12]}")
        elif t == "tiny_text":
            rep.warn("layout", f"text below 6 pt ({len(xs)}x)", f"{label}s {pages[:12]}")
        elif t == "blank_page":
            rep.warn("layout", "blank page(s)", f"{label}s {pages}")


def drive_pdf(path, rep, outdir):
    pdf = os.path.join(outdir, "render.pdf")
    rc, out = run([sys.executable, CONVERT, path, pdf], timeout=300)
    if rc or not os.path.exists(pdf):
        rep.info("render", f"Drive render not available ({out.strip()[-160:]}); visual check must use another way")
        return None
    rep.info("render", "rendered through Google Drive; fonts that Google lacks (e.g. Instrument Sans in PPT) are substituted, so judge spacing, not typeface")
    return pdf


# ------------------------------------------------------------------ XLSX
def check_xlsx(rep, path, a):
    from openpyxl import load_workbook
    try:
        wb = load_workbook(path)
        wbv = load_workbook(path, data_only=True)
    except Exception as e:
        rep.err("file", f"cannot open workbook: {e}")
        return
    rep.facts["sheets"] = wb.sheetnames
    chunks = []
    for ws in wb.worksheets:
        wsv = wbv[ws.title]
        if ws.sheet_state != "visible":
            rep.info("structure", f"sheet {ws.title!r} is {ws.sheet_state}")
        if ws.max_row <= 1 and ws.max_column <= 1 and ws["A1"].value is None:
            rep.warn("structure", f"sheet {ws.title!r} is empty")
        for row in ws.iter_rows():
            for c in row:
                v = c.value
                if v is None:
                    continue
                if isinstance(v, str):
                    chunks.append((f"{ws.title}!{c.coordinate}", v))
                    if v.startswith("=") and "#REF!" in v:
                        rep.err("formula", "formula contains #REF!", f"{ws.title}!{c.coordinate}")
                cv = wsv[c.coordinate].value
                if isinstance(cv, str) and cv.startswith("#") and cv.rstrip("!?0/") in ("#REF", "#DIV", "#NAME", "#VALUE", "#N/A", "#NUM", "#NULL"):
                    rep.err("formula", f"cell shows {cv}", f"{ws.title}!{c.coordinate}")
        overflow_check(rep, ws)
    text_rules(rep, chunks, a.customer_facing)
    ws = wb.worksheets[0]
    is_timeline = a.profile == "timeline" or (a.profile == "auto" and any(
        isinstance(c.value, str) and "TASK LIST" in c.value.upper() for row in ws.iter_rows(max_row=12) for c in row))
    if is_timeline:
        rep.profile = "timeline"
        for w in wb.worksheets:
            if any(isinstance(c.value, str) and "TASK LIST" in c.value.upper() for row in w.iter_rows(max_row=12) for c in row):
                check_timeline(rep, w, wbv[w.title])
    if not a.no_render:
        out = os.path.join(a.outdir, "render")
        os.makedirs(out, exist_ok=True)
        pdf = drive_pdf(path, rep, out)
        if pdf:
            pdf_pages_to_png(pdf, out, rep, dpi=70)


def overflow_check(rep, ws):
    """Text that does not wrap and spills over a non-empty neighbour, or column too narrow for numbers."""
    from openpyxl.utils import get_column_letter
    widths = {k: (v.width or 8.43) for k, v in ws.column_dimensions.items()}
    merged = {cell for rng in ws.merged_cells.ranges for row in ws.iter_rows(min_row=rng.min_row, max_row=rng.max_row,
              min_col=rng.min_col, max_col=rng.max_col) for cell in [c.coordinate for c in row]}
    hits = []
    for row in ws.iter_rows():
        for c in row:
            if not isinstance(c.value, str) or c.value.startswith("=") or c.coordinate in merged:
                continue
            if c.alignment is not None and c.alignment.wrap_text:
                continue
            w = widths.get(get_column_letter(c.column), 8.43)
            longest = max(len(l) for l in c.value.split("\n"))
            if longest > w * 1.15 + 2:
                nxt = ws.cell(row=c.row, column=c.column + 1).value
                if nxt not in (None, ""):
                    hits.append(c.coordinate)
    if hits:
        rep.warn("layout", f"{len(hits)} cell(s) with text wider than the column, not wrapped, cut off by the next cell",
                 f"{ws.title}: {', '.join(hits[:10])}")


RACI_OK = {"R", "A", "C", "I", "RA", "CI", "RC", "RI", "AC", "AI", "RAC", "RACI", "-", ""}


def check_timeline(rep, ws, wsv):
    """ICS low-level timeline format (timeline-mandays-dataai references/format.md)."""
    hdr_row, cols = None, {}
    for row in ws.iter_rows(max_row=12):
        for c in row:
            if isinstance(c.value, str) and c.value.strip().upper() == "TASK LIST":
                hdr_row = c.row
    if not hdr_row:
        rep.warn("timeline", "header row with TASK LIST not found")
        return
    for r in (hdr_row, hdr_row + 1):
        for c in ws[r]:
            if isinstance(c.value, str):
                k = c.value.strip().upper()
                if k.startswith("NO"):
                    cols.setdefault("no", c.column)
                elif "TASK" in k:
                    cols["task"] = c.column
                elif "TIMELINE" in k or k.startswith("WEEK"):
                    cols.setdefault("week", c.column)
                elif "ARCHITECT" in k or "ENGINEER" in k or "(DAYS)" in k or "MANAGER" in k or "CONSULTANT" in k:
                    cols.setdefault("days", []).append(c.column)
                elif k in ("ICS", "CUSTOMER", "DATABRICKS", "AWS", "PARTNER") or "RACI" in k:
                    if k != "RACI":
                        cols.setdefault("raci", []).append(c.column)
    rep.facts["timeline_columns"] = {k: v for k, v in cols.items()}
    for need in ("no", "task", "week"):
        if need not in cols:
            rep.err("timeline", f"column {need.upper()} not found in the header")
    if not cols.get("days"):
        rep.err("timeline", "no mandays columns (Architect/Engineer Days) found")
    if not cols.get("raci"):
        rep.warn("timeline", "no RACI columns (ICS / Customer) found")
    if any(k not in cols for k in ("no", "task")):
        return
    merged_top = {}
    for rng in ws.merged_cells.ranges:
        for r in range(rng.min_row, rng.max_row + 1):
            for cc in range(rng.min_col, rng.max_col + 1):
                merged_top[(r, cc)] = (rng.min_row, rng.min_col)
    def val(r, c):
        r0, c0 = merged_top.get((r, c), (r, c))
        return ws.cell(row=r0, column=c0).value
    phases, cur, total_row, last_start = [], None, None, -1
    bad_md, bad_raci, phase_with_md, not_center = [], [], [], []
    for r in range(hdr_row + 2, ws.max_row + 1):
        no, task = ws.cell(row=r, column=cols["no"]).value, ws.cell(row=r, column=cols["task"]).value
        label = f"{no if no is not None else ''} {task or ''}".strip()
        if isinstance(task, str) and task.strip().upper().startswith("TOTAL") or (isinstance(no, str) and no.strip().upper().startswith("TOTAL")):
            total_row = r
            break
        if no is None and not task:
            continue
        s = str(no).strip() if no is not None else ""
        is_phase = bool(re.fullmatch(r"\d+", s)) or (isinstance(no, (int, float)) and float(no).is_integer() and "." not in s)
        a = ws.cell(row=r, column=cols["no"]).alignment
        if no is not None and (a is None or a.horizontal not in ("center", "centerContinuous")):
            not_center.append(ws.cell(row=r, column=cols["no"]).coordinate)
        if is_phase:
            cur = {"no": s, "name": str(task or ""), "rows": [], "weeks": set()}
            phases.append(cur)
            for dc in cols.get("days", []):
                if (r, dc) not in merged_top and ws.cell(row=r, column=dc).value not in (None, ""):
                    phase_with_md.append(label[:40])
            continue
        if cur is None:
            continue
        cur["rows"].append(r)
        wk = val(r, cols["week"]) if "week" in cols else None
        if wk not in (None, ""):
            cur["weeks"].add(str(wk))
        for dc in cols.get("days", []):
            if merged_top.get((r, dc), (r, dc)) != (r, dc):
                continue
            v = ws.cell(row=r, column=dc).value
            if v in (None, ""):
                continue
            if isinstance(v, str) and v.startswith("="):
                continue
            try:
                fv = float(v)
            except (TypeError, ValueError):
                bad_md.append(f"{ws.cell(row=r, column=dc).coordinate}={v!r}")
                continue
            if fv == 0 or fv < 0.5 or abs(fv * 2 - round(fv * 2)) > 1e-9:
                bad_md.append(f"{ws.cell(row=r, column=dc).coordinate}={v}")
            if cur["no"] == "0":
                rep.err("timeline", "Prerequisites (phase 0) must carry no mandays", ws.cell(row=r, column=dc).coordinate)
        raci = [str(ws.cell(row=r, column=rc).value or "").replace(" ", "").upper() for rc in cols.get("raci", [])]
        if raci:
            if any(x not in RACI_OK for x in raci) or sum(x.count("A") for x in raci) != 1:
                bad_raci.append(f"row {r}: {'/'.join(raci) or 'empty'}")
    if phase_with_md:
        rep.err("timeline", "mandays written on phase rows (must sit on activity rows)", "; ".join(phase_with_md[:5]))
    if bad_md:
        rep.err("timeline", f"mandays not a multiple of 0.5, below 0.5, zero or text ({len(bad_md)}x)", "; ".join(bad_md[:8]))
    if bad_raci:
        rep.err("timeline", f"RACI invalid or not exactly one Accountable ({len(bad_raci)}x)", "; ".join(bad_raci[:8]))
    if not_center:
        rep.warn("timeline", "numbers in column NO not centered", ", ".join(not_center[:8]))
    if phases:
        if not phases[0]["name"].lower().startswith("prereq"):
            rep.warn("timeline", f"phase 0 should be Prerequisites, found {phases[0]['name']!r}")
        if len(phases) > 1 and not phases[1]["name"].lower().startswith("initial"):
            rep.warn("timeline", f"phase 1 should be Initial Phase, found {phases[1]['name']!r}")
        prev_end = -1
        for ph in phases:
            nums = [int(x) for w in ph["weeks"] for x in re.findall(r"\d+", w)]
            if not ph["rows"]:
                rep.warn("timeline", f"phase {ph['no']} {ph['name']!r} has no activities")
            elif not nums:
                rep.err("timeline", f"phase {ph['no']} {ph['name']!r} has no Timeline (Week) value")
            else:
                if min(nums) < prev_end:
                    rep.err("timeline", f"phase {ph['no']} {ph['name']!r} starts in week {min(nums)} before the previous phase ends (week {prev_end}); weeks must be sequential")
                prev_end = max(prev_end, max(nums))
        rep.facts["phases"] = [f"{p['no']} {p['name']}" for p in phases]
        rep.facts["last_week"] = prev_end
    if not total_row:
        rep.err("timeline", "Total row not found")
    else:
        for dc in cols.get("days", []):
            v = ws.cell(row=total_row, column=dc).value
            if not (isinstance(v, str) and v.upper().startswith("=SUM")):
                rep.warn("timeline", "Total row mandays are not a live SUM formula", ws.cell(row=total_row, column=dc).coordinate)
    tail = " ".join(str(c.value) for row in ws.iter_rows(min_row=total_row or 1) for c in row if c.value is not None).lower()
    if "half" not in tail or "09:00" not in tail.replace(".", ":"):
        rep.warn("timeline", "standard Note block not found (half-day minimum, 09:00-18:00, OOH x1.5, Sunday x2)")
    if "grand total" not in tail:
        rep.err("timeline", "rate card with GRAND TOTAL not found")
    if "30%" not in tail and "0.3" not in tail:
        rep.warn("timeline", "PM +30% line not found in the rate card")
    for rate in ("4400000", "3200000"):
        if rate not in tail.replace(",", "").replace(".", ""):
            rep.info("timeline", f"standard rate Rp{int(rate):,} not found (fine if a per-role rate card was agreed)")
    if re.search(r"\btbc\b", tail):
        rep.err("timeline", "TBC in the rate card / cost block (cost cells must hold numbers)")
    rp = [c for row in ws.iter_rows(min_row=total_row or 1) for c in row if isinstance(c.value, (int, float)) and c.value >= 100000]
    if rp and not any("Rp" in (c.number_format or "") for c in rp):
        rep.warn("timeline", 'currency cells are not formatted "Rp" #,##0')
    if not ws.freeze_panes:
        rep.info("timeline", "header is not frozen")


# ------------------------------------------------------------------ DOCX
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def check_docx(rep, path, a):
    import docx
    from docx.shared import Emu
    try:
        d = docx.Document(path)
    except Exception as e:
        rep.err("file", f"cannot open document: {e}")
        return
    sec = d.sections[0]
    text_w = (sec.page_width - sec.left_margin - sec.right_margin)
    rep.facts["text_width_in"] = round(text_w / 914400, 2)
    chunks, fonts, heads, empties, max_empty = [], collections.Counter(), [], 0, 0
    for i, p in enumerate(d.paragraphs):
        t = p.text
        chunks.append((f"para {i + 1}", t))
        if p.style.name.startswith("Heading"):
            lvl = int(re.sub(r"\D", "", p.style.name) or 1)
            heads.append((lvl, t.strip(), i + 1))
        if not t.strip() and not p._p.findall(f".//{W}drawing") and not p._p.findall(f".//{W}br"):
            empties += 1
            max_empty = max(max_empty, empties)
        else:
            empties = 0
        for r in p.runs:
            if r.text.strip():
                fonts[r.font.name or "(style)"] += len(r.text)
    for ti, t in enumerate(d.tables, 1):
        for row in t.rows:
            for cell in row.cells:
                chunks.append((f"table {ti}", cell.text))
    rep.facts["fonts_by_chars"] = fonts.most_common(6)
    rep.facts["headings_1"] = [h[1] for h in heads if h[0] == 1][:20]
    h1_all = " | ".join(rep.facts["headings_1"]).lower()
    sow_like = a.profile == "sow" or (a.profile == "auto" and ("document control" in h1_all or "scope of work" in h1_all))
    if sow_like:
        # template boilerplate (About ICS, About Principal, CAF, Confidentiality) is not the author's writing
        boiler, keep, cur = ("confidentiality", "about pt innovation", "about our principal", "cloud adoption"), [], ""
        heads_at = {i: t.lower() for lvl, t, i in heads if lvl == 1 and t}
        for where, t in chunks:
            if where.startswith("para "):
                n = int(where.split()[1])
                cur = heads_at.get(n, cur)
            if not any(b in cur for b in boiler):
                keep.append((where, t))
        rep.info("writing", "SOW template chapters (Confidentiality, About ICS, About Principal, CAF) excluded from writing checks")
        chunks = keep
    text_rules(rep, chunks, a.customer_facing)
    if max_empty >= 4:
        (rep.info if sow_like else rep.warn)("layout", f"{max_empty} empty paragraphs in a row; use page breaks or spacing instead")
    blank_heads = [h[2] for h in heads if not h[1]]
    if len(blank_heads) > 3:
        rep.info("structure", f"{len(blank_heads)} empty Heading paragraphs (template cover/TOC often has some)")
    prev = 0
    for lvl, t, i in heads:
        if t and lvl > prev + 1 and prev:
            (rep.info if sow_like else rep.warn)("structure", f"heading level jumps from H{prev} to H{lvl}: {t[:50]!r}", f"para {i}")
        if t:
            prev = lvl
    # tables: width vs text area (offside), vertical centring
    not_vc = 0
    for ti, t in enumerate(d.tables, 1):
        grid = t._tbl.find(f"{W}tblGrid")
        tw = sum(int(g.get(f"{W}w") or 0) for g in grid.findall(f"{W}gridCol")) * 635 if grid is not None else 0
        ind = t._tbl.find(f"{W}tblPr/{W}tblInd")
        indent = int(ind.get(f"{W}w") or 0) * 635 if ind is not None and (ind.get(f"{W}type") in (None, "dxa")) else 0
        if tw and tw + indent > text_w * 1.03:
            rep.err("layout", f"table {ti} is {tw / 914400:.2f} in wide (+{indent / 914400:.2f} in indent); text area is {text_w / 914400:.2f} in, it runs into the margin", f"table {ti}: {t.rows[0].cells[0].text[:30]!r}")
        cols = len(t.columns)
        gc = [int(g.get(f"{W}w") or 0) for g in grid.findall(f"{W}gridCol")] if grid is not None else []
        if cols >= 3 and gc and len(set(gc)) == 1 and len(t.rows) > 1:
            lens = [max(len(r.cells[k].text) for r in t.rows) for k in range(cols)]
            if max(lens) > 4 * max(1, min(lens)):
                rep.warn("layout", f"table {ti} has equal column widths but very unequal content; ICS rule: widths proportional to content", f"table {ti}: {t.rows[0].cells[0].text[:30]!r}")
        for tc in t._tbl.iter(f"{W}tc"):
            va = tc.find(f"{W}tcPr/{W}vAlign")
            if va is None or va.get(f"{W}val") != "center":
                not_vc += 1
    if not_vc:
        rep.warn("layout", f"{not_vc} table cell(s) not vertically centred (ICS rule: all cells vertically centred)")
    # images wider than text area
    for i, s in enumerate(d.inline_shapes, 1):
        if s.width and s.width > text_w * 1.02:
            rep.err("layout", f"image {i} is {s.width / 914400:.2f} in wide, wider than the text area", f"image {i}")
    # SOW profile
    h1 = " | ".join(rep.facts["headings_1"]).lower()
    is_sow = a.profile == "sow" or (a.profile == "auto" and ("document control" in h1 or "scope of work" in h1))
    if is_sow:
        rep.profile = "sow"
        missing = [s for s in SOW_H1 if s not in h1]
        if missing:
            rep.warn("sow", f"SOW chapters not found as Heading 1: {missing}")
        order = [h1.find(s) for s in SOW_H1 if s in h1]
        if order != sorted(order):
            rep.warn("sow", "SOW chapters are out of the template order")
        body = "\n".join(t for _, t in chunks).lower()
        if "ics-sow/" not in body:
            rep.warn("sow", "SOW number (ICS-SOW/PS/...) not found")
        if re.search(r"cost[^\n]{0,60}\btbc\b", body):
            rep.err("sow", "cost shown as TBC; cost cells must hold numbers")
        for k in ("acceptance", "change request"):
            if k not in body:
                rep.warn("sow", f"section/text {k!r} not found")
    if not a.no_render:
        out = os.path.join(a.outdir, "render")
        os.makedirs(out, exist_ok=True)
        pdf = drive_pdf(path, rep, out)
        if pdf:
            pdf_layout_qa(pdf, rep, margin=0)
            pdf_pages_to_png(pdf, out, rep, dpi=70)


# ------------------------------------------------------------------ PPTX
def check_pptx(rep, path, a):
    from pptx import Presentation
    from pptx.util import Emu
    try:
        prs = Presentation(path)
    except Exception as e:
        rep.err("file", f"cannot open deck: {e}")
        return
    with zipfile.ZipFile(path) as z:
        dup = [n for n, c in collections.Counter(z.namelist()).items() if c > 1]
        if z.testzip() or dup:
            rep.err("file", f"zip problems (bad member or duplicate parts {dup[:3]}); PowerPoint may ask to repair")
    E = 914400
    SW, SH = prs.slide_width / E, prs.slide_height / E
    rep.facts["slide_size_in"] = [round(SW, 3), round(SH, 3)]
    rep.facts["slides"] = len(prs.slides)
    if abs(SW - 10) > 0.02 or abs(SH - 5.625) > 0.02:
        rep.warn("brand", f"slide size {SW:.2f} x {SH:.2f} in; ICS kit is 10 x 5.625 in (16:9)")
    measure = _font_measure()
    slides = list(prs.slides)
    titles = [_slide_text(s)[:80] for s in slides]
    tail = " ".join(titles[-3:]).lower()
    has_template_tail = (("about" in tail or "a data and ai company" in tail) and "thank" in tail)
    n_content = len(slides) - 3 if has_template_tail else len(slides)
    if not has_template_tail:
        rep.warn("structure", "deck does not end with the 3 ICS template slides (About ICS, Customers, Thank You)")
    fonts, chunks, notes_slides = collections.Counter(), [], []
    for i, s in enumerate(slides, 1):
        is_tpl = i > n_content
        where = f"slide {i}"
        reds, has_logo, has_num, oob = 0, False, False, []
        if s.has_notes_slide and s.notes_slide.notes_text_frame is not None and s.notes_slide.notes_text_frame.text.strip():
            notes_slides.append(i)
        for sh in _walk(s.shapes):
            x, y, w, h = [(v or 0) / E for v in (sh.left, sh.top, sh.width, sh.height)]
            if not is_tpl and (x < -0.02 or y < -0.02 or x + w > SW + 0.02 or y + h > SH + 0.02):
                if not (w >= SW - 0.05 and h >= SH - 0.05):  # full-bleed background is fine
                    oob.append(f"{sh.name} ({x:.2f},{y:.2f},{w:.2f}x{h:.2f})")
            if sh.shape_type == 13:  # picture
                try:
                    im_w, im_h = sh.image.size
                    crop = (sh.crop_left + sh.crop_right, sh.crop_top + sh.crop_bottom)
                    nat = (im_w * (1 - crop[0])) / max(1, im_h * (1 - crop[1]))
                    if h > 0 and abs((w / h) / nat - 1) > 0.04:
                        rep.err("brand", f"picture {sh.name!r} is stretched ({w / h:.2f} vs native {nat:.2f})", where)
                    if 3.2 < nat < 3.6 and y < 0.8 and (x > SW * 0.6 or i == 1 or x < 1.2):
                        has_logo = True
                    if abs(nat - 1) < 0.05 and y < 0.8 and w < 1.2:
                        has_logo = True
                except Exception:
                    pass
            fill = _fill_hex(sh)
            if fill:
                if fill in OLD_BRAND:
                    rep.err("brand", f"{OLD_BRAND[fill]} #{fill} used (old style, replaced by Brand Kit 2026)", where)
                if fill == RED and w * h > 0.15 and min(w, h) > 0.12:
                    reds += 1
            if not sh.has_text_frame:
                continue
            tf = sh.text_frame
            txt = tf.text
            if not txt.strip():
                continue
            if not is_tpl:  # template slides are copied as-is; their wording is not the author's
                chunks.append((where, txt))
            if re.fullmatch(r"\s*\d{1,2}\s*", txt) and y > SH - 0.8 and x > SW - 1.6:
                has_num = True
            red_text = False
            sizes = []
            for p in tf.paragraphs:
                for r in p.runs:
                    if not r.text.strip():
                        continue
                    fn = r.font.name or "(theme)"
                    fonts[fn] += len(r.text)
                    if r.font.size:
                        sizes.append(r.font.size.pt)
                        if r.font.size.pt < 8 and not is_tpl:
                            rep.warn("layout", f"text {r.text[:30]!r} at {r.font.size.pt:.1f} pt (ICS floor ~8 pt)", where)
                    try:
                        col = str(r.font.color.rgb) if r.font.color and r.font.color.type is not None and r.font.color.rgb else ""
                    except Exception:
                        col = ""
                    if col.upper() in OLD_BRAND:
                        rep.err("brand", f"{OLD_BRAND[col.upper()]} text colour #{col}", where)
                    if col.upper() == RED:
                        red_text = True
                        if r.font.size and r.font.size.pt < 12 and len(r.text) > 40:
                            rep.warn("brand", f"long red text at {r.font.size.pt:.0f} pt; red on white is for large text only", where)
            if red_text:
                reds += 1
            if not is_tpl and w > 0 and h > 0 and measure:
                need = _text_height(tf, w, measure, sizes)
                if need and need > h * 1.08 + 0.05:
                    sev = rep.err if need > h * 1.35 else rep.warn
                    sev("layout", f"text in {sh.name!r} needs about {need:.2f} in height but the box is {h:.2f} in; likely overflow: {txt.strip()[:50]!r}", where)
        if oob:
            rep.err("layout", f"{len(oob)} shape(s) outside the slide: {'; '.join(oob[:3])}", where)
        if is_tpl:
            continue
        if not has_logo:
            rep.warn("brand", "ICS logo not detected (top-right on content slides, top-left on cover)", where)
        if i > 1 and not has_num and not _looks_dark(s):
            rep.warn("brand", "two-digit slide number not found bottom-right", where)
        if reds > 3:
            rep.warn("brand", f"{reds} red elements; Farhan's rule is one red focus per slide (kicker + one focal item)", where)
    rep.facts["fonts_by_chars"] = fonts.most_common(6)
    bad_fonts = [f for f, n in fonts.items() if f not in ("(theme)",) and "instrument" not in f.lower() and n > 20]
    if bad_fonts:
        sev = rep.err if any(f.lower() in ("calibri", "cambria") for f in bad_fonts) else rep.warn
        sev("brand", f"fonts other than Instrument Sans: {bad_fonts}")
    if notes_slides and a.customer_facing:
        rep.warn("content", f"speaker notes on slides {notes_slides[:10]}; check they hold nothing internal before sending")
    text_rules(rep, chunks, a.customer_facing)
    if not a.no_render:
        out = os.path.join(a.outdir, "render")
        os.makedirs(out, exist_ok=True)
        pdf = drive_pdf(path, rep, out)
        if pdf:
            pdf_layout_qa(pdf, rep, margin=0, label="slide")
            pdf_pages_to_png(pdf, out, rep, dpi=60, label="slide")


def _walk(shapes):
    for sh in shapes:
        if sh.shape_type == 6:  # group
            yield from _walk(sh.shapes)
        else:
            yield sh


def _slide_text(s):
    return " ".join(sh.text_frame.text.strip() for sh in s.shapes if sh.has_text_frame and sh.text_frame.text.strip())


def _fill_hex(sh):
    try:
        if sh.fill.type == 1:
            return str(sh.fill.fore_color.rgb).upper()
    except Exception:
        return None
    return None


def _looks_dark(s):
    for sh in s.shapes:
        if sh.shape_type == 13 and (sh.width or 0) > 9 * 914400 and (sh.height or 0) > 5 * 914400:
            return True
    return False


def _font_measure():
    try:
        from PIL import ImageFont
        reg = os.path.join(FONT_DIR, "InstrumentSans-Regular.ttf")
        cache = {}
        def m(text, pt):
            k = round(pt * 2)
            if k not in cache:
                cache[k] = ImageFont.truetype(reg, size=max(1, int(pt * 10)))
            return cache[k].getlength(text) / 10 / 72  # inches
        return m
    except Exception:
        return None


def _text_height(tf, box_w, measure, sizes):
    """Estimate wrapped height in inches with Instrument Sans metrics (word wrap, 1.2 line height)."""
    bp = tf._txBody.find("{http://schemas.openxmlformats.org/drawingml/2006/main}bodyPr")
    def ins(k, d):
        v = bp.get(k) if bp is not None else None
        return int(v) / 914400 if v is not None else d
    if bp is not None and (bp.find("{http://schemas.openxmlformats.org/drawingml/2006/main}spAutoFit") is not None
                           or bp.find("{http://schemas.openxmlformats.org/drawingml/2006/main}normAutofit") is not None):
        return None  # PowerPoint resizes/shrinks; cannot judge statically
    if bp is not None and bp.get("wrap") == "none":
        return None
    avail = box_w - ins("lIns", 0.1) - ins("rIns", 0.1)
    if avail <= 0.1:
        return None
    default = sizes[0] if sizes else 18
    total = ins("tIns", 0.05) + ins("bIns", 0.05)
    for p in tf.paragraphs:
        pt = next((r.font.size.pt for r in p.runs if r.font.size), default)
        text = "".join(r.text for r in p.runs) or " "
        lines, cur = 0, ""
        for word in text.split(" "):
            t = (cur + " " + word).strip()
            if measure(t, pt) <= avail * 1.02 or not cur:
                cur = t
            else:
                lines += 1
                cur = word
        lines += 1
        ls = 1.2
        try:
            if p.line_spacing and isinstance(p.line_spacing, float):
                ls = 1.2 * p.line_spacing
        except Exception:
            pass
        sb = (p.space_before.pt if p.space_before else 0) + (p.space_after.pt if p.space_after else 0)
        total += lines * pt * ls / 72 + sb / 72
    return total


# ------------------------------------------------------------------ DRAWIO
def check_drawio(rep, path, a):
    for name, script in (("team validate.py", os.path.join(SKILLS, "aws-drawio-topology/scripts/validate.py")),
                         ("AWS R24 brand_check.py", os.path.join(SKILLS, "drawio-aws-diagram/scripts/brand_check.py"))):
        if os.path.exists(script):
            rc, out = run([sys.executable, script, path], timeout=120)
            if "brand_check" in script:
                _brand_check_parse(rep, rc, out)
                continue
            lines = [l.strip() for l in out.splitlines() if l.strip()]
            errs = [l for l in lines if re.match(r"^(ERROR|ERR|E[: ]|\[E)", l, re.I) or "error" in l.lower()[:12]]
            warns = [l for l in lines if re.match(r"^(WARN|W[: ]|\[W)", l, re.I) or "warn" in l.lower()[:12]]
            if rc:
                rep.err("checker", f"{name} exit {rc}: " + " | ".join((errs or lines)[:4])[:400])
            elif warns:
                rep.warn("checker", f"{name}: {len(warns)} warning(s): " + " | ".join(warns[:3])[:300])
            else:
                rep.info("checker", f"{name}: clean")
    try:
        pages = _drawio_pages(path)
    except Exception as e:
        rep.err("file", f"cannot parse .drawio: {e}")
        return
    rep.facts["pages"] = len(pages)
    chunks = []
    for pi, (pname, root) in enumerate(pages, 1):
        cells = {}
        for el in root.iter():
            c = el if el.tag == "mxCell" else (el.find("mxCell") if el.tag in ("object", "UserObject") else None)
            if c is None:
                continue
            cid = el.get("id") or c.get("id")
            label = el.get("label") if el.tag != "mxCell" else c.get("value")
            g = c.find("mxGeometry")
            cells[cid] = {"cell": c, "label": _plain(label or ""), "style": c.get("style") or "", "parent": c.get("parent"),
                          "vertex": c.get("vertex") == "1", "edge": c.get("edge") == "1",
                          "geo": [float(g.get(k) or 0) for k in ("x", "y", "width", "height")] if g is not None else None,
                          "rel": g is not None and g.get("relative") == "1"}
        for cid, c in cells.items():
            if c["label"]:
                chunks.append((f"page {pi} {cid}", c["label"]))
        def absbox(cid):
            c = cells[cid]
            x, y, w, h = c["geo"] or (0, 0, 0, 0)
            p = c["parent"]
            while p in cells and cells[p]["vertex"] and cells[p]["geo"]:
                x += cells[p]["geo"][0]; y += cells[p]["geo"][1]
                p = cells[p]["parent"]
            return x, y, w, h
        verts = [k for k, c in cells.items() if c["vertex"] and c["geo"] and not c["rel"] and c["geo"][2] > 0]
        is_group = lambda c: "group" in c["style"] or "container=1" in c["style"] or "swimlane" in c["style"]
        offside, overlap = [], []
        for k in verts:
            c = cells[k]
            p = c["parent"]
            if p in cells and cells[p]["vertex"] and cells[p]["geo"]:
                pw, ph = cells[p]["geo"][2], cells[p]["geo"][3]
                x, y, w, h = c["geo"]
                if x < -2 or y < -2 or x + w > pw + 2 or y + h > ph + 2:
                    offside.append(f"{c['label'][:25] or k} outside {cells[p]['label'][:25] or p}")
        leaf = [k for k in verts if not is_group(cells[k]) and "text;" not in cells[k]["style"][:6]]
        by_parent = collections.defaultdict(list)
        for k in leaf:
            by_parent[cells[k]["parent"]].append(k)
        for p, ks in by_parent.items():
            for i in range(len(ks)):
                for j in range(i + 1, len(ks)):
                    ax, ay, aw, ah = cells[ks[i]]["geo"]; bx, by_, bw, bh = cells[ks[j]]["geo"]
                    ix = min(ax + aw, bx + bw) - max(ax, bx); iy = min(ay + ah, by_ + bh) - max(ay, by_)
                    if ix > 4 and iy > 4:
                        overlap.append(f"{cells[ks[i]]['label'][:20] or ks[i]} / {cells[ks[j]]['label'][:20] or ks[j]}")
        if offside:
            rep.err("layout", f"{len(offside)} shape(s) stick out of their container: {'; '.join(offside[:4])}", f"page {pi} {pname}")
        if overlap:
            rep.warn("layout", f"{len(overlap)} pair(s) of shapes overlap: {'; '.join(overlap[:4])}", f"page {pi} {pname}")
        long_labels = [c["label"][:30] for c in cells.values() if c["vertex"] and c["label"] and c["label"].count("\n") >= 2 and "group" not in c["style"]]
        if long_labels:
            rep.warn("brand", f"labels longer than two lines: {long_labels[:4]}", f"page {pi}")
        dangling = [k for k, c in cells.items() if c["edge"] and (not c["cell"].get("source") or not c["cell"].get("target"))]
        if dangling:
            rep.warn("structure", f"{len(dangling)} edge(s) not attached at both ends (they will not follow when shapes move)", f"page {pi}")
        rep.facts[f"page{pi}_counts"] = {"vertices": len(verts), "edges": sum(1 for c in cells.values() if c["edge"])}
        os.makedirs(a.outdir, exist_ok=True)
        png = os.path.join(a.outdir, f"wireframe_p{pi}.png")
        _wireframe(cells, absbox, verts, png)
        rep.renders.append(png)
    text_rules(rep, chunks, a.customer_facing)
    rep.info("render", "draw.io has no renderer here; wireframe PNG shows boxes, labels and straight edge lines only (icons are drawn as boxes). Ask Farhan for a screenshot to judge the final look.")


def _brand_check_parse(rep, rc, out):
    sect, items = None, collections.defaultdict(lambda: collections.defaultdict(list))
    for l in out.splitlines():
        m = re.match(r"^(ERRORS|WARNINGS) \((\d+)\)", l.strip())
        if m:
            sect = m.group(1)
            continue
        if sect and l.startswith("  ") and l.strip():
            parts = l.strip().split(None, 2)
            items[sect][parts[0]].append(" ".join(parts[1:])[:90])
    for cat, xs in items["ERRORS"].items():
        rep.err("aws-brand", f"AWS R24 {cat}: {len(xs)}x, e.g. {xs[0]}")
    for cat, xs in items["WARNINGS"].items():
        if cat == "ARROW":
            rep.info("aws-brand", f"AWS R24 deck prefers open arrows ({len(xs)} edges use classic); the ICS house style keeps the library default, so this is not a defect")
        else:
            rep.warn("aws-brand", f"AWS R24 {cat}: {len(xs)}x, e.g. {xs[0]}")
    if rc and not items["ERRORS"]:
        rep.err("checker", f"brand_check.py exit {rc}: {out.strip()[-200:]}")


def _drawio_pages(path):
    raw = open(path, encoding="utf-8").read()
    root = ET.fromstring(raw)
    out = []
    diagrams = root.findall("diagram") if root.tag == "mxfile" else []
    if not diagrams and root.tag == "mxGraphModel":
        return [("page", root)]
    for d in diagrams:
        m = d.find("mxGraphModel")
        if m is None and (d.text or "").strip():
            data = base64.b64decode(d.text.strip())
            xml = urllib.parse.unquote(zlib.decompress(data, -15).decode("utf-8"))
            m = ET.fromstring(xml)
        out.append((d.get("name") or f"page{len(out) + 1}", m))
    return out


def _plain(v):
    import html as _h
    v = re.sub(r"<br\s*/?>", "\n", v, flags=re.I)
    v = re.sub(r"<(?:div|p)[^>]*>", "\n", v, flags=re.I)
    v = re.sub(r"<[^>]+>", "", v)
    for _ in range(2):  # labels are often entity-encoded twice (&amp;#xa;)
        v = _h.unescape(v)
    return re.sub(r"\n{2,}", "\n", v.replace("\xa0", " ")).strip()


def _wireframe(cells, absbox, verts, png):
    from PIL import Image, ImageDraw, ImageFont
    boxes = {k: absbox(k) for k in verts}
    if not boxes:
        return
    x0 = min(b[0] for b in boxes.values()); y0 = min(b[1] for b in boxes.values())
    x1 = max(b[0] + b[2] for b in boxes.values()); y1 = max(b[1] + b[3] for b in boxes.values())
    scale = min(1.0, 1800 / max(1, x1 - x0), 1400 / max(1, y1 - y0))
    pad = 30
    im = Image.new("RGB", (int((x1 - x0) * scale) + 2 * pad + 160, int((y1 - y0) * scale) + 2 * pad + 50), "white")
    d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype(os.path.join(FONT_DIR, "InstrumentSans-Regular.ttf"), 11)
    except Exception:
        f = ImageFont.load_default()
    T = lambda x, y: (pad + (x - x0) * scale, pad + (y - y0) * scale)
    order = sorted(verts, key=lambda k: -(boxes[k][2] * boxes[k][3]))
    for k in order:
        x, y, w, h = boxes[k]
        st = cells[k]["style"]
        grp = "group" in st or "container=1" in st
        col = re.search(r"strokeColor=#([0-9A-Fa-f]{6})", st) if grp else None
        col = "#" + col.group(1) if col and col.group(1).upper() not in ("FFFFFF", "F5F5F5") else ("#888888" if grp else "#333333")
        a, b = T(x, y), T(x + w, y + h)
        d.rectangle([a, b], outline=col, width=2 if grp else 1)
        lab = "\n".join(l[:30] for l in cells[k]["label"].split("\n")[:2])
        if lab:
            if grp:
                d.text((a[0] + 4, a[1] + 3), lab, fill=col, font=f)
            else:
                d.text((a[0], b[1] + 2), lab, fill="black", font=f)
    for k, c in cells.items():
        if not c["edge"]:
            continue
        s, t = c["cell"].get("source"), c["cell"].get("target")
        if s in boxes and t in boxes:
            sx, sy, sw, sh = boxes[s]; tx, ty, tw, th = boxes[t]
            dash = "dashed=1" in c["style"]
            p1, p2 = T(sx + sw / 2, sy + sh / 2), T(tx + tw / 2, ty + th / 2)
            d.line([p1, p2], fill="#EC1C24", width=1)
            if dash:
                d.text(((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2), "- -", fill="#EC1C24", font=f)
    d.text((pad, im.height - 18), "wireframe: groups grey/coloured outline, nodes black box + label below, edges red straight lines centre-to-centre", fill="#5A5852", font=f)
    im.save(png)


# ------------------------------------------------------------------ PDF
def check_pdf(rep, path, a):
    rc, out = run([sys.executable, PDFTOOL, "preflight", path])
    try:
        pf = json.loads(out[out.index("{"):])
        for x in pf.get("issues", []):
            rep.err("file", x)
        for x in pf.get("notes", []):
            rep.info("file", x)
    except Exception:
        rep.warn("file", f"preflight could not run: {out[-200:]}")
    import pymupdf
    doc = pymupdf.open(path)
    text_rules(rep, [(f"page {p.number + 1}", p.get_text()) for p in doc], a.customer_facing)
    pdf_layout_qa(path, rep, margin=a.margin)
    if not a.no_render:
        pdf_pages_to_png(path, os.path.join(a.outdir, "render"), rep, dpi=70)


# ------------------------------------------------------------------ stamps
def _load_stamps():
    try:
        return json.load(open(STAMPS))
    except Exception:
        return {}


def _save_stamp(path, verdict, report, reason=""):
    os.makedirs(STATE, exist_ok=True)
    st = _load_stamps()
    rp = os.path.realpath(path)
    s = os.stat(rp)
    prev = st.get(rp, {})
    st[rp] = {"mtime": s.st_mtime, "size": s.st_size, "verdict": verdict, "report": report, "reason": reason,
              "ts": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
              "rounds": prev.get("rounds", 0) + (0 if verdict == "SKIPPED" else 1)}
    tmp = STAMPS + ".tmp"
    json.dump(st, open(tmp, "w"), indent=1)
    os.replace(tmp, STAMPS)


def stamp_current(path):
    st = _load_stamps().get(os.path.realpath(path))
    if not st:
        return None
    s = os.stat(path)
    return st if abs(st["mtime"] - s.st_mtime) < 1e-6 and st["size"] == s.st_size else None


# ------------------------------------------------------------------ main
def write_report(rep, outdir):
    os.makedirs(outdir, exist_ok=True)
    data = {"file": rep.path, "kind": rep.kind, "profile": rep.profile, "verdict": rep.verdict,
            "counts": dict(collections.Counter(f["severity"] for f in rep.findings)),
            "facts": rep.facts, "findings": rep.findings, "renders_to_review": rep.renders,
            "checked_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
    json.dump(data, open(os.path.join(outdir, "findings.json"), "w"), indent=1, ensure_ascii=False, default=str)
    L = [f"# Validation: {os.path.basename(rep.path)}", "",
         f"- File: `{rep.path}`", f"- Type / profile: {rep.kind} / {rep.profile}",
         f"- Automated verdict: **{rep.verdict}** ({data['counts']})", ""]
    for sev in ("error", "warning", "info"):
        fs = [f for f in rep.findings if f["severity"] == sev]
        if fs:
            L.append(f"## {sev.title()}s ({len(fs)})")
            L += [f"- [{f['area']}] {f['message']}" + (f" _({f['where']})_" if f["where"] else "") for f in fs]
            L.append("")
    if rep.facts:
        L += ["## Facts", "```", json.dumps(rep.facts, indent=1, ensure_ascii=False, default=str)[:3000], "```", ""]
    if rep.renders:
        L += ["## Renders to LOOK at (the reviewer must open these)"] + [f"- `{p}`" for p in rep.renders[:40]] + [""]
    L += ["## Reviewer section (filled by the ics-validator agent)", "", "_Visual + content review not yet recorded._", ""]
    open(os.path.join(outdir, "report.md"), "w").write("\n".join(L))
    return data


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*")
    ap.add_argument("--out", help="report dir (default ~/.kiro/ics-scratch/validator/<stem>-<time>)")
    ap.add_argument("--profile", default="auto", choices=["auto", "timeline", "sow", "deck", "topology", "generic"])
    ap.add_argument("--no-render", action="store_true")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--customer-facing", dest="customer_facing", action="store_true", default=True)
    g.add_argument("--internal", dest="customer_facing", action="store_false")
    ap.add_argument("--margin", type=float, default=0, help="pdf safe margin in pt for layout QA")
    ap.add_argument("--skip", action="store_true", help="stamp files as SKIPPED (intermediate files) without checking")
    ap.add_argument("--reason", default="")
    ap.add_argument("--status", action="store_true")
    a = ap.parse_args()
    if not a.files:
        ap.print_help()
        sys.exit(2)
    if a.status:
        for f in a.files:
            print(f, json.dumps(stamp_current(f) or {"stamp": "none for current version"}, indent=1))
        return
    if a.skip:
        if not a.reason:
            sys.exit("--skip needs --reason")
        for f in a.files:
            _save_stamp(f, "SKIPPED", "", a.reason)
            print(f"stamped SKIPPED: {f}")
        return
    worst = 0
    summary = []
    for f in a.files:
        if not os.path.exists(f):
            print(f"missing: {f}")
            worst = 2
            continue
        ext = os.path.splitext(f)[1].lower()
        if ext not in EXTS:
            print(f"unsupported type {ext}: {f}")
            continue
        stem = re.sub(r"[^\w.-]+", "_", os.path.splitext(os.path.basename(f))[0])[:50]
        outdir = a.out if (a.out and len(a.files) == 1) else os.path.join(
            a.out or os.path.join(HOME, ".kiro/ics-scratch/validator"),
            f"{stem}-{dt.datetime.now().strftime('%Y%m%d-%H%M%S')}")
        os.makedirs(outdir, exist_ok=True)
        a.outdir = outdir
        kind = ext[1:]
        rep = Report(os.path.abspath(f), kind, a.profile if a.profile != "auto" else {"pptx": "deck", "drawio": "topology"}.get(kind, "generic"))
        try:
            {"xlsx": check_xlsx, "docx": check_docx, "pptx": check_pptx, "drawio": check_drawio, "pdf": check_pdf}[kind](rep, f, a)
        except Exception as e:
            import traceback
            rep.err("validator", f"checker crashed: {e}; {traceback.format_exc().splitlines()[-2][:160]}")
        data = write_report(rep, outdir)
        _save_stamp(f, rep.verdict, os.path.join(outdir, "report.md"))
        c = data["counts"]
        summary.append(f"{rep.verdict:16s} errors {c.get('error', 0):3d}  warnings {c.get('warning', 0):3d}  {f}\n{'':17s}report: {os.path.join(outdir, 'report.md')}")
        if rep.verdict == "FAIL":
            worst = max(worst, 1)
    print("\n".join(summary))
    sys.exit(worst)


if __name__ == "__main__":
    main()
