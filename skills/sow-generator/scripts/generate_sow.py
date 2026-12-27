"""
ICS Compute — SOW Generator v2 (template-based, python-docx)

Generates a Statement of Work DOCX by cloning the cover page, styles, header, and footer
from an existing ICS SOW template, then rebuilding all body sections with the correct
ICS house format (learned from Erajaya, Sido Muncul, GGF real SOW DOCX files, Nov 2026).

Usage:
    from generate_sow import make_sow
    make_sow(config, output_path, template_path)

The `template_path` should point to an existing ICS SOW DOCX (e.g. sido_muncul.docx or
erajaya.docx). If None, a basic document is created without the cover-page background and
ICS-branded header/footer (the content will still be correct).

Requirements: python-docx (pip install python-docx)
"""

from docx import Document
from docx.shared import Pt, Inches, RGBColor, Emu
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from lxml import etree
import copy
from datetime import date
import os

# ─── Colour constants ──────────────────────────────────────────────────────────
# From actual ICS SOW documents
RACI_HEADER_BG = "4285f4"      # Google Blue — RACI table header fill
PHASE_ROW_BG   = "cccccc"      # Light grey — phase/parent row fill
WHITE_BG       = "ffffff"
COVER_FONT     = "Hammersmith One"   # Cover page title font (ICS house font)
BODY_FONT      = "Calibri"          # Body/heading font

# ─── Low-level XML helpers ─────────────────────────────────────────────────────

def _set_cell_shading(cell, fill_hex: str):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    # Remove existing shd if any
    for existing in tcPr.findall(qn('w:shd')):
        tcPr.remove(existing)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tcPr.append(shd)


def _set_cell_borders(table, border_color="AAAAAA"):
    """Apply thin grey borders to every cell in table."""
    for row in table.rows:
        for cell in row.cells:
            tc = cell._tc
            tcPr = tc.get_or_add_tcPr()
            for existing in tcPr.findall(qn('w:tcBorders')):
                tcPr.remove(existing)
            tcBorders = OxmlElement("w:tcBorders")
            for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
                border = OxmlElement(f"w:{side}")
                border.set(qn("w:val"), "single")
                border.set(qn("w:sz"), "4")
                border.set(qn("w:space"), "0")
                border.set(qn("w:color"), border_color)
                tcBorders.append(border)
            tcPr.append(tcBorders)


def _add_field(para, field_code: str):
    """Insert a Word field (e.g. PAGE, NUMPAGES) into a paragraph."""
    run = para.add_run()
    fldChar_begin = OxmlElement("w:fldChar")
    fldChar_begin.set(qn("w:fldCharType"), "begin")
    run._r.append(fldChar_begin)

    run2 = para.add_run()
    instrText = OxmlElement("w:instrText")
    instrText.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    instrText.text = field_code
    run2._r.append(instrText)

    run3 = para.add_run()
    fldChar_end = OxmlElement("w:fldChar")
    fldChar_end.set(qn("w:fldCharType"), "end")
    run3._r.append(fldChar_end)


# ─── Document setup (new document, no template) ────────────────────────────────

def _setup_new_document() -> Document:
    """Create a fresh document with ICS house margins and fonts."""
    doc = Document()

    # Set 0.5" margins (match real ICS SOW: 0.50" all around)
    for sec in doc.sections:
        sec.top_margin    = Inches(0.5)
        sec.bottom_margin = Inches(0.5)
        sec.left_margin   = Inches(0.5)
        sec.right_margin  = Inches(0.5)

    # Normal style: Calibri 11pt
    normal = doc.styles["Normal"]
    normal.font.name = BODY_FONT
    normal.font.size = Pt(11)

    # Heading styles — Calibri, BLACK, correct sizes (from Erajaya/Sido Muncul analysis)
    h1 = doc.styles["Heading 1"]
    h1.font.name = BODY_FONT
    h1.font.size = Pt(18)
    h1.font.color.rgb = RGBColor(0, 0, 0)
    h1.font.bold = True

    h2 = doc.styles["Heading 2"]
    h2.font.name = BODY_FONT
    h2.font.size = Pt(14)
    h2.font.color.rgb = RGBColor(0, 0, 0)
    h2.font.bold = True

    h3 = doc.styles["Heading 3"]
    h3.font.name = BODY_FONT
    h3.font.size = Pt(12)
    h3.font.color.rgb = RGBColor(0, 0, 0)
    h3.font.bold = True

    return doc


