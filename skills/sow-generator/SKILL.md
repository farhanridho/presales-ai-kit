---
name: sow-generator
description: "Generate or revise an ICS Compute Statement of Work (SOW) as a Word .docx in the official ICS template: document control, project overview, scope of work, architecture, cost estimate, milestones, RACI, acceptance. Covers PoC, implementation and migration for Data Analytics (Databricks, AWS, Amazon Quick), cloud infrastructure and AI. Always start from the previous SOW or the template and edit it; do not write a Word file from nothing. Use when asked for a SOW, scope of work, statement of work, proposal document, or in Indonesian: buat SOW, revisi SOW, update SOW."
---

# SOW Generator — ICS Compute

> **Rule 0: edit, do not create from scratch.** If a previous SOW, a customer's edited version, or the ICS template exists, ask for it first (a file, or a Drive link) and change only the content that changed. Keep the formatting, cover, images and the user's own edits. Generate a new document with the script below only when no usable SOW or template exists. When the user says they edited a file, download their version and work from it.

> **DEFAULT = v4 (16 Nov 2026).** Use `scripts/generate_sow_v4.py` with the 2026 ICS SOW
> template (Google Doc id `1UGejQLDl6IQ23aR7FPgkrdMG_MBPPpkswqZ5nAdUj8k`, export as DOCX).
> It copies the template and rebuilds only project content by cloning prototype paragraphs and
> table rows, so cover background, logos, header/footer, indents and fonts stay identical.
> Config example: `examples/insera_sena_amazon_quick_v4.json`. Run:
> `python3 scripts/generate_sow_v4.py config.json template.docx out.docx`
> Table rules from the ICS owner: all cells vertically centred, person tables centred, column widths
> proportional (see `WIDTHS` in the script). The customer logo replaces the cover logo
> (`logo_path`). v1-v3 below are superseded; ignore them.
>
> **Always build with `--toc` and look at the render before delivering (17 Nov 2026):**
> `python3 scripts/generate_sow_v4.py config.json template.docx out.docx --toc` renders through
> Google Docs (`scripts/render_preview.py`, one reusable internal preview Doc in Drive > ICS Data
> Analytics > Skills), writes the real page numbers into the TOC, then run
> `python3 scripts/render_preview.py out.docx outdir 1-3` and
> `python3 scripts/contact_sheet.py outdir/doc.pdf outdir` and read every `sheet_N.png`.
> `fix_layout()` puts the cover title in the red band, keeps the proposal block on page 1, starts
> Document Control / TOC / every chapter on a new page, keeps labels with their tables, and drops the
> template signer's signature image. Google Docs ignores keepNext inside tables, so check splits visually.
> AWS Cost: Amazon Quick is NOT in the AWS Pricing Calculator; price it from aws.amazon.com/quick/pricing
> (per-user plan + USD 250/account/month infrastructure fee) and put only the AWS network services in the
> calculator estimate. Never leave cost cells as TBC.

Generates a fully structured ICS Statement of Work (SOW) as a Microsoft Word DOCX file,
following the standard ICS format validated against live SOW documents (CITIS, GGF, Erajaya,
Sido Muncul, DurianPay — all studied Nov 2026).

---

## When to use

- The user says "buat SOW untuk [customer]", "generate SOW", "bikin SOW"
- A new PoC or Implementation has been approved and needs a legal/commercial SOW document
- The user needs to send a formal proposal to a customer as a Word document

## Output

A `.docx` file containing:
1. Cover page (customer name, project title, version, date, Confidential mark)
2. Document Control
3. Confidentiality Notice
4. About ICS (boilerplate — hardcoded, correct as of Nov 2026)
5. About Our Principal (Databricks / Amazon Quick / AWS — choose correct boilerplate)
6. Introduction (legal parties, SOW number table, bank details)
7. Project Overview (Exec Summary, Team tables, Success Criteria, Assumptions, Prerequisites)
8. Scope of Work (Activity / Deliverables table per phase)
9. Solution Architecture (description + component list)
10. Summary of Milestone & Deliverables (RACI table + Delivery Plan + Change/Risk mgmt)
11. Acceptance (dual signature blocks + ICS team resource list)
12. Appendix (Attachment note + Change Request Form template)

---

## Workflow

### Step 1 — Gather project details

Collect from the conversation or from the project steering file:
- `customer_full_name` — exact legal name (e.g. "PT Insera Sena")
- `project_title` — full project title
- `sow_number` — format: `ICS-SOW/PS/{CODE}/{YEAR}/{MONTH}/{SEQ}` (ask the user or use placeholder)
- `platform` — "Databricks" | "Amazon Quick" | "AWS" | "Huawei Cloud" | other
- `about_principal` — paragraph describing the platform (see `references/boilerplate.md`)
- Executive Summary 4 fields: `current_condition`, `objective`, `high_level_approach`, `business_value`
- ICS team: list of `{name, title, email}`
- Customer team: list of `{name, title, email}`
- `scope_phases` — list of `{activity, deliverables}` per project phase
- `milestone_tasks` — RACI task list (see example below)
- `assumptions_attrs` — tech sizing table rows

