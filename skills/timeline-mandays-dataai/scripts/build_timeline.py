#!/usr/bin/env python3
"""
build_timeline.py - ICS Compute Data & AI timeline + mandays builder (portable, no Drive access).

What it does
  * Assembles a task list from LOCKED front/back templates plus a DYNAMIC middle you describe.
  * Schedules every block of work on a calendar (week 0 = prerequisites, week 1 = kickoff) and
    writes the Timeline (Week) column, e.g. "1", "2-4".
  * Writes the ICS low-level .xlsx format: mandays sit on activity rows (merged cells over the
    activities that share one value); Prerequisites carry NO mandays; Total row shows total weeks.
  * Every mandays value is a multiple of 0.5 (minimum 0.5).

Quick start (see README.md for a full example)
    from scripts.build_timeline import *
    spec = {"name": "ACME - AWS PoC", "platform": "AWS", "kind": "poc", "region": "Jakarta (ap-southeast-3)",
            "services": ["VPC, Subnet, and Routing Table", "S3 Bucket", "Glue"],
            "middle": [ingestion_phase(batch=[("Source A", "medium")]), ...]}
    print(build(spec, "ACME-timeline.xlsx"))
"""
import math
from dataclasses import dataclass, field
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

# ----------------------------------------------------------------------------- rates
STANDARD_RATES = {"Technical Architect": 4_400_000, "Engineer": 3_200_000}  # + PM 30%
PER_ROLE_RATES = {
    "Project Manager": 4_400_000, "Cloud Architect": 4_400_000, "Data Architect": 4_400_000,
    "Sr Data Engineer": 4_400_000, "Data Engineer": 3_200_000, "Cloud Engineer": 3_200_000,
    "SAP Technical Consultant": 4_400_000,  # Architect tier; SAP ERP (ECC/S4HANA/RISE) only
}
PM_UPLIFT = 0.30
DAYS_PER_WEEK = 5

# ----------------------------------------------------------------------------- benchmarks (references/benchmarks.md)
BENCH = {  # (kind, scale): typical ranges taken from 33 real ICS timelines
    ("poc", "normal"): dict(weeks=(3, 6), arch=(2, 9.5), eng=(6.5, 18), jt=(38, 120)),
    ("production", "normal"): dict(weeks=(6, 10), arch=(6, 14), eng=(14, 25), jt=(88, 250)),
    ("poc", "large"): dict(weeks=(6, 9), arch=(8, 30), eng=(15, 30), jt=(100, 270)),
    ("production", "large"): dict(weeks=(16, 22), arch=(30, 365), eng=(55, 400), jt=(425, 3700)),
}

# ----------------------------------------------------------------------------- mandays maths
UNIT_EFFORT = {  # md per unit: simple / medium / complex (confirmed from real ICS timelines)
    "table": (0.1, 0.1, 0.1),      # ~10 tables per manday (DMS & S3 migration)
    "pipeline": (0.5, 1.0, 2.0),   # one ingestion pipeline
    "sp": (0.5, 1.0, 2.0),         # stored procedure (very complex = 3.0)
    "view": (0.2, 0.2, 0.2),       # functions / views ~5 per manday
    "model": (1.0, 2.0, 3.0),      # silver / gold / medallion slice
    "dashboard": (0.5, 1.0, 2.0),  # one new dashboard; AI-assisted build (0.5 less than the older 1.0 / 1.5 / 2.5 curve)
    "agent": (1.5, 3.0, 5.0),      # GenAI agent / use case
}
CX = {"simple": 0, "medium": 1, "complex": 2}


def half_day(md):
    """Round UP to a multiple of 0.5, minimum 0.5 (ICS minimum chargeable unit). 0 stays 0."""
    if not md or md <= 0:
        return 0.0
    return max(0.5, math.ceil(md * 2 - 1e-9) / 2)


def weighted(unit, mix=(0.25, 0.50, 0.25)):
    s, m, c = UNIT_EFFORT[unit]
    return mix[0] * s + mix[1] * m + mix[2] * c


def pkg(unit, count, mix=(0.25, 0.50, 0.25)):
    """per-unit effort x count at a complexity mix, rounded to a 0.5 multiple."""
    return half_day(weighted(unit, mix) * count)