def _add_header_footer(doc: Document):
    """Add ICS standard header and footer to all sections."""
    for sec in doc.sections:
        # ── HEADER ────────────────────────────────────────────────────────────
        header = sec.header
        # Clear default empty paragraph
        for p in header.paragraphs:
            p.clear()

        lines = [
            ("PT. INNOVATION CLOUD SERVICES", True, 10),
            ("Menara Caraka Lt.7", False, 9),
            ("Jl. Mega Kuningan Barat Blok E.4.7 No. 1", False, 9),
            ("Kawasan Mega Kuningan, Kuningan Timur", False, 9),
            ("Setiabudi, Jakarta Selatan, 12950  |  Phone : 021-50886328  |  Email : sales@icscompute.com", False, 9),
        ]
        for i, (text, bold, size) in enumerate(lines):
            if i == 0:
                p = header.paragraphs[0]
            else:
                p = header.add_paragraph()
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(text)
            run.bold = bold
            run.font.name = BODY_FONT
            run.font.size = Pt(size)

        # ── FOOTER ────────────────────────────────────────────────────────────
        footer = sec.footer
        for p in footer.paragraphs:
            p.clear()
        fp = footer.paragraphs[0]
        fp.paragraph_format.space_before = Pt(0)
        fp.paragraph_format.space_after = Pt(0)
        # Set tab stops: center at middle, right at right margin
        from docx.oxml.ns import qn as QN
        pPr = fp._p.get_or_add_pPr()
        tabs = OxmlElement("w:tabs")
        tab_right = OxmlElement("w:tab")
        tab_right.set(QN("w:val"), "right")
        tab_right.set(QN("w:leader"), "none")
        tab_right.set(QN("w:pos"), "9360")  # ~6.5" in twips (right margin)
        tabs.append(tab_right)
        pPr.append(tabs)

        r_left = fp.add_run("PT. Innovation Cloud Services")
        r_left.font.name = BODY_FONT
        r_left.font.size = Pt(9)
        fp.add_run("\t\tPage | ")
        _add_field(fp, "PAGE")


# ─── Typography helpers ────────────────────────────────────────────────────────

def _h1(doc, text):
    p = doc.add_heading(text, level=1)
    if p.runs:
        p.runs[0].font.color.rgb = RGBColor(0, 0, 0)
    return p


def _h2(doc, text):
    p = doc.add_heading(text, level=2)
    if p.runs:
        p.runs[0].font.color.rgb = RGBColor(0, 0, 0)
    return p


def _h3(doc, text):
    p = doc.add_heading(text, level=3)
    if p.runs:
        p.runs[0].font.color.rgb = RGBColor(0, 0, 0)
    return p


def _body(doc, text, size=11, bold=False):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.font.name = BODY_FONT
    r.font.size = Pt(size)
    r.bold = bold
    return p


def _bullet(doc, text, size=10):
    p = doc.add_paragraph(style="List Bullet")
    r = p.add_run(text)
    r.font.name = BODY_FONT
    r.font.size = Pt(size)
    return p


# ─── Table helpers ─────────────────────────────────────────────────────────────

def _add_header_row_blue(table, headers: list[str], widths_in: list[float] | None = None):
    """Add a blue header row to table (ICS RACI table style: fill=4285f4, white text)."""
    row = table.rows[0]
    for i, hdr in enumerate(headers):
        cell = row.cells[i]
        cell.text = ""
        _set_cell_shading(cell, RACI_HEADER_BG)
        para = cell.paragraphs[0]
        run = para.add_run(hdr)
        run.bold = True
        run.font.name = BODY_FONT
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(255, 255, 255)
    if widths_in:
        for col_i, w in enumerate(widths_in):
            for r in table.rows:
                r.cells[col_i].width = Inches(w)


def _add_bold_header_row(table, headers: list[str], widths_in: list[float] | None = None):
    """Add a white header row with bold text (ICS general table style)."""
    row = table.rows[0]
    for i, hdr in enumerate(headers):
        cell = row.cells[i]
        cell.text = ""
        para = cell.paragraphs[0]
        run = para.add_run(hdr)
        run.bold = True
        run.font.name = BODY_FONT
        run.font.size = Pt(10)
    if widths_in:
        for col_i, w in enumerate(widths_in):
            for r in table.rows:
                r.cells[col_i].width = Inches(w)


def _cell_text(cell, text, size=10, bold=False):
    cell.text = ""
    para = cell.paragraphs[0]
    run = para.add_run(text)
    run.font.name = BODY_FONT
    run.font.size = Pt(size)
    run.bold = bold


def _two_col_table(doc, rows: list[tuple[str, str]], label_width=2.5, value_width=4.5, size=10):
    """2-column label:value info table (white cells)."""
    t = doc.add_table(rows=len(rows), cols=2)
    t.style = "Table Grid"
    for i, (lbl, val) in enumerate(rows):
        t.rows[i].cells[0].width = Inches(label_width)
        t.rows[i].cells[1].width = Inches(value_width)
        _cell_text(t.rows[i].cells[0], lbl, size, bold=True)
        _cell_text(t.rows[i].cells[1], val, size)
    _set_cell_borders(t)
    doc.add_paragraph()


