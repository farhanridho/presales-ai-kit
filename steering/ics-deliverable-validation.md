---
inclusion: auto
name: ics-deliverable-validation
description: Validate ICS deliverables before handover. Use after creating or changing an .xlsx timeline or mandays file, a .docx SOW, a .pptx deck, a .drawio topology or a .pdf report, and before uploading or emailing it.
---

# Validate every deliverable before you hand it over

Applies to every .xlsx, .docx, .pptx, .drawio and .pdf file you create or change: timeline and mandays, SOW, deck, topology, report.

1. **Get it reviewed.** If an `ics-validator` agent is installed, hand it the absolute file path(s), say what each file is, which skill or template built it, and whether it is customer-facing or internal. Start the prompt with: `Act as the ICS validator: read and follow ~/.kiro/skills/ics-validator/agent/reviewer-prompt.md.`
2. **If no agent is available, review it yourself.** Run `python3 ~/.kiro/skills/ics-validator/scripts/validate.py <files>`, open the renders it lists, and apply `~/.kiro/skills/ics-validator/references/rubric.md`. Say in the reply that it was a self-review.
3. **Fix** every Blocker and the real Major items, then validate again. At most 2 fix rounds. For Drive uploads use a new file name; never overwrite someone else's file.
4. **In the reply**, give the verdict, what was fixed, what is still open, and what could not be verified (for example, you cannot see how Word or PowerPoint renders it).
5. Intermediate build files that are not deliverables: stamp them with `validate.py --skip <file> --reason "..."`.

The reviewer only reports; it never edits the deliverable.
