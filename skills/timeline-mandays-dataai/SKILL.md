---
name: timeline-mandays-dataai
description: "Build an ICS Compute Data and AI project timeline and mandays estimate (.xlsx) for a PoC or Production project from a customer assessment: locked front and back phases, a multiplier-based middle, one merged Timeline (Week) cell per phase in sequential order, mandays in multiples of 0.5, rate card and totals, checked against 33 real ICS timelines. Covers AWS, Databricks, Huawei and Alibaba provisioning, Jakarta then Singapore region rule, SAP, batch vs streaming and CDC. Use when asked to size, estimate or plan delivery effort, mandays, timeline, WBS, task list or rate card, or in Indonesian: bikin timeline, hitung mandays, estimasi effort."
---

# ICS Compute - Data & AI Timeline & Mandays skill

> **Rule 0: ask for the customer assessment first, and look for a similar earlier timeline.** If the user has an existing timeline for the same type of project, start from it and adjust. Never invent mandays; every number comes from the model and benchmarks in `references/`. Task list first, then manpower and rates on top of the final task list.

Use this for **any** Data & AI delivery timeline + mandays estimate for ICS Compute:
Databricks / AWS / Huawei / Alibaba data platform, lakehouse migration, BI, GenAI/agentic,
PoC or Production. It turns a **customer assessment** into a low-level task list (WBS) with
per-task RACI, mandays and **weeks**, built on **locked front/back templates** and a
**dynamic, multiplier-based middle**.

This skill is self-contained and portable. It hardcodes the rules, the phase templates, the
per-unit effort model, the benchmarks and the rate card, so anyone on the team can run it
**without access to the original Drive files**. Read the reference that applies before you act:

| File | Read when |
|---|---|
| `references/assessment-form.md` | **Always, first.** What you must get from the user before you may size anything. |
| `references/phases.md` | Deciding the task list. Locked front/back phases + dynamic middle; PoC vs Production. |
| `references/task-catalog.md` | **Writing task rows.** Real task and service names per phase (provisioning per service, connectivity, ingestion, Bronze/Silver/Gold, dashboard, closure). |
| `references/mandays-model.md` | Turning assessment numbers into mandays. Per-unit rates x counts, 0.5 rule, scaling rule, rate card. |
| `references/benchmarks.md` | **Scheduling weeks and sanity-checking.** Typical weeks, mandays and Rp by project type; week offsets of each phase. |
| `references/platform-provisioning.md` | Choosing a region and the cloud services to provision. |
| `references/format.md` | The exact .xlsx shape - columns, merged cells, week column, rate-card block. |
| `references/reference-library.md` | Pattern-matching a new project. 33 real ICS timelines (2025-26) with links. |

The build toolkit is in `scripts/`: `scripts/build_timeline.py` (builder + scheduler, openpyxl) and
`scripts/assessment_template.md` (blank form you hand to the user). Run with system `python3`
(needs `openpyxl`). `README.md` has a complete example.

---

## The one rule that defines this skill

**You never guess the customer's environment. The user who prompts you must provide the
assessment first.** The middle of the timeline is sized directly from that assessment; the
front and back are fixed templates. If the assessment is missing, your job this turn is to
ask for it - not to invent tables, pipelines, users, or a cloud platform.

---

## Workflow

### 1. Get the assessment (gate - do not skip)
Ask for the customer **assessment** before you size anything. Any form is fine: a filled
assessment form, a sizing questionnaire, a use-case brief, an RFQ/RFP, or numbers in chat. What
you must end up knowing is in `references/assessment-form.md`; hand over
`scripts/assessment_template.md` if they want a blank form.

The minimum you cannot proceed without:
- **Cloud platform** (AWS / Databricks-on-AWS / Databricks-on-Azure / Huawei / Alibaba / Azure / Snowflake) - drives provisioning.
- **Region** - default **Jakarta (priority 1)**, then **Singapore (priority 2)**; ask which the user prefers.
- **PoC or Production** - drives the back template.
- **Data sources, number of tables / pipelines, and the use cases** - drive the dynamic middle (Gold follows use cases, Bronze follows sources).
- **Batch or streaming?** - default **batch**; always confirm whether streaming is needed (streaming adds CDC).
- **BI dashboard yes/no and how many**, **users / personas**, **SAP source type** (ERP vs BW) - drive consumption, access control and SAP setup.