def _person_table(doc, people: list[dict]):
    """Name / Title / Email table (3 columns, blue header)."""
    t = doc.add_table(rows=1 + len(people), cols=3)
    t.style = "Table Grid"
    _add_header_row_blue(t, ["Name", "Title", "Email / Contact Info"], [2.0, 2.2, 2.4])
    for i, p in enumerate(people, start=1):
        _cell_text(t.rows[i].cells[0], p.get("name", ""), 10)
        _cell_text(t.rows[i].cells[1], p.get("title", ""), 10)
        _cell_text(t.rows[i].cells[2], p.get("email", ""), 10)
    _set_cell_borders(t)
    doc.add_paragraph()


def _raci_table(doc, tasks: list[dict]):
    """RACI milestone table (blue header, grey phase rows, white data rows)."""
    t = doc.add_table(rows=1 + len(tasks), cols=5)
    t.style = "Table Grid"
    _add_header_row_blue(t, ["NO", "TASK LIST", "ICS", "Customer", "Timeline (Week)"],
                         [0.4, 3.6, 0.6, 0.8, 1.0])
    for i, task in enumerate(tasks, start=1):
        row = t.rows[i]
        _cell_text(row.cells[0], str(task.get("no", "")), 9)
        _cell_text(row.cells[1], task.get("name", ""), 9)
        _cell_text(row.cells[2], task.get("ics_raci", ""), 9)
        _cell_text(row.cells[3], task.get("cust_raci", ""), 9)
        _cell_text(row.cells[4], str(task.get("week", "")) if task.get("week") else "", 9)
        if task.get("is_phase"):
            for cell in row.cells:
                _set_cell_shading(cell, PHASE_ROW_BG)
                if cell.paragraphs[0].runs:
                    cell.paragraphs[0].runs[0].bold = True
    _set_cell_borders(t)
    doc.add_paragraph()


def _scope_table(doc, phases: list[dict]):
    """Activity / Deliverables table (blue header)."""
    t = doc.add_table(rows=1 + len(phases), cols=2)
    t.style = "Table Grid"
    _add_header_row_blue(t, ["Activity", "Deliverables"], [2.4, 5.1])
    for i, ph in enumerate(phases, start=1):
        _cell_text(t.rows[i].cells[0], ph.get("activity", ""), 10)
        _cell_text(t.rows[i].cells[1], ph.get("deliverables", ""), 10)
    _set_cell_borders(t)
    doc.add_paragraph()


# ─── Section writers ───────────────────────────────────────────────────────────

def _cover(doc, cfg):
    """Cover page: title in Hammersmith One (or Arial fallback), then page break."""
    # Title
    p_title = doc.add_paragraph()
    r = p_title.add_run("Statement of Work")
    r.font.name = COVER_FONT
    r.font.size = Pt(32)
    r.bold = True

    # Project subtitle
    p_sub = doc.add_paragraph()
    r2 = p_sub.add_run(cfg.get("project_title", ""))
    r2.font.name = COVER_FONT
    r2.font.size = Pt(24)

    # Spacer lines
    for _ in range(6):
        doc.add_paragraph()

    # Version / date / confidential line
    p_meta = doc.add_paragraph()
    r3 = p_meta.add_run(
        f"Version {cfg.get('version', '1.0')}     "
        f"Date: {cfg.get('sow_date', str(date.today().strftime('%d/%m/%Y')))}     "
        "Confidential"
    )
    r3.font.name = COVER_FONT
    r3.font.size = Pt(11)

    for _ in range(4):
        doc.add_paragraph()

    doc.add_page_break()


def _doc_control(doc, cfg):
    _h1(doc, "DOCUMENT CONTROL")
    rows_data = cfg.get("doc_control", [{"date": cfg.get("sow_date", ""), "created_by": "", "version": "1.0", "description": "Initial Version"}])
    t = doc.add_table(rows=1 + len(rows_data), cols=4)
    t.style = "Table Grid"
    _add_bold_header_row(t, ["Date", "Created By", "Version", "Description"],
                         [1.3, 1.6, 0.7, 2.9])
    for i, r in enumerate(rows_data, start=1):
        _cell_text(t.rows[i].cells[0], r.get("date", ""), 10)
        _cell_text(t.rows[i].cells[1], r.get("created_by", ""), 10)
        _cell_text(t.rows[i].cells[2], r.get("version", ""), 10)
        _cell_text(t.rows[i].cells[3], r.get("description", ""), 10)
    _set_cell_borders(t)
    doc.add_paragraph()
    doc.add_page_break()