def unit_md(unit, complexity="medium"):
    """mandays of ONE unit at a stated complexity (simple | medium | complex), rounded to 0.5."""
    return half_day(UNIT_EFFORT[unit][CX[complexity]])


# ----------------------------------------------------------------------------- data model
@dataclass
class Task:
    text: str
    ics: str = "RA"
    cust: str = "CI"
    partner: str = "I"


@dataclass
class Block:
    """Consecutive activities that share ONE timeline value and ONE mandays value (merged cells)."""
    tasks: list
    arch: float = 0.0
    eng: float = 0.0
    mode: str = "seq"        # kept for compatibility; the task list is WATERFALL, so every block runs after the previous one
    elapsed: float = 0.0     # minimum calendar days (customer testing window, approvals)
    wait: float = 0.0        # calendar days of waiting on the customer before this block starts
    fixed_week: str = None   # e.g. "0" for Prerequisites (not scheduled, no mandays)
    ws: int = None
    we: int = None


@dataclass
class Phase:
    name: str
    blocks: list = field(default_factory=list)
    ws: int = None   # first week of the phase (filled by schedule())
    we: int = None   # last week of the phase


def T(text, ics="RA", cust="CI"):
    return Task(text, ics, cust)


def CU(text):
    """Customer-led activity (approval, UAT, go-live in the customer environment)."""
    return Task(text, "CI", "RA")


def CS(text):
    """Customer executes in their own environment, ICS consulted (network, admin access)."""
    return Task(text, "C", "RA")


def _task(t):
    if isinstance(t, Task):
        return t
    if isinstance(t, str):
        return Task(t)
    t = list(t)
    return Task(t[0], t[1] if len(t) > 1 else "RA", t[2] if len(t) > 2 else "CI")


def B(tasks, arch=0.0, eng=0.0, **kw):
    """Block helper: tasks may be str / Task / (text, ics, cust). Mandays are rounded to 0.5."""
    return Block([_task(t) for t in tasks], half_day(arch), half_day(eng), **kw)


# ----------------------------------------------------------------------------- locked FRONT template
def prerequisites_phase(platform):
    """Week 0, pre-sales work: NO mandays are charged."""
    cloud = {"AWS": "AWS", "Databricks-on-AWS": "AWS", "Databricks-on-Azure": "Azure", "Huawei": "Huawei Cloud",
             "Alibaba": "Alibaba Cloud", "Azure": "Azure", "Snowflake": "Snowflake"}.get(platform, platform)
    rows = ["Confirm current architecture, data models, and reporting dashboard",
            "Confirm scope, objectives, timelines, and deliverables",
            f"{cloud} Account Preparation", f"Access to {cloud} Account"]
    if platform.startswith("Databricks"):
        rows += ["Databricks Account Preparation", "Access to Databricks Account"]
    return Phase("Prerequisites", [B(rows, fixed_week="0")])


def initial_phase(scale="normal"):
    a1, a2 = (1.0, 0.5) if scale == "normal" else (2.0, 1.0)  # long projects: bigger design + kickoff
    return Phase("Initial Phase", [
        B([T("Create Deployment Plan"), CU("Review and Approval Deployment Plan"), T("Create Design Document"),
           CU("Review and Approval Design Document"), CU("UAT Checklist")], arch=a1),
        B([T("Pre-Kickoff alignment"), T("Kick Off meeting")], arch=a2),
    ])


