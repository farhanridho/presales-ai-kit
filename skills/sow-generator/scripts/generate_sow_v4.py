"""
ICS Compute - SOW Generator v4 (2026 template, prototype cloning)

Copies the latest ICS SOW template (Google Doc exported as DOCX) and rewrites only the
project-specific parts. Every new paragraph or table row is a deep copy of a prototype
element that already exists in the template, so indents, fonts, sizes, list numbering,
table colours, header, footer, cover background and logos stay exactly as ICS made them.

Kept as-is from the template: cover background, ICS logos, header/footer, About ICS,
About Our Principal (AWS), Cloud Adoption Framework, RACI legend, Delivery Plan,
Change Management, Acceptance layout, Appendix (Change Request Form image).

Rebuilt from config: cover title/customer/version/date, customer logo on cover,
Document Control, Introduction tables, Project Overview 5.1-5.5, Scope of Work table,
Solution Architecture text, AWS Cost table, Summary of Milestone table, signatories,
resources.

Table rules (Farhan, 16 Nov 2026): every cell vertically centred; person tables
centred horizontally; column widths proportional per table (see WIDTHS).

Usage:
    python3 generate_sow_v4.py config.json template.docx output.docx
"""
import copy, json, re, shutil, sys, os
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
WP = '{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'

# Old customer strings in the 2026 template (Adhi Cakra Redshift PoC)
OLD_NAMES = [("PT. Adhi Cakra Utama Mulia", "full"), ("PT Adhi Cakra Utama Mulia", "full"),
             ("Adhi Cakra Utama Mulia", "full"), ("Adhi Cakra", "short"),
             ("Adicakra", "short"), ("ACUM", "code")]

# Proportional column widths in twips (page text width 10800)
WIDTHS = {
    "person":    [3000, 3000, 4080],
    "spec":      [700, 3100, 6280],
    "scope":     [1800, 4900, 3800],          # table indent 300 -> ends at 10800
    "cost":      [1700, 1900, 4500, 1250, 1450],
    "milestone": [750, 6050, 1000, 1000, 2000],
}


PPR_ORDER = ["pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr", "widowControl", "numPr",
             "suppressLineNumbers", "pBdr", "shd", "tabs", "suppressAutoHyphens", "kinsoku", "wordWrap",
             "overflowPunct", "topLinePunct", "autoSpaceDE", "autoSpaceDN", "bidi", "adjustRightInd",
             "snapToGrid", "spacing", "ind", "contextualSpacing", "mirrorIndents", "suppressOverlap", "jc",
             "textDirection", "textAlignment", "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr",
             "sectPr", "pPrChange"]


def ppr_set(p, tag, attrs=None):
    """Create/replace a pPr child in schema order (Word rejects out-of-order pPr children)."""
    pPr = p.find(W + 'pPr')
    if pPr is None:
        pPr = OxmlElement('w:pPr')
        p.insert(0, pPr)
    for old in pPr.findall(W + tag):
        pPr.remove(old)
    el = OxmlElement('w:' + tag)
    for k, v in (attrs or {}).items():
        el.set(qn('w:' + k), str(v))
    rank = PPR_ORDER.index(tag)
    for i, ch in enumerate(list(pPr)):
        name = ch.tag.replace(W, '')
        if name in PPR_ORDER and PPR_ORDER.index(name) > rank:
            ch.addprevious(el)
            return el
    pPr.append(el)
    return el


def is_empty_par(el):
    """True for spacer paragraphs: no visible text, no image/object, no section break."""
    if el.tag != W + 'p':
        return False
    if txt(el).strip():
        return False
    if el.findall('.//' + W + 'drawing') or el.findall('.//' + W + 'pict') or el.findall('.//' + W + 'object'):
        return False
    if el.find(W + 'pPr/' + W + 'sectPr') is not None:
        return False
    return True


def drop_empty_before(el):
    prev = el.getprevious()
    while prev is not None and is_empty_par(prev):
        nxt = prev.getprevious()
        prev.getparent().remove(prev)
        prev = nxt


