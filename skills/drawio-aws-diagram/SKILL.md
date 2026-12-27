---
name: drawio-aws-diagram
description: "Rules for draw.io diagrams and the official AWS Architecture Icons brand guideline (Release 24): find the right official icon, check or restyle a .drawio against the guideline, review the architecture with the Well-Architected Framework, and draw Azure, GCP, Databricks, multi-cloud or BPMN diagrams. Use after aws-topology-house-style to check icons and brand, or when a diagram is not AWS-only, or when asked to review an architecture or find an AWS icon."
---

# drawio-aws-diagram (house rules + fallback)

## Which tool to use (decision made 6 Nov 2026)

| Request | Use |
|---|---|
| AWS architecture / network / VPC / landing zone / serverless / hybrid / data-pipeline diagram | **`aws-topology-house-style`** (default since 6 Nov 2026, `~/.kiro/skills/aws-topology-house-style/SKILL.md`; validate with the team `validate.py`). Alternative / rollback: **`aws-drawio-topology`** (ICS team skill, `~/.kiro/skills/aws-drawio-topology/SKILL.md`). Load it and follow it. This is the default. |
| Azure, GCP, Databricks, multi-cloud, BPMN | `drawio-ai-kit` (below) |
| A big AWS diagram where hand layout becomes messy | Try the team skill first; fall back to `drawio-ai-kit` only if the result is clearly unreadable, and then run the team `validate.py` on the output to catch legacy/retired icons |
| Diagram inside a PPT slide | `ics-ppt` skill: plain native boxes with red connectors, no AWS icons, unless Farhan asks otherwise. Offer the `.drawio` as a separate file |

