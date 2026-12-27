# Mandays model — multipliers, scaling, rate card

Mandays are never a lump guess. The **middle** is `per-unit effort × count` from the
assessment; the **front/back** carry baseline template mandays adjusted by the scaling rule.
Say openly that per-task figures are engineering judgment, finalized in the SoW.

---

## 1. Per-unit effort (the multiplier model)

Define a **task package per unit** with an embedded mandays figure, then multiply by the count
from the assessment. Per-unit figures below are **confirmed from real ICS timelines** (TIKI,
Mitra Keluarga, Durian Pay, Great Giant Foods, Kompas, Bank Neo Commerce — see
`reference-library.md`):

| Unit | Effort | Source pattern |
|---|---|---|
| **Table migration** (DMS & S3) | **~10 tables / manday** (≈0.1 md/table) | TIKI 1250 tables ≈ 125 md |
| **Ingestion pipeline** (per source/table→Bronze) | 0.5 / 1.0 / 2.0 md (S/M/C) | per-pipeline package |
| **ETL / transformation pipeline** (refactor) | **~1.5 md / pipeline** | Kompas/Mitra pipeline-option sheets |
| **Stored-procedure conversion** | **Simple 0.5 · Medium 1 · Complex 2 · Very Complex 3** md | TIKI SP migration |
| **Function / View** (Silver/Gold) | **~5 per manday** (≈0.2 md each) | TIKI functions/views |
| **DDL conversion** (MySQL→PostgreSQL) | **~150 AI-generated tables/day** + manual validation | TIKI FULL Implementation |
| **BI dashboard** | new build 0.5 / 1.0 / 2.0 (AI-assisted); migrating existing ones: assess 2 · build 1 · integrate 0.5 per batch of dashboards | Asuka, Erajaya; TIKI / Kompas migration |
| **AI agent / GenAI use-case** | 1.5 / 3.0 / 5.0 md (S/M/C) | ABM agent tasks |

These are the real multipliers — prefer them over guesses. For units not listed, fall back to
the simple/medium/complex curve below.

| Unit | Simple | Medium | Complex | Notes |
|---|---|---|---|---|
| **Ingestion pipeline** (per source table/pipeline) | 0.5 | 1.0 | 2.0 | md/pipeline. Batch simple; streaming/CDC = medium+. |
| **Stored-procedure conversion** | 0.5 | 1.0 | 2.0 | md/SP (very complex = 3.0). From TIKI SP curve. |
| **Gold datamart (per use case)** | 1.0 | 2.0 | 3.0 | follows the number of use cases, not tables. Silver per domain uses the pipeline curve (0.5 / 1.0 / 2.0). |
| **BI dashboard (new build)** | 0.5 | 1.0 | 2.0 | md/dashboard, AI-assisted build (Farhan, Nov 2026). |
| **AI agent / GenAI use-case** | 1.5 | 3.0 | 5.0 | md/agent. RAG/anti-hallucination/scheduled prompt. |

**Complexity mix:** if unknown, default to **25% simple / 50% medium / 25% complex** (ABM/GAR
convention). Weighted per-unit = `0.25·S + 0.50·M + 0.25·C`. Multiply by the count.

**Half-day rounding (mandatory):** the minimum chargeable unit is **half a day**, so **every**
mandays figure in the timeline must be a **multiple of 0.5**, floor 0.5 for any task that carries
effort. After `per-unit × count`, round the result **UP to the nearest 0.5** (never
under-estimate): 1.62 → 2.0, 0.3 → 0.5, 4.1 → 4.5. The builder's `pkg()` / `half_day()` do this
automatically; round by hand if you set a value manually. A value of 0 (role not involved) stays 0.

Example — 40 tables, ~1 pipeline per table, mix 25/50/25:
`weighted = 0.25·0.5 + 0.5·1.0 + 0.25·2.0 = 1.125 md/pipeline × 40 = 45 md` for ingestion.

---

## 2. Baseline template mandays (front + back)

Locked phases, baseline for a normal project (values are the medians of the real timelines, see
`benchmarks.md` section 3). Mandays sit on the **activity rows**, never on the phase row.

