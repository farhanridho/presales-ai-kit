# Task catalog — real task names and service names from ICS timelines

Names below are taken from the 33 reference timelines (`reference-library.md`). Reuse the
wording so every timeline reads the same way. The number in brackets is how many projects use
the task (when counted). RACI shown as ICS / Customer.

## 1. Front template

**0 Prerequisites** (week 0, no mandays - pre-sales work)
- Confirm current architecture, data models, and reporting dashboard (12) `RA/CI`
- Confirm scope, objectives, timelines, and deliverables (14) `RA/CI`
- AWS Account Preparation (22) / Access to AWS Account (21) `RA/CI`
- Databricks Account Preparation (9) / Access to Databricks Account (10) `RA/CI`
- Other platforms: Confirm Huawei Cloud account, Jakarta region, and service quota - Confirm source system access, credentials, and network path `CI/RA`

**1 Initial Phase** (week 1)
- Create Deployment Plan (25) `RA/CI` - Review and Approval Deployment Plan (25) `CI/RA`
- Create Design Document (25) `RA/CI` - Review and Approval Design Document (25) `CI/RA`
- UAT Checklist (25) `CI/RA`
- Pre-Kickoff alignment `RA/CI` - Kick Off meeting (29) `RA/CI`

## 2. Provision infrastructure - one row per service

Format of each row: `Create & Configure <service>` `RA/CI`. Start with the plan rows, end with a
verify row. Write **only the services this project uses**.

**AWS** (rows in the order used by the references)
- Configure Quota Limit (10) - Create Terraform Template (12) - Review and Approval Terraform Template by Customer (12)
- Create & Configure IAM User, Role and Policies (21)
- Create & Configure VPC, Subnet, and Routing Table (22)
- Create & Configure Internet & NAT Gateway (12)
- Create & Configure Security Group (11) - Create & Configure VPC Peering - Create & Configure Site-to-Site VPN
- Create & Configure CloudWatch (12) - Create & Configure CloudTrail (12)
- Create & Configure Secret Manager (7) - Create & Configure EventBridge (6) - Create & Configure SNS (5)
- Create & Configure S3 Bucket (10) (per layer when needed: raw / processed / curated)
- Create & Configure Glue (Crawler, ETL, Data Catalog) (4) - Create & Configure Athena (4) - Create & Configure Lambda
- Create & Configure Redshift - Create & Configure QuickSuite (3) - Create & Configure EC2
- Create & Configure AWS DMS Replication Job to S3 Bucket (4) - Setup DataSync, DMS, Glue Connection to Data Sources
- Streaming: Create & Configure Kinesis Data Stream / Kinesis Data Firehose / MSK
- AI/ML: Create & Configure SageMaker Studio Domain
- Verify AWS Infrastructure (22) `RA/CI`

**Databricks** (a second phase, after the cloud phase)
- Databricks Workspace Setup (14) - User Access and Permissions Configuration (9)
- Configure Unity Catalog for governance (4) - Setup Databricks Warehouse (6)
- Databricks Networking (S3 Bucket Access) (4) - Provide data source connection for Databricks (3) (SAP ECC, S3 bucket, Dynamics 365)
- Create & Configure Jobs Compute - Verify Databricks Infrastructure (5)

**Huawei Cloud** (Darma Henwa PoC)
- VPC, subnet, and security group setup - VPC Peering to source VPC and connectivity test
- OBS bucket setup for Bronze and Silver layers - DLI elastic resource pool and queue setup - DWS cluster provisioning and sizing
- IAM users, roles, and least-privilege policies - CES, LTS, and CTS monitoring and audit enablement
- DataArts Studio workspace and data source connections - Configure DataArts Migration (CDM / DRS) job framework
- DataArts Catalog metadata collection and lineage - Define DataArts Quality rules - Orchestrate pipelines in DataArts Factory

**Alibaba Cloud, Azure, Snowflake** - no ICS reference timeline with a service list yet (only the
ABM line "Azure: networking + storage + identity"). Use the same row pattern with that vendor's
services and mark the list "to verify" until a first reference exists.

Mandays pattern for this phase: the plan + service rows share **one Engineer block** (1.0 md up
to 8 services, 1.5 md for 9-14, 2.0 md for 15+; Terraform is the main effort) and
**Verify = Architect 0.5**. Databricks phase: Engineer 1.0 + Verify Architect 0.5.

## 3. Source connectivity (when sources are on-prem or in another network)

- Confirm source system access, credentials, and network path `CI/RA`
- Create & Configure Site-to-Site VPN (or Direct Connect / VPC Peering / PrivateLink) `C/RA` (customer network team)
- Validation Site-to-Site VPN / Validation VPC Peering `RA/CI`
- Setup connection to source Database (JDBC / ODBC / Glue connection / DMS endpoint) `RA/CI`
- Setup DataSync, DMS, Glue Connection to Data Sources
- Validate extraction impact on the source production system `RA/CI`
- Typical size: Architect 0.5 + Engineer 1.0 for the ICS-side tasks, **plus Engineer 0.5 for guidance and troubleshooting on the customer-executed tasks** (access, VPN, VPN validation). The customer also adds days of waiting.

