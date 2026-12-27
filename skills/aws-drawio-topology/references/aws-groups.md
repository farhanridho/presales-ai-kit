# AWS group styles (draw.io, current AWS architecture-icon design)

Source: draw.io `Sidebar-AWS4.js` "AWS / Groups". Every group is a container: add
`container=1;pointerEvents=0;collapsible=0;recursiveResize=0;` and fill `points=[...]` is optional.
Children use `parent="<group id>"` with coordinates relative to the group. Group title = `value`.
Small corner icon is 32 px; keep 40 px of top padding so children clear the header.

Prefix used by the five "icon" groups below (call it `G`):
`sketch=0;outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;fontSize=12;fontStyle=0;container=1;pointerEvents=0;collapsible=0;recursiveResize=0;`

| Group | Style (append to G where marked) |
|---|---|
| AWS Cloud | G + `shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_aws_cloud;strokeColor=#232F3E;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;fontColor=#232F3E;dashed=0;` (`group_aws_cloud_alt` = logo variant) |
| Region | G + `shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_region;strokeColor=#00A4A6;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;fontColor=#147EBA;dashed=1;` |
| Availability Zone (no icon) | `fillColor=none;strokeColor=#147EBA;dashed=1;verticalAlign=top;fontStyle=0;fontColor=#147EBA;whiteSpace=wrap;html=1;container=1;pointerEvents=0;collapsible=0;recursiveResize=0;` |
| VPC | G + `shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_vpc2;strokeColor=#8C4FFF;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;fontColor=#AAB7B8;dashed=0;` |
| Public subnet | G + `shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_security_group;grStroke=0;strokeColor=#7AA116;fillColor=#F2F6E8;verticalAlign=top;align=left;spacingLeft=30;fontColor=#248814;dashed=0;` |
| Private subnet | G + `shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_security_group;grStroke=0;strokeColor=#00A4A6;fillColor=#E6F6F7;verticalAlign=top;align=left;spacingLeft=30;fontColor=#147EBA;dashed=0;` |
| Security group (no icon) | `fillColor=none;strokeColor=#DD3522;verticalAlign=top;fontStyle=0;fontColor=#DD3522;whiteSpace=wrap;html=1;container=1;pointerEvents=0;collapsible=0;recursiveResize=0;` |
| Auto Scaling group | G + `shape=mxgraph.aws4.groupCenter;grIcon=mxgraph.aws4.group_auto_scaling_group;grStroke=1;strokeColor=#D86613;fillColor=none;verticalAlign=top;align=center;fontColor=#D86613;dashed=1;spacingTop=25;` |
| AWS Account | G + `shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_account;strokeColor=#CD2264;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;fontColor=#CD2264;dashed=0;` |
| Corporate data center | G + `shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_corporate_data_center;strokeColor=#7D8998;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;fontColor=#5A6C86;dashed=0;` |
| Server contents / on-premises | same with `grIcon=mxgraph.aws4.group_on_premise` |
| EC2 instance contents | G + `shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_ec2_instance_contents;strokeColor=#D86613;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;fontColor=#D86613;dashed=0;` |
| Step Functions workflow | G + `shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_aws_step_functions_workflow;strokeColor=#CD2264;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;fontColor=#CD2264;dashed=0;` |
| Generic group (dashed) | `fillColor=none;strokeColor=#5A6C86;dashed=1;verticalAlign=top;fontStyle=0;fontColor=#5A6C86;whiteSpace=wrap;html=1;container=1;pointerEvents=0;collapsible=0;recursiveResize=0;` |
| Generic group (filled) | `fillColor=#EFF0F3;strokeColor=none;dashed=0;verticalAlign=top;fontStyle=0;fontColor=#232F3D;whiteSpace=wrap;html=1;container=1;pointerEvents=0;collapsible=0;recursiveResize=0;` |

Other groups (Beanstalk, Spot Fleet, IoT Greengrass, ...): `python3 scripts/aws_icon.py <name> --kind group`.

## Category colors (resourceIcon fillColor, current palette)

| Category | Fill |
|---|---|
| Compute, Containers | `#ED7100` |
| Storage | `#7AA116` |
| Database | `#C925D1` |
| Networking & Content Delivery, Analytics | `#8C4FFF` |
| Security, Identity & Compliance | `#DD344C` |
| App Integration, Management & Governance | `#E7157B` |
| AI / ML, Business Apps, End-user, IoT | `#01A88D` (always take the exact value from `aws_icon.py`) |