| Activity (block) | Architect (md) | Engineer (md) |
|---|---|---|
| **Prerequisites (week 0)** | **none - pre-sales, not charged** | **none** |
| Initial Phase: deployment plan, design document, approvals, UAT checklist | 1.0 | - |
| Initial Phase: pre-kickoff + Kick Off meeting | 0.5 | - |
| Provision Infrastructure: Terraform + one row per service | - | 0.5 (up to 14 services), 1.0 (15+); Terraform makes it fast |
| Verify infrastructure (each phase) | 0.5 | - |
| Databricks phase (workspace, access, Unity Catalog, warehouse) | - | 1.0 |
| POC Testing (PoC) / UAT and Validation (Production, 0.5 each) | 0.5 | 0.5 |
| Go-Live | 0.5 | 0.5 (PoC: Go-Live and Rollback Plan share one block of 0.5 / 0.5) |
| Rollback Plan (Production) | 0.5 | 0.5 |
| Monitoring and Support After Go-Live, 1 week | 2.0 | 2.0 (each extra week +1.0 / +1.0) |
| Create PoC Report & Resource Termination (PoC) | - | 0.5 (large 1.0) |
| Create Technical Documentation (Production) | - | 1.0 (large 2.0) |
| Handover & Sharing Session | 0.5 | PoC 0, Production 1.0 (large 2.0 / 2.0) |
| BAST - Project Closed | - | - |
| Source connectivity: customer-executed tasks (access, VPN, VPN validation) | - | 0.5 guidance and troubleshooting |
| Source connectivity (ICS-side tasks) | 0.5 | 1.0 (+0.5 per extra source type) |

## 2b. Weeks from mandays (how the Timeline column is derived)

5 working days = 1 week. A block of work lasts `max(Architect md, Engineer md)` calendar days
(one architect and one engineer in parallel), then the next block starts. A week can hold several
activities, so a 5 md activity that starts after a 2 md activity in the same week spans **two** weeks.
Customer-led windows (testing, approvals, network setup) have a minimum elapsed time even when the
mandays are small. The task list is waterfall: nothing runs in parallel in the file, each block starts when the previous one ends.
Full rules and the typical total weeks: `benchmarks.md`. The builder (`schedule()`) does this.

---

## 3. Scaling rule (complexity by duration)

The template is for ~1–2 month projects. If the project is **far longer** (e.g. 6–12 months =
high complexity), raise the baseline template mandays:
- Initial Phase: 1.0 / 0.5 → **2.0 / 1.0**. (Prerequisites stay at zero: pre-sales.)
- Technical Documentation: 0.5–1 → **2**.
- Technical Sharing Session: 0.5–1 → **2** (two full dedicated PS days for handover to customer).
- Monitoring: pick 4 weeks / 1 month rather than 1 week.

Keep the middle driven purely by the multiplier; scaling only inflates the locked ends.

---

## 4. Rate cards

**Standard ICS rate card** (default; multiples of 10k):
| Role | Rate/day |
|---|---|
| Technical Architect | Rp 4,400,000 |
| Engineer | Rp 3,200,000 |
| PM | **+30%** on subtotal (not a day rate) |

**Per-role rate card** (use when the engagement agreed named roles, e.g. ABM):
| Role | Rate/day |
|---|---|
| Project Manager | Rp 4,400,000 |
| Cloud Architect | Rp 4,400,000 |
| Data Architect | Rp 4,400,000 |
| Sr Data Engineer | Rp 4,400,000 |
| Data Engineer | Rp 3,200,000 |
| Cloud Engineer | Rp 3,200,000 |

Pick **one** rate card per timeline (ask which the engagement uses). Commercial total =
Σ(role mandays × role rate); if using the standard card, Subtotal = Arch + Eng, then PM +30%.

### SAP Technical Consultant / SAP Basis (conditional role — ERP sources only)
Add this role **only** when a data source is **SAP ERP (ECC / S/4HANA / RISE)** and the SAP-side
setup (ODP, OData services, CDS View) is in ICS scope. **Not needed for SAP BW / Business
Warehouse** (JDBC/ODBC connector, instant, no SAP-consultant effort).

- **Rate:** bill it at an **Architect-tier rate — Rp 4,400,000/day** (same as Technical /
  Data / Cloud Architect). Do not use a special inflated SAP rate; some old sheets (GGF) used
  Rp 6.5jt but the standard for this framework is the Architect rate.
- **Effort (per-unit, from GGF +SAP sheet):** SAP Setup ≈ **1–2 md per source system** to set up
  ODP + OData/CDS View + data gateway. Scale by number of SAP source systems. Large landscapes
  (GGF) ran ~32 md across many objects — size from the real object/source count.
- **Who provides it:** ICS-provided (full md), customer-provided (ICS md → 0, role=Consulted),
  or customer-provided + ICS guidance (reduced md, ICS=C). Ask the assessment.

---

## 5. Commercial computation
```
subtotal        = Σ (role_mandays × role_rate)         # or Architect + Engineer with standard card
pm_fee          = 0.30 × subtotal                      # standard card only; per-role card bills PM as a role
grand_total     = subtotal + pm_fee
```
Taxes are handled in the SoW (VAT 11% + PPh 23 2%), not in the timeline sheet. Note on the sheet:
"mandays indicative, finalized in SoW".