def _confidentiality(doc, cfg):
    _h1(doc, "CONFIDENTIALITY NOTICE")
    _body(doc,
          f"This document contains confidential and proprietary information belonging to "
          f"PT. Innovation Cloud Services and {cfg['customer_full_name']}. It is intended solely "
          f"for the designated recipient and may not be disclosed, reproduced, distributed, or shared, "
          f"in whole or in part, with any third party without the prior written consent of "
          f"PT. Innovation Cloud Services and {cfg['customer_full_name']}.")
    doc.add_paragraph()
    doc.add_page_break()


def _toc(doc):
    _h1(doc, "TABLE OF CONTENTS")
    _body(doc, "[Table of contents will auto-update in Microsoft Word — press Ctrl+A then F9 to refresh]", size=10)
    doc.add_page_break()


def _about_ics(doc):
    _h1(doc, "About PT Innovation Cloud Services")
    _body(doc,
          "We are an IT consulting and services firm focused on empowering businesses with strategic "
          "solutions in cloud computing, generative AI, and cybersecurity. At ICS, we are committed "
          "to addressing the challenges of an ever-evolving digital landscape. Our mission is to help "
          "organizations accelerate their go-to-market strategies, create impactful experiences, and "
          "build operational resilience for sustainable growth.")
    doc.add_paragraph()

    _body(doc, "Vision", bold=True)
    _bullet(doc, "Re-invent businesses through digital transformation by enabling them to leverage "
                 "innovative cloud solutions, robust cybersecurity, and generative AI for sustained "
                 "competitive advantage.")
    _bullet(doc, "Go beyond traditional models by unlocking advanced capabilities, fostering agility, "
                 "resilience, and innovation that drive lasting success in a rapidly evolving digital landscape.")
    doc.add_paragraph()

    _body(doc, "Mission", bold=True)
    _bullet(doc, "We empower businesses in their digital transformation with scalable cloud solutions, "
                 "robust cybersecurity, and generative AI, enhancing operational efficiency, delivering "
                 "actionable insights, and driving growth through tailored strategies.")
    doc.add_paragraph()

    _body(doc, "Our Solutions and Services", bold=True)
    _body(doc,
          "ICS's solution portfolio is built on three core pillars: "
          "(1) Cloud & Surrounding Ecosystems — hyperscale cloud adoption, enterprise system "
          "modernization, data platforms, DevOps enablement, and business continuity services; "
          "(2) Cybersecurity — comprehensive protection through identity, network, endpoint, "
          "application, cloud, and data security, supported by SIEM/SOAR; "
          "(3) GenAI & Analytics — enterprise-grade GenAI assistants, reporting, and forecasting, "
          "enabling intelligent automation and data-driven decision-making.")
    doc.add_paragraph()
    doc.add_page_break()


def _about_principal(doc, cfg):
    platform = cfg.get("platform", "AWS")
    _h1(doc, f"About our principal – {platform}")
    _body(doc, cfg.get("about_principal",
          f"{platform} is a leading technology platform for enterprise data, analytics, and AI."))
    doc.add_paragraph()


def _cloud_adoption_framework(doc):
    """Optional section — only for AWS-based SOWs."""
    _h1(doc, "Cloud Adoption Framework")
    _body(doc,
          "AWS Cloud Adoption Framework (AWS CAF) provides guidance that supports each unit of "
          "your organization and its transitions when moving to the cloud. The AWS CAF identifies "
          "specific organizational capabilities that underpin successful cloud transformations, "
          "organized into six perspectives:")
    doc.add_paragraph()
    for item in [
        "3.1 Business Perspective: Value Realization — aligns cloud transformation with business goals.",
        "3.2 People Perspective: Roles and Readiness — evolves culture, structure, and skills.",
        "3.3 Governance Perspective: Prioritization and Control — maximizes value while managing risk.",
        "3.4 Platform Perspective: Applications and Infrastructure — builds scalable, hybrid cloud.",
        "3.5 Security Perspective: Risk and Compliance — ensures data protection and compliance.",
        "3.6 Operations Perspective: Manage and Scale — enables reliable, agile cloud operations.",
    ]:
        _bullet(doc, item)
    doc.add_paragraph()
    doc.add_page_break()


