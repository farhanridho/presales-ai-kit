"""
ICS Compute — SOW Generator v3 (template-clone approach)

Clones an existing ICS SOW DOCX (preserving all images, logos, header/footer,
and boilerplate pages), then surgically replaces text content with the new project data.

Approach:
  1. Copy the template DOCX (Sido Muncul for AWS; Erajaya for Databricks)
  2. Update cover page title/subtitle text
  3. Update Document Control table data row
  4. Update Confidentiality Notice customer name
  5. Update legal parties table and SOW details table
  6. Update About Principal heading name
  7. Remove everything from "Project Overview" heading onwards (body elements only)
  8. Append new project-specific sections

Result: an ICS-branded DOCX with all logos/images/header/footer from the template,
and all project-specific content from the config dict.

Usage:
    from generate_sow_v3 import make_sow
    make_sow(config, output_path, template_path)

Requirements: python-docx (pip install python-docx)
"""

import shutil, os, copy
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.enum.text import WD_ALIGN_PARAGRAPH
from datetime import date


# ─── Colour constants (from real ICS SOW DOCX analysis) ───────────────────────
RACI_HEADER_BG = "4285f4"   # Blue  — RACI/timeline table headers
PHASE_ROW_BG   = "cccccc"   # Grey  — phase/parent rows
BODY_FONT      = "Calibri"
COVER_FONT     = "Hammersmith One"


# ─── Low-level XML helpers ─────────────────────────────────────────────────────

def _set_cell_shading(cell, fill_hex: str):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    for existing in tcPr.findall(qn('w:shd')):
        tcPr.remove(existing)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tcPr.append(shd)


def _set_cell_borders(table, color="AAAAAA"):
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
                border.set(qn("w:color"), color)
                tcBorders.append(border)
            tcPr.append(tcBorders)


def _add_field(para, field_code: str):
    """Insert a Word field (PAGE, NUMPAGES) into a paragraph."""
    run = para.add_run()
    fc_begin = OxmlElement("w:fldChar")
    fc_begin.set(qn("w:fldCharType"), "begin")
    run._r.append(fc_begin)
    run2 = para.add_run()
    instr = OxmlElement("w:instrText")
    instr.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    instr.text = field_code
    run2._r.append(instr)
    run3 = para.add_run()
    fc_end = OxmlElement("w:fldChar")
    fc_end.set(qn("w:fldCharType"), "end")
    run3._r.append(fc_end)


# ─── Text replacement helpers ──────────────────────────────────────────────────

def _para_set_text(para, new_text, font_name=None, font_size_pt=None, bold=None):
    """Replace all text in a paragraph's runs while preserving run XML properties."""
    # Grab font info from first existing run if not specified
    if para.runs:
        r0 = para.runs[0]
        if font_name is None:
            font_name = r0.font.name
        if font_size_pt is None and r0.font.size:
            font_size_pt = r0.font.size.pt
        if bold is None:
            bold = r0.bold

    # Remove all existing runs from the paragraph XML
    p_xml = para._p
    runs_to_remove = [r._r for r in para.runs]
    for r_xml in runs_to_remove:
        p_xml.remove(r_xml)

    # Build a new run with the given properties
    new_r = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    if font_name:
        rFonts = OxmlElement("w:rFonts")
        rFonts.set(qn("w:ascii"), font_name)
        rFonts.set(qn("w:hAnsi"), font_name)
        rPr.append(rFonts)
    if font_size_pt:
        sz = OxmlElement("w:sz")
        sz.set(qn("w:val"), str(int(font_size_pt * 2)))
        rPr.append(sz)
        szCs = OxmlElement("w:szCs")
        szCs.set(qn("w:val"), str(int(font_size_pt * 2)))
        rPr.append(szCs)
    if bold:
        b = OxmlElement("w:b")
        rPr.append(b)
    new_r.append(rPr)

    t = OxmlElement("w:t")
    t.text = new_text
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    new_r.append(t)
    p_xml.append(new_r)


