# Benchmarks — duration, mandays and value of real ICS Data & AI timelines

Computed from the 33 reference workbooks listed in `reference-library.md` (every sheet read;
drafts, copies and "ignore" sheets excluded). Value = (Architect md x Rp 4,400,000 + Engineer md
x Rp 3,200,000) x 1.30 (standard rate card + PM 30%), so projects that used other rates are
normalised. **Use these to sanity-check a new timeline**: if your total weeks, mandays or value
fall outside the typical range, say why (scope, parallel team, customer wait) or fix the plan.

## 1. Project size by type

| Type | Sheets | Weeks (median / mean) | Typical weeks | Architect md (median) | Engineer md (median) | Value Rp (median / mean) |
|---|---|---|---|---|---|---|
| **PoC** | 18 | 4 / 4.8 | **3 - 6** (extremes 2 and 8-9) | 5.5 | 9.25 | 66 jt / 82 jt (range 25 - 268 jt) |
| **Implementation (standard)** | 14 | 8 / 7.6 | **6 - 10** (small add-ons 2-3, big ones 11) | 9 | 19.75 | 126 jt / 144 jt (range 47 - 296 jt) |
| **Large / pipeline-count driven** | 3 | 16 / 18 | **16 - 22** | 33 - 365 | 57 - 397 | Rp 425 jt - 3.7 M |
| **Large migration (month-based)** | 6+ | 9 - 16 **months** | - | - | 100 - 460 | Rp 1.0 - 3.4 M (TIKI, GGF, Mitra, Bank Neo) |

Notes
- PoC outliers: Kompas Option 1 (8 weeks, 26.5 / 28 md, Rp 268 jt) and Home Credit PoC (2 weeks with 21 / 28.5 md, a parallel team).
- Short Implementations (2-3 weeks) are small add-ons: Finance Dashboard on Amazon Quick (2 w), Asian Bulk (3 w).
- Weeks are **calendar weeks from kickoff** (week 0 = prerequisites, not counted as delivery effort).
- Effort grows faster than duration: a 2x bigger team shortens weeks but not mandays.

## 2. Where each phase sits on the calendar

Median distance from the **last week** of the project (0 = same week as the end):

| Phase | PoC | Implementation |
|---|---|---|
| Testing (POC Testing / UAT and Validation) | 1 week before the end | 2 weeks before the end |
| Go-Live (+ Rollback Plan) | last week | 1 - 2 weeks before the end |
| Monitoring and Support | - (none) | 1 week before the end |
| Closure (documentation / PoC report, handover, BAST) | last week | last week |

Fixed anchors in every project: **Prerequisites = week 0**, **Initial Phase = week 1**,
**Provision Infrastructure = week 1** (or 1-2 when 15+ services). Development phases start at
week 2 and run until testing starts.

Real examples (weeks): Sido Muncul PoC 5 (initial 1, provision 1, staging 2, ML 3, API 4,
testing 4, closure 5) - Erajaya Implementation 6 (UAT 4, go-live 4, monitoring 5, closure 6) -
Ucoal Implementation 8 (pipeline 2-4, dashboard 5, UAT 6, go-live 7, monitoring 7, closure 8) -
Indopaket Implementation 11 (data source integration 3-7, dashboard 8, UAT 8, go-live 9,
monitoring 10, closure 11).

## 3. Typical mandays of the template tasks (median of the rows that carry a value)

| Task | Architect | Engineer | n |
|---|---|---|---|
| Create Deployment Plan | 1.0 | - | 46 |
| Kick Off meeting | 0.5 | - | 20 |
| Create Terraform Template (AWS) | - | 1.0 | 20 |
| Verify AWS / Databricks Infrastructure | 0.5 | - | 46 |
| UAT | 0.5 | 0.5 | 35 |
| Validation | 0.5 | 0.5 | 13 |
| POC Testing | 0.5 | 0.5 | 7 |
| Go-Live | 0.5 | 0.5 | 29 |
| Rollback Plan | 0.5 | 0.5 | 12 |
| Monitoring and Support After Go-Live (1 week) | 2.0 | 2.0 | 19 / 28 |
| Create Technical Documentation | 0.5 | 1.5 (0.5 - 2) | 5 / 32 |
| Handover and (Enablement) Sharing Session | 0.5 | 0.75 | 29 / 28 |
| Create PoC Report (and Resource Termination) | - | 0.5 | 22 |
| Validate dashboard with Customer | 0.5 | 0.5 | 18 |

