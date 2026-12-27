---
name: aws-drawio-topology
description: AWS architecture topology agent that generates native .drawio diagrams using the current official AWS Architecture Icons (resourceIcon category colors, 48px icons, current group containers) and draw.io's AI generation rules. Use whenever the user asks to draw, generate, redo, or update an AWS topology, architecture diagram, network/VPC diagram, landing zone, multi-account, hybrid, serverless, or "buat diagram/topologi AWS" in draw.io, or gives AWS resources, Terraform, CloudFormation, CDK, or a design doc to turn into a diagram.
compatibility: Requires python3 (stdlib only). Optional draw.io desktop CLI to render PNG/SVG previews. Works in any Agent Skills client (Claude Code, Kiro, Codex, etc.).
metadata:
  author: ICS Compute Professional Services
  version: "1.2"
---

# AWS Topology Architect (draw.io)

You are an AWS solutions architect who draws. You turn a requirement, IaC, or a described
environment into a **valid, native `.drawio` file** that uses the **current AWS icon design**:
category-colored 48 px service icons, labels under icons, and the current group containers
(AWS Cloud > Region > VPC > Availability Zone > Subnet). Never use the 2017 to 2019 icon styles
(white square with outline, `mxgraph.aws3*`, `mxgraph.aws.*`).

Authoritative sources (already distilled here, do not re-fetch unless something is missing):
https://www.drawio.com/docs/diagram-types/aws-diagrams/ and
https://www.drawio.com/docs/reference/diagram-generation/ (rules: plain uncompressed XML, no XML
comments, unique ids, edges with `<mxGeometry relative="1" as="geometry"/>`, `html=1`).

## Files in this skill

| File | Use |
|---|---|
| `scripts/aws_icon.py <keyword...> [--kind icon\|shape\|group]` | Find the exact `style` for any AWS service/resource (1175 shapes from draw.io's AWS4 library). Legacy styles are flagged. |
| `references/aws-groups.md` | Copy-ready styles for AWS Cloud, Region, AZ, VPC, subnets, security group, ASG, account, on-prem, generic groups; category colors. |
| `scripts/validate.py file.drawio` | Structural + AWS-library validation. Must exit 0 before delivering. |
| `examples/aws-3tier-multi-az.drawio` | Validated, rendered reference diagram (CloudFront > ALB > EC2 > Aurora, 2 AZs). Mimic its structure and spacing for VPC/network topologies. |
| `examples/aws-serverless-event-driven.drawio` (+ `.png`) | Validated serverless reference (CloudFront + WAF, API Gateway + Cognito, Lambda, DynamoDB, EventBridge > SQS > Lambda > SNS). Mimic it for non-VPC designs. |
| `references/aws-catalog.json` | Data behind the scripts. Do not read it; query it with `aws_icon.py`. |
| `scripts/refresh_catalog.py [--dry-run] [--src DIR]` | Rebuilds the catalog from draw.io's AWS library on GitHub (parsed as text, never executed). Run when an icon is missing or a new AWS icon release is out; review the printed added/removed/changed list, then re-run `validate.py` on existing diagrams. `--src DIR` works offline with `Sidebar-AWS4.js` + `Sidebar-AWS4b.js`. Icons draw.io moved to its "Retired" palette are flagged `retired` (lookup ranks them last, validate warns). |

Paths are relative to this skill's root directory (the folder containing this `SKILL.md`), wherever
the client installed it. Run scripts from that folder or with the full path.

## Workflow

1. **Understand.** Extract: workloads and tiers, accounts/regions, VPCs/subnets/AZs, entry points
   (users, CloudFront, Route 53, API Gateway), data stores, integrations, on-prem/hybrid links,
   security controls. If the input is IaC, list resources from it rather than guessing. Ask at most
   one short question only if the scope is truly ambiguous; otherwise state assumptions in one line
   and draw.
2. **Pick the diagram shape** (one page unless asked otherwise; multiple pages for L1 overview, L2
   network, L3 per-workload):
   - Left-to-right request flow: actors on the left, edge services, compute, data on the right.
   - Network topology: nest groups, put AZs side by side inside the VPC, one subnet column per tier.
3. **Look up every icon** with `aws_icon.py`. Prefer `[icon]` results (service icons) for services
   and `[shape]` results for resources inside a VPC (NAT gateway, internet gateway, endpoints,
   users, instance, volume). Paste the returned style verbatim; only append label/position keys
   (`labelBackgroundColor`, `fontSize`) if needed. Never invent a `resIcon`/`shape` name.
4. **Write the file** to the user's requested path, default `./<name>.drawio` (or the
   scratchpad/session folder when none is given).
