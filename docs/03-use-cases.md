# Use cases: what to give the AI, what you get

For each task: the skill that loads, what to hand over, the output, and the usual mistakes. Prompts are in `portable/prompt-library.md`.

| Task | Skill / MCP | Give it | You get | Check yourself |
|---|---|---|---|---|
| SOW | `sow-generator` | previous SOW or ICS template, customer assessment, scope changes | .docx in the ICS template | scope, out of scope, rates, dates, customer name everywhere |
| Timeline and mandays | `timeline-mandays-dataai` | customer assessment, platform, region, PoC or production | .xlsx: phases, RACI, weeks, mandays, rate card | one merged Timeline cell per phase, sequential weeks, mandays in 0.5 steps, total vs similar past projects |
| AWS architecture diagram | `aws-topology-house-style`, `drawio-aws-diagram` | design in words, or Terraform/CloudFormation, or the customer diagram | .drawio in ICS house style, official AWS icons | every service present, labels short, flows correct. Open it in draw.io |
| Huawei or other cloud | same skills, `timeline-mandays-dataai` covers Huawei and Alibaba provisioning | design in words | diagram and mandays; for cost, use the vendor's own calculator | prices and bundled components: verify against official docs before writing "includes X" |
| AWS Calculator link | MCP `aws-pricing-calculator` | services, sizes, region | estimate ID / link | re-open the estimate and compare service count and key services with your list |
| Excel download | `xlsx` | what the sheet must contain | .xlsx with formulas | totals, formulas, formats |
| Deck (PPT) | `ics-ppt` | outline or previous deck | .pptx in the ICS 2026 brand | text fit, logo ratio, numbers, sources |
| Interactive HTML presentation | `frontend-slides` | outline | one .html file you open in Chrome | open it yourself; check at full screen |
| Check a file | `ics-validator` | the file path | verdict, blockers, majors | what it could not verify |
| Email | MCP `gmail` | context, recipient | a DRAFT | recipients, Cc, attachments, tone. Send only after you read it |
| Find customer files | MCP `gdrive` | customer name or topic | file list and summaries | the file is the latest version |
| Customer background | steering in `steering/customers/` | mention the customer | the AI already knows the brief | facts are as of the date in the file; confirm anything new |

## One flow, end to end (the session demo)

1. Paste the Drive folder link of the new customer. The AI reads the assessment through the Drive MCP.
2. It asks for what is missing (steering rule: ask, do not invent).
3. SOW: it edits the last similar SOW.
4. Timeline and mandays from the same assessment.
5. Topology from the design.
6. AWS Calculator estimate, then a re-check of what the link contains.
7. The validator checks the files.
8. A draft email to the customer or the manager with the files. You read it, then send.

## Things that went wrong before (and the fix)

- A new Word file written from nothing had broken numbering and tables: edit an existing SOW instead.
- A deck built without a rendered preview had overlapping text: always open it, or render it through LibreOffice/PDF, and send a screenshot back to the AI.
- A price "including" a bundled component was copied from a PoC into production: verify bundled items in official docs or actual billing before writing them.
- An estimate link was pasted into a SOW without opening it: re-import and compare first.
