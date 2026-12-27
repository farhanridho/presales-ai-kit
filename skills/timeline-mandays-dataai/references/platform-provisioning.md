# Platform provisioning + region rules

The **Provision Infrastructure** phase (front template) is the only locked phase whose *content*
changes by platform. Ask the user the platform first; then write the right service list.

---

## Region rule (ask before generating)
1. **Default priority: Jakarta first, Singapore second.** AWS ap-southeast-3 (Jakarta) →
   ap-southeast-1 (Singapore). Azure: Indonesia Central / Southeast Asia (Singapore).
   Huawei: ap-southeast-3 (Jakarta) / ap-southeast-1 (Singapore). Alibaba: ap-southeast-5
   (Jakarta) / ap-southeast-1 (Singapore).
2. **Unless the user specifies a region**, use the default priority — but still **ask their
   preference** before you generate.
3. **Verify service availability in the chosen region before building.** Some managed / AI
   services are not in Jakarta. If a service you need is missing there, tell the user and
   recommend the nearest region (usually Singapore), then let them choose. Never assume a
   region has a service.

---

## AWS
Provision: **VPC**, subnets (public/private), **NAT Gateway**, Internet Gateway, route tables,
**S3 bucket(s)**, **CloudWatch**, **CloudTrail**, **IAM** roles/policies, VPC endpoints
(S3 gateway endpoint), optional PrivateLink. Add only what the architecture needs.

## Databricks (on AWS)
Provision **both layers**:
- Underlying AWS: VPC, subnets, NAT GW, S3 (workspace + Unity Catalog storage), IAM
  cross-account role, VPC endpoints.
- Databricks: workspace(s), **Unity Catalog metastore**, catalogs/schemas per entity,
  SQL warehouse, cluster/compute policies, secret scopes.
DEV & PROD = separate workspaces. Multi-cloud (AWS+Azure) adds Delta Sharing + cross-cloud
governance tasks.

## Databricks (on Azure)
Provision **both layers**:
- Underlying Azure: VNet, subnets, NAT, **ADLS / storage account**, managed identity, networking.
- Databricks: workspace(s), Unity Catalog metastore, catalogs/schemas, SQL warehouse.

## Huawei Cloud
Provision Huawei equivalents: **VPC**, subnets, **NAT Gateway**, **EIP**, **OBS** (object
storage), **IAM**, **Cloud Eye** (monitoring), **CTS** (Cloud Trace Service), **DLI / MRS**
(big-data/analytics) as the architecture requires.

## Alibaba Cloud
Provision Alibaba equivalents: **VPC**, VSwitch, **NAT Gateway**, **EIP**, **OSS** (object
storage), **RAM** (identity), **CloudMonitor**, **ActionTrail**, **MaxCompute / E-MapReduce**
as the architecture requires.

---

## RACI note for provisioning
Actions that need admin credentials in the **customer's own** cloud / identity tenant
(provisioning accounts, SSO/MFA, IAM, metastore) → **Customer = R**, **ICS = C** (ICS
designs, guides, verifies). Large customers will not share admin credentials. Keep in-platform
design/implementation that ICS can do itself as ICS = R/A. Exactly one Accountable per row.

---

## Service rows in the timeline

List **every service the project uses on its own row** (`Create & Configure <service>`), for every
platform, instead of one generic "provision infrastructure" line. The exact names used in real
timelines (AWS, Databricks, Huawei) are in `task-catalog.md` section 2. Alibaba, Azure and
Snowflake have no ICS reference timeline with a service list yet, so mark those lists "to verify".
Always web-search the provider's regional service list for the chosen region before you write them.