def fix_layout(doc, cfg):
    """Deterministic pagination: replace the template's spacer paragraphs with real page breaks.
    Verified against a Google Docs PDF render (scripts/render_preview.py)."""
    body = doc.element.body

    def first(prefix):
        for el in body:
            if el.tag == W + 'p' and txt(el).strip().startswith(prefix):
                return el
        raise KeyError(prefix)

    # Cover: lift title + subtitle into the red band, keep the proposal block on page 1
    title = first("Statement of Work")
    for _ in range(cfg.get("cover_trim_before_title", 1)):
        prev = title.getprevious()
        if prev is not None and is_empty_par(prev):
            body.remove(prev)
    info = first("Technical Proposal for")
    drop_empty_before(info)                      # spacers between subtitle and proposal block
    ppr_set(info, "spacing", {"before": cfg.get("cover_info_space_before", 2800), "after": 0,
                              "line": 276, "lineRule": "auto"})
    doc_ctrl = first("DOCUMENT CONTROL")
    drop_empty_before(doc_ctrl)
    ppr_set(doc_ctrl, "pageBreakBefore")

    toc_title = first("Table of Content")
    drop_empty_before(toc_title)
    ppr_set(toc_title, "pageBreakBefore")

    # Every chapter (Heading 1) starts on a new page, except the notice that shares page 2
    for el in list(body):
        if el.tag != W + 'p':
            continue
        sty = el.find(W + 'pPr/' + W + 'pStyle')
        if sty is None or sty.get(qn('w:val')) not in ('Heading1', 'heading1'):
            continue
        t = txt(el).strip()
        if not t or t.startswith(("DOCUMENT CONTROL", "CONFIDENTIALITY NOTICE")):
            continue
        drop_empty_before(el)
        ppr_set(el, "pageBreakBefore")

    # Keep table captions with their tables, and never split a table row across pages
    for tbl in body.iter(W + 'tbl'):
        prev = tbl.getprevious()
        if prev is not None and prev.tag == W + 'p' and txt(prev).strip():
            ppr_set(prev, "keepNext")
        for tr in tbl.findall(W + 'tr'):
            trPr = tr.find(W + 'trPr')
            if trPr is None:
                trPr = OxmlElement('w:trPr')
                tblPrEx = tr.find(W + 'tblPrEx')
                (tblPrEx.addnext(trPr) if tblPrEx is not None else tr.insert(0, trPr))
            if trPr.find(W + 'cantSplit') is None:
                trPr.insert(0, OxmlElement('w:cantSplit'))

    # Short tables (signatures, contacts, SOW details, spec) stay on one page;
    # for long tables, at least never leave the last row alone on a new page
    for tbl in body.iter(W + 'tbl'):
        rows = tbl.findall(W + 'tr')
        small = len(rows) <= 14 and len(txt(tbl)) < 1800
        keep_rows = rows[:-1] if small else rows[-2:-1]
        for tr in keep_rows:
            for p in tr.iter(W + 'p'):
                ppr_set(p, "keepNext")

    # Labels directly above a table ("First Party", party name, "Second Party", headings) stay
    # with the table; walk back over consecutive short labels
    for tbl in body.iter(W + 'tbl'):
        prev = tbl.getprevious()
        hops = 0
        while prev is not None and prev.tag == W + 'p' and hops < 4:
            t = txt(prev).strip()
            if is_empty_par(prev) or (t and len(t) < 90):
                ppr_set(prev, "keepNext")
                # never chain across a page start or into the cover / previous chapter
                if prev.find(W + 'pPr/' + W + 'pageBreakBefore') is not None:
                    break
                prev = prev.getprevious(); hops += 1
            else:
                break

    # Template rows carry fixed "at least" heights sized for the old content; drop the tall ones
    # so rows fit their new text (keeps short header rows as designed)
    for tbl in body.iter(W + 'tbl'):
        for h in list(tbl.iter(W + 'trHeight')):
            if h.get(qn('w:hRule')) == 'atLeast' and int(float(h.get(qn('w:val'), '0'))) > 600:
                h.getparent().remove(h)
        for cs in tbl.iter(W + 'cantSplit'):
            cs.set(qn('w:val'), '1')

    # The SOW details table starts on its own page rather than leaving two rows behind
    try:
        ppr_set(first("This SoW defines the specific scope"), "pageBreakBefore")
    except KeyError:
        pass
    # "Additional Notes" stays with its bullet list
    try:
        an = first("Additional Notes")
        ppr_set(an, "keepNext")
        nx = an.getnext()
        while nx is not None and is_empty_par(nx):
            ppr_set(nx, "keepNext"); nx = nx.getnext()
    except KeyError:
        pass

    # Remove the template signer's handwritten signature image from the Acceptance page
    acc = first("Acceptance")
    el = acc.getnext()
    while el is not None and not (el.tag == W + 'p' and txt(el).strip().startswith("Additional Authorized")):
        for drw in list(el.iter(W + 'drawing')):
            r = drw.getparent()
            r.getparent().remove(r)
        el = el.getnext()


