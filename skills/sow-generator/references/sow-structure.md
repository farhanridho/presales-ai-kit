# ICS Compute — SOW Document Structure Reference

Compiled from live SOW documents (CITIS v1.0 Sep 2026, GGF v2 Oct 2025, Erajaya Oct 2026,
Sido Muncul Jun 2026, DurianPay multiple versions). Authoritative for all new SOW generation.

---

## Document Sections (in order)

| # | Section | Type | Notes |
|---|---|---|---|
| — | Cover / Title Page | dynamic | Customer name, project name, version, date, "Confidential" |
| 1 | Document Control | table | Date / Created By / Version / Description rows |
| 2 | Confidentiality Notice | boilerplate | Standard ICS confidentiality text |
| — | Table of Contents | auto | Auto-generated section list |
| A | About PT Innovation Cloud Services | boilerplate | ICS company overview, vision, mission, pillars |
| B | About Our Principal – [Platform] | semi-dynamic | Varies by platform (Databricks / AWS / Amazon Quick) |
| 3 | Introduction | semi-dynamic | Legal parties, SOW number table, agreement clause |
| 4 | Project Overview | dynamic | 5 sub-sections |
| 4.1 | Executive Summary | dynamic | Current condition / Objective / High-level approach / Business value |
| 4.2 | Stakeholders & ICS Team | dynamic | 3 tables: Customer contacts, ICS team, Escalation contacts |
| 4.3 | Project Success Criteria | dynamic | Bulleted list of measurable criteria |
| 4.4 | Project Assumptions | dynamic | Bullet list + tech specs table (data size, sources, tables, etc.) |
| 4.5 | Project Prerequisites & Customer Responsibilities | dynamic | Technical + Project prerequisites |
| 5 | Scope of Work — High Level Technical Project Plan | dynamic | 2-column table: Activity / Deliverables per phase |
| 6 | Solution Architecture / Architectural Diagram | dynamic | Description text + placeholder for diagram |
| 7 | [AWS Cost Estimated] | optional | Present in AWS-based SOWs; omit for SaaS-only |
| 8 | Summary of Milestone & Deliverables | dynamic | RACI table + Delivery Plan + Change Mgmt + Risk Mgmt |
| 9 | Acceptance | semi-dynamic | Signature blocks (Customer + ICS) + Resources list |
| 10 | Appendix | boilerplate | 10.1 Attachment description, 10.2 Change Request Form |

---

## SOW Numbering Format

```
ICS-SOW/PS/{CustomerCode}/{Year}/{Month}/{SequentialNumber}
Example: ICS-SOW/PS/CSK4673/2026/09/994
```

---

## ICS Company Details (boilerplate — do not change)

- **Full name:** PT Innovation Cloud Services
- **Address:** Menara Caraka, 7th Floor, Jl. Dr. Ide Anak Agung Gde Agung Kuningan Timur, Jakarta 12950
- **Bank:** Bank Central Asia KCP Menara Palma
- **Swift:** CENAIDJA
- **Account:** 5425440338 (PT Innovation Cloud Services)
- **Tax treatment:** Exclude VAT 11%, not include Income Tax Art 23 of 2%

---

## RACI Legend (boilerplate — always include)

- **R** – Responsible: The person who does the work.
- **A** – Accountable: The person who is ultimately answerable for the work and must sign off.
- **C** – Consulted: People who provide input or expertise.
- **I** – Informed: People who are kept updated on progress or decisions.

---

## Standard ICS Escalation Contacts (boilerplate — use in Section 4.2)

| Name | Title | Email |
|---|---|---|
| Henry Tedja | Chief Technology Officer | t.henry@icscompute.com |
| Ahmad Faiz | Proserv Manager | ahmad.faiz@icscompute.com |

---

## Delivery Plan Table (boilerplate — Section 8.1)

| No | Activity | Frequency | Participants | Topics | Tools |
|---|---|---|---|---|---|
| 1 | Implementation Planning | Before Execution | PM, SA, Engineer | Project Kick Off | Google Meet |
| 2 | End of Day Report | After Execution (EOD) | PM, SA, Engineer | Progress, Result, Issues | WhatsApp, ASANA |
| 3 | Weekly Report or Meeting | Weekly / Ad hoc | PM, SA, Engineer | Progress, Risk, Escalation | Email / Google Meet |
| 4 | Project Documentation Meeting | Project Closure | PM, SA, Engineer | Technical Documentation Review | Google Doc |

---

## About Platform — Databricks (boilerplate B-variant)

Databricks is a **unified, open data and AI platform** designed to enable organizations to build, deploy,
share, and manage enterprise-grade analytics and artificial intelligence solutions at scale. The
**Databricks Data Intelligence Platform** brings together data engineering, analytics, and AI on a single
architecture — the **Lakehouse Platform**. Built on open standards and tightly integrated with leading cloud
providers, Databricks seamlessly connects with cloud storage and security services. With built-in natural
language capabilities, users discover, analyze, and interact with data using plain language. By unifying
data, analytics, and AI within a governed and scalable platform, Databricks empowers organizations to
accelerate insights, enable AI-driven innovation, and confidently support data-driven decision-making.

---

## About Platform — Amazon Quick (boilerplate B-variant)

**Amazon Quick** is AWS's unified business intelligence and AI assistant platform (GA October 2025),
combining BI dashboards, natural language Q&A, AI agents, and automation workflows in a single managed
service. Amazon Quick succeeds Amazon QuickSight and Amazon Q Business, providing a fully managed,
serverless analytics experience with no infrastructure to provision. It connects to on-premises and cloud
data sources through VPC connectors, supports MySQL, PostgreSQL, Redshift, S3, SharePoint, and CSV/Excel
uploads, and delivers governed, natural-language analytics to business users without requiring SQL skills.
Amazon Quick is backed by AWS infrastructure, inheriting AWS's ISO 27001, SOC 2 Type II, and regional
data residency capabilities.

---

## About Platform — AWS (generic boilerplate B-variant)

Amazon Web Services (AWS) is the world's most comprehensive and broadly adopted cloud platform, offering
over 200 fully featured services from data centers globally. AWS leads the Gartner Magic Quadrant for
Cloud Infrastructure and Platform Services. AWS provides on-demand cloud computing platforms including
compute, storage, networking, database, analytics, AI/ML, and security services, enabling organizations
to scale rapidly while reducing infrastructure costs and operational overhead.

---

## Assumptions Table Attributes (Section 4.4 standard rows)

| Attribute | Description |
|---|---|
| Total data size | e.g. "2.5 TB" or "TBC" |
| Data Sources | Enumerated list of source systems |
| Data Type | "Structured / relational", "Excel/tabular", etc. |
| Batch data frequency | "Daily", "Weekly", "Real-time streaming", "TBC" |
| Load Type | "Full load", "Incremental/CDC", "File upload", etc. |
| Total Tables | Number or "TBC" |
| No. of Dashboards | Number or "TBC" |
| No. of KPIs | Number or "TBC" |

---

## Notes on Format Variants

- **Data Analytics SOWs** (Databricks, AWS analytics): use full 10-section format.
- **Cloud/Infra SOWs** (migration, DR, EKS): lighter Scope of Work section, often no Section 7.
- **PoC SOWs**: shorter timeline table (typically 3–8 weeks), simpler architecture section.
- **Google Doc vs DOCX**: ICS uses both. Google Doc is for collaborative editing; DOCX is for client delivery. Final client copy is always DOCX.
- Some SOWs use "Scope of Work" as a Presentation (PPTX) for pre-signing purposes; the signed legal document is always DOCX.