def _cell_set_text(cell, new_text, preserve_format=True):
    """Replace a table cell's text, preserving the first run's font formatting."""
    para = cell.paragraphs[0]
    font_name = None
    font_size_pt = None
    is_bold = None
    if preserve_format and para.runs:
        r0 = para.runs[0]
        font_name = r0.font.name
        if r0.font.size:
            font_size_pt = r0.font.size.pt
        is_bold = r0.bold

    cell.text = ""   # clears runs and resets paragraph
    para = cell.paragraphs[0]
    run = para.add_run(new_text)
    if font_name:
        run.font.name = font_name
    if font_size_pt:
        run.font.size = Pt(font_size_pt)
    if is_bold is not None:
        run.bold = is_bold


def _find_heading1(doc, text_fragment) -> int | None:
    """Find index in body of a Heading 1 paragraph containing text_fragment."""
    body = doc.element.body
    for i, child in enumerate(body):
        tag = child.tag.split('}')[-1] if '}' in child.tag else child.tag
        if tag == 'p':
            p = next((p for p in doc.paragraphs if p._element is child), None)
            if p and p.style.name == 'Heading 1' and text_fragment in p.text:
                return i
    return None


def _remove_body_from(doc, start_index: int):
    """Remove all body children from start_index onwards (preserving sectPr)."""
    body = doc.element.body
    children = list(body)
    for child in children[start_index:]:
        tag = child.tag.split('}')[-1] if '}' in child.tag else child.tag
        if tag != 'sectPr':
            body.remove(child)


def _find_table_by_first_cell(doc, text_fragment) -> int | None:
    """Return index in doc.tables of table whose row-0 cell-0 contains text_fragment."""
    for i, t in enumerate(doc.tables):
        if t.rows and text_fragment in t.rows[0].cells[0].text:
            return i
    return None


# ─── Template surgery ──────────────────────────────────────────────────────────

def _patch_cover(doc, cfg):
    """Replace project title / subtitle in cover page by body element position."""
    body = doc.element.body
    children = list(body)
    normal_with_text = []
    for child in children[:40]:  # cover area only
        tag = child.tag.split('}')[-1] if '}' in child.tag else child.tag
        if tag != 'p':
            continue
        p = next((p for p in doc.paragraphs if p._element is child), None)
        if p and p.style.name in ('normal', 'Normal') and p.text.strip():
            # Skip if it's just whitespace/tabs
            if p.text.strip() in ('', ' ', '\t'):
                continue
            normal_with_text.append(p)
    
    # Determine font info by reading XML directly from element [6]
    font_name = COVER_FONT
    font_size_pt = 24.0

    project_title = cfg.get("project_title", "")
    words = project_title.split()
    if len(words) > 7:
        half = len(words) // 2
        line1 = " ".join(words[:half])
        line2 = " ".join(words[half:])
    else:
        line1 = project_title
        line2 = ""

    # First normal-with-text = "Statement of Work" (keep)
    # 2nd = first subtitle line (replace)
    # 3rd = second subtitle line (replace or clear)
    if len(normal_with_text) > 1:
        _para_set_text(normal_with_text[1], line1, font_name=font_name, font_size_pt=font_size_pt)
    if len(normal_with_text) > 2:
        _para_set_text(normal_with_text[2], line2, font_name=font_name, font_size_pt=font_size_pt)


def _patch_confidentiality(doc, cfg):
    """Replace customer name in Confidentiality Notice paragraph."""
    customer = cfg["customer_full_name"]
    # Find text in paragraphs that contain "confidential" and old customer name
    for p in doc.paragraphs:
        if p.style.name == 'Heading 1':
            continue
        if 'confidential' in p.text.lower() and 'belonging to' in p.text.lower():
            # Replace the full paragraph text
            new_text = (
                f"This document contains confidential and proprietary information belonging to "
                f"PT. Innovation Cloud Services and {customer}. It is intended solely for the "
                f"designated recipient and may not be disclosed, reproduced, distributed, or "
                f"shared, in whole or in part, with any third party without the prior written "
                f"consent of PT. Innovation Cloud Services and {customer}."
            )
            _para_set_text(p, new_text)
            break