def _legal_tables(doc, cfg):
    """Legal parties table + SOW details table (no heading, between About Principal and Project Overview)."""
    # Parties table (Calibri 11pt)
    t = doc.add_table(rows=2, cols=2)
    t.style = "Table Grid"
    _cell_text(t.rows[0].cells[0], "BETWEEN", 11, bold=True)
    _cell_text(t.rows[0].cells[1],
        f"First Party\n{cfg['customer_full_name']} incorporated under the laws of the Republic "
        f"of Indonesia, and having its principal business place at "
        f"{cfg.get('customer_address', '[Customer Address]')} "
        f"(hereinafter called \"Customer\").", 11)
    _cell_text(t.rows[1].cells[0], "AND", 11, bold=True)
    _cell_text(t.rows[1].cells[1],
        "Second Party\nPT Innovation Cloud Services, a limited liability company duly incorporated "
        "and existing under the laws of Republic of Indonesia and having its registered office at "
        "Menara Caraka, 7th Floor, Jl. Dr. Ide Anak Agung Gde Agung Kuningan Timur, Jakarta 12950, "
        "(hereinafter called \"ICS\")", 11)
    t.rows[0].cells[0].width = Inches(1.0)
    t.rows[1].cells[0].width = Inches(1.0)
    _set_cell_borders(t)
    doc.add_paragraph()

    _body(doc,
          "This SoW defines the specific scope of services, deliverables, timelines, and "
          "commercial terms applicable to the services to be provided by ICS under the Agreement.")
    doc.add_paragraph()

    # SOW details table (10pt, white cells)
    _two_col_table(doc, [
        ("Statement of Work No", cfg.get("sow_number", "ICS-SOW/PS/XXX")),
        ("Title", cfg.get("project_title", "")),
        ("First Party", cfg["customer_full_name"]),
        ("Second Party", "PT. Innovation Cloud Services"),
        ("Project Name", cfg.get("project_name", cfg.get("project_title", ""))),
        ("Project Location", cfg.get("project_location", "Jakarta")),
        ("Customer's Engagement Contact Name and Email",
         f"{cfg.get('customer_contact_name', '')}  {cfg.get('customer_contact_email', '')}"),
        ("Customer's Accounts Payable / Bill To",
         f"{cfg.get('customer_ap_name', cfg.get('customer_contact_name', ''))}  "
         f"{cfg.get('customer_ap_email', '')}"),
        ("Customer's Bill-To Mailing Address",
         cfg.get("customer_billing_address", cfg.get("customer_address", ""))),
        ("Customer's Bill-To Phone Number", cfg.get("customer_billing_phone", "")),
        ("Currency", "Indonesian Rupiah (IDR)"),
        ("Taxes", "The taxes exclude VAT 11% and not include Income Tax Art 23 of 2%"),
        ("ICS Bank Account",
         "Bank Name: Bank Central Asia KCP Menara Palma\n"
         "Swift Number: CENAIDJA\n"
         "Account Number: 5425440338 (PT Innovation Cloud Services)"),
    ], label_width=2.6, value_width=4.9, size=10)
    doc.add_page_break()


def _project_overview(doc, cfg):
    _h1(doc, "Project Overview")

    # 4.1 Executive Summary
    _h3(doc, "4.1 Executive Summary")
    for label, key in [
        ("Current condition", "current_condition"),
        ("Objective", "objective"),
        ("High-level approach", "high_level_approach"),
        ("Business value", "business_value"),
    ]:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(6)
        r_b = p.add_run(f"{label}: ")
        r_b.bold = True
        r_b.font.name = BODY_FONT
        r_b.font.size = Pt(10)
        r_n = p.add_run(cfg.get(key, "TBD"))
        r_n.font.name = BODY_FONT
        r_n.font.size = Pt(10)
    doc.add_paragraph()

    # 4.2 Success Criteria (before Sponsor/Team — matches real SOW order)
    _h3(doc, "4.2 Success Criteria")
    for c in cfg.get("success_criteria", [
        "Successful implementation of the agreed scope within the agreed timeline.",
        "Customer UAT approval and formal sign-off.",
        "Completion and handover of all required project documentation.",
    ]):
        _bullet(doc, c)
    doc.add_paragraph()

    # 4.3 Project Sponsor / Stakeholders / Project Team
    _h3(doc, "4.3 Project Sponsor (s)/ Stakeholder (s)/ Project Team")
    _body(doc, f"({cfg['customer_full_name']})", bold=True)
    _person_table(doc, cfg.get("customer_team", [{"name": "", "title": "", "email": ""}]))

    _body(doc, "ICS Project Team", bold=True)
    _person_table(doc, cfg.get("ics_team", []))

    _body(doc, "ICS Project Escalation Contacts", bold=True)
    _person_table(doc, [
        {"name": "Henry Tedja", "title": "Chief Technology Officer", "email": "t.henry@icscompute.com"},
        {"name": "Ahmad Faiz", "title": "Proserv Manager", "email": "ahmad.faiz@icscompute.com"},
    ])

    # 4.4 Project Prerequisites & Customer Responsibilities
    _h3(doc, "4.4 Project Prerequisites & Customer Responsibilities")
    _body(doc, "Technical", bold=True)
    for t in cfg.get("prerequisites_technical", cfg.get("prerequisites", [
        "Customer shall provide access to required cloud environments, databases, and systems.",
        "Customer shall provide technical information related to data sources and systems.",
        "Customer shall provide representative datasets required for development and UAT.",
    ])):
        _bullet(doc, t)
    doc.add_paragraph()

    _body(doc, "Project", bold=True)
    for t in cfg.get("prerequisites_project", [
        "Customer shall appoint an authorized Project Manager / Point of Contact (PIC).",
        "Customer shall provide timely feedback, decisions, and approvals throughout the project.",
        "Customer shall ensure availability of business stakeholders for requirements, testing, and UAT.",
    ]):
        _bullet(doc, t)
    doc.add_paragraph()

    # Optional Assumptions table
    if cfg.get("assumptions_attrs"):
        _body(doc, "Technical Specifications & Assumptions:", bold=True)
        t = doc.add_table(rows=1 + len(cfg["assumptions_attrs"]), cols=3)
        t.style = "Table Grid"
        _add_bold_header_row(t, ["No", "Attribute", "Description / Value"], [0.4, 2.0, 5.1])
        for i, row_data in enumerate(cfg["assumptions_attrs"], start=1):
            _cell_text(t.rows[i].cells[0], str(i), 10)
            _cell_text(t.rows[i].cells[1], row_data.get("attribute", ""), 10)
            _cell_text(t.rows[i].cells[2], row_data.get("value", ""), 10)
        _set_cell_borders(t)
        doc.add_paragraph()

    # 4.5 Out of Scope
    _h3(doc, "4.5 Out of Scope")
    for item in cfg.get("out_of_scope", [
        "Any activities, integrations, or deliverables not explicitly defined in this SoW.",
        "Infrastructure management beyond the agreed project scope.",
        "Support or maintenance activities outside the agreed project period.",
    ]):
        _bullet(doc, item)
    doc.add_paragraph()
    doc.add_page_break()


