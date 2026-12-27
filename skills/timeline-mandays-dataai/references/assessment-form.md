# Assessment — what you must know before sizing

The user who prompts you must provide this **before** you build a timeline. It can arrive as a
filled form, a sizing questionnaire, a use-case brief, an RFQ, or just numbers in chat. If a
field is missing and it affects the size, ask for it. Hand over
`scripts/assessment_template.md` if they want a blank form.

## A. Engagement shape (drives which template)
| Field | Why it matters |
|---|---|
| **PoC or Production** | PoC → PoC Report, no monitoring, shorter. Production → Technical Documentation + post-go-live monitoring. |
| **Target duration / rough window** | Drives the scaling rule (6–12 months = high complexity → bigger template mandays). |
| **Environments** | DEV only, or DEV + PROD. More envs = more provisioning + more deploy tasks. |

## B. Cloud & region (drives provisioning — MANDATORY to ask)
| Field | Why it matters |
|---|---|
| **Cloud platform** | AWS / Databricks-on-AWS / Databricks-on-Azure / Huawei / Alibaba. Sets the provisioning task list. |
| **Region preference** | Default **Jakarta (prio 1) → Singapore (prio 2)**. Ask if unstated. Verify service availability in region. |
| **Existing account / landing zone** | Reuse vs create-new changes prerequisite + provisioning effort. |

## C. Data sources & volume (drives ingestion + pipeline middle)
| Field | Why it matters |
|---|---|
| **Data sources & where they live** | SQL Server, SAP/SAP HANA, Oracle, RAMCO, Odoo, S3, Azure, flat file/CSV/Excel, SharePoint, API, on-prem. Each connector = ingestion effort. |
| **Number of tables** | Drives number of ingestion pipelines (one or few tables per pipeline). |
| **Number of pipelines** (if known) | The primary multiplier for the dynamic middle. |
| **Batch vs streaming** (ASK — default batch) | **Default flow = batch.** Always confirm whether **streaming** is needed. Can be batch-only, streaming-only, or both. Streaming **always** requires CDC setup + stream connector and is sized higher per pipeline. Split the two in the ingestion phase. |
| **Data volume** (GB/TB, growth) | Sanity-checks compute sizing; large volume ⇒ bigger implementation. |
| **Stored procedures to convert** (lines/count) | SP → pipeline conversion is a sizeable middle task. |
| **SAP source? which kind?** | **SAP ERP (ECC / S/4HANA / RISE)** needs a SAP Technical Consultant / SAP Basis to set up ODP + OData/CDS View before ingestion. **SAP BW / Business Warehouse** does NOT (JDBC/ODBC, instant). |
| **If SAP ERP: who provides the SAP consultant?** | ICS-provided / customer-provided / customer-provided + ICS guidance. Changes whether the SAP role carries full, zero, or reduced mandays. |

## D. Modelling & consumption (drives medallion + BI phases)
| Field | Why it matters |
|---|---|
| **Use cases** (list) | Each use case ≈ a modelling + consumption slice. |
| **Medallion layers** | Bronze→Silver→Gold modelling effort per domain/use case. |
| **BI dashboard needed? which tool?** | Yes → consumption phase (dashboards, Genie/NL, per-persona access). Power BI / Tableau / in-house / Lakeview. |
| **Number of dashboards / reports** | Multiplier for the consumption phase. |

## E. AI / GenAI (drives the AI phase — optional)
| Field | Why it matters |
|---|---|
| **AI/GenAI in scope?** | NL analytics (Genie), agents, RAG, anti-hallucination, scheduled prompt → email/Teams, ML/PdM. |
| **Models / providers** | Hosted vs external; governance/guardrails effort. |

## F. Identity, access, governance (drives SSO/RBAC effort)
| Field | Why it matters |
|---|---|
| **Number of users & personas** | Technical (engineers/analysts) vs non-technical (execs/finance). Drives SSO + RBAC + dashboard-access tasks. |
| **SSO / IdP** | M365 / Entra ID / Active Directory / Okta. SCIM/SAML integration effort. |
| **Isolation requirements** | Per-legal-entity / per-BU / cross-cloud sharing = extra governance tasks. |

## Mapping cheat-sheet (assessment → timeline)
- N tables / N pipelines → **Ingestion & CDC** phase size (md/pipeline × count).
- Stored procedures → **Transformation / SP-conversion** tasks.
- Use cases + medallion → **Modelling** phase (md/use-case or md/model).
- BI dashboard = yes → **Consumption** phase (md/dashboard × count) + per-persona access.
- AI/GenAI = yes → **AI phase** (md/agent or md/use-case).
- User count + SSO + isolation → **Identity & Access + Governance testing** effort.
- Cloud platform → **Provisioning** task list (see platform-provisioning.md).
- PoC/Production + duration → front/back template + scaling rule.

If a section is "no / not in scope", **omit that middle phase entirely** — the timeline is
dynamic. Never carry a phase the assessment does not justify.