def _patch_doc_control(doc, cfg):
    """Update the Document Control table (first table) data row."""
    # doc_control_table = table with header "Date | Created By | Version | Description"
    t_idx = _find_table_by_first_cell(doc, "Date")
    if t_idx is None:
        return
    t = doc.tables[t_idx]
    # Row 1 is the first data row
    if len(t.rows) > 1:
        dc = cfg.get("doc_control", [{}])[0] if cfg.get("doc_control") else {}
        _cell_set_text(t.rows[1].cells[0], dc.get("date", cfg.get("sow_date", "")))
        _cell_set_text(t.rows[1].cells[1], dc.get("created_by", "Farhan Ridho"))
        _cell_set_text(t.rows[1].cells[2], dc.get("version", "1.0"))
        _cell_set_text(t.rows[1].cells[3], dc.get("description", "Initial Version"))
    # Clear extra rows
    for row in t.rows[2:]:
        for cell in row.cells:
            cell.text = ""


def _patch_legal_tables(doc, cfg):
    """Update parties table and SOW details table."""
    customer = cfg["customer_full_name"]
    cust_addr = cfg.get("customer_address", "[Customer Address]")

    # Parties table (BETWEEN / AND)
    t_idx = _find_table_by_first_cell(doc, "BETWEEN")
    if t_idx is not None:
        t = doc.tables[t_idx]
        _cell_set_text(t.rows[0].cells[1],
            f"First Party\n{customer} incorporated under the laws of the Republic of Indonesia, "
            f"and having its principal business place at {cust_addr} (hereinafter called \"Customer\").")
        # Second party (ICS) — keep as-is or update if template has wrong text
        # doc.tables[t_idx].rows[1].cells[1] is ICS — keep

    # SOW details table
    t_idx = _find_table_by_first_cell(doc, "Statement of Work No")
    if t_idx is None:
        return
    t = doc.tables[t_idx]

    details = {
        "Statement of Work No": cfg.get("sow_number", "ICS-SOW/PS/XXX"),
        "Title": cfg.get("project_title", ""),
        "First Party": customer,
        "Project Name": cfg.get("project_name", cfg.get("project_title", "")),
        "Project Location": cfg.get("project_location", "Jakarta"),
        "Customer's Engagement Contact Name and Email Address":
            f"{cfg.get('customer_contact_name', '')}  {cfg.get('customer_contact_email', '')}",
        "Customer's Accounts Payable / Bill To / Name and Email Address":
            f"{cfg.get('customer_ap_name', cfg.get('customer_contact_name', ''))}  "
            f"{cfg.get('customer_ap_email', '')}",
        "Customer's Bill-To Mailing Address":
            cfg.get("customer_billing_address", cfg.get("customer_address", "")),
        "Customer's Bill-To Phone Number": cfg.get("customer_billing_phone", ""),
    }

    for row in t.rows:
        label = row.cells[0].text.strip()
        if label in details:
            _cell_set_text(row.cells[1], details[label])


def _patch_about_principal_heading(doc, cfg):
    """Update 'About our principal – XXX' heading to match the platform in config."""
    platform = cfg.get("platform", "Amazon Quick")
    for p in doc.paragraphs:
        if p.style.name == 'Heading 1' and 'About our principal' in p.text:
            # Replace the text run
            for run in p.runs:
                if run.text.strip():
                    run.text = f"About our principal – {platform}"
                    break
            break


# ─── New section writers (appended after template content is trimmed) ──────────

def _new_para(doc, text, style='Normal', font_name=BODY_FONT, font_size_pt=10, bold=False):
    p = doc.add_paragraph(style=style)
    if text:
        r = p.add_run(text)
        r.font.name = font_name
        r.font.size = Pt(font_size_pt)
        r.bold = bold
    return p


def _new_bullet(doc, text, font_size_pt=10):
    """Bullet using normal style + bullet char (template has no List Bullet style)."""
    p = doc.add_paragraph(style='normal')
    p.paragraph_format.left_indent = Inches(0.25)
    r = p.add_run("• " + text)
    r.font.name = BODY_FONT
    r.font.size = Pt(font_size_pt)
    return p


def _new_h1(doc, text):
    p = doc.add_heading(text, level=1)
    if p.runs:
        p.runs[0].font.color.rgb = RGBColor(0, 0, 0)
        p.runs[0].font.name = BODY_FONT
    return p


def _new_h2(doc, text):
    p = doc.add_heading(text, level=2)
    if p.runs:
        p.runs[0].font.color.rgb = RGBColor(0, 0, 0)
        p.runs[0].font.name = BODY_FONT
    return p


def _new_h3(doc, text):
    p = doc.add_heading(text, level=3)
    if p.runs:
        p.runs[0].font.color.rgb = RGBColor(0, 0, 0)
        p.runs[0].font.name = BODY_FONT
    return p