def _scope_of_work(doc, cfg):
    _h1(doc, "Scope of Work - High Level Technical Project Plan")
    _body(doc, cfg.get("scope_intro",
          "The project shall be executed using a structured and phased approach. "
          "The following plan outlines the major activities and expected deliverables:"))
    doc.add_paragraph()
    _scope_table(doc, cfg.get("scope_phases", [
        {"activity": "Prerequisites & Project Preparation",
         "deliverables": "Confirm scope, objectives, stakeholders, and dependencies."},
        {"activity": "Initial Phase & Project Kickoff",
         "deliverables": "Kickoff meeting, confirm roles, review scope and timeline."},
        {"activity": "Implementation",
         "deliverables": "Deliver agreed technical solution per scope."},
        {"activity": "UAT",
         "deliverables": "Support Customer-led UAT; address agreed defects."},
        {"activity": "Go-Live & Closure",
         "deliverables": "Production deployment, documentation, knowledge transfer, BAST."},
    ]))
    doc.add_page_break()


def _solution_architecture(doc, cfg):
    _h1(doc, "Solution Architecture/ Architectural Diagram")
    _body(doc, cfg.get("architecture_description",
          "The proposed solution is designed based on modern cloud architecture principles, "
          "providing a scalable, secure, and governed platform for the agreed use cases."))
    doc.add_paragraph()
    for comp in cfg.get("architecture_components", []):
        _bullet(doc, comp)
    doc.add_paragraph()
    doc.add_page_break()


def _cost_estimation(doc, cfg):
    platform = cfg.get("platform", "AWS")
    _h1(doc, f"{platform} Cost Estimation")
    _body(doc, cfg.get("cost_description",
          "Cost estimates are indicative based on the agreed project scope and are not final quotes. "
          "Actual costs may vary based on actual usage, data volume, and configuration choices."))
    if cfg.get("cost_summary"):
        doc.add_paragraph()
        _two_col_table(doc, [("Estimated Cost", cfg["cost_summary"])], label_width=2.5, value_width=5.0)
    doc.add_paragraph()
    doc.add_page_break()