PLATFORM_SERVICES = {  # default one-row-per-service lists (references/task-catalog.md section 2)
    "AWS": ["VPC, Subnet, and Routing Table", "Internet & NAT Gateway", "Security Group",
            "IAM User, Role and Policies", "CloudWatch", "CloudTrail", "S3 Bucket"],
    "Databricks-on-AWS": ["VPC, Subnet, and Routing Table", "Internet & NAT Gateway", "IAM User, Role and Policies",
                          "S3 Bucket", "CloudWatch", "CloudTrail"],
    "Databricks-on-Azure": ["Resource Group, VNet and Subnets", "NAT Gateway", "Storage Account (ADLS Gen2)",
                            "Microsoft Entra ID roles and RBAC", "Azure Monitor and Activity Log", "Key Vault"],
    "Huawei": ["VPC, Subnet, and Security Group", "OBS Bucket", "IAM Users, Roles, and Policies",
               "CES, LTS, and CTS Monitoring and Audit"],
    "Alibaba": ["VPC, VSwitch, and Security Group", "NAT Gateway", "OSS Bucket", "RAM Users, Roles, and Policies",
                "CloudMonitor and ActionTrail"],
    "Azure": ["Resource Group, VNet and Subnets", "NAT Gateway", "Storage Account (ADLS Gen2)",
              "Microsoft Entra ID roles and RBAC", "Azure Monitor and Activity Log", "Key Vault"],
    "Snowflake": ["Snowflake Account and Role Hierarchy", "Virtual Warehouse and Resource Monitor",
                  "Storage Integration to Cloud Storage", "Network Policy", "User and Role Provisioning (SSO)"],
}
VENDOR = {"AWS": "AWS", "Databricks-on-AWS": "AWS", "Databricks-on-Azure": "Azure", "Huawei": "Huawei Cloud",
          "Alibaba": "Alibaba Cloud", "Azure": "Azure", "Snowflake": "Snowflake"}
DATABRICKS_ROWS = ["Databricks Workspace Setup", "User Access and Permissions Configuration",
                   "Configure Unity Catalog for governance", "Setup Databricks Warehouse",
                   "Provide data source connection for Databricks"]


def _prov_eng(n_services, scale):
    # Terraform makes provisioning fast: 0.5 md up to 14 services, 1.0 md for 15+ (Farhan, Nov 2026)
    base = 0.5 if n_services <= 14 else 1.0
    return base + (0.5 if scale == "large" else 0.0)


def provision_phases(platform, services=None, scale="normal"):
    """One row per service ('Create & Configure <service>'), then a Verify row."""
    services = list(services) if services else list(PLATFORM_SERVICES[platform])
    vendor = VENDOR[platform]
    rows = []
    if platform in ("AWS", "Databricks-on-AWS"):
        rows += [T("Create Terraform Template"), CU("Review and Approval Terraform Template by Customer")]
    rows += [_task(s) if not isinstance(s, str) else T(f"Create & Configure {s}") for s in services]
    phases = [Phase(f"Provision {vendor} Infrastructure", [
        B(rows, eng=_prov_eng(len(services), scale)),
        B([T(f"Verify {vendor} Infrastructure")], arch=0.5),
    ])]
    if platform.startswith("Databricks"):
        phases.append(Phase("Provision Databricks Infrastructure", [
            B(DATABRICKS_ROWS, eng=1.0),
            B([T("Verify Databricks Infrastructure")], arch=0.5),
        ]))
    return phases


# ----------------------------------------------------------------------------- DYNAMIC middle helpers
def source_connectivity_phase(method="Site-to-Site VPN", sources=None, extra_types=0, customer_wait_days=2,
                              guidance_md=0.5):
    """On-prem / cross-network sources. The network tasks are done by the customer, but an ICS Engineer still gives
    guidance and troubleshooting (guidance_md, default 0.5 md); the customer also adds waiting time."""
    sources = sources or ["source database"]
    eng = 1.0 + 0.5 * extra_types
    return Phase("Source Connectivity", [
        B([CU("Confirm source system access, credentials, and network path"),
           CS(f"Create & Configure {method}"), T(f"Validation {method}")], eng=guidance_md, wait=customer_wait_days),
        B([T(f"Setup connection to source: {', '.join(sources)}"),
           T("Validate extraction impact on the source production system")], arch=0.5, eng=eng),
    ])