### 2. Confirm platform + region, and check service availability
Research that every service you will provision exists in the chosen region (web search the
provider's regional service list). If one is **not** in Jakarta, tell the user, recommend the
nearest region (usually Singapore) and ask. Never silently assume. See `references/platform-provisioning.md`.

### 3. Build the task list - locked ends, dynamic middle
Use `references/phases.md` for the structure and `references/task-catalog.md` for the wording.
- **FRONT (locked):** **0 Prerequisites** (week 0, **no mandays**, it is pre-sales work) -> **1 Initial Phase** (week 1: deployment plan, design document + customer approval, UAT checklist, pre-kickoff, **kickoff meeting**) -> **Provision Infrastructure** (week 1, **one row per service** the project uses, then Verify).
- **MIDDLE (dynamic):** source connectivity, ingestion, transformation, dashboard, AI, governance - only what the assessment needs. Break each into the rows of the catalog. **Bronze, Silver and Gold are separate rows** with their own mandays (Bronze follows source tables, Gold follows use cases). Same for dashboards: one block per dashboard.
- **BACK (locked):** POC Testing or UAT + Validation -> **Go-Live + Rollback Plan** -> (Production only) Monitoring and Support 1-4 weeks -> **Closure** (PoC Report *or* Technical Documentation, Handover, Technical Sharing Session, **BAST**).

### 4. Compute mandays
Per-unit effort x count for the middle (`references/mandays-model.md`); template values for the
front and back. **Every value is a multiple of 0.5, minimum 0.5.** Apply the scaling rule for
long projects. Prerequisites carry **no** mandays.

### 5. Schedule the weeks
Week 0 = Prerequisites, week 1 = Initial Phase and Provision. Place every other block by its
mandays (5 working days = 1 week), sharing slots with neighbouring activities and adding customer
waiting time where the customer must act. The task list is **waterfall**: nothing runs in parallel
in the file and the Timeline column always reads in order (`2-3` then `3-4`, never `2-3` then `1-2`).
The builder does this for you (`references/benchmarks.md` section 4). The **total weeks must
follow similar real projects** (PoC about 3-6, standard implementation about 6-10); if not,
explain why or change the plan.

### 6. Build the .xlsx
`scripts/build_timeline.py` writes the house format (`references/format.md`): **one merged Timeline
(Week) cell per phase**, mandays on the activity rows with merged cells, numbers centered, total weeks in the Total row, notes, assumptions and the rate card with live formulas.

### 7. Check before handing over
- The builder prints benchmark warnings (duration, Architect md, Engineer md, Rp). Resolve or explain each.
- Prerequisites: week 0, no mandays. Every mandays cell is a multiple of 0.5.
- Provision rows list only services this project uses. Bronze / Silver / Gold are separate rows.
- Exactly one Accountable per RACI row; numbers trace to the assessment; every guess is written in the **Assumptions** list of the sheet.

### 8. Deliver
State the total weeks, mandays, grand total and the assumptions. Keep paths relative; this skill
lives on GitHub and assumes no Drive access. Append new reference timelines to
`references/reference-library.md` when a project is finished.

---

## Hard rules (most common past mistakes)

- **Assessment first**; ask platform and region if unstated; check service availability in the region.
- **Prerequisites = week 0 and no mandays.** Initial Phase and Provision Infrastructure = week 1. Duration counts from the kickoff meeting.
- **Mandays sit on activity rows**, never on the phase title row; activities that share one value are merged into one cell.
- **Minimum 0.5 and always a multiple of 0.5.**
- **The Timeline (Week) column is one merged cell per phase** (all its activities), and the Total row shows the total weeks. Weeks come from mandays + sharing slots + customer waiting, strictly **sequential (waterfall)**; total duration must resemble similar real projects.
- **Calibrate against the closest real projects** (`references/benchmarks.md` section 5). A PoC like Erela (AWS lake + warehouse, 4 sources, 3 use cases) lands around Rp 100 jt; provisioning is 0.5 md (Terraform), PoC Report 0.5 md, a dashboard 0.5-1.0 md (AI-assisted).
- **Provision Infrastructure lists each cloud service on its own row** (`Create & Configure <service>`), per platform. Databricks = Databricks phase **plus** the underlying cloud phase.
- **Task lists are detailed** and reuse the names in `references/task-catalog.md`.
- **Bronze / Silver / Gold and dashboards are broken down** into separate rows and mandays; Gold follows use cases, not tables.
- **Batch vs streaming**: default batch, confirm streaming; streaming always adds CDC + connector and is a separate row group.
- **SAP**: add the SAP Technical Consultant only for SAP ERP (ECC / S/4HANA / RISE), at the Architect rate; not for SAP BW.
- **PoC vs Production differ in the back:** PoC -> PoC Report, no monitoring. Production -> Technical Documentation + Monitoring (1-4 weeks by project size).
- **Mandays are a multiplier, not a guess**; per-task figures are engineering judgment - say so; finalize in the SoW.
- Rate card: Architect Rp4,400,000/day, Engineer Rp3,200,000/day, PM +30% (standard); per-role rates in `references/mandays-model.md`.
