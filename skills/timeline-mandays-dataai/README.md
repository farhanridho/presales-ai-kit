# ICS Data & AI - Timeline & Mandays skill

A reusable, self-contained framework for building an **ICS Compute Data & AI project timeline +
mandays estimate** (PoC or Production) from a customer assessment. It hardcodes the house rules -
task-list structure, week scheduling, per-unit mandays, benchmarks, rate card, platform
provisioning and the cloud/region policy - so **anyone on the team can run it without access to
the original Drive files**.

It is packaged as a [Kiro Crew](https://kiro.dev) skill, but the reference docs and the Python
builder are plain Markdown + Python and work standalone.

---

## What it produces

A low-level timeline `.xlsx` in the ICS house format:

- **Locked front and back phases** (Prerequisites, Initial Phase, Provision Infrastructure; Testing, Go-Live + Rollback, Monitoring, Closure) and a **dynamic middle** sized by `per-unit effort x count`.
- **One merged Timeline (Week) cell per phase** and the total duration in the Total row, scheduled from the mandays, shared weekly slots and customer waiting time, strictly sequential (waterfall).
- **Mandays on the activity rows** with merged cells; **Prerequisites carry no mandays**; every value is a multiple of **0.5** (minimum 0.5).
- **Provisioning one cloud service per row**; **Bronze, Silver and Gold as separate rows**; detailed task names taken from 33 real ICS timelines.
- Notes, an **Assumptions** list, and the rate card with live formulas.
- A **benchmark check**: warnings when duration, mandays or value fall outside what similar real projects looked like.

## The one rule

**Never guess the customer's environment.** The requester must provide the assessment first (see
`scripts/assessment_template.md`). Before building, confirm: **cloud platform**, **region**
(default Jakarta, then Singapore, and check the services exist there), **PoC or Production**, and
**batch vs streaming** (default batch; streaming adds CDC).

---

## Install (as a Kiro Crew skill)

```bash
git clone <this-repo> ~/.kiro/skills/timeline-mandays-dataai
```

It triggers on prompts like "bikin timeline", "hitung mandays", "effort estimate", "sizing".
Standalone: read `SKILL.md` and the `references/`, then run the builder with `python3`
(needs `openpyxl`).

---

## Usage

1. Get the assessment and confirm platform, region, PoC / Production, batch / streaming.
2. Pick the rows from `references/task-catalog.md` and size them with `references/mandays-model.md`.
3. Describe the project as a `spec` and call `build()`.
4. Read the printed summary: total weeks, mandays, Rp, and any benchmark warnings.

```python
from scripts.build_timeline import (build, ingestion_phase, etl_phase, dashboard_phase,
                                    governance_phase, source_connectivity_phase)

spec = {
    "name": "ACME - AWS Data Platform PoC",
    "platform": "AWS",              # AWS | Databricks-on-AWS | Databricks-on-Azure | Huawei | Alibaba | Azure | Snowflake
    "kind": "poc",                  # poc | production
    "scale": "normal",              # normal | large (6-12 month projects)
    "region": "Jakarta (ap-southeast-3)",
    "services": ["VPC, Subnet, and Routing Table", "Internet & NAT Gateway", "IAM User, Role and Policies",
                 "CloudWatch", "CloudTrail", "S3 Bucket", "Glue (Crawler, ETL, Data Catalog)", "Redshift Serverless"],
    "middle": [
        source_connectivity_phase(method="Site-to-Site VPN", sources=["ERP database"]),
        ingestion_phase(batch=[("ERP", "medium"), ("Marketing app", "simple")], tool="AWS Glue"),
        etl_phase(silver=[("sales", "medium")], gold=[("Sales overview", "simple"), ("Stock", "simple")]),
        dashboard_phase([("Management dashboard", "medium")], tool="Amazon Quick"),
        governance_phase([("Configure role-based access control (RBAC) per persona", 0.5)]),
    ],
    "assumptions": ["2 batch pipelines; the final source list is not fixed."],
}
summary = build(spec, "ACME-timeline.xlsx")
print(summary["weeks"], summary["architect_md"], summary["engineer_md"], summary["grand_total"], summary["warnings"])
```

Other helpers: `sap_setup_phase()` (SAP ERP only; SAP BW needs none), `rows_phase()` (free-form
rows), `B()` / `T()` / `CU()` / `CS()` to build blocks by hand, `pkg()` / `unit_md()` / `half_day()`
for mandays maths. For streaming, pass `stream=[("source", "medium")]` to `ingestion_phase()`;
CDC rows are added automatically.

---

## Rules baked in

- Prerequisites = week 0 and no mandays; Initial Phase and Provision = week 1; duration counts from the kickoff meeting.
- Mandays on activity rows, merged where activities share a value; multiples of 0.5, minimum 0.5.
- Weeks derive from mandays (5 days = 1 week), shared slots and customer waiting; the list is waterfall (no parallel, phases in order) and the total must resemble similar real projects.
- Provisioning 0.5 md (Terraform), PoC Report 0.5 md, dashboard 0.5 / 1.0 / 2.0 md (AI-assisted).
- PoC ends with a PoC Report (no monitoring); Production ends with Technical Documentation after Monitoring of 1-4 weeks.
- SAP Technical Consultant only for SAP ERP, at the Architect rate (Rp 4,400,000/day); none for SAP BW.
- Rate card: Architect Rp 4,400,000 / Engineer Rp 3,200,000 / PM +30%.

---

## Repo layout

```
timeline-mandays-dataai/
├── SKILL.md                         # entry point - workflow, hard rules, reference map
├── references/
│   ├── assessment-form.md           # input fields that drive sizing
│   ├── phases.md                    # locked front/back templates + dynamic middle
│   ├── task-catalog.md              # real task and service names per phase
│   ├── mandays-model.md             # per-unit multipliers, 0.5 rule, scaling, rate cards, SAP role
│   ├── benchmarks.md                # typical weeks / mandays / Rp and how weeks are derived
│   ├── platform-provisioning.md     # services per cloud + region rules
│   ├── format.md                    # exact .xlsx layout
│   └── reference-library.md         # 33 real ICS timelines with links
└── scripts/
    ├── build_timeline.py            # builder + scheduler (openpyxl)
    └── assessment_template.md       # blank assessment form
```

## Requirements

Python 3.10+ and `openpyxl` (`pip install openpyxl`).

## Notes

- Per-task effort figures are engineering judgment calibrated on real timelines; finalize in the SoW.
- Taxes (VAT 11% + PPh 23 2%) are handled in the SoW, not in the timeline sheet.
- Reference links live in the ICS shared Drive.
