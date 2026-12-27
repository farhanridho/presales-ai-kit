# ICS review rubric (what the reviewer judges after the automated checks)

The script catches structure and obvious layout faults. The reviewer adds what needs eyes and judgement. Every point below is checked against the renders (PNG) and the file content, never from memory of how the file was built.

Severity:
- **Blocker**: must be fixed before the file goes to Farhan or a customer. Wrong facts, broken layout, wrong template, cost TBC, customer data leak.
- **Major**: visibly off-brand or confusing. Fix now unless Farhan said otherwise.
- **Minor**: polish.

## All file types
1. **Purpose fit**: the file answers the request it was built for. Name the request and say if anything asked for is missing.
2. **Facts**: numbers, names, dates and product names trace to a source (steering file, customer document, calculator, research). Flag any figure with no visible source. Never invent the correction; say what must be checked.
3. **Consistency**: the same number or name is the same everywhere (totals, durations, customer name, region, SOW number, version).
4. **Language**: English for deliverables unless asked otherwise; plain business English; no AI-tell (sentences about the document itself, a bold label leading every bullet, buzzwords, em-dash chains); avoid-list words from `ics-ppt/references/writing.md`.
5. **Customer safety** (customer-facing files): no internal notes, other customers' names, internal margins, or "squad/internal" labels; compliance wording "aligned with", never "fully compliant"; commercial numbers only when Farhan asked for them.
6. **Placeholders**: `TBC`/`TBD`/`[X]` are allowed only where the information is truly unknown, and each one is listed in the reply as an open item. Cost cells are never TBC.

## PPTX (ICS Brand Kit 2026 + `ics-ppt` skill)
- White default background, dark graphic background on cover/dividers/closing; not monotone.
- Black text, Cool Grey secondary, **one** red focus per slide; peers share one colour.
- Instrument Sans; title Medium, max Semibold. Body not below ~8 pt.
- Kicker + message title (a full sentence) + lead paragraph on content slides; logo top-right; two-digit slide number bottom-right; no brand footer bottom-left.
- Nothing touches or overlaps: lead paragraph vs content, labels vs tables, sources line vs cards. Look at every slide PNG, not only the contact sheet.
- Last three slides: About ICS, Customers, Thank You, untouched.
- Research slides carry `Research sources:` / `Source:` lines.
- Note: the Google render substitutes fonts, so judge spacing and collisions, and mention that true font metrics need PowerPoint.

## DOCX (SOW template 2026, `sow-generator` skill)
- Cloned from the ICS template (cover, logos, header/footer intact); chapter order: Document Control, Confidentiality Notice, About ICS, About Principal, CAF, Introduction, Project Overview, Scope of Work, Solution Architecture, Cost Estimate, Milestone & Deliverables, Acceptance, Appendix.
- Page 1 title placement, information on page 2, TOC position: compare with the template renders.
- All table cells vertically centred; person tables centred; column widths proportional to content; no table or image wider than the text area.
- Labels stay with their tables (no heading orphaned at a page bottom).
- SOW number format `ICS-SOW/PS/...`; customer and principal names right in the Introduction; cost section has real numbers and the calculator estimate ID.
- Milestones/mandays match the timeline workbook if one exists (same phases, same totals).

## XLSX (timeline & mandays, `timeline-mandays-dataai` format)
- Header: NO | TASK LIST | RACI | Timeline (Week) | Architect (Days) | Engineer (Days); phase rows whole numbers, title only; activity rows decimal with RACI and exactly one Accountable.
- Phase 0 Prerequisites (no mandays), phase 1 Initial Phase; weeks sequential (waterfall).
- Mandays on activity rows, multiples of 0.5, merged cells for shared values; per person per phase not above the working days of that phase.
- Total row with live SUM; Note block verbatim; Assumptions; rate card (Architect Rp4,400,000, Engineer Rp3,200,000 unless a per-role card was agreed), PM +30%, GRAND TOTAL, "Rp" format.
- Numbers centred; text wraps; nothing cut off in the render.
- Effort is plausible against `timeline-mandays-dataai/references/benchmarks.md`; say so when it looks low or high.

## DRAWIO (AWS topology, `aws-topology-house-style` default)
- Team `validate.py` clean (no legacy or retired icons, edges attached); R24 brand warnings explained.
- Nesting: AWS Cloud > Region > VPC > subnets; services outside a VPC sit in the Region.
- No shape outside its container, no overlapping icons, labels max two lines, short corpus-style labels.
- Main flow on one row, on-premises left, AWS right; dashed lines only for VPN/encryption/management/replication.
- No invented CIDRs, account IDs or AZ counts.
- The wireframe shows boxes and straight centre lines only. Say that the real look (icons, routing, label collisions) needs Farhan's screenshot.

## PDF
- `pdftool.py qa` clean; fonts embedded; every page looked at; page numbers and headers right; nothing cut at the edges.