### Step 2 — Build the config dict or JSON

Use `examples/insera_sena_amazon_quick.json` as the reference template.
Key fields and their defaults: see `make_sow()` docstring in `scripts/generate_sow.py`.

### Step 3 — Generate the DOCX

```python
import sys
sys.path.insert(0, '~/.kiro/skills/sow-generator/scripts')
from generate_sow import make_sow

config = { ... }  # filled from Step 1
output_path = f"/tmp/SOW-{customer_code}-{project_code}.docx"
make_sow(config, output_path)
```

Or via CLI:
```bash
python3 ~/.kiro/skills/sow-generator/scripts/generate_sow.py \
  /path/to/config.json /tmp/output.docx
```

### Step 4 — Verify

```python
from docx import Document
doc = Document(output_path)
print("Paragraphs:", len(doc.paragraphs), "| Tables:", len(doc.tables))
for p in doc.paragraphs:
    if p.style.name.startswith("Heading 1"):
        print(" ★", p.text)
```

Expected: ~140 paragraphs, 13 tables, 10 Heading 1 sections.

### Step 5 — Upload to Drive

Upload to `ICS Data Analytics` folder (id `1yOZY2LBG5vCZrWAiqpACITo8lK9RjgGN`) or the
appropriate project subfolder using the gdrive MCP `upload_file` tool.

**Note:** Dashboard redacts full Drive URLs — give the user the File ID and the pattern
`drive.google.com/file/d/<ID>/view` or `docs.google.com/document/d/<ID>/edit`.

---

## Config keys — quick reference

| Key | Required | Description |
|---|---|---|
| `customer_full_name` | ✅ | Full legal company name |
| `project_title` | ✅ | Full project/SOW title |
| `sow_number` | ✅ | ICS-SOW/PS/... format |
| `platform` | ✅ | "Databricks" / "Amazon Quick" / "AWS" |
| `about_principal` | ✅ | Platform description paragraph |
| `sow_date` | ✅ | e.g. "November 2026" |
| `customer_address` | rec. | On-prem or HQ address |
| `customer_contact_name/email` | rec. | Primary contact |
| `ics_team` | rec. | List of `{name, title, email}` |
| `current_condition` | rec. | Exec Summary: current state |
| `objective` | rec. | Exec Summary: what we aim to do |
| `high_level_approach` | rec. | Exec Summary: how we'll do it |
| `business_value` | rec. | Exec Summary: outcome for customer |
| `scope_phases` | rec. | List of `{activity, deliverables}` |
| `milestone_tasks` | rec. | RACI task list (see example JSON) |
| `success_criteria` | opt. | Bullet list of measurable criteria |
| `assumptions` | opt. | Bullet list of project assumptions |
| `assumptions_attrs` | opt. | Tech specs table rows |
| `prerequisites` | opt. | Customer responsibility list |
| `architecture_description` | opt. | Architecture section paragraph |
| `architecture_components` | opt. | List of architecture components |
| `aws_cost` | opt. | `true` to include Section 7 (AWS Cost) |
| `ics_signer_name/title` | opt. | ICS signatory on acceptance page |

---

## About Principal text — by platform

See `references/boilerplate.md` for ready-to-use `about_principal` paragraphs for:
- **Databricks** — "Databricks is a unified, open data and AI platform..."
- **Amazon Quick** — "Amazon Quick is AWS's unified business intelligence and AI assistant platform..."
- **AWS** — "Amazon Web Services (AWS) is the world's most comprehensive cloud platform..."

---

## Files in this skill

```
sow-generator/
├── SKILL.md                                    ← this file
├── scripts/
│   └── generate_sow.py                         ← DOCX generator (python-docx)
├── references/
│   ├── sow-structure.md                        ← full section structure + ICS boilerplate
│   └── boilerplate.md                          ← verbatim text for fixed sections
└── examples/
    └── insera_sena_amazon_quick.json           ← reference config (Insera Sena PoC)
```

---

## Example: minimal config

```python
config = {
    "customer_full_name": "PT Example Customer",
    "project_title": "PoC Amazon Quick for Analytics",
    "sow_number": "ICS-SOW/PS/EXC001/2026/11/001",
    "sow_date": "November 2026",
    "platform": "Amazon Quick",
    "about_principal": (
        "Amazon Quick is AWS's unified BI and AI assistant platform (GA October 2025), "
        "providing NL Q&A, dashboards, and AI agents without requiring SQL skills."
    ),
    "ics_team": [
        {"name": "Farhan Ridho", "title": "Data & AI Specialist", "email": "farhan.ridho@icscompute.com"}
    ],
}
```
