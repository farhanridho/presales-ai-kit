# Phases - locked front/back templates, dynamic middle

A Data & AI timeline has three bands. The **front** and **back** are fixed templates that appear
in almost every ICS project. The **middle** is sized from the assessment and includes only what
the customer needs. Task wording: `task-catalog.md`. Weeks and sizes: `benchmarks.md`.

## FRONT TEMPLATE (locked)

### 0 Prerequisites - week 0, NO mandays
Pre-sales work, not charged. Rows: confirm current architecture / data models / reporting dashboard;
confirm scope, objectives, timelines and deliverables; `<Cloud>` account preparation; access to the
`<Cloud>` account; (Databricks) Databricks account preparation and access. All `RA / CI`.

### 1 Initial Phase - week 1 (the project is counted from the kickoff meeting)
- Create Deployment Plan - Review and Approval Deployment Plan (customer)
- Create Design Document - Review and Approval Design Document (customer) - UAT Checklist (customer)
  -> Architect 1.0 (large projects 2.0)
- Pre-Kickoff alignment - **Kick Off meeting** (mandatory) -> Architect 0.5 (large projects 1.0)

### 2 Provision Infrastructure - week 1 (1-2 when 15+ services)
- AWS: Create Terraform Template - Review and Approval Terraform Template by Customer - then
  **one row per service the project uses** (`Create & Configure <service>`) - Verify AWS Infrastructure.
- Databricks: the cloud phase above (AWS or Azure) **plus** a Databricks phase (workspace, access
  and permissions, Unity Catalog, warehouse, data source connection, verify).
- Huawei / Alibaba / Azure / Snowflake: the same pattern with that vendor's services (lists in `task-catalog.md`).
- Mandays: one Engineer block for plan + services (0.5 md up to 14 services, 1.0 for 15+; Terraform is fast), Verify = Architect 0.5.
- Actions needing admin access in the customer's own accounts: customer executes (`C / RA`), ICS advises.

## MIDDLE (dynamic) - include a phase only when the assessment justifies it

| Phase | Trigger | Rows and size |
|---|---|---|
| **Source Connectivity** | on-prem or other-network sources | confirm access and network path, VPN / Direct Connect / peering and its validation (done by the customer, adds waiting time, but an ICS Engineer gives guidance and troubleshooting: **E0.5**); setup connection to each source; validate extraction impact. ICS side about A0.5 + E1.0 |
| **SAP Setup (ERP only)** | SAP ECC / S/4HANA / RISE | ODP queue, OData services / CDS View, data gateway, customer provides the connection. SAP consultant at the Architect rate: 1.5 md per system (ICS), 0.5 (customer + ICS guidance), 0 (customer). **Not for SAP BW** (JDBC / ODBC) |
| **Data Ingestion (Bronze)** | sources, tables, pipelines | assessment / mapping row; **one row per source pipeline** (md by complexity); incremental + error handling; initial load + validation. Batch and streaming are separate groups |
| **Data Transformation** | use cases, layers | medallion layout; **Silver rows per domain**, **Gold rows per use case** (not per table); load to the warehouse if separate; schedule jobs; data quality with customer |
| **Stored procedures / views** | legacy SQL | per object: simple 0.5, medium 1, complex 2, very complex 3 md |
| **Dashboard Development** | BI = yes | per dashboard: define layout + develop in one Engineer block (AI-assisted, 0.5 / 1.0 / 2.0), filters and refresh 0.5, validate with customer |
| **AI / ML / GenAI** | AI in scope | per model or agent by complexity; dataset prep, training, evaluation, deployment, Genie space |
| **Security and Access Control** | personas, SSO, masking | RBAC per persona, data masking, SSO (a separate phase after the dashboard; the task list is sequential) |

### Batch vs streaming
Default is **batch**; always confirm whether streaming is needed. A project can be batch only,
streaming only, or both, and the two are **separate row groups**. Streaming **always** adds Setup
CDC, stream connector and error management, and is sized higher than batch.

### Why Bronze, Silver and Gold are separate rows
Bronze depends on the number of **source tables**. Silver depends on the number of **domains**.
Gold depends on the number of **use cases**: supply chain = 1, critical materials = 2, marketing
= 3 gives three Gold rows even if there are twelve Bronze pipelines. One line "Bronze to Gold" hides this.

## BACK TEMPLATE (locked)

| | PoC | Production |
|---|---|---|
| Testing | **POC Testing** (customer-led, a calendar week) | **UAT** and **Validation** (customer-led) |
| Release | **Go-Live** + **Rollback Plan**: one block of A0.5 / E0.5 | **Go-Live** + **Rollback Plan** (A0.5 / E0.5 each) |
| Monitoring | none | Monitoring and Support After Go-Live, 1 / 2 / 4 weeks by project size (1 week = A2 / E2) |
| Closure | Create PoC Report & Resource Termination (E0.5), Handover & Sharing Session (A0.5), BAST | Create Technical Documentation (E1.0, large 2.0), Handover & Sharing Session (A0.5 / E1.0, large 2.0 / 2.0), BAST |

The task list is **waterfall** (every phase after the previous one, in the Timeline column too). Long projects (6-12 months, high complexity):
Initial Phase, Technical Documentation and Sharing Session grow to 2 (two dedicated PS days).

## Typical size (details in `benchmarks.md`)
- PoC: about 3-6 weeks, Architect about 5.5 md, Engineer about 9 md, median Rp 66 jt.
- Standard implementation: about 6-10 weeks, Architect about 9 md, Engineer about 20 md, median Rp 126 jt.
- Large / migration: 16-22 weeks or 9-16 months, Rp 425 jt - 3.7 M.
