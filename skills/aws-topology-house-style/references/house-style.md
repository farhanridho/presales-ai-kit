# House style learned from the ICS topology corpus (6 Nov 2026)

## Source and limits
- 524 `.drawio` files (2,088 pages, about 132,000 cells) found by searching the Drive for `topology`, `.drawio` and every folder named `2. Topology` (816 folders). Siantar Top, Erela and `aws-drawio-topology.zip` were excluded because they were AI-generated.
- Authorship is unknown. Drive returns no owner for Shared Drive files, and only 3 to 4 files carry farhan.ridho@icscompute.com. So this is the ICS team house style as it appears in the folders shared with Farhan, not a proven "Farhan-only" style.
- Statistics come from the XML. Visual impressions come from two PNG exports only (a migration topology for MPM Rent and a landing-zone diagram). Nothing here was checked on a rendered screen.

## Numbers (counted, no judgement)
| Item | Finding |
|---|---|
| Icon size | resourceIcon at 78 x 78 px is by far the most common (about 9,900); smaller 30, 40, 20 px icons appear in dense diagrams; the team skill uses 48 |
| Icon label | below the icon, Helvetica default, 12 px, colour `#232F3E`; labels are short (median 11 characters) |
| Typical content | median 30 services and 18 groups per file |
| Edges | 89% `orthogonalEdgeStyle`; 87% default colour (black); 94% default width; 9% dashed; 58% use entry/exit ports; 35% have manual waypoints (not adopted, the team validator forbids them); only 1% carry a label |
| Legend | only 26 of 524 files (5%) have a Legend |
| Page | draw.io default 850 x 1100 for most files; grid 10 |
| Icon spacing inside subnets | median pitch 90 px between icons, quartiles 56 to 139; left padding about 57, top padding about 36 |

## Containers (most frequent style strings, copied into `scripts/house.py`)
- AWS Cloud: `group_aws_cloud_alt`, stroke `#232F3E`, label "AWS Cloud".
- Account: `group_account`, pink `#CD2264`, labels such as "AWS Account", "Production Account".
- Region: `group_region`, dashed teal `#00A4A6`, label "Jakarta Region (ap-southeast-3)" or "Singapore Region (ap-southeast-1)"; median size 750 x 520.
- VPC: `group_vpc2` purple `#8C4FFF`, label colour `#AAB7B8`, label "VPC" or "VPC Production"; median 580 x 381. The older grey `group_vpc` (`#879196`) is also common.
- Subnets: `group_security_group` with `grStroke=0`. Public = stroke `#7AA116`, fill `#F2F6E8`, font `#248814`. Private = stroke `#00A4A6`, fill `#E6F6F7`, font `#147EBA`. Median 170 x 130 (public) and 240 x 136 (private).
- On-premises: `group_corporate_data_center` (grey `#7D8998`), labels "On-Premise", "Customer Network", "Data Source"; `group_on_premise` (grey `#858B94`) is the second most common.
- Availability Zone: dashed grey `#545B64`, used rarely (34 groups); auto scaling group dashed orange `#D86613`.

## Naming
- Subnets: "Public subnet", "Private App Subnet", "Private Data Subnet", "Data Subnet", "App Subnet" (the corpus also contains typos such as "Pulic Subnet", which are not copied).
- Abbreviations on icons: IGW, NAT GW, CGW, TGW Attachment, VPN Site to Site, S3, IAM, CloudTrail, CloudWatch, KMS.
- EC2 servers are often labelled with a number or server name rather than the word "EC2" (seen in the MPM Rent PNG).

## Visual patterns seen in the two PNGs only
- Hierarchy AWS Cloud > AWS Account > VPC > Availability Zone > named subnets; the standby AZs are drawn with faded content.
- On-premises sits on the left, AWS on the right; red dashed lines for migration or replication traffic.
- Landing-zone diagrams use one account box per account, with a legend box at the top right.

## How the new skill differs from the team skill
Same icon catalog (read from `aws-drawio-topology/references/aws-catalog.json`), but 78 px icons, the corpus group styles above, plain default edges, short corpus-style labels and no title or legend unless the diagram needs one.