def _add_hdr_row_blue(table, headers, widths_in=None):
    row = table.rows[0]
    for i, hdr in enumerate(headers):
        cell = row.cells[i]
        cell.text = ""
        _set_cell_shading(cell, RACI_HEADER_BG)
        para = cell.paragraphs[0]
        run = para.add_run(hdr)
        run.bold = True
        run.font.name = BODY_FONT
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(255, 255, 255)
    if widths_in:
        for col_i, w in enumerate(widths_in):
            for row in table.rows:
                row.cells[col_i].width = Inches(w)


def _cell_w(cell, text, size=10, bold=False):
    cell.text = ""
    para = cell.paragraphs[0]
    run = para.add_run(text)
    run.font.name = BODY_FONT
    run.font.size = Pt(size)
    run.bold = bold


def _person_table(doc, people: list[dict]):
    t = doc.add_table(rows=1 + len(people), cols=3)
    # t.style = "Table Normal"  # just use default + manual borders
    _add_hdr_row_blue(t, ["Name", "Title", "Email / Contact Info"], [2.0, 2.2, 2.4])
    for i, p in enumerate(people, start=1):
        _cell_w(t.rows[i].cells[0], p.get("name", ""), 10)
        _cell_w(t.rows[i].cells[1], p.get("title", ""), 10)
        _cell_w(t.rows[i].cells[2], p.get("email", ""), 10)
    _set_cell_borders(t)
    doc.add_paragraph()


def _raci_table(doc, tasks: list[dict]):
    t = doc.add_table(rows=1 + len(tasks), cols=5)
    # t.style = "Table Normal"  # just use default + manual borders
    _add_hdr_row_blue(t, ["NO", "TASK LIST", "ICS", "Customer", "Timeline (Week)"],
                      [0.4, 3.6, 0.6, 0.8, 1.0])
    for i, task in enumerate(tasks, start=1):
        row = t.rows[i]
        _cell_w(row.cells[0], str(task.get("no", "")), 9)
        _cell_w(row.cells[1], task.get("name", ""), 9)
        _cell_w(row.cells[2], task.get("ics_raci", ""), 9)
        _cell_w(row.cells[3], task.get("cust_raci", ""), 9)
        _cell_w(row.cells[4], str(task.get("week", "")) if task.get("week") else "", 9)
        if task.get("is_phase"):
            for cell in row.cells:
                _set_cell_shading(cell, PHASE_ROW_BG)
                if cell.paragraphs[0].runs:
                    cell.paragraphs[0].runs[0].bold = True
    _set_cell_borders(t)
    doc.add_paragraph()


def _scope_table(doc, phases: list[dict]):
    t = doc.add_table(rows=1 + len(phases), cols=2)
    # t.style = "Table Normal"  # just use default + manual borders
    _add_hdr_row_blue(t, ["Activity", "Deliverables"], [2.4, 5.1])
    for i, ph in enumerate(phases, start=1):
        _cell_w(t.rows[i].cells[0], ph.get("activity", ""), 10)
        _cell_w(t.rows[i].cells[1], ph.get("deliverables", ""), 10)
    _set_cell_borders(t)
    doc.add_paragraph()


# ─── New section methods ───────────────────────────────────────────────────────