def ingestion_phase(batch=None, stream=None, target="Bronze (raw) layer", initial_load_md=1.0,
                    mapping_md=(0.5, 0.5), tool="", name="Data Ingestion"):
    """Bronze ingestion. batch / stream = [(source name, complexity)], complexity = simple|medium|complex.
    Batch and streaming are separate row groups. Streaming ALWAYS adds Setup CDC + stream connector."""
    batch, stream = batch or [], stream or []
    via = f" using {tool}" if tool else ""
    blocks = [B([T("Listing data model mapping from source tables to target tables")], arch=mapping_md[0], eng=mapping_md[1])]
    for src, cx in batch:
        blocks.append(B([T(f"Create batch ingestion pipeline for {src} into {target}{via}")], eng=unit_md("pipeline", cx)))
    if batch:
        blocks.append(B([T("Configure incremental load logic where applicable"),
                         T("Implement error handling, retries, and logging in ingestion jobs")], eng=0.5))
    if stream:
        blocks.append(B([T("Setup CDC (change data capture) for streaming sources")], eng=1.0))
        for src, cx in stream:
            blocks.append(B([T(f"Create streaming ingestion pipeline for {src} into {target}")],
                            eng=max(unit_md("pipeline", cx), 1.0)))
        blocks.append(B([T("Setup stream connector and error management"), T("Monitor CDC latency and replication lag")], eng=1.0))
    blocks.append(B([T("Initial data load and data validation"), T("Validate Bronze data completeness (row counts against source)")],
                    eng=initial_load_md))
    return Phase(name, blocks)


def etl_phase(silver=None, gold=None, warehouse=None, schedule_md=0.5, name="Data Transformation (Silver and Gold)"):
    """Bronze/Silver/Gold are SEPARATE rows. silver = [(domain, cx)], gold = [(use case, cx)]. Gold follows use cases."""
    silver, gold = silver or [], gold or []
    blocks = [B([T("Define medallion structure (Bronze/Silver/Gold) and bucket / schema layout")], eng=0.5)]
    for dom, cx in silver:
        # Silver = cleaning / standardizing one domain, closer to a pipeline step than to a datamart
        blocks.append(B([T(f"Create Silver (cleaned, standardized) transformation for {dom}")], eng=unit_md("pipeline", cx)))
    for uc, cx in gold:
        blocks.append(B([T(f"Create Gold (aggregated datamart) for use case: {uc}")], eng=unit_md("model", cx)))
    if warehouse:
        blocks.append(B([T(f"Load Gold datamarts into {warehouse}")], eng=1.0))
    blocks.append(B([T("Configure ETL jobs and schedule pipelines")], eng=schedule_md))
    blocks.append(B([T("Data quality checks and master-data consistency checks"),
                     CU("Data quality validation with Customer")], arch=0.5, eng=0.5))
    return Phase(name, blocks)


def dashboard_phase(dashboards=None, tool="BI tool", refresh_note="", name="Dashboard Development", define_arch=0.0):
    """dashboards = [(dashboard name, complexity)]. Per dashboard: define layout + develop in ONE engineer block
    (AI-assisted, curve 0.5 / 1.0 / 2.0), then filters + refresh schedule, then validation with the customer.
    define_arch = Architect md for a dashboard with many components (0 for a simple PoC dashboard)."""
    dashboards = dashboards or [("dashboard", "medium")]
    blocks = []
    for d, cx in dashboards:
        blocks.append(B([T(f"Define dashboard layout, structure, components and calculated fields: {d}"),
                         T(f"Development {tool} dashboard: {d}")], arch=define_arch, eng=unit_md("dashboard", cx)))
    blocks.append(B([T(f"Configure filters, parameters, interactions and refresh schedule{refresh_note}")], eng=0.5))
    blocks.append(B([CU("Validate dashboard with Customer")], arch=0.5, eng=0.5))
    return Phase(name, blocks)


def governance_phase(items=None, name="Security and Access Control"):
    """items = [(task text, engineer md)] e.g. RBAC per persona, data masking, SSO. Waterfall: runs after the previous phase."""
    items = items or [("Configure role-based access control (RBAC) per persona", 0.5)]
    return Phase(name, [B([T(t)], eng=md) for t, md in items])


