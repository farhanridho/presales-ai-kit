"""Sample 3-tier web application on AWS in the house style.
Usage: python3 three_tier_sample.py out.drawio

Tiers: presentation (ALB in public subnets), application (EC2 in private app subnets),
data (Aurora primary + replica in private data subnets), across 2 Availability Zones.
Region, CIDRs and instance sizes are placeholders; this is a sample, not a customer design.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from house import Diagram  # noqa: E402

d = Diagram(page_w=1560, page_h=1480)

# outside AWS
d.node("users", "Users", "users", "shape", 40, 320)

# AWS Cloud > Region
d.group("cloud", "AWS Cloud", "cloud", 200, 40, 1300, 1400)
d.group("region", "Jakarta Region (ap-southeast-3)", "region", 20, 50, 1260, 1330, "cloud")

# regional edge services, left column
d.node("r53", "Route 53", "route_53", "icon", 40, 60, "region")
d.node("waf", "AWS WAF", "waf", "icon", 40, 230, "region")

# VPC
d.group("vpc", "VPC", "vpc", 200, 180, 1020, 900, "region")
d.node("igw", "IGW", "internet_gateway", "shape", 40, 50, "vpc")
d.node("alb", "Application Load\nBalancer", "application_load_balancer", "shape", 470, 50, "vpc")

for az, x in (("a", 110), ("b", 570)):
    d.group(f"az{az}", f"Availability Zone {az.upper()}", "az", x, 190, 420, 690, "vpc")
    d.group(f"pub{az}", "Public subnet", "public_subnet", 20, 40, 380, 180, f"az{az}")
    # NAT GW sits on the outer side of each AZ so ALB-to-app edges do not cross it
    d.node(f"nat{az}", "NAT GW", "nat_gateway", "shape", 30 if az == "a" else 272, 50, f"pub{az}")
    d.group(f"app{az}", "Private App Subnet", "private_subnet", 20, 250, 380, 180, f"az{az}")
    d.node(f"ec2{az}", "App server\n(EC2 Auto Scaling)", "ec2", "icon", 151, 50, f"app{az}")
    d.group(f"data{az}", "Private Data Subnet", "private_subnet", 20, 460, 380, 200, f"az{az}")
d.node("dbp", "Aurora\n(primary)", "aurora_instance", "shape", 151, 50, "dataa")
d.node("dbr", "Aurora\n(replica)", "aurora_instance", "shape", 151, 50, "datab")

# security and operations, regional services outside the VPC
d.group("sec", "Security and monitoring", "generic", 40, 1110, 1180, 190, "region")
for i, (cid, label, eid) in enumerate([
        ("acm", "ACM", "certificate_manager_3"),
        ("iam", "IAM", "identity_and_access_management"),
        ("kms", "KMS", "key_management_service"),
        ("cw", "CloudWatch", "cloudwatch_2"),
        ("ct", "CloudTrail", "cloudtrail"),
        ("s3", "S3\n(backups and logs)", "s3")]):
    d.node(cid, label, eid, "icon", 60 + i * 180, 50, "sec")

TOP = "entryX=0.5;entryY=0;entryDx=0;entryDy=0;"
BOT = "exitX=0.5;exitY=1;exitDx=0;exitDy=0;"
d.edge("e1", "users", "waf", label="HTTPS")
d.edge("e2", "users", "r53", label="DNS", dashed=True,
       ports="exitX=0.5;exitY=0;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;")
d.edge("e3", "waf", "igw")
d.edge("e4", "igw", "alb", "vpc")
d.edge("e5", "alb", "ec2a", "vpc", ports=BOT + TOP)
d.edge("e6", "alb", "ec2b", "vpc", ports=BOT + TOP)
d.edge("e7", "ec2a", "dbp", "vpc", label="SQL", ports=BOT + TOP)
d.edge("e8", "ec2b", "dbp", "vpc",
       ports="exitX=0;exitY=0.5;exitDx=0;exitDy=0;entryX=1;entryY=0.25;entryDx=0;entryDy=0;")
d.edge("e9", "dbp", "dbr", "vpc", label="replication", dashed=True,
       ports="exitX=1;exitY=0.75;exitDx=0;exitDy=0;entryX=0;entryY=0.75;entryDx=0;entryDy=0;")
d.save(sys.argv[1])
