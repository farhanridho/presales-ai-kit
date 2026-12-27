---
name: ics-validator
description: "Review and validate ICS deliverable files before handover: .xlsx timeline or mandays, .docx SOW, .pptx deck, .drawio topology, .pdf report. Checks the ICS template and Brand Kit 2026, layout problems (overflow, off-page, overlap) and content (facts, consistency, customer safety), and reports blockers and majors. Use after creating or changing any such file and before uploading or emailing it, or when asked to validate, review, check or in Indonesian: cek file ini, validasi dokumen, review hasil."
---

# ICS deliverable validator

Two layers, both required:

1. **Automated checks**: `scripts/validate.py` (structure, ICS template rules, layout faults, placeholders, writing avoid-list) plus renders to PNG.
2. **Reviewer judgement**: the `ics-validator` agent (or the main agent when no subagent can start) looks at the renders and the content with `references/rubric.md`.

A file is ready only when both are done and no Blocker is left.

## Run

```
V=~/.kiro/skills/ics-validator/scripts/validate.py
python3 $V FILE [FILE ...]                 # report in ~/.kiro/ics-scratch/validator/<stem>-<time>/
python3 $V FILE --internal                 # internal file: skip customer-safety warnings
python3 $V FILE --profile timeline|sow|deck|topology|generic   # override auto-detection
python3 $V FILE --no-render                # offline / quick re-check
python3 $V --skip FILE --reason "..."      # intermediate artefact, not a deliverable
python3 $V --status FILE                   # is this exact version validated?
```

Exit 0 = PASS or PASS_WITH_NOTES, 1 = FAIL. Each run writes `report.md` + `findings.json`, and a stamp that the Stop-hook gate reads.

Rendering: DOCX, PPTX and XLSX go through Google Drive (temporary file, deleted afterwards), PDFs render locally, and draw.io gets a wireframe PNG (boxes, labels, straight lines). Google substitutes Instrument Sans in PPTX, so judge spacing and collisions, not the typeface.

## What the automated checks cover

| Type | Checks |
|---|---|
| all | placeholders (Lorem, `{{ }}`, TBC/TBD, TODO), ICS avoid-list words, em-dash count, internal wording in customer-facing files |
| xlsx | formula errors, `#REF!`, text cut off by the next cell, empty/hidden sheets; **timeline profile**: header columns, phase vs activity rows, RACI with one Accountable, mandays multiple of 0.5 and not on phase rows, Prerequisites without mandays, sequential weeks, live SUM total, Note block, rate card, PM 30%, GRAND TOTAL, Rp format, TBC in cost, centred numbers |
| docx | tables or images wider than the text area, cells not vertically centred, equal column widths with unequal content, runs of empty paragraphs, heading jumps; **SOW profile**: chapter list and order, SOW number, cost not TBC, acceptance and change request present; render + text overflow/overlap QA |
| pptx | zip health, slide size 10 x 5.625, shapes off the slide, stretched pictures, old brand colours, fonts other than Instrument Sans, text below 8 pt, red elements per slide, long small red text, logo and slide number on content slides, text-box overflow estimate with Instrument Sans metrics, the 3 template slides at the end, speaker notes; render + overlap QA |
| drawio | team `validate.py`, AWS R24 `brand_check.py`, shapes outside their container, overlapping shapes, labels over two lines, edges not attached; wireframe PNG |
| pdf | preflight (fonts embedded, scanned pages, metadata) + `pdftool.py qa` + render |

Template slides (last 3 of a deck) and SOW boilerplate chapters (Confidentiality, About ICS, About Principal, CAF) are excluded from the writing checks because they are copied as-is.

## Review procedure (agent)

1. Run `validate.py` on every file. Read `report.md`.
2. Open the contact sheet, then **every** page/slide PNG with a finding plus a sample of the rest (all of them for decks up to 30 slides). Do not judge layout from text alone.
3. Read the content: open the file text (python-docx / python-pptx / openpyxl, or `pdf` skill `pdftool.py text`) and apply `references/rubric.md`. Check facts against the steering files of the project and any source the requester named.
4. Separate the script's false positives from real issues. Say which findings you dismissed and why.
5. Append your review to the `## Reviewer section` of `report.md` (file edit), then answer in this format:

```
VERDICT: PASS | PASS WITH NOTES | FAIL
File: <path>   Report: <report.md path>
Blockers: - <issue> (where) -> <exact fix>
Major:    - ...
Minor:    - ...
Dismissed script findings: - <finding>: <why it is fine>
Not verified: <what could not be checked, e.g. real fonts in PowerPoint, draw.io icon routing>
```

Rules for the reviewer: do not edit, rebuild or upload the deliverable; fixes are the builder's job. Give fixes concrete enough to apply (slide, cell, paragraph, value). Never invent the right number; say where to verify it.

## The automatic trigger (Stop-hook gate)

`scripts/stop_gate.py` runs as a Kiro Crew **Stop** hook. When a turn ends and its final reply names a deliverable file changed during the turn that has no stamp for that version, it blocks the end of the turn once and tells the agent to run this validator first. It skips subagent turns, files named nowhere in the reply, stamped versions, and any file already validated 3 times in the session. State lives in `~/.kiro/ics-state/validator/`. Hook setup is in `README.md`.

## Limits

- No LibreOffice or PowerPoint here: text overflow in PPTX is an estimate; true fonts need the file opened on a desktop.
- draw.io has no renderer here; the wireframe is not the real look.
- Drive render needs network and the service account; with `--no-render` only structure is checked.