def replace_cover_logo(doc, logo_path):
    """The customer logo is the lowest non-background anchored picture in the first-page header."""
    from PIL import Image
    import io
    part = doc.sections[0].first_page_header.part
    best = None
    for anchor in part.element.iter(WP + 'anchor'):
        if anchor.get('behindDoc') == '1':
            continue
        pos = anchor.find(WP + 'positionV/' + WP + 'posOffset')
        y = int(pos.text) if pos is not None else 0
        if best is None or y > best[0]:
            best = (y, anchor)
    if best is None:
        raise RuntimeError("cover logo anchor not found")
    anchor = best[1]
    rid = next(anchor.iter(A + 'blip')).get(R + 'embed')
    logo = open(logo_path, 'rb').read()
    part.related_parts[rid]._blob = logo
    lw, lh = Image.open(io.BytesIO(logo)).size
    ext = anchor.find(WP + 'extent')
    cx = int(ext.get('cx'))
    cy = int(cx * lh / lw)
    ext.set('cy', str(cy))
    for e in anchor.iter(A + 'ext'):
        if e.get('cx'):
            e.set('cx', str(cx)); e.set('cy', str(cy))


def toc_entries(doc):
    """[(entry_title, page_text_element)] for the cached Table of Contents."""
    out = []
    for sdt in doc.element.body.iter(W + 'sdt'):
        for p in sdt.iter(W + 'p'):
            ts = list(p.iter(W + 't'))
            runs_with_tab = [r for r in p.iter(W + 'r') if r.find(W + 'tab') is not None]
            if not runs_with_tab or not ts:
                continue
            r = runs_with_tab[0]
            rts = r.findall(W + 't')
            title = ''.join(x.text or '' for x in rts[:-1]).strip()
            if title and rts[-1].text and rts[-1].text.strip().isdigit():
                out.append((title, rts[-1]))
    return out


def update_toc_pages(docx_path, pdf_path):
    """Second pass: write real page numbers into the cached TOC using a rendered PDF."""
    import re as _re
    import pdfplumber
    doc = Document(docx_path)
    entries = toc_entries(doc)
    pages = []
    with pdfplumber.open(pdf_path) as pdf:
        for pg in pdf.pages:
            pages.append(_re.sub(r'\s+', ' ', pg.extract_text() or ''))
    toc_page = next((i for i, t in enumerate(pages) if 'Table of Content' in t), 0)

    def norm(s):
        return _re.sub(r'[^a-z0-9]', '', s.lower())

    changed = []
    start = toc_page + 2
    for title, t_el in entries:
        key = norm(title)
        # strip a leading chapter number ("5." / "5.1") because Word renders list numbers separately
        key_alt = norm(_re.sub(r'^[\d.]+\s*', '', title))
        found = None
        for i in range(start, len(pages)):
            body_norm = norm(pages[i])
            if key in body_norm or (len(key_alt) > 6 and key_alt in body_norm):
                found = i
                break
        if found is not None:
            new = str(found + 1)
            if t_el.text.strip() != new:
                changed.append((title, t_el.text.strip(), new))
            t_el.text = new
            start = found
    doc.save(docx_path)
    return changed


def normalize_widths(doc):
    """Google Docs export writes fractional twips (e.g. 2861.666); Word wants integers."""
    for el in doc.element.body.iter():
        if el.tag in (W + 'gridCol', W + 'tcW', W + 'tblW', W + 'tblInd'):
            v = el.get(qn('w:w'))
            if v and '.' in v:
                el.set(qn('w:w'), str(int(round(float(v)))))


# ── element helpers ────────────────────────────────────────────────────────────
def txt(el):
    return ''.join(t.text or '' for t in el.iter(W + 't'))


def set_par(p, segs):
    """Rewrite paragraph runs, keeping pPr and the first run's rPr as the base.
    segs: list of (text, bold) or (text, bold, line_break_after)."""
    pPr = p.find(W + 'pPr')
    first = p.find(W + 'r')
    base = first.find(W + 'rPr') if first is not None else None
    base = copy.deepcopy(base) if base is not None else None
    for ch in list(p):
        if ch is not pPr:
            p.remove(ch)
    for seg in segs:
        text, bold = seg[0], seg[1]
        brk = seg[2] if len(seg) > 2 else False
        r = OxmlElement('w:r')
        rPr = copy.deepcopy(base) if base is not None else OxmlElement('w:rPr')
        for tag in ('b', 'bCs'):
            for x in rPr.findall(W + tag):
                rPr.remove(x)
        if bold:
            b = OxmlElement('w:b')
            # w:b must come after rFonts/rStyle; insert near start is accepted by Word
            rPr.insert(0, b) if rPr.find(W + 'rFonts') is None else rPr.find(W + 'rFonts').addnext(b)
        r.append(rPr)
        t = OxmlElement('w:t')
        t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        t.text = text
        r.append(t)
        if brk:
            r.append(OxmlElement('w:br'))
        p.append(r)
    return p