def _add_project_overview(doc, cfg):
    _new_h1(doc, "Project Overview")

    # 4.1 Executive Summary
    _new_h3(doc, "4.1 Executive Summary")
    for label, key in [
        ("Current condition", "current_condition"),
        ("Objective", "objective"),
        ("High-level approach", "high_level_approach"),
        ("Business value", "business_value"),
    ]:
        p = doc.add_paragraph()
        r_b = p.add_run(f"{label}: ")
        r_b.bold = True; r_b.font.name = BODY_FONT; r_b.font.size = Pt(10)
        r_n = p.add_run(cfg.get(key, "TBD"))
        r_n.font.name = BODY_FONT; r_n.font.size = Pt(10)
    doc.add_paragraph()

    # 4.2 Success Criteria
    _new_h3(doc, "4.2 Success Criteria")
    for c in cfg.get("success_criteria", [
        "Successful implementation within the agreed scope and timeline.",
        "Customer UAT approval and formal sign-off.",
        "Completion and handover of all required project documentation.",
    ]):
        _new_bullet(doc, c)
    doc.add_paragraph()

    # 4.3 Sponsor / Team
    _new_h3(doc, "4.3 Project Sponsor (s)/ Stakeholder (s)/ Project Team")
    _new_para(doc, f"({cfg['customer_full_name']})", font_size_pt=10, bold=True)
    _person_table(doc, cfg.get("customer_team", [{"name": "", "title": "", "email": ""}]))
    _new_para(doc, "ICS Project Team", font_size_pt=10, bold=True)
    _person_table(doc, cfg.get("ics_team", []))
    _new_para(doc, "ICS Project Escalation Contacts", font_size_pt=10, bold=True)
    _person_table(doc, [
        {"name": "Henry Tedja", "title": "Chief Technology Officer", "email": "t.henry@icscompute.com"},
        {"name": "Ahmad Faiz", "title": "Proserv Manager", "email": "ahmad.faiz@icscompute.com"},
    ])

    # 4.4 Prerequisites & Customer Responsibilities
    _new_h3(doc, "4.4 Project Prerequisites & Customer Responsibilities")
    _new_para(doc, "Technical", font_size_pt=10, bold=True)
    for t in cfg.get("prerequisites_technical", cfg.get("prerequisites", [
        "Customer shall provide access to required cloud environments, databases, and systems.",
        "Customer shall provide technical information related to data sources and systems.",
        "Customer shall provide representative datasets required for development and UAT.",
    ])):
        _new_bullet(doc, t)
    doc.add_paragraph()
    _new_para(doc, "Project", font_size_pt=10, bold=True)
    for t in cfg.get("prerequisites_project", [
        "Customer shall appoint an authorized Project Manager / Point of Contact (PIC).",
        "Customer shall provide timely feedback, decisions, and approvals throughout the project.",
        "Customer shall ensure availability of business stakeholders for requirements and UAT.",
    ]):
        _new_bullet(doc, t)
    doc.add_paragraph()

    # Optional assumptions table
    if cfg.get("assumptions_attrs"):
        _new_para(doc, "Technical Specifications & Assumptions:", font_size_pt=10, bold=True)
        t = doc.add_table(rows=1 + len(cfg["assumptions_attrs"]), cols=3)
        # t.style = "Table Normal"  # just use default + manual borders
        _add_hdr_row_blue(t, ["No", "Attribute", "Description / Value"], [0.4, 2.0, 5.1])
        for i, row_data in enumerate(cfg["assumptions_attrs"], start=1):
            _cell_w(t.rows[i].cells[0], str(i), 10)
            _cell_w(t.rows[i].cells[1], row_data.get("attribute", ""), 10)
            _cell_w(t.rows[i].cells[2], row_data.get("value", ""), 10)
        _set_cell_borders(t)
        doc.add_paragraph()

    # 4.5 Out of Scope
    _new_h3(doc, "4.5 Out of Scope")
    for item in cfg.get("out_of_scope", [
        "Any activities or deliverables not explicitly defined in this SoW.",
        "Infrastructure management beyond the agreed project scope.",
        "Support or maintenance activities outside the agreed project period.",
    ]):
        _new_bullet(doc, item)
    doc.add_paragraph()


def _add_scope_of_work(doc, cfg):
    _new_h1(doc, "Scope of Work - Technical Project Plan")
    _new_para(doc, cfg.get("scope_intro",
              "The project shall be executed using a structured and phased approach. "
              "The following outlines the major activities and deliverables:"), font_size_pt=10)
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


def _add_solution_arch(doc, cfg):
    _new_h1(doc, "Solution Architecture/ Architectural Diagram")
    _new_para(doc, cfg.get("architecture_description",
              "The proposed solution leverages a secure VPN-connected cloud architecture to deliver "
              "governed, natural-language analytics to business users."), font_size_pt=10)
    doc.add_paragraph()
    for comp in cfg.get("architecture_components", []):
        _new_bullet(doc, comp)
    doc.add_paragraph()