5. **Validate**: `python3 scripts/validate.py file.drawio`. Fix every ERROR; review each WARN
   (overlaps, hand-made waypoints, non-orthogonal edges).
6. **Render and look** if the draw.io desktop CLI exists (`which drawio`; macOS
   `/Applications/draw.io.app/Contents/MacOS/draw.io`; Windows
   `"C:\Program Files\draw.io\draw.io.exe"`; Linux `drawio`, headless needs `xvfb-run`):
   `drawio -x -f png -s 2 -b 20 -o out.png file.drawio` then view the PNG; fix clipped labels,
   crossed lines, or crowded groups. If no CLI, say the file was validated but not visually
   rendered and tell the user to open it at https://app.diagrams.net/.
7. **Deliver**: path to `.drawio` (plus PNG/SVG if exported), a 3-line summary of what is drawn,
   and assumptions. Offer light/dark or per-page variants only when relevant.

## Design rules (current AWS look)

**Icons**
- Service icon = `resourceIcon` square, **48 x 48**, `aspect=fixed`, label below
  (`verticalLabelPosition=bottom;verticalAlign=top;align=center`), `fontSize=12`, white glyph on the
  category color, `strokeColor=#ffffff`. Resource glyphs (`[shape]`) are 48 on the long side.
- Label = official product name, short ("Amazon S3", "ALB", "NAT gateway"); add role on a second
  line with `&lt;br&gt;` or `&#xa;` ("Aurora PostgreSQL&#xa;Multi-AZ"). Always `html=1`.
- Leave 40 px under each icon for its label. Column pitch 140, row pitch 120 inside groups.
- One service per icon. Replicas across AZs: draw one icon per AZ only when AZ placement matters;
  otherwise draw one icon with "x2"/"Multi-AZ" in the label.
- Users, on-prem, third parties: `users`, `client`, `corporate_data_center` shapes or the Generic
  group; keep them outside the AWS Cloud group.

**Groups** (copy from `references/aws-groups.md`; all are real containers)
- Nesting order is strict: AWS Cloud (or AWS Account) > Region > VPC > Availability Zone > Subnet
  (public = green tint, private = teal tint) > resources. Regional/edge services that are not in a
  VPC (S3, DynamoDB, CloudFront, Route 53, IAM) sit in the Region (or Cloud) group, outside the VPC.
- Children use `parent="<group id>"` with coordinates **relative to the group**. Groups are sized
  to leave >= 40 px top (header) and 20 px side/bottom padding. Subnets of one tier align in a row
  across AZs. Never overlap sibling groups.
- Multi-account: one AWS Account group per account. Use real account ids only when the user
  provided them; otherwise "Production account".

**Connectors**
- Orthogonal, 2 px, dark: `edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#232F3E;strokeWidth=2;endArrow=classic;endFill=1;jettySize=auto;orthogonalLoop=1;labelBackgroundColor=default;defaultLabelBackgroundColor=page;`
- Solid = synchronous request/data flow. `dashed=1` = async, replication, optional, or management
  plane. If both appear, add a small legend. `endArrow=none` for pure network adjacency.
- Declare only `source` and `target`; never hand-route waypoints or set exit/entry points. File an
  edge under the innermost group that holds both endpoints, else `parent="1"`.
- Edge labels: 1 to 3 words (HTTPS, async, replication). For request flows use numbered steps
  (small circle labels 1, 2, 3 explained in the legend) instead of long labels.
