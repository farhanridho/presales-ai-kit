# ICS Data & AI — Customer Assessment Form (fill before timeline sizing)

> Fill what you know. "Not in scope" / "unknown" is a valid answer — it changes the timeline.
> The person requesting the timeline provides this. No Drive access required.

## A. Engagement
- PoC or Production: __________
- Target duration / window: __________ (e.g. 2 months, 6 months, 1 year)
- Environments: [ ] DEV only  [ ] DEV + PROD

## B. Cloud & region  (MANDATORY)
- Cloud platform: [ ] AWS  [ ] Databricks-on-AWS  [ ] Databricks-on-Azure  [ ] Huawei  [ ] Alibaba
- Region preference: __________ (default Jakarta → Singapore if blank)
- Existing account / landing zone to reuse? __________

## C. Data sources & volume
- Data sources & where they live: __________ (SQL Server, SAP/HANA, Oracle, RAMCO, Odoo, S3, Azure, CSV/Excel, API, on-prem…)
- Number of source tables: __________
- Number of pipelines (if known): __________
- Batch or streaming? [ ] Batch only (default)  [ ] Streaming only  [ ] Both
  - If streaming — confirmed streaming needed? (streaming always adds CDC setup + stream connector): __________
- Data volume (GB/TB + growth): __________
- Stored procedures to convert (count / lines): __________
- SAP source? [ ] None  [ ] SAP ERP: ECC / S4HANA / RISE  [ ] SAP BW / Business Warehouse
  - If SAP ERP — SAP consultant provided by: [ ] ICS  [ ] Customer  [ ] Customer + ICS guidance
- Complexity mix (simple/medium/complex %): ______ / ______ / ______  (default 25/50/25)

## D. Modelling & consumption
- Use cases (list): __________
- Medallion layers (Bronze/Silver/Gold)? __________
- BI dashboard needed? [ ] Yes [ ] No — tool: __________ (Power BI / Tableau / Lakeview / in-house)
- Number of dashboards / reports: __________

## E. AI / GenAI  (optional)
- AI/GenAI in scope? [ ] Yes [ ] No — what: __________ (NL analytics/Genie, agents, RAG, ML/PdM, scheduled prompt)
- Models / providers: __________

## F. Identity, access, governance
- Number of users: __________  — personas (technical vs non-technical): __________
- SSO / IdP: __________ (M365 / Entra ID / Active Directory / Okta)
- Isolation needs: __________ (per legal entity / per BU / cross-cloud sharing)

## G. Commercial
- Rate card: [ ] Standard (Architect/Engineer + PM 30%)  [ ] Per-role (named roles)
- Partner co-delivery (adds RACI column)? __________ (e.g. Databricks / AWS)