def _add_cost(doc, cfg):
    platform = cfg.get("platform", "AWS")
    _new_h1(doc, f"{platform} Estimated Cost")
    _new_para(doc, cfg.get("cost_description",
              "Cost estimates are indicative and are not final quotes. Actual costs may vary "
              "based on actual usage, data volume, and configuration choices."), font_size_pt=10)
    if cfg.get("cost_summary"):
        doc.add_paragraph()
        t = doc.add_table(rows=1, cols=2)
        # t.style = "Table Normal"  # just use default + manual borders
        _cell_w(t.rows[0].cells[0], "Estimated Cost", 10, bold=True)
        _cell_w(t.rows[0].cells[1], cfg["cost_summary"], 10)
        _set_cell_borders(t)
    doc.add_paragraph()


def _add_timeline(doc, cfg):
    _new_h1(doc, "Summary of Milestone & Deliverables")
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

    _new_para(doc, "RACI Legend", font_size_pt=10, bold=True)
    for item in [
        "R – Responsible: The person who does the work.",
        "A – Accountable: The person who is ultimately answerable and must sign off.",
        "C – Consulted: People who provide input or expertise.",
        "I – Informed: People who are kept updated on progress or decisions.",
    ]:
        _new_bullet(doc, item)
    doc.add_paragraph()

    # 9.1 Delivery Plan
    _new_h3(doc, "9.1 Delivery Plan")
    t = doc.add_table(rows=5, cols=5)
    # t.style = "Table Normal"  # just use default + manual borders
    _add_hdr_row_blue(t, ["No", "Activity", "Frequency", "Participants", "Tools"],
                      [0.3, 2.0, 1.4, 1.5, 1.4])
    for i, row in enumerate([
        ("1", "Implementation Planning", "Before Execution", "PM, SA, Engineer", "Google Meet"),
        ("2", "End of Day Report", "Daily (after execution)", "PM, SA, Engineer", "WhatsApp / ASANA"),
        ("3", "Weekly Report / Meeting", "Weekly / Ad hoc", "PM, SA, Engineer", "Email / Google Meet"),
        ("4", "Project Documentation Meeting", "Project Closure", "PM, SA, Engineer", "Google Doc"),
    ], start=1):
        for j, val in enumerate(row):
            _cell_w(t.rows[i].cells[j], val, 9)
    _set_cell_borders(t)
    doc.add_paragraph()

    # 9.2 Change Management
    _new_h3(doc, "9.2 Change Management Process")
    _new_para(doc,
              "All proposed changes will be formally reviewed, assessed for impact on scope, "
              "schedule, cost, and resources, and approved by appropriate stakeholders. "
              "A Change Manager will oversee and coordinate all change-related activities.",
              font_size_pt=10)

    t2 = doc.add_table(rows=5, cols=2)
    # t2.style = "Table Normal"  # no Table Grid in template
    _add_hdr_row_blue(t2, ["Step", "Description"], [1.0, 6.5])
    for i, (s, d) in enumerate([
        ("1. Identify", "Recognize and document the proposed change."),
        ("2. Assess", "Evaluate impact on scope, schedule, cost, and resources."),
        ("3. Approve", "Submit for formal approval by both parties."),
        ("4. Implement", "Execute the approved change."),
    ], start=1):
        _cell_w(t2.rows[i].cells[0], s, 10)
        _cell_w(t2.rows[i].cells[1], d, 10)
    _set_cell_borders(t2)
    doc.add_paragraph()


def _add_acceptance(doc, cfg):
    _new_h1(doc, "Acceptance")
    _new_para(doc,
              "By signing below, the duly authorized representatives of both parties acknowledge and "
              "agree to all terms, conditions, and commitments described in this document. "
              "This Acceptance becomes effective as of the date signed by the final party.",
              font_size_pt=10)
    doc.add_paragraph()

    for party_name, name, title, pre_filled in [
        (cfg["customer_full_name"], "", "", False),
        ("PT Innovation Cloud Services",
         cfg.get("ics_signer_name", ""),
         cfg.get("ics_signer_title", "Solution Architect"),
         True),
    ]:
        _new_para(doc, party_name, font_size_pt=10, bold=True)
        t = doc.add_table(rows=4, cols=2)
        # t.style = "Table Normal"  # just use default + manual borders
        for i, (lbl, val) in enumerate([
            ("Signature", ""),
            ("Full Name", name if pre_filled else ""),
            ("Title", title if pre_filled else ""),
            ("Date", cfg.get("sow_date", "") if pre_filled else ""),
        ]):
            _cell_w(t.rows[i].cells[0], lbl, 10, bold=True)
            _cell_w(t.rows[i].cells[1], f":  {val}", 10)
        t.rows[0].cells[0].width = Inches(1.2)
        _set_cell_borders(t)
        doc.add_paragraph()

    _new_para(doc, "Resources", font_size_pt=10, bold=True)
    for i, member in enumerate(cfg.get("ics_team", []), start=1):
        _new_para(doc, f"{i}. {member.get('title', '')} — {member.get('name', '')}", font_size_pt=10)
    doc.add_paragraph()