def sap_setup_phase(num_systems=1, provider="ICS"):
    """SAP ERP (ECC / S/4HANA / RISE) only. Not needed for SAP BW (JDBC / ODBC).
    The SAP Technical Consultant is billed at the Architect rate, so the mandays go in the Architect column.
    provider: ICS (full) | Customer (ICS md 0) | Customer+ICS (guidance)."""
    ics, cust, a = {"ICS": ("RA", "CI", 1.5), "Customer+ICS": ("C", "R", 0.5), "Customer": ("CI", "RA", 0.0)}[provider]
    blocks = []
    for i in range(1, num_systems + 1):
        sfx = f" (system {i})" if num_systems > 1 else ""
        blocks.append(B([Task(f"Setup SAP operational data queue using ODP{sfx}", ics, cust),
                         Task(f"Setup SAP OData services / CDS View to publish data{sfx}", ics, cust),
                         Task(f"Setup SAP data gateway using ODP and OData Services{sfx}", ics, cust)], arch=a))
    blocks.append(B([Task("Provide SAP connection to the platform", "CI", "RA")]))
    return Phase("SAP Setup (ERP only)", blocks)


def rows_phase(name, rows):
    """Free-form phase. rows = [(text, ics, cust, arch_md, eng_md)] - every row becomes its own block."""
    return Phase(name, [B([T(r[0], r[1], r[2])], arch=r[3], eng=r[4]) for r in rows])


# ----------------------------------------------------------------------------- locked BACK template
def tail_phases(kind="production", scale="normal", monitor_weeks=1):
    """PoC: POC Testing -> Go-Live + Rollback Plan -> Closure (PoC Report).
    Production: UAT + Validation -> Go-Live, Rollback -> Monitoring -> Closure. Everything is sequential (waterfall)."""
    large = scale == "large"
    ph = []
    if kind == "poc":
        ph.append(Phase("POC Testing", [B([CU("POC Testing")], arch=0.5, eng=0.5, elapsed=5)]))
        # a PoC go-live only hands the PoC environment over: Go-Live and Rollback Plan share one block of 0.5 / 0.5
        ph.append(Phase("Release and Go-Live", [B([CU("Go-Live"), T("Rollback Plan")], arch=0.5, eng=0.5)]))
    else:
        ph.append(Phase("UAT and Validation", [B([CU("UAT")], arch=0.5, eng=0.5, elapsed=3),
                                               B([CU("Validation")], arch=0.5, eng=0.5, elapsed=2)]))
        ph.append(Phase("Release and Go-Live", [B([CU("Go-Live")], arch=0.5, eng=0.5),
                                                B([T("Rollback Plan")], arch=0.5, eng=0.5)]))
        m = 2.0 + max(0, monitor_weeks - 1) * 1.0
        ph.append(Phase("Monitoring and Support", [
            B([T(f"Monitoring and Support After Go-Live ({monitor_weeks} week{'s' if monitor_weeks > 1 else ''})")],
              arch=m, eng=m, elapsed=DAYS_PER_WEEK * monitor_weeks)]))
    sharing = (2.0, 2.0) if large else ((0.5, 1.0) if kind == "production" else (0.5, 0.0))
    if kind == "production":
        first = B([T("Create Technical Documentation")], eng=2.0 if large else 1.0)
    else:
        first = B([T("Create PoC Report & Resource Termination")], eng=1.0 if large else 0.5)
    ph.append(Phase("Closure", [first, B([T("Handover & Sharing Session")], arch=sharing[0], eng=sharing[1]),
                                B([T("BAST - Project Closed")])]))
    return ph