def clone(el, segs=None):
    c = copy.deepcopy(el)
    if segs is not None:
        set_par(c, segs)
    return c


def cell_par(tc):
    return tc.find(W + 'p')


def set_cell(tc, text, bold=None):
    p = cell_par(tc)
    # drop extra paragraphs in the cell
    for extra in tc.findall(W + 'p')[1:]:
        tc.remove(extra)
    first = p.find(W + 'r')
    if bold is None:
        bold = first is not None and first.find(W + 'rPr/' + W + 'b') is not None
    set_par(p, [(text, bold)])


def tcs(tr):
    return tr.findall(W + 'tc')


def set_valign_center(tbl):
    for tc in tbl.iter(W + 'tc'):
        tcPr = tc.find(W + 'tcPr')
        if tcPr is None:
            tcPr = OxmlElement('w:tcPr')
            tc.insert(0, tcPr)
        for v in tcPr.findall(W + 'vAlign'):
            tcPr.remove(v)
        v = OxmlElement('w:vAlign')
        v.set(qn('w:val'), 'center')
        tcPr.append(v)


def set_jc(tc, val):
    for p in tc.findall(W + 'p'):
        pPr = p.find(W + 'pPr')
        if pPr is None:
            pPr = OxmlElement('w:pPr')
            p.insert(0, pPr)
        for j in pPr.findall(W + 'jc'):
            pPr.remove(j)
        jc = OxmlElement('w:jc')
        jc.set(qn('w:val'), val)
        # jc goes after ind/spacing; appending at end of pPr is tolerated except before rPr
        rpr = pPr.find(W + 'rPr')
        if rpr is not None:
            rpr.addprevious(jc)
        else:
            pPr.append(jc)
        # cell paragraphs must not carry body indents
        for ind in pPr.findall(W + 'ind'):
            pPr.remove(ind)


def set_widths(tbl, widths):
    grid = tbl.find(W + 'tblGrid')
    cols = grid.findall(W + 'gridCol')
    for gc, w in zip(cols, widths):
        gc.set(qn('w:w'), str(w))
    tblPr = tbl.find(W + 'tblPr')
    tw = tblPr.find(W + 'tblW')
    if tw is not None:
        tw.set(qn('w:w'), str(sum(widths)))
        tw.set(qn('w:type'), 'dxa')
    lay = tblPr.find(W + 'tblLayout')
    if lay is None:
        lay = OxmlElement('w:tblLayout')
        tblPr.append(lay)
    lay.set(qn('w:type'), 'fixed')
    for tr in tbl.findall(W + 'tr'):
        col = 0
        for tc in tcs(tr):
            tcPr = tc.find(W + 'tcPr')
            span = 1
            if tcPr is not None and tcPr.find(W + 'gridSpan') is not None:
                span = int(tcPr.find(W + 'gridSpan').get(qn('w:val')))
            w = sum(widths[col:col + span])
            col += span
            if tcPr is None:
                tcPr = OxmlElement('w:tcPr')
                tc.insert(0, tcPr)
            tcW = tcPr.find(W + 'tcW')
            if tcW is None:
                tcW = OxmlElement('w:tcW')
                tcPr.insert(0, tcW)
            tcW.set(qn('w:w'), str(w))
            tcW.set(qn('w:type'), 'dxa')


def set_vmerge(tc, val):
    tcPr = tc.find(W + 'tcPr')
    for v in tcPr.findall(W + 'vMerge'):
        tcPr.remove(v)
    if val:
        vm = OxmlElement('w:vMerge')
        if val == 'restart':
            vm.set(qn('w:val'), 'restart')
        tcW = tcPr.find(W + 'tcW')
        (tcW.addnext(vm) if tcW is not None else tcPr.insert(0, vm))