## 4. Data ingestion (Bronze) - split batch and streaming

**Assessment row (always first)**
- Listing data model mapping from <source> tables to <target> tables (Databricks Delta / Redshift / S3) (3)
- Assessment data from data sources tables (Ucoal) - List all source systems and data mapping

**Batch**
- Create ingestion pipeline for <source name> into Bronze (raw) layer - **one row per source** (Wallet, Weaver, ... as in Indopaket)
- Ingestion with Lakeflow / Auto Loader (Databricks): Create ingestion pipelines for Bronze (raw) layer using Lakeflow (4) - Set up Auto Loader and Delta Lake (4)
- AWS: Initial data staging into S3 bucket with Glue (2) - Migrate Tables using DMS & S3
- Configure incremental load logic where applicable - Implement error handling, retries, and logging in ingestion jobs
- Initial data load and data validation - Validate Bronze data completeness (row counts against the source)

**Streaming / CDC** (always add the CDC rows)
- Setup CDC (change data capture): Configure Full Load + CDC Replication Task - Configuration Producer Debezium CDC - Configure AWS DMS CDC
- Setup and Configuration Consumer Kinesis Stream and Firehose - Create Streaming Pipeline with Kinesis to S3 Bronze
- Validate CDC Replication - Monitor CDC Latency & Replication Lag

## 5. Transformation - Bronze, Silver and Gold are separate rows

Never one line for the whole ETL. Size each layer on its own driver:
- **Bronze** is driven by the **number of source tables / pipelines**.
- **Silver** is driven by the **number of domains / table groups** to clean and standardize.
- **Gold** is driven by the **number of use cases / datamarts**, not by source tables (e.g. supply chain = 1, critical materials = 2, marketing = 3 -> three Gold rows even with twelve Bronze pipelines).

Row names used in the references
- Define medallion structure (Bronze/Silver/Gold) / Implement folder structure for raw and processed datasets
- Create data cleaning & standardization job from S3 Bronze to S3 Silver - Apply transformations for Silver (cleaned) layer
- Create data transformation job from S3 Silver to S3 Gold - Create ETL for Gold (aggregated) data / Silver to Gold (datamart)
- Implement DLT Pipelines (Bronze, Silver, Gold) (4) - Setup Glue Job (ETL) from S3 Bronze to S3 Silver / Silver to Gold
- Migrate Stored Procedures: Simple 0.5 / Medium 1 / Complex 2 / Very Complex 3 md each - Migrate Functions / Views (5 per md)
- Configure ETL jobs and schedule pipelines (4) - Set up Databricks Asset Bundle (4) - Create Jobs pipeline (Bronze-Silver-Gold)
- Data quality checks and data validation with Customer (9) `CI/RA`
- Implement completeness, timeliness, and validity checks across datasets

## 6. SAP sources

- Setup SAP operational data queue using ODP - Setup SAP OData services to publish data (CDS View) - Setup SAP data gateway using ODP and OData Services
- Provide SAP ECC / SAP BW connection for Databricks `CI/RA` (customer) - SAP BW and other warehouses use JDBC / ODBC and need no SAP setup
- Listing data model mapping from SAP tables to Databricks Delta tables (3)

## 7. Consumption, AI and governance

**Dashboard** (one block per dashboard)
- Define dashboard layout, structure and components, calculated fields - Development dashboards / Build <tool> dashboards - Configure filters, parameters, and interactions
- Build Databricks dashboards with Genie BI assistant (4) - Provide guidance for 3rd Party dashboard to connect to Databricks warehouse
- Build Amazon Quick dashboards / spaces and chat agents - Setup Power BI Connection
- Validate dashboard with Customer (9) `CI/RA`

**AI / ML** (SageMaker, AutoML, forecasting PoCs)
- Parse datasets and profile schema - Data quality checks - Feature engineering and dataset preparation - Time-based split into training, validation and test sets
- Select forecasting / ranking approach - Train and validate models - Fine-tune hyperparameters - Offline evaluation and benchmark vs baseline
- Register model and deploy endpoint - Deployment API - Create AutoML job - Create a sample Genie space for chatbot

**Governance**
- Configure role-based access (RBAC) per persona - Configure data masking for sensitive and personal data - Enable audit logging (CloudTrail) - SSO integration (Entra ID / M365 / AD)

## 8. Back template

- **PoC:** POC Testing `CI/RA` (8) - Go-Live - Rollback Plan - Create PoC Report & Resource Termination (13 + 9) - Handover & Enablement Sharing Session (11) - BAST - Project Closed (29)
- **Production:** UAT `CI/RA` (17) - Validation `CI/RA` (10) - Go-Live `CI/RA` (11) - Rollback Plan (11) - Monitoring and Support After Go-Live (1 week) (13) - Create technical Documentation (16) - Handover & Sharing Session (17) - BAST - Project Closed (29)