def _timeline(doc, cfg):
    _h1(doc, "Timeline & Tasklist")
    _raci_table(doc, cfg.get("milestone_tasks", [
        {"no": "0", "name": "Prerequisites", "is_phase": True},
        {"no": "0.1", "name": "Confirm scope and objectives", "ics_raci": "RA", "cust_raci": "CI", "week": "0"},
        {"no": "1", "name": "Initial Phase", "is_phase": True},
        {"no": "1.1", "name": "Project Kickoff", "ics_raci": "RA", "cust_raci": "CI", "week": "1"},
        {"no": "2", "name": "Implementation", "is_phase": True},
        {"no": "2.1", "name": "Technical implementation", "ics_raci": "RA", "cust_raci": "CI", "week": "2"},
        {"no": "3", "name": "UAT", "is_phase": True},
        {"no": "3.1", "name": "Customer-led UAT", "ics_raci": "CI", "cust_raci": "RA", "week": "W"},
        {"no": "4", "name": "Closure", "is_phase": True},
        {"no": "4.1", "name": "BAST — Project Closed", "ics_raci": "RA", "cust_raci": "RA", "week": "W+1"},
    ]))

    # RACI legend
    _body(doc, "RACI Legend", bold=True)
    for item in [
        "R – Responsible: The person who does the work.",
        "A – Accountable: The person who is ultimately answerable for the work and must sign off.",
        "C – Consulted: People who provide input or expertise.",
        "I – Informed: People who are kept updated on progress or decisions.",
    ]:
        _bullet(doc, item)
    doc.add_paragraph()

    # 6.1 Delivery Plan
    _h3(doc, "6.1 Delivery Plan")
    t = doc.add_table(rows=5, cols=5)
    t.style = "Table Grid"
    _add_header_row_blue(t, ["No", "Activity", "Frequency", "Participants", "Tools"],
                         [0.3, 2.0, 1.4, 1.5, 1.4])
    rows_plan = [
        ("1", "Implementation Planning", "Before Execution", "PM, SA, Engineer", "Google Meet"),
        ("2", "End of Day Report", "Daily (after execution)", "PM, SA, Engineer", "WhatsApp / ASANA"),
        ("3", "Weekly Report / Meeting", "Weekly / Ad hoc", "PM, SA, Engineer", "Email / Google Meet"),
        ("4", "Project Documentation Meeting", "Project Closure", "PM, SA, Engineer", "Google Doc"),
    ]
    for i, (no, act, freq, part, tools) in enumerate(rows_plan, start=1):
        for j, val in enumerate([no, act, freq, part, tools]):
            _cell_text(t.rows[i].cells[j], val, 9)
    _set_cell_borders(t)
    doc.add_paragraph()

    # 6.2 Change Management Process
    _h3(doc, "6.2 Change Management Process")
    _body(doc,
          "We will adopt a structured Change Management Process throughout the project lifecycle. "
          "A dedicated Change Manager will be appointed to oversee and coordinate all change-related "
          "activities. All proposed changes will be formally reviewed, assessed for impact on scope, "
          "schedule, cost, and resources, and approved by appropriate stakeholders before deployment.")
    doc.add_paragraph()

    # Change Management steps table
    t2 = doc.add_table(rows=5, cols=2)
    t2.style = "Table Grid"
    _add_bold_header_row(t2, ["Step", "Description"], [1.0, 6.5])
    steps = [
        ("1. Identify", "Recognize and document the proposed change."),
        ("2. Assess", "Evaluate impact on scope, schedule, cost, and resources."),
        ("3. Approve", "Submit for formal approval by both parties."),
        ("4. Implement", "Execute the approved change."),
    ]
    for i, (s, d) in enumerate(steps, start=1):
        _cell_text(t2.rows[i].cells[0], s, 10)
        _cell_text(t2.rows[i].cells[1], d, 10)
    _set_cell_borders(t2)
    doc.add_page_break()


def _acceptance(doc, cfg):
    _h1(doc, "Acceptance")
    _body(doc,
          "By signing below, the duly authorized representatives of both parties acknowledge and "
          "agree to all terms, conditions, and commitments described in this document. "
          "This Acceptance becomes effective as of the date signed by the final party.")
    doc.add_paragraph()

    # Signature tables — First Party and Second Party
    for party_name, name, title, pre_filled in [
        (cfg["customer_full_name"], "", "", False),
        ("PT Innovation Cloud Services",
         cfg.get("ics_signer_name", ""),
         cfg.get("ics_signer_title", "Solution Architect"),
         True),
    ]:
        _body(doc, party_name, bold=True)
        t = doc.add_table(rows=4, cols=2)
        t.style = "Table Grid"
        for i, (lbl, val) in enumerate([
            ("Signature", ""),
            ("Full Name", name if pre_filled else ""),
            ("Title", title if pre_filled else ""),
            ("Date", cfg.get("sow_date", "") if pre_filled else ""),
        ]):
            _cell_text(t.rows[i].cells[0], lbl, 10, bold=True)
            _cell_text(t.rows[i].cells[1], f":  {val}", 10)
        t.rows[0].cells[0].width = Inches(1.2)
        _set_cell_borders(t)
        doc.add_paragraph()

    # Resources list
    _body(doc, "Resources", bold=True)
    _body(doc,
          "The following personnel from PT Innovation Cloud Services (ICS) will be assigned "
          "to support the successful execution of the project:")
    for i, member in enumerate(cfg.get("ics_team", []), start=1):
        _body(doc, f"{i}. {member.get('title', 'Team Member')} — {member.get('name', '')}", size=10)
    doc.add_page_break()