def new_num(doc, proto_par):
    """Give a cloned decimal list its own w:num so it restarts at 1."""
    numPr = proto_par.find(W + 'pPr/' + W + 'numPr')
    old_id = numPr.find(W + 'numId').get(qn('w:val'))
    numbering = doc.part.numbering_part.element
    old = numbering.find(f'{W}num[@{W}numId="{old_id}"]')
    abs_id = old.find(W + 'abstractNumId').get(qn('w:val'))
    ids = [int(n.get(qn('w:numId'))) for n in numbering.findall(W + 'num')]
    nid = str(max(ids) + 1)
    num = OxmlElement('w:num')
    num.set(qn('w:numId'), nid)
    a = OxmlElement('w:abstractNumId'); a.set(qn('w:val'), abs_id); num.append(a)
    lo = OxmlElement('w:lvlOverride'); lo.set(qn('w:ilvl'), '0')
    so = OxmlElement('w:startOverride'); so.set(qn('w:val'), '1'); lo.append(so); num.append(lo)
    numbering.append(num)
    return nid


def with_num(par, nid):
    par.find(W + 'pPr/' + W + 'numPr/' + W + 'numId').set(qn('w:val'), nid)
    return par


def find_par(body, text, style_h=None, start=0):
    for i, el in enumerate(body):
        if i < start or el.tag != W + 'p':
            continue
        if txt(el).strip().startswith(text):
            return i
    raise KeyError(text)