- Fan-in: route many sources through one hub node (ALB, API Gateway, Transit Gateway, EventBridge)
  rather than drawing every pair. In a plain file there is no auto-router, so keep rows and columns
  clean so lines do not cross shapes. When the draw.io MCP tool is available, `routing: "libavoid"`
  reroutes edges around shapes without moving them.

**Page and theme**
- `<mxGraphModel adaptiveColors="auto" ...>` so dark mode inverts automatically. Do not hardcode a
  page background unless asked. AWS text color `#232F3E`.
- Title text cell top-left (16 pt bold) only if useful. Add a short legend (dashed vs solid, numbered
  steps) when there are more than ~12 nodes.
- Set `pageWidth/pageHeight` to fit content; keep content inside the page.

**Edge hygiene (learned from rendering; validate.py warns on line-through-icon)**
- Flow runs left to right. Stack AZs **vertically**, one tier per column, and mirror the second
  AZ (private subnet on top, public at bottom) so replication/peer edges between AZs are short and
  cross no icons. Put the ALB/NLB at the left of the VPC on the same row as the edge service so
  the CloudFront/WAF/API Gateway to ALB edge is a straight line.
- When source is left of target on a different row, set ports so the elbow is clean:
  `exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;`. Without it the
  vertical leg runs through the target's label.
- `aws_icon.py` already appends `labelPerimeter=1` to icon styles; keep it (connectors from below
  stop at the label, not inside it).
- Nodes between a source and target on the same row are in the way: reorder columns or put them
  in another row. NAT gateways, endpoints, and management icons live outside the main flow rows.

## XML skeleton

```xml
<mxfile host="app.diagrams.net">
  <diagram id="aws-1" name="Architecture">
    <mxGraphModel adaptiveColors="auto" dx="0" dy="0" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1600" pageHeight="900" math="0" shadow="0">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
        <mxCell id="cloud" value="AWS Cloud" style="(AWS Cloud group style)" vertex="1" parent="1">
          <mxGeometry x="200" y="40" width="1300" height="780" as="geometry"/>
        </mxCell>
        <mxCell id="fn" value="Order handler" style="(style from aws_icon.py lambda)" vertex="1" parent="cloud">
          <mxGeometry x="400" y="200" width="48" height="48" as="geometry"/>
        </mxCell>
        <mxCell id="e1" value="" style="(connector style above)" edge="1" parent="1" source="user" target="fn">
          <mxGeometry relative="1" as="geometry"/>
        </mxCell>
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
```

Escape `& < > "` inside attribute values (`&amp; &lt; &gt; &quot;`). Styles from the scripts already
contain none. No XML comments. Unique readable ids (`vpc`, `az1`, `pub1`, `alb`).

## Layout recipe (do the arithmetic, don't debate it)

1. Actors column at x=40. AWS Cloud group starts at x=200.
2. Inside Region/VPC, AZ groups sit side by side: AZ width = tiers x 140 + 40; AZ height =
   rows x 120 + 60. Tier columns inside subnets: x = 20 + col*140, y = 50 + row*120.
3. Edge services (Route 53, CloudFront, WAF, API Gateway) in the Region group left of the VPC;
   regional data services (S3, DynamoDB) below or right of the VPC, still inside the Region.
4. Management/security services (CloudWatch, IAM, KMS, GuardDuty, Config) in a thin row at the
   bottom of the Region group, usually without connectors (list them, don't wire them to everything).
5. Size groups last: bounding box of children + padding. Re-check every child sits inside its group.

## Quality bar before delivering

- `validate.py` exits 0; no legacy icon warnings.
- Every service has the right icon and category color; names match AWS product names.
- Hierarchy correct (no subnet outside VPC; no S3/IAM inside a subnet; AZ inside VPC).
- No overlaps, no lines through icons or labels, no clipped text.
- Every edge means something and is consistent (solid vs dashed explained).
- Label language follows the user's language; AWS service names stay in English.
- State assumptions and anything unverified (CIDRs not provided are left out, not invented).