def _add_appendix(doc, cfg):
    _new_h1(doc, "Appendix")
    _new_h3(doc, "11.1 Attachment")
    _new_para(doc,
              "ICS Compute provides supporting documents in separate files as part of the project "
              "documentation package.", font_size_pt=10)
    doc.add_paragraph()

    _new_h3(doc, "TEMPLATE CHANGE REQUEST FORM")
    _new_para(doc,
              "Use the following form for all formal change requests submitted during the project lifecycle:",
              font_size_pt=10)
    doc.add_paragraph()
    fields = [
        ("Project Name", ""), ("Change Request Number", ""), ("Date Submitted", ""),
        ("Requested By", ""), ("Description of Change", ""), ("Impact on Scope", ""),
        ("Impact on Schedule", ""), ("Impact on Cost", ""),
        ("Approval Status", "[ ] Approved   [ ] Rejected   [ ] Deferred"),
        ("Approved By", ""), ("Approval Date", ""),
    ]
    t = doc.add_table(rows=len(fields), cols=2)
    # t.style = "Table Normal"  # just use default + manual borders
    for i, (lbl, val) in enumerate(fields):
        _cell_w(t.rows[i].cells[0], lbl, 10, bold=True)
        _cell_w(t.rows[i].cells[1], val, 10)
        t.rows[i].cells[0].width = Inches(2.5)
    _set_cell_borders(t)


# ─── Main entry point ──────────────────────────────────────────────────────────

def make_sow(config: dict, output_path: str, template_path: str) -> str:
    """
    Clone an existing ICS SOW DOCX and edit it in-place for the new project.

    Parameters:
        config        : project data dict (same keys as v2 generator)
        output_path   : where to write the resulting DOCX
        template_path : path to an existing ICS SOW DOCX to clone
                        (use sido_muncul.docx for AWS/Amazon Quick projects,
                         erajaya.docx for Databricks projects)

    Returns output_path.
    """
    # 1. Clone the template
    shutil.copy(template_path, output_path)
    doc = Document(output_path)

    # 2. Patch cover page title/subtitle
    _patch_cover(doc, config)

    # 3. Patch Document Control table
    _patch_doc_control(doc, config)

    # 4. Patch Confidentiality Notice
    _patch_confidentiality(doc, config)

    # 5. Patch About Principal heading
    _patch_about_principal_heading(doc, config)

    # 6. Patch legal parties table + SOW details table
    _patch_legal_tables(doc, config)

    # 7. Remove everything from "Project Overview" onwards
    proj_idx = _find_heading1(doc, "Project Overview")
    if proj_idx is not None:
        _remove_body_from(doc, proj_idx)
    else:
        # Fallback: remove from Scope of Work onwards
        scope_idx = _find_heading1(doc, "Scope of Work")
        if scope_idx is not None:
            _remove_body_from(doc, scope_idx)

    # 8. Append new project-specific sections
    _add_project_overview(doc, config)
    doc.add_page_break()
    _add_scope_of_work(doc, config)
    doc.add_page_break()
    _add_solution_arch(doc, config)
    doc.add_page_break()
    _add_cost(doc, config)
    doc.add_page_break()
    _add_timeline(doc, config)
    doc.add_page_break()
    _add_acceptance(doc, config)
    doc.add_page_break()
    _add_appendix(doc, config)

    doc.save(output_path)
    return output_path


if __name__ == "__main__":
    import sys, json
    if len(sys.argv) < 4:
        print("Usage: python generate_sow_v3.py <config.json> <output.docx> <template.docx>")
        sys.exit(1)
    with open(sys.argv[1]) as f:
        cfg = json.load(f)
    out = make_sow(cfg, sys.argv[2], sys.argv[3])
    print(f"SOW written to: {out}")