# ── main ───────────────────────────────────────────────────────────────────────
def make_sow(cfg, template, out):
    shutil.copy(template, out)
    doc = Document(out)
    bodyel = doc.element.body
    body = list(bodyel)
    tables = list(doc.tables)

    # Prototypes (deep copies taken before anything is removed)
    def P(prefix, start=0):
        return copy.deepcopy(body[find_par(body, prefix, start=start)])

    i_po = find_par(body, "Project Overview")
    proto = {
        "h3_num":   P("5.1 Executive Summary"),
        "body720":  P("Current condition"),
        "intro":    P("The proposed connectivity approach"),
        "bullet":   P("Connecting the new data warehouse environment"),
        "empty720": copy.deepcopy(body[find_par(body, "Business value") + 2]),
        "party":    P("ICS Project Team"),
        "crit":     P("Dynamics 365 Data Integration"),
        "h2":       P("1. Technical Assumptions"),
        "h3_let":   P("a. AWS Account and Environment"),
        "assume":   P("PT. Adhi Cakra Utama Mulia shall appoint the required"),
        "a_bullet": P("Project owner or project manager"),
        "oos":      P("Any project design, implementation"),
        "arch_h3":  P("1. Data Source"),
        "arch_p":   P("The primary data source is Microsoft"),
        "arch_b":   P("Dataverse / Web API / OData"),
        "res_b":    P("The ICS Technical Team may be expanded"),
        "plain":    copy.deepcopy(body[find_par(body, "Additional Notes")]),
    }
    person_tbl = copy.deepcopy(tables[4]._tbl)     # ICS team table (has data rows)
    escal_tbl = copy.deepcopy(tables[5]._tbl)      # escalation contacts

    full, short, code = cfg["customer_full_name"], cfg["customer_short"], cfg["customer_code"]

    # ── 1. Cover ──────────────────────────────────────────────────────────────
    i = find_par(body, "Proof of Concept Data Warehouse")
    set_par(body[i], [(cfg["project_title"], False)])
    i = find_par(body, "Technical Proposal for")
    set_par(body[i], [("Technical Proposal for ", False), (full, True)])
    set_par(body[find_par(body, "Version ")], [(f"Version {cfg['version']}", False)])
    set_par(body[find_par(body, "Date ")], [(f"Date {cfg['sow_date_short']}", False)])

    # Customer logo on cover (first-page header)
    if cfg.get("logo_path"):
        lp = cfg["logo_path"]
        if not os.path.isabs(lp):
            lp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", lp)
        replace_cover_logo(doc, lp)

    # ── 2. Global customer-name replacement (runs) ────────────────────────────
    repl = {"full": full, "short": short, "code": code}
    for part_el in [doc.element] + [s.part.element for s in (doc.sections[0].header, doc.sections[0].first_page_header, doc.sections[0].footer)]:
        for t in part_el.iter(W + 't'):
            if t.text:
                for old, kind in OLD_NAMES:
                    if old in t.text:
                        t.text = t.text.replace(old, repl[kind])

    # ── 3. Document Control ───────────────────────────────────────────────────
    t0 = tables[0]._tbl.findall(W + 'tr')
    for tc, v in zip(tcs(t0[1]), [cfg["sow_date_long"], cfg["created_by"], cfg["version"], "Initial Proposal"]):
        set_cell(tc, v, bold=False)

    # ── 4. Introduction tables ────────────────────────────────────────────────
    t1 = tables[1]._tbl.findall(W + 'tr')
    set_cell(tcs(t1[0])[1],
             f"First Party {full} incorporated under the laws of the Republic of Indonesia, and having "
             f"its principal business place at {cfg['customer_address']} (hereinafter called \"Customer\").",
             bold=False)
    labels = {
        "statement of work no": cfg["sow_number"],
        "title": f"Statement of Work - {cfg['project_title']}",
        "first party": full,
        "project name": cfg["project_title"],
        "project location": cfg["project_location"],
        "engagement contact": f"{full} {cfg['customer_contact_name']} {cfg['customer_contact_email']}",
        "accounts payable": f"{cfg['customer_ap_name']} {cfg['customer_ap_email']}",
        "mailing address": cfg.get("customer_billing_address", ""),
        "phone number": cfg.get("customer_billing_phone", ""),
    }
    for tr in tables[2]._tbl.findall(W + 'tr'):
        c = tcs(tr)
        lab = txt(c[0]).strip().lower()
        for key, val in labels.items():
            if lab.startswith(key) or (key in lab and key not in ("title",)):
                if key == "title" and lab != "title":
                    continue
                set_cell(c[1], val, bold=False)
                break

    # ── 5. Project Overview 5.1-5.5 (rebuild) ─────────────────────────────────
    body = list(bodyel)
    s = find_par(body, "5.1 Executive Summary")
    e = find_par(body, "Scope of Work - High Level")
    anchor = body[e]
    for el in body[s:e]:
        bodyel.remove(el)

    def add(el):
        anchor.addprevious(el)
        return el

    add(clone(proto["h3_num"], [("5.1 Executive Summary", False)]))
    for item in cfg["exec_summary"]:
        if "bullet" in item:
            add(clone(proto["bullet"], [(item["bullet"], False)]))
        elif item["label"]:
            add(clone(proto["body720"], [(item["label"], True), (" : ", False), (item["text"], False)]))
        elif item["text"].endswith(":"):
            add(clone(proto["intro"], [(item["text"], False)]))
        else:
            add(clone(proto["body720"], [(item["text"], False)]))
    add(copy.deepcopy(proto["empty720"]))

    add(clone(proto["h3_num"], [("5.2 Project Sponsor (s)/ Stakeholder (s)/ Manage Service Team", False)]))

    def person_table(people, base):
        tbl = copy.deepcopy(base)
        rows = tbl.findall(W + 'tr')
        row_proto = copy.deepcopy(rows[1])
        for r in rows[1:]:
            tbl.remove(r)
        for pp in people:
            r = copy.deepcopy(row_proto)
            for tc, v in zip(tcs(r), [pp["name"], pp["title"], pp["email"]]):
                set_cell(tc, v, bold=False)
            tbl.append(r)
        return tbl

    def finish_person(tbl):
        set_widths(tbl, WIDTHS["person"])
        set_valign_center(tbl)
        for tc in tbl.iter(W + 'tc'):
            set_jc(tc, 'center')
        return tbl

    add(clone(proto["party"], [(f"{full}.", True)]))
    add(finish_person(person_table(cfg["customer_team"], person_tbl)))
    add(clone(proto["party"], [("ICS Project Team", True)]))
    add(finish_person(person_table(cfg["ics_team"], person_tbl)))
    add(copy.deepcopy(proto["empty720"]))
    add(clone(proto["party"], [("ICS Project Escalation Contacts", True)]))
    add(finish_person(copy.deepcopy(escal_tbl)))
    add(copy.deepcopy(proto["empty720"]))

    add(clone(proto["h3_num"], [("5.3 Project Success Criteria", False)]))
    add(clone(proto["intro"], [(cfg["success_intro"], False)]))
    nid = new_num(doc, proto["crit"])
    for c in cfg["success_criteria"]:
        add(with_num(clone(proto["crit"], [(c["title"], True, True), (c["text"], False)]), nid))
    add(copy.deepcopy(proto["empty720"]))

    add(clone(proto["h3_num"], [("5.4 Assumptions", False)]))
    add(clone(proto["body720"], [(cfg["assumptions_intro"], False)]))

    letters = "abcdefghijklmnopqrstuvwxyz"

    def assumption_block(items, start_letter=0):
        k = start_letter
        for a in items:
            add(clone(proto["h3_let"], [(f"{letters[k]}. {a['title']}", False)]))
            add(clone(proto["assume"], [(a["text"], False)]))
            for b in a.get("bullets", []):
                add(clone(proto["a_bullet"], [(b, False)]))
            k += 1
        return k

    add(clone(proto["h2"], [("1. Technical Assumptions", False)]))
    k = assumption_block(cfg["technical_assumptions"])
    if cfg.get("spec_table"):
        add(clone(proto["h3_let"], [(f"{letters[k]}. Technical Specifications", False)]))
        spec = copy.deepcopy(person_tbl)
        rows = spec.findall(W + 'tr')
        for tc, v in zip(tcs(rows[0]), ["No", "Attribute", "Description"]):
            set_cell(tc, v)
        row_proto = copy.deepcopy(rows[1])
        for r in rows[1:]:
            spec.remove(r)
        for n, row in enumerate(cfg["spec_table"], 1):
            r = copy.deepcopy(row_proto)
            for tc, v in zip(tcs(r), [str(n), row["attribute"], row["value"]]):
                set_cell(tc, v, bold=False)
            spec.append(r)
        set_widths(spec, WIDTHS["spec"])
        set_valign_center(spec)
        for tr in spec.findall(W + 'tr'):
            c = tcs(tr)
            set_jc(c[0], 'center')
            for x in c[1:]:
                set_jc(x, 'center' if tr is spec.findall(W + 'tr')[0] else 'left')
        add(spec)
        add(copy.deepcopy(proto["empty720"]))
    add(clone(proto["h2"], [("2. Project Assumptions", False)]))
    assumption_block(cfg["project_assumptions"])

    add(clone(proto["h3_num"], [("5.5 Out of Scope", False)]))
    add(clone(proto["body720"], [(cfg["out_of_scope_intro"], False)]))
    nid = new_num(doc, proto["oos"])
    for o in cfg["out_of_scope"]:
        add(with_num(clone(proto["oos"], [(o, False)]), nid))
    add(copy.deepcopy(proto["empty720"]))

    # ── 6. Scope of Work table ────────────────────────────────────────────────
    body = list(bodyel)
    i = find_par(body, "Scope of Work - High Level")
    set_par(body[i + 1], [(cfg["scope_intro"], False)])
    sc = doc.tables[[t._tbl for t in doc.tables].index(body[i + 2])]._tbl if body[i + 2].tag == W + 'tbl' else None
    rows = sc.findall(W + 'tr')
    row_proto = copy.deepcopy(rows[1])
    for r in rows[1:]:
        sc.remove(r)
    for ph in cfg["scope_phases"]:
        r = copy.deepcopy(row_proto)
        c = tcs(r)
        set_cell(c[0], ph["phase"], bold=True)
        set_cell(c[1], ph["activities"], bold=False)
        set_cell(c[2], ph["deliverables"], bold=False)
        sc.append(r)
    set_widths(sc, WIDTHS["scope"])
    set_valign_center(sc)

    # ── 7. Solution Architecture (text rebuilt, old topology image removed) ──
    body = list(bodyel)
    s = find_par(body, "Solution Architecture")
    e = find_par(body, "AWS Cost Estimated")
    anchor = body[e]
    for el in body[s + 1:e]:
        bodyel.remove(el)
    add(clone(proto["arch_p"], [("[Architecture diagram to be inserted here]", True)]))
    add(clone(proto["arch_p"], [(cfg["architecture_intro"], False)]))
    for n, comp in enumerate(cfg["architecture_components"], 1):
        add(clone(proto["arch_h3"], [(f"{n}. {comp['title']}", False)]))
        add(clone(proto["arch_p"], [(comp["text"], False)]))
        for b in comp.get("bullets", []):
            add(clone(proto["arch_b"], [(b, False)]))
    add(clone(proto["plain"], [("", False)]))

    # ── 8. AWS Cost table ─────────────────────────────────────────────────────
    body = list(bodyel)
    i = find_par(body, "AWS Cost Estimated")
    j = i + 1
    while body[j].tag != W + 'tbl':
        j += 1
    ct = body[j]
    rows = ct.findall(W + 'tr')
    data_proto, total_proto = copy.deepcopy(rows[2]), copy.deepcopy(rows[-1])
    for r in rows[1:]:
        ct.remove(r)
    for row in cfg["cost_rows"]:
        r = copy.deepcopy(total_proto if row["description"] == "Total" else data_proto)
        for tc, v in zip(tcs(r), [row["description"], row["service"], row["config"], row["monthly"], row["yearly"]]):
            set_cell(tc, v)
        ct.append(r)
    set_widths(ct, WIDTHS["cost"])
    set_valign_center(ct)
    k = find_par(body, "Link Calc", start=i)
    set_par(body[k], [(cfg["cost_link"], False)])

    # ── 9. Summary of Milestone & Deliverables ────────────────────────────────
    body = list(bodyel)
    i = find_par(body, "Summary of Milestone")
    mt = body[i + 1]
    rows = mt.findall(W + 'tr')
    phase_proto, task_proto, total_proto = copy.deepcopy(rows[2]), copy.deepcopy(rows[3]), copy.deepcopy(rows[-1])
    for r in rows[2:]:
        mt.remove(r)
    prev_week, prev_cell = None, None
    for task in cfg["milestone_tasks"]:
        if task.get("is_phase"):
            r = copy.deepcopy(phase_proto)
            c = tcs(r)
            set_cell(c[0], task["no"]); set_cell(c[1], task["name"])
            for x in c[2:]:
                set_cell(x, "")
            prev_week, prev_cell = None, None
        else:
            r = copy.deepcopy(task_proto)
            c = tcs(r)
            for tc, v in zip(c, [task["no"], task["name"], task["ics"], task["cust"], task["week"]]):
                set_cell(tc, v, bold=False)
            # merge equal consecutive weeks inside one phase
            if task["week"] == prev_week and prev_cell is not None:
                set_vmerge(prev_cell, 'restart') if prev_cell.find(W + 'tcPr/' + W + 'vMerge') is None else None
                set_vmerge(c[4], 'continue')
                set_cell(c[4], "", bold=False)
            else:
                prev_cell = c[4]
            prev_week = task["week"]
        mt.append(r)
    r = copy.deepcopy(total_proto)
    c = tcs(r)
    set_cell(c[-1], cfg["total_weeks"])
    mt.append(r)
    set_widths(mt, WIDTHS["milestone"])
    set_valign_center(mt)
    for tr in mt.findall(W + 'tr'):
        for n, tc in enumerate(tcs(tr)):
            if n != 1:
                set_jc(tc, 'center')
    # header row labels: customer column name
    hdr2 = tcs(mt.findall(W + 'tr')[1])
    set_cell(hdr2[3], code if len(code) <= 8 else "Customer")

    # ── 10. Other kept tables: vertical centring only ────────────────────────
    for t in doc.tables:
        set_valign_center(t._tbl)

    # ── 11. Acceptance: ICS signer + resources ────────────────────────────────
    for t in doc.tables:
        rows = t._tbl.findall(W + 'tr')
        if len(rows) == 4 and txt(rows[1]).startswith("Full Name") and "Wanda" in txt(rows[1]) or \
           (len(rows) == 4 and txt(rows[0]).startswith("Signature") and t._tbl.getprevious() is not None
                and "Innovation Cloud" in txt(t._tbl.getprevious())):
            set_cell(tcs(rows[1])[1], f": {cfg['ics_signer_name']}")
            set_cell(tcs(rows[2])[1], f": {cfg['ics_signer_title']}")
            set_cell(tcs(rows[3])[1], f": {cfg['sow_date_long']}")
    body = list(bodyel)
    i = find_par(body, "Resources")
    anchor = body[i + 1]
    lead = clone(proto["plain"], [("The following personnel from PT Innovation Cloud Services (ICS) will be "
                                   "assigned to support the successful execution of the project.", False)])
    anchor.addprevious(lead)
    for m in cfg["ics_team"]:
        anchor.addprevious(clone(proto["res_b"], [(f"{m['title']} - {m['name']}", False)]))
    anchor.addprevious(clone(proto["plain"], [("", False)]))
    set_par(anchor, [("Additional Notes", False)])

    fix_layout(doc, cfg)
    normalize_widths(doc)
    doc.save(out)
    return out


if __name__ == "__main__":
    # python3 generate_sow_v4.py config.json template.docx out.docx [--toc]
    # --toc renders through Google Docs (render_preview.py) and writes real TOC page numbers
    import subprocess
    cfg = json.load(open(sys.argv[1]))
    out = make_sow(cfg, sys.argv[2], sys.argv[3])
    if "--toc" in sys.argv:
        here = os.path.dirname(os.path.abspath(__file__))
        tmp = out + "_render"
        subprocess.run([sys.executable, os.path.join(here, "render_preview.py"), out, tmp, "1-1"], check=True)
        for title, old, new in update_toc_pages(out, os.path.join(tmp, "doc.pdf")):
            print(f"TOC {title[:55]!r}: {old} -> {new}")
    print(out)
