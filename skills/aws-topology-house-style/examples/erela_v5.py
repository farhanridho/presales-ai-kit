"""Erela POC in the learned house style (v5). Usage: python3 erela_v5.py out.drawio"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from house import Diagram  # noqa: E402

d = Diagram(page_w=1650, page_h=1200)

# on-premises, left
d.group("onprem", "On-Premise", "onprem", 40, 100, 300, 520)
d.node("ifs", "IFS ERP\n(supply chain)", "servers", "shape", 20, 50, "onprem")
d.node("ora", "Oracle database", "servers", "shape", 20, 180, "onprem")
d.node("prod", "Production\napplication", "servers", "shape", 20, 310, "onprem")
d.node("cgw", "Customer gateway", "customer_gateway", "shape", 190, 180, "onprem")
d.node("vpn", "Site-to-Site VPN", "site_to_site_vpn", "icon", 400, 280)

# AWS cloud > region > VPC
d.group("cloud", "AWS Cloud", "cloud", 540, 120, 1040, 990)
d.group("region", "Jakarta Region (ap-southeast-3)", "region", 20, 50, 1000, 920, "cloud")
d.group("vpc", "VPC", "vpc", 20, 40, 804, 240, "region")
d.node("vgw", "Virtual private\ngateway", "vpn_gateway", "shape", 20, 70, "vpc")
d.group("subg", "Private App Subnet", "private_subnet", 130, 30, 170, 180, "vpc")
d.node("glue", "AWS Glue\n(VPC connection)", "glue", "icon", 46, 40, "subg")
d.node("s3ep", "S3 gateway\nendpoint", "endpoints", "shape", 350, 70, "vpc")
d.group("subr", "Private Data Subnet", "private_subnet", 604, 30, 170, 180, "vpc")
d.node("rs", "Redshift\nServerless", "redshift", "icon", 46, 40, "subr")

# regional services outside the VPC
d.node("qs", "Amazon QuickSight", "quick_suite", "icon", 870, 110, "region")
d.group("lake", "Amazon S3 data lake", "generic", 330, 340, 458, 300, "region")
d.node("bronze", "Bronze\n(raw)", "s3", "icon", 40, 40, "lake")
d.node("silver", "Silver\n(cleaned)", "s3", "icon", 190, 40, "lake")
d.node("gold", "Gold\n(business-ready)", "s3", "icon", 340, 40, "lake")
d.box("mkt", "Marketing data\n(already on AWS)", 160, 400, 150, 60, "region")

d.group("sec", "Security and cost control", "generic", 40, 700, 748, 190, "region")
d.node("iam", "IAM", "identity_and_access_management", "icon", 30, 50, "sec")
d.node("ct", "CloudTrail", "cloudtrail", "icon", 180, 50, "sec")
d.node("cw", "CloudWatch", "cloudwatch_2", "icon", 330, 50, "sec")
d.node("kms", "KMS", "key_management_service", "icon", 480, 50, "sec")
d.node("bud", "AWS Budgets", "budgets_2", "icon", 630, 50, "sec")

R = "exitX=1;exitY=0.5;exitDx=0;exitDy=0;"
d.edge("e1", "ifs", "cgw", "onprem", ports=R + "entryX=0;entryY=0.25;entryDx=0;entryDy=0;")
d.edge("e2", "ora", "cgw", "onprem", ports=R + "entryX=0;entryY=0.5;entryDx=0;entryDy=0;")
d.edge("e3", "prod", "cgw", "onprem", ports=R + "entryX=0;entryY=0.75;entryDx=0;entryDy=0;")
d.edge("e4", "cgw", "vpn", label="IPsec")
d.edge("e5", "vpn", "vgw")
d.edge("e6", "vgw", "glue", "vpc", ports=R + "entryX=0;entryY=0.5;entryDx=0;entryDy=0;")
d.edge("e7", "glue", "s3ep", "vpc")
d.edge("e8", "s3ep", "bronze", "region")
d.edge("e9", "bronze", "silver", "lake")
d.edge("e10", "silver", "gold", "lake")
d.edge("e11", "gold", "rs", "region")
d.edge("e12", "rs", "qs", "region")
d.edge("e13", "mkt", "glue", "region", ports="exitX=0.5;exitY=0;exitDx=0;exitDy=0;entryX=0.5;entryY=1;entryDx=0;entryDy=0;")
d.edge("e14", "kms", "lake", "region", label="encrypt", dashed=True)
d.save(sys.argv[1])
