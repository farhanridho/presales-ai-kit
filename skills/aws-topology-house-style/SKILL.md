---
name: aws-topology-house-style
description: "Draw AWS architecture and topology diagrams (.drawio) in the ICS house style learned from 524 existing ICS topology files: 78 px icons, AWS Cloud > Region > VPC > subnets, plain orthogonal edges, short labels. Default for any AWS, VPC, hybrid, landing zone, serverless or data pipeline diagram, even when draw.io is not mentioned. Use when asked to draw, redo or update an architecture diagram, topology or network diagram, or in Indonesian: bikin topologi AWS, gambar arsitektur. Validate the result with the scripts in this skill."
---

# AWS topology in the ICS house style

## When to use
Every request to draw, redo or revise an AWS architecture or topology diagram. For non-AWS clouds, BPMN or auto-layout use `drawio-ai-kit` (see skill `drawio-aws-diagram`). Diagrams inside PPT slides stay plain native boxes unless Farhan asks for AWS icons.

## Workflow
1. Read `references/house-style.md` (what the corpus does, with counts). Read `examples/erela_v5.py` for a worked layout.
2. Find icon ids with the team tool: `python3 ~/.kiro/skills/aws-drawio-topology/scripts/aws_icon.py <keyword> [--kind icon|shape]`. Use `[shape]` entries for Customer Gateway, Virtual Private Gateway, Servers and Endpoints (the `[icon]` versions are legacy). QuickSight is retired, use `quick_suite`.
3. Write a short generator with `scripts/house.py` (`Diagram.group`, `node`, `box`, `edge`, `save`). Do not hand-write XML.
4. Run the team validator: `python3 ~/.kiro/skills/aws-drawio-topology/scripts/validate.py out.drawio`, it must exit 0 with no warnings left unexplained. Optionally run `drawio-ai validate out.drawio --strict`.
5. Upload to Drive (`ICS Data Analytics` > project subfolder) under a new name (v5, v6), never overwrite. Give File ID and the `drive.google.com/file/d/<ID>/view` pattern.
6. Run the Well-Architected review when the diagram is a new customer topology (skill `aws-well-architected-review`, helpers in `drawio-aws-diagram/scripts`).
7. Say what was and was not checked: there is no renderer on this host, so layout (overlaps, label collisions) is unseen; ask for a screenshot and fix from it.

## Layout recipe (78 px icons)
- Icon pitch 150 px horizontally, 130 px vertically (labels take two lines). The corpus median pitch is a tighter 90, use it only in dense subnets.
- Main flow on one horizontal row; on-premises on the left, AWS Cloud on the right, VPN/Direct Connect icon in the gap between them.
- Nesting: AWS Cloud > (Account) > Region > VPC > subnets. Services that are not in a VPC (S3, QuickSight, IAM, KMS, CloudTrail, CloudWatch, Budgets) sit in the Region, outside the VPC. Glue with a VPC connection and Redshift Serverless are placed in private subnets.
- Align a source and its target on the same column for vertical edges (straight line, label sits on a straight segment).
- Subnet group about 170 x 180 for one 78 px icon with a two-line label (header 30, icon at y 40).
- Do not invent CIDRs, account ids or AZ counts. Leave them out and list them as open questions.
- No title and no legend by default (95% of the corpus has none). Add a legend only when two or more line types need explaining.
- Edges: library default (plain orthogonal, default colour, default arrow), no waypoints. Dashed only for VPN/encryption/management or replication. Labels only when the protocol matters (IPsec, HTTPS, JDBC).
- Labels: short and corpus-like (IGW, NAT GW, CGW, S3, KMS); multi-line labels use a real line break (`\n`) in the generator, the library encodes it.
- Check that a dashed management edge does not pass through a node center-to-center; the team validator warns about it. Fix by aligning the source under the target group's center and making the group tall enough that its center is not on top of a child icon.

## Rollback
The team skill `aws-drawio-topology` is kept unchanged as the fallback.

## Not done / limits
Authorship of the corpus is unknown (Drive shows no owner on Shared Drive files), so this is the team's style, not a proven personal one. Only two exported PNGs were looked at visually.