Do NOT use awsdac for these. Why the team skill won: it is the ICS standard (repo `ics-compute/ps-ai-hub`, PR #20), its icon catalog flags legacy/retired icons, and its validator caught real bugs in the drawio-ai-kit Erela diagram (legacy Customer Gateway / VPN Gateway icons, retired QuickSight icon). Source commit of the installed copy is in `aws-drawio-topology/.source-commit`.

## House rules that apply on top of the team skill (every diagram)

1. **Always upload to Google Drive.** Folder `ICS Data Analytics` (id `1yOZY2LBG5vCZrWAiqpACITo8lK9RjgGN`) > per-project subfolder (Erela id `1IglTTNtjU7WtCWYwr97Jr2eFxSyam2mI`; create one if missing). Search for a same-named file first; if one exists, upload under a distinct name (`v2`, `v3`) instead of overwriting, because Farhan may have placed it himself. Use the gdrive MCP `upload_file` (Shared Drive only). Give Farhan the File ID and the pattern `drive.google.com/file/d/<ID>/view` (full Drive URLs are redacted by the dashboard).
2. **Validate before delivering:** `python3 ~/.kiro/skills/aws-drawio-topology/scripts/validate.py <file>` must exit 0. Then run the AWS brand check (next section) on every AWS diagram that leaves ICS.
3. **Be honest about the visual check.** This host has no draw.io desktop CLI, Chromium or Xvfb, so no render. Say the layout was validated but not seen, and ask Farhan for a screenshot. Neither validator catches an edge label colliding with an icon label. Do not present a Pillow preview as proof.
4. **Layout habits that worked (Erela v3, Farhan approved):** one main flow row so the connectors are straight; fan-in lines enter the hub at different heights (`entryY` 0.25 / 0.5 / 0.75); two-line labels (`&#xa;`) so labels stay inside their group; labels only on long horizontal edges; no waypoints; `adaptiveColors="auto"`.
5. **Retired icons:** QuickSight's draw.io icon is retired; use `quick_suite` ("Quick"). The official Release 24 package has only `Amazon Quick` (Business Applications), no QuickSight icon. Keep the product name Farhan's customer document uses in the label unless he says otherwise, and tell him.
6. **Generator pattern:** for repeatable builds write a small Python script that reads styles from the team catalog (`references/aws-catalog.json`) and emits the XML. A working example is `examples/erela-poc-ics-skill-generator.py` (set `SKILL_DIR=~/.kiro/skills/aws-drawio-topology`). Do not write the script with a shell heredoc; use the file-edit tool.
7. **Do not edit the installed team skill.** To update it: `git clone --depth 1 https://farhanridho@github.com/ics-compute/ps-ai-hub.git` into scratch (private repo, stored HTTPS credential), copy `skill/aws-drawio-topology` over the installed folder and rewrite `.source-commit`.

## AWS brand guideline: Architecture Icons Release 24 (2026.07.31)

The official AWS deck and icon package are the authority for how an AWS diagram must look. They replace the old Release 17 deck (23 Oct 2023). Full rules, exact numbers and the comparison with the team catalog: `references/aws-brand-guideline-r24.md` (same text as `memory/notes/aws-architecture-icons-guideline-r24.md`). Local copies: `~/.kiro/ics-assets/aws-architecture-icons/` (`icons/` 4,035 files, `guideline-decks/` Light and Dark, `CATALOG.md`).

Short version of the rules:
- Groups: 1.25 pt border, unfilled, label Arial 12 black (white on Dark). Colours: AWS Cloud black, Region `#00A4A6` dotted, AZ `#00A4A6` dashed, Security group `#DD344C`, Auto Scaling `#ED7100` dashed, VPC `#8C4FFF`, Private subnet `#00A4A6`, Public subnet `#7AA116`, corporate data center and server contents `#7D8998`, EC2 instance contents `#ED7100`, AWS account and Step Functions workflow `#E7157B`. Nested groups keep at least 0.05 in of space.
- Icons: use at the preset size (32, 48 or 64 px), never crop, flip, rotate or stretch; SVG, not PNG. Service icon colour is the category colour (flat, no gradient).
- Labels: Arial 12, two lines at most, "AWS" or "Amazon" stays on the line with the first word of the name, no mid-word breaks.
- Arrows: 1.25 pt, Open Arrow, straight lines and right angles first.
- Callouts: black circles, white bold digits, one size per diagram, numbered in reading order.
- Training and Certification diagrams: white background only, all type 16 pt black, all lines 2 pt.

Workflow for an AWS diagram:
1. Generate with `aws-drawio-topology` as before (default, do not edit that skill).
2. `python3 ~/.kiro/skills/aws-drawio-topology/scripts/validate.py <file>` must exit 0.
3. `python3 ~/.kiro/skills/drawio-aws-diagram/scripts/brand_check.py <file>` lists where the diagram differs from Release 24 (errors: group colour and non-official icon fills; warnings: icon size, label size and lines, arrowheads; info: label colour and tint fills). Exit 1 only when there are errors; the file stays valid either way.
4. For a diagram that goes to AWS or to a customer as "AWS style", make a corrected COPY: `brand_check.py <file> --fix <file>-r24.drawio` (add `--black-labels`, `--untint`, `--open-arrows` only if Farhan wants the full deck look; they change how it looks). Re-run `validate.py` on the copy. Never overwrite a diagram Farhan already approved, and say which version is which. Known gap: the team catalog uses older draw.io colours (AZ `#147EBA`, Security group `#DD3522`, Auto Scaling `#D86613`, AWS account `#CD2264`); the comparison table is in the reference.
5. Find an icon instead of guessing its name: `python3 ~/.kiro/skills/drawio-aws-diagram/scripts/find_icon.py <words> [--kind service|resource|group|category] [--size 48] [--copy DIR]`. It prints the SVG path and the category colour from `references/aws-icon-index.json`.
6. Say what was and was not checked. The checker reads styles only. It cannot see overlaps, label collisions or crossed lines, and nobody has seen a render on this host; ask Farhan for a screenshot.

Keeping it current: AWS releases the package every quarter except Q4 (end of January, April, July). To update, download both zips from https://aws.amazon.com/architecture/icons/ (Microsoft PPTx toolkits and Icon package), extract into `assets/aws-architecture-icons/` (drop `__MACOSX` and `.DS_Store`), run `scripts/build_icon_index.py`, re-read the "Groups", arrows and "What's New" slides with the helpers in `scripts/deck_tools/` (python-pptx from the gdrive venv), and update the reference. The PPTX files are large; do not read them with OCR, read the slide XML.

Where this does NOT apply: plain native boxes in PPT slides (see the table above) and non-AWS diagrams.

## Well-Architected topology review (run after validate.py, when asked or when the diagram is for a customer)

Reviewer and advisor on the structure of the architecture, not on how to deploy it. Uses the installed skill `aws-well-architected-review` (`~/.kiro/skills/aws-well-architected-review/SKILL.md`, from `aws/agent-toolkit-for-aws`, do not edit it) plus two scripts of this skill:

1. `python3 ~/.kiro/skills/drawio-aws-diagram/scripts/drawio_topology.py <file.drawio>` prints the facts in the diagram (containment, placement, connections, counts, what a diagram cannot show). It gives no advice. Add `--json out.json` if needed.
2. `python3 ~/.kiro/skills/drawio-aws-diagram/scripts/wa_corpus.py "~/.kiro/ics-scratch/wa-corpus"` fetches the live question and best-practice inventory (Step 4 of the review skill). It must exit 0 (`valid: true`). Never cite a BP ID that is not in `best-practices.jsonl`.
3. Review profile (a deliberate narrowing of the skill's quick review, say so in the output): evidence is the topology summary, so every finding is "Based on the diagram"; scope Reliability, Security, Cost optimization, Performance efficiency and Sustainability; skip Operational excellence because process and tooling are not visible in a drawing. Override the skill's PlantUML step (the diagram already exists), do not create GitHub issues, do not write the 300-row ledger. Go down to best-practice level only for questions that a topology can answer: REL02, REL03, REL10, REL11, SEC05, SEC08, SEC09, PERF04, SUS01; other questions at question level.
4. Calibrate to the workload: a PoC may accept a single region, a single VPN and no DR; record those as accepted risks, not Critical. Mark anything the diagram cannot show as Cannot Determine and turn it into a question for the customer.
5. Output, one page: the CONFIDENTIAL banner from the skill; scope and the profile deviations; findings table (Pillar, ID, what the diagram shows, advice, risk); gaps in the diagram itself (for example no VPC or AZ drawn, a group label that does not match its content, services drawn but not connected); the top five actions; questions for the customer. Offer to save it as a .md in the project Drive folder; do not upload unless asked.
6. Be honest that the review only reads the drawing. It does not validate icons or layout; that is `validate.py` and the screenshot loop.

First run: Erela v3 (6 Nov 2026). The review found that the diagram draws no VPC, AZ or subnets, with the virtual private gateway placed at region level.

## drawio-ai-kit (fallback, non-AWS or auto-layout)

- Optional CLI `drawio-ai` (npm package `drawio-ai-kit` v2.0.2, install with `--ignore-scripts`, needs Node >= 20.6). Not required for the default workflow.
- Workflow: `drawio-ai search "a, b, c"` for icon names (never guess) > `drawio-ai scaffold --list` then `drawio-ai scaffold <template>.mjs -o <dir>/build.mjs --name <name>.drawio` > edit `build.mjs` with the file-edit tool (no x/y numbers, pack 3 to 8 icons per `grid`) > `drawio-ai run <dir>/build.mjs` > fix every error/warning/advice > `drawio-ai validate <file> --strict` > `drawio-ai suggest-layout <file>`.
- Known weaknesses seen in practice: its "General" category icons and retired icons are not flagged (customer_gateway, vpn_gateway, quicksight); it writes explicit waypoints; edge labels on short vertical links collide with icon labels (keep those links label-less, use `gap: 44` or more in vertical grids); `{ flow: true }` renders dashed lines.
- Install dir for projects: `~/.kiro/ics-scratch/drawio/<project>/`. Never write into the kit folder.
- Safety evidence so far: npm signature and SLSA provenance verified; no URLs or http/net/dns modules in `dist/`; `src/` has no network calls; only the optional Python `vendor/aiicons.py` (`logo` command) touches the network. No runtime sandbox test was possible. Never call it "proven safe". Do not run the kit's `install.sh` or `drawio-ai logo` for customer work without telling Farhan.

## Worked examples

- Team-skill route: `examples/erela-poc-ics-skill-generator.py` (Erela POC, on-prem to AWS Jakarta). Result on Drive in the Erela folder: `Erela - AWS Architecture POC v3 (ICS skill).drawio`.
- Kit route: `examples/erela-poc-hybrid-build.mjs` (v2, superseded).