# ----------------------------------------------------------------------------- scheduling
def schedule(phases, n_arch=1, n_eng=1):
    """WATERFALL: every block starts when the previous one ends (plus any customer wait); nothing runs in parallel in the
    task list. Returns total project weeks. Fills block.ws / block.we and phase.ws / phase.we (a phase spans its first
    block to its last block)."""
    cursor = 0.0
    for ph in phases:
        ph.ws = ph.we = None
        for b in ph.blocks:
            if b.fixed_week is not None:
                continue
            dur = max(b.arch / n_arch, b.eng / n_eng, b.elapsed)
            start = cursor + b.wait
            end = start + dur
            b.ws = int(start // DAYS_PER_WEEK + 1e-9) + 1
            b.we = max(b.ws, math.ceil(end / DAYS_PER_WEEK - 1e-9))
            cursor = end
            ph.ws = b.ws if ph.ws is None else min(ph.ws, b.ws)
            ph.we = b.we if ph.we is None else max(ph.we, b.we)
    return max(1, math.ceil(cursor / DAYS_PER_WEEK - 1e-9))


def check_waterfall(phases):
    """A phase may share the last week of the previous phase but must never start before it (no 1-2 after 2-3)."""
    issues, prev = [], None
    for ph in phases:
        if ph.ws is None:
            continue
        if prev is not None and ph.ws < prev.we:
            issues.append(f"phase '{ph.name}' starts in week {ph.ws}, before '{prev.name}' ends (week {prev.we}) - not sequential")
        prev = ph
    return issues


def week_label(b):
    if b.fixed_week is not None:
        return int(b.fixed_week)
    return b.ws if b.ws == b.we else f"{b.ws}-{b.we}"


def phase_week_label(ph):
    if ph.blocks and ph.blocks[0].fixed_week is not None:
        return int(ph.blocks[0].fixed_week)
    return ph.ws if ph.ws == ph.we else f"{ph.ws}-{ph.we}"


def assemble(spec):
    kind, scale, platform = spec.get("kind", "poc"), spec.get("scale", "normal"), spec["platform"]
    phases = [prerequisites_phase(platform), initial_phase(scale)]
    phases += provision_phases(platform, spec.get("services"), scale)
    phases += spec["middle"]
    phases += tail_phases(kind, scale, spec.get("monitor_weeks", 1))
    return phases


# ----------------------------------------------------------------------------- workbook
RED = PatternFill("solid", fgColor="EC1C24")
PAPER = PatternFill("solid", fgColor="F3F0E9")
WHITE_B = Font(color="FFFFFF", bold=True)
BOLD = Font(bold=True)
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)
THIN = Side(style="thin", color="D0D0D0")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def build(spec, out_path):
    """Build the .xlsx. Returns a summary dict (weeks, mandays, rupiah, benchmark warnings)."""
    phases = assemble(spec)
    kind, scale = spec.get("kind", "poc"), spec.get("scale", "normal")
    total_weeks = schedule(phases, spec.get("n_architect", 1), spec.get("n_engineer", 1))
    partner = spec.get("partner")

    wb = Workbook()
    ws = wb.active
    ws.title = "Timeline"
    ncol = 7 + (1 if partner else 0)
    c_week, c_arch, c_eng = (6 if partner else 5), (7 if partner else 6), (8 if partner else 7)
    months = round(total_weeks / 4.33, 1)

    ws.cell(1, 1, f"{spec['name']} - Timeline and Mandays").font = Font(bold=True, size=13, color="EC1C24")
    sub = (f"Platform: {spec['platform']}   |   Region: {spec.get('region', 'Jakarta (ap-southeast-3)')}   |   "
           f"Type: {'PoC' if kind == 'poc' else 'Production'}   |   Duration: {total_weeks} weeks (about {months} months)")
    ws.cell(2, 1, sub).font = Font(color="5A5852")

    # header (2 rows, like the house format)
    h = 4
    heads = {1: "NO", 2: "TASK LIST", 3: "RACI", c_week: "Timeline (Week)", c_arch: "Architect (Days)", c_eng: "Engineer (Days)"}
    for c, t in heads.items():
        ws.cell(h, c, t)
    ws.cell(h + 1, 3, "ICS")
    ws.cell(h + 1, 4, "Customer")
    if partner:
        ws.cell(h + 1, 5, partner)
    ws.merge_cells(start_row=h, start_column=3, end_row=h, end_column=4 + (1 if partner else 0))
    for c in (1, 2, c_week, c_arch, c_eng):
        ws.merge_cells(start_row=h, start_column=c, end_row=h + 1, end_column=c)
    for r in (h, h + 1):
        for c in range(1, ncol + 1):
            cell = ws.cell(r, c)
            cell.fill, cell.font, cell.alignment, cell.border = RED, WHITE_B, CENTER, BORDER

    row = h + 2
    first_data = row
    for pn, ph in enumerate(phases):
        ws.cell(row, 1, pn)
        ws.cell(row, 2, ph.name)
        for c in range(1, ncol + 1):
            ws.cell(row, c).fill, ws.cell(row, c).font, ws.cell(row, c).border = PAPER, BOLD, BORDER
        ws.cell(row, 1).alignment = CENTER  # phase number centered, not right-aligned
        row += 1
        # Timeline (Week): ONE merged cell per phase, spanning all of its activity rows
        n_act = sum(len(b.tasks) for b in ph.blocks)
        if n_act:
            ws.cell(row, c_week, phase_week_label(ph)).alignment = CENTER
            if n_act > 1:
                ws.merge_cells(start_row=row, start_column=c_week, end_row=row + n_act - 1, end_column=c_week)
        k = 0
        for b in ph.blocks:
            top = row
            for t in b.tasks:
                k += 1
                ws.cell(row, 1, f"{pn}.{k}")
                ws.cell(row, 2, t.text).alignment = LEFT
                ws.cell(row, 3, t.ics)
                ws.cell(row, 4, t.cust)
                if partner:
                    ws.cell(row, 5, t.partner)
                for c in range(1, ncol + 1):
                    ws.cell(row, c).border = BORDER
                    if c != 2:
                        ws.cell(row, c).alignment = CENTER
                row += 1
            bottom = row - 1
            if b.fixed_week is None:
                if b.arch:
                    ws.cell(top, c_arch, b.arch)
                if b.eng:
                    ws.cell(top, c_eng, b.eng)
            for c in (c_arch, c_eng):
                ws.cell(top, c).alignment = CENTER
                if bottom > top:
                    ws.merge_cells(start_row=top, start_column=c, end_row=bottom, end_column=c)
    last_data = row - 1

    # total row (total weeks in the Timeline column, like the references)
    ws.cell(row, 2, "Total").font = BOLD
    ws.cell(row, c_week, total_weeks).font = BOLD
    ws.cell(row, c_arch, f"=SUM({ws.cell(first_data, c_arch).coordinate}:{ws.cell(last_data, c_arch).coordinate})").font = BOLD
    ws.cell(row, c_eng, f"=SUM({ws.cell(first_data, c_eng).coordinate}:{ws.cell(last_data, c_eng).coordinate})").font = BOLD
    for c in (c_week, c_arch, c_eng):
        ws.cell(row, c).alignment = CENTER
    total_row = row
    ws.cell(row + 1, 2, f"Total duration: {total_weeks} weeks (about {months} months) counted from the kickoff meeting; week 0 = prerequisites.")
    ws.cell(row + 1, 2).font = Font(italic=True, color="5A5852")

    r = row + 3
    ws.cell(r, 1, "Note:").font = BOLD
    notes = ["The minimum chargeable period is half a day.",
             "Working hours are 09:00 to 18:00, Monday to Friday excluding public holidays.",
             "Out of working hours during a working week and Saturday is x 1.5.",
             "Out of working hours during a Sunday is x 2.",
             "Mandays are indicative; final figures are confirmed in the SoW."]
    for i, n in enumerate(notes, 1):
        ws.cell(r + i, 1, i)
        ws.cell(r + i, 2, n)
    r += len(notes) + 2
    if spec.get("assumptions"):
        ws.cell(r, 1, "Assumptions:").font = BOLD
        for i, a in enumerate(spec["assumptions"], 1):
            ws.cell(r + i, 1, i)
            ws.cell(r + i, 2, a).alignment = LEFT
        r += len(spec["assumptions"]) + 2

    # rate card block with live formulas
    ar = ws.cell(total_row, c_arch).coordinate
    er = ws.cell(total_row, c_eng).coordinate
    for j, t in enumerate(["No", "Title", "Unit", "Rate /Day", "Mandays", "Total"], 1):
        ws.cell(r, j, t).font = BOLD
    ws.cell(r + 1, 1, 1); ws.cell(r + 1, 2, "Technical Architect"); ws.cell(r + 1, 3, "Day")
    ws.cell(r + 1, 4, STANDARD_RATES["Technical Architect"]); ws.cell(r + 1, 5, f"={ar}"); ws.cell(r + 1, 6, f"=D{r+1}*E{r+1}")
    ws.cell(r + 2, 1, 2); ws.cell(r + 2, 2, "Engineer"); ws.cell(r + 2, 3, "Day")
    ws.cell(r + 2, 4, STANDARD_RATES["Engineer"]); ws.cell(r + 2, 5, f"={er}"); ws.cell(r + 2, 6, f"=D{r+2}*E{r+2}")
    ws.cell(r + 3, 2, "Subtotal").font = BOLD; ws.cell(r + 3, 6, f"=F{r+1}+F{r+2}").font = BOLD
    ws.cell(r + 4, 2, "PM (+30%)"); ws.cell(r + 4, 6, f"=F{r+3}*{PM_UPLIFT}")
    ws.cell(r + 5, 2, "GRAND TOTAL").font = BOLD; ws.cell(r + 5, 6, f"=F{r+3}+F{r+4}").font = BOLD
    for rr in range(r + 1, r + 6):
        for cc in (4, 6):
            ws.cell(rr, cc).number_format = '"Rp" #,##0'

    widths = {1: 7, 2: 78, 3: 10, 4: 11}
    for c in range(1, ncol + 1):
        ws.column_dimensions[ws.cell(1, c).column_letter].width = widths.get(c, 16)
    ws.freeze_panes = ws.cell(h + 2, 1)
    wb.save(out_path)

    # python-side totals for the summary (the sheet itself uses formulas)
    arch = sum(b.arch for ph in phases for b in ph.blocks)
    eng = sum(b.eng for ph in phases for b in ph.blocks)
    sub_total = arch * STANDARD_RATES["Technical Architect"] + eng * STANDARD_RATES["Engineer"]
    grand = sub_total * (1 + PM_UPLIFT)
    warn = []
    bm = BENCH.get((kind, scale))
    if bm:
        lo, hi = bm["weeks"]
        if not lo <= total_weeks <= hi:
            warn.append(f"duration {total_weeks} weeks is outside the typical {lo}-{hi} weeks for a {scale} {kind}")
        if not bm["arch"][0] <= arch <= bm["arch"][1]:
            warn.append(f"Architect {arch:g} md is outside the typical {bm['arch'][0]:g}-{bm['arch'][1]:g}")
        if not bm["eng"][0] <= eng <= bm["eng"][1]:
            warn.append(f"Engineer {eng:g} md is outside the typical {bm['eng'][0]:g}-{bm['eng'][1]:g}")
        if not bm["jt"][0] <= grand / 1e6 <= bm["jt"][1]:
            warn.append(f"value Rp{grand/1e6:.0f} jt is outside the typical Rp{bm['jt'][0]}-{bm['jt'][1]} jt")
    warn += check_waterfall(phases)
    return {"path": out_path, "weeks": total_weeks, "months": months, "architect_md": arch, "engineer_md": eng,
            "phase_weeks": [(ph.name, phase_week_label(ph)) for ph in phases],
            "subtotal": sub_total, "pm": sub_total * PM_UPLIFT, "grand_total": grand, "warnings": warn,
            "schedule": [(ph.name, [(b.tasks[0].text[:48], week_label(b), b.arch, b.eng) for b in ph.blocks]) for ph in phases]}


if __name__ == "__main__":
    demo = {
        "name": "DEMO - AWS Data Platform PoC", "platform": "AWS", "kind": "poc", "region": "Jakarta (ap-southeast-3)",
        "services": ["VPC, Subnet, and Routing Table", "Internet & NAT Gateway", "IAM User, Role and Policies", "CloudWatch",
                     "CloudTrail", "S3 Bucket", "Glue (Crawler, ETL, Data Catalog)", "Redshift"],
        "middle": [
            ingestion_phase(batch=[("Source A", "medium"), ("Source B", "simple")]),
            etl_phase(silver=[("domain 1", "medium")], gold=[("use case 1", "medium")], warehouse="Redshift"),
            dashboard_phase([("Management dashboard", "medium")], tool="Amazon Quick"),
        ],
        "assumptions": ["Demo only."],
    }
    s = build(demo, "/tmp/ics_timeline_demo.xlsx")
    print("built:", s["path"], "| weeks:", s["weeks"], "| A:", s["architect_md"], "E:", s["engineer_md"],
          "| grand: Rp{:,.0f}".format(s["grand_total"]), "| warnings:", s["warnings"])
