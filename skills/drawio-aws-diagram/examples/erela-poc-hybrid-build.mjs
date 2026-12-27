// Erela POC — on-premises sources to AWS data platform (Jakarta). type "hybrid". NO hardcoded coords.
import { writeFileSync } from "node:fs";
import { Diagram, group, frame, grid, icon, box, band, phantom, renderTree } from "drawio-ai-kit";

const d = new Diagram("hybrid");
const onp = (id, label) => box(id, label, { w: 190, h: 52, fill: "#FFFFFF", stroke: "#666666" });

// ---- left: on-premises data center (non-AWS components as plain boxes) ----
const onprem = group("onprem", "group_corporate_data_center", "On-premises data center", { dir: "row", gap: 70, align: "center" }, [
  phantom("srcs", "", { dir: "col", gap: 22, header: 0 }, [
    onp("op_ifs", "IFS ERP (supply chain)"),
    onp("op_ora", "Oracle database"),
    onp("op_prod", "Production application"),
  ]),
  icon("op_cgw", "customer_gateway", "Customer Gateway"),
]);

// ---- middle: connectivity ----
const link = phantom("conn", "", { dir: "col", gap: 40, header: 0 }, [
  icon("vpn", "site_to_site_vpn", "Site-to-Site VPN"),
]);

// ---- right: AWS Cloud / Region ap-southeast-3 (Jakarta) ----
const ingest = grid("ingest", null, "Ingestion and ETL", { cols: 1, gap: 44 }, [
  icon("vgw", "vpn_gateway", "Virtual Private Gateway"),
  icon("glue", "glue", "AWS Glue"),
  box("mkt", "Marketing data (already on AWS)", { w: 170, h: 50, fill: "#FFFFFF", stroke: "#666666" }),
]);

const lake = grid("lake", null, "Amazon S3 data lake", { cols: 1, gap: 44 }, [
  icon("bronze", "s3", "Bronze (raw)"),
  icon("silver", "s3", "Silver (cleaned)"),
  icon("gold", "s3", "Gold (business-ready)"),
]);

const serve = grid("serve", null, "Analytics and dashboards", { cols: 1, gap: 44 }, [
  icon("rs", "redshift", "Redshift Serverless"),
  icon("qs", "quicksight", "QuickSight"),
]);

const gov = band("gov", "Security and cost control", [
  icon("kms", "key_management_service", "KMS"),
  icon("iam", "identity_and_access_management", "IAM"),
  icon("ct", "cloudtrail", "CloudTrail"),
  icon("cw", "cloudwatch_2", "CloudWatch"),
]);

const cloud = group("cloud", "group_aws_cloud_alt", "AWS Cloud (new account)", { dir: "col", gap: 24 }, [
  group("region", "group_region", "Region ap-southeast-3 (Jakarta)", { dir: "col", gap: 20 }, [
    phantom("flow", "", { dir: "row", gap: 60, align: "center", header: 0 }, [ingest, lake, serve]),
    gov,
  ]),
]);

const tree = phantom("root", "", { dir: "row", gap: 90, align: "center", header: 0, pad: 10 },
  [onprem, link, cloud]);

renderTree(d, tree, [40, 80]);
d.title("Erela POC — data platform on AWS (on-premises to AWS, Jakarta)");

// sources -> customer gateway -> VPN -> virtual private gateway -> Glue
d.link("op_ifs", "op_cgw");
d.link("op_ora", "op_cgw");
d.link("op_prod", "op_cgw");
d.link("op_cgw", "vpn", "IPsec tunnel");
d.link("vpn", "vgw");
d.link("vgw", "glue");
d.link("mkt", "glue");
// data lake flow (solid lines; short vertical edges carry no label)
d.link("glue", "bronze", "land");
d.link("bronze", "silver");
d.link("silver", "gold");
// serving
d.link("gold", "rs", "load");
d.link("rs", "qs");

const res = d.validate();
console.log("VALIDATE:", JSON.stringify({ ok: res.ok, errors: res.errors, warnings: res.warnings, advice: res.audit.advice }));
writeFileSync(new URL("./Erela-POC-AWS.drawio", import.meta.url), d.mxfile("Erela POC AWS"));

// Self-check tail (added by `drawio-ai scaffold`): one run = build + validate + render + issues.
import { execFileSync as __exec } from "node:child_process";
// `drawio-ai run` sets DRAWIO_AI_CLI, so this works even when drawio-ai is not on PATH
const __cli = (a) => process.env.DRAWIO_AI_CLI
  ? __exec(process.execPath, [process.env.DRAWIO_AI_CLI, ...a], { encoding: "utf8" })
  : __exec("drawio-ai", a, { encoding: "utf8" });
const __f = new URL("./Erela-POC-AWS.drawio", import.meta.url).pathname;
try {
  console.log(__cli(["render", __f, "--check", "-o", __f + ".png"]).trim());
} catch (e) { console.error("RENDER-SKIPPED:", String(e.message).split("\n")[0]); }