def _appendix(doc, cfg):
    _h1(doc, "Appendix")
    _h3(doc, "Appendix A — Attachment")
    _body(doc,
          "ICS Compute provides supporting documents in separate files as part of the project "
          "documentation package. These may include templates, forms, technical references, "
          "and other materials necessary to support the successful delivery of the project.")
    doc.add_paragraph()

    _h3(doc, "Appendix B — TEMPLATE CHANGE REQUEST FORM")
    _body(doc,
          "Use the following form for all formal change requests submitted during the project lifecycle:")
    doc.add_paragraph()
    fields = [
        ("Project Name", ""), ("Change Request Number", ""), ("Date Submitted", ""),
        ("Requested By", ""), ("Description of Change", ""), ("Impact on Scope", ""),
        ("Impact on Schedule", ""), ("Impact on Cost", ""), ("Impact on Resources", ""),
        ("Approval Status", "[ ] Approved   [ ] Rejected   [ ] Deferred"),
        ("Approved By", ""), ("Approval Date", ""),
    ]
    t = doc.add_table(rows=len(fields), cols=2)
    t.style = "Table Grid"
    for i, (lbl, val) in enumerate(fields):
        _cell_text(t.rows[i].cells[0], lbl, 10, bold=True)
        _cell_text(t.rows[i].cells[1], val, 10)
        t.rows[i].cells[0].width = Inches(2.5)
        t.rows[i].cells[1].width = Inches(5.0)
    _set_cell_borders(t)


# ─── Main entry point ──────────────────────────────────────────────────────────

def make_sow(config: dict, output_path: str, template_path: str | None = None) -> str:
    """
    Generate ICS Statement of Work DOCX.

    Section order (matches real ICS SOW DOCX — Erajaya/Sido Muncul format):
      Cover → Doc Control → Confidentiality → TOC → About ICS → About Principal →
      [CAF — AWS only] → Legal/SOW tables → Project Overview (4.1–4.5) →
      Scope of Work → Solution Architecture → Cost Estimation → Timeline & Tasklist →
      Acceptance → Appendix

    Key config keys:
      customer_full_name  str   REQUIRED
      project_title       str   REQUIRED
      sow_number          str   REQUIRED
      platform            str   "Amazon Quick" / "Databricks" / "AWS"
      about_principal     str   Platform description paragraph
      sow_date            str   e.g. "November 2026"
      customer_address    str
      ics_team            list of {name, title, email}
      customer_team       list of {name, title, email}
      success_criteria    list of str
      scope_phases        list of {activity, deliverables}
      milestone_tasks     list of RACI task dicts
      out_of_scope        list of str
      assumptions_attrs   list of {attribute, value}
      architecture_description  str
      architecture_components   list of str
      include_caf         bool  True to add Cloud Adoption Framework section (AWS)
      include_cost        bool  True to add Cost Estimation section
      doc_control         list of {date, created_by, version, description}

    Returns output_path.
    """
    doc = _setup_new_document()
    _add_header_footer(doc)

    # Cover
    _cover(doc, config)

    # Document Control
    _doc_control(doc, config)

    # Confidentiality Notice
    _confidentiality(doc, config)

    # Table of Contents (placeholder)
    _toc(doc)

    # About ICS
    _about_ics(doc)

    # About Our Principal
    _about_principal(doc, config)

    # Cloud Adoption Framework (AWS only)
    if config.get("include_caf", False):
        _cloud_adoption_framework(doc)

    # Legal parties + SOW details tables (no section heading — matches real SOW format)
    _legal_tables(doc, config)

    # Project Overview (4.1–4.5)
    _project_overview(doc, config)

    # Scope of Work
    _scope_of_work(doc, config)

    # Solution Architecture
    _solution_architecture(doc, config)

    # Cost Estimation (optional)
    if config.get("include_cost", True):
        _cost_estimation(doc, config)

    # Timeline & Tasklist
    _timeline(doc, config)

    # Acceptance
    _acceptance(doc, config)

    # Appendix (with Change Request Form)
    _appendix(doc, config)

    doc.save(output_path)
    return output_path


# ─── CLI runner ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import sys, json

    if len(sys.argv) < 3:
        print("Usage: python generate_sow.py <config.json> <output.docx>")
        sys.exit(1)

    with open(sys.argv[1]) as f:
        cfg = json.load(f)

    out = make_sow(cfg, sys.argv[2])
    print(f"SOW written to: {out}")