## 4. How weeks are derived (rules used by `scripts/build_timeline.py`)

1. **Week 0** = Prerequisites (pre-sales work, **no mandays charged**). **Week 1** starts at the
   Initial Phase; the project is counted from the kickoff meeting.
2. One person-day is one working day; a week has 5 working days (Mon - Fri). A block of work
   takes `max(Architect md, Engineer md)` calendar days (one architect and one engineer working
   side by side; set more people in the spec to shorten it).
3. **Slots are shared.** Blocks run one after another, so a week can hold several activities.
   Example: Source connectivity 2 md (days 0 - 2) then Data ingestion 5 md (days 2 - 7) puts
   connectivity in week 1 and ingestion in weeks **1-2**, because 2 of the 5 days of week 1 are
   already used.
4. **Mandays can be small while weeks are long** when the customer must act: UAT / POC testing
   and validation windows, source connectivity (VPN, credentials), design / Terraform approvals.
   These blocks carry a minimum elapsed time (`elapsed`) or a `wait`.
5. **The task list is waterfall.** Work can overlap in the field, but nothing runs in parallel in
   the file: every phase starts in the same week the previous phase ends (it may share that week)
   and never earlier, so the Timeline column always reads in order (`2-3` then `3-4`, never `2-3`
   then `1-2`). The Timeline cell is one merged cell per phase.
6. After scheduling, the total weeks must land inside the typical range of section 1. If not,
   explain the reason or adjust scope / team size.
7. Week ranges are written like `2-4`. Careful when reading old files: Excel turned some of
   them into dates (`3-5` became 5 March), so a date in a Timeline cell is a week range.

## 5. Closest analogues - AWS data analytics PoCs (use these to calibrate a similar new PoC)

| Project | Type | Weeks | Architect md | Engineer md | Rp (std card + PM) |
|---|---|---|---|---|---|
| Asuka Engineering | AWS data analytics PoC (Glue, Athena, QuickSight) | 5 | 4.0 | 9.5 | 62 jt |
| Emos Global Digital | AWS Redshift PoC (DMS replication) | 4 | 5.5 | 5.0 | 52 jt |
| Sido Muncul | AWS SageMaker PoC | 5 | 3.0 | 11.5 | 65 jt |
| Catur Elang Perkasa | AWS predictive maintenance PoC with BI dashboard | 8 | 8.0 | 18.0 | 121 jt |
| Erela (this skill, v3) | AWS lake + warehouse PoC, 4 sources, 3 use cases, on-prem VPN | 6 | 5.0 | 17.0 | 99 jt |

Row-level mandays in Asuka (the closest): provisioning with 20 services (quota limit + Terraform)
**E1.0**, Verify infrastructure **A0.5**, Glue ingestion **E1.0**, Glue transformation **E3.0**,
crawler + data catalog **E1.0**, QuickSight dashboard **E2.0**, Q topic **E0.5**, scheduler and
monitoring **E0.5**, verify solution **A1.0**, UAT **A1.0**, PoC Report **E0.5**, handover **A0.5**.
Emos: Terraform **E0.5**, deployment plan **A1.0**.

Calibration notes from Farhan (4 Nov 2026), now built into the skill:
- Provisioning is fast because ICS uses Terraform: **0.5 md** (Engineer), not 1.5.
- The PoC Report is **0.5 md**, not 1.0.
- Developing a dashboard is easy with AI help: **0.5 / 1.0 / 2.0** (simple / medium / complex), not 1.0 / 1.5 / 2.5.
- A PoC of this kind usually lands **below Rp 100 jt**; a first draft above that means the Architect column or some rows are over-sized.
