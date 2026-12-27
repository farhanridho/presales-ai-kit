---
name: ics-ppt
description: "Build, restyle or review ICS Compute PowerPoint decks (.pptx) in the ICS Brand Kit 2026 style: white background, one red accent, Instrument Sans, executive or reading-deck structure, standard About ICS / Customers / Thank You slides, build toolkit and layout QA. Use when asked to make or fix a deck, PPT, slides, proposal deck, pitch deck, roadmap deck or customer presentation, or in Indonesian: bikin PPT, buat slide, rapihin deck, presentasi customer. Not for animated browser presentations (use frontend-slides)."
---

# ICS Compute PPT skill

> **Rule 0: edit, do not rebuild.** When the user hands you an existing deck (or says they edited it on Drive), download their version, diff it against your build, and change only what was asked. Never overwrite their file; save a new file name. Copy the three standard slides (About ICS, Customers, Thank You) as-is from the template; do not regenerate them.

Use this for **any** PowerPoint work for ICS Compute: a new deck, one new slide,
a revision of an existing deck, or a review of someone else's deck. It bundles everything
learned so far about ICS branding, executive storytelling, layout, the build toolkit and QA.

Read the reference files that apply before you start:

| File | Read when |
|---|---|
| `references/brand.md` | Always. Colours, font, logo, backgrounds, template slides. |
| `references/structure.md` | Building a deck or a new section. SCQA, message titles, presentation vs reading deck. |
| `references/layout.md` | Placing content on a slide. Favourite layout patterns, sizes, grid, what Farhan rejects. |
| `references/writing.md` | Writing any slide text. Plain English, banned words, sources, numbers. |
| `references/build-and-qa.md` | Generating the .pptx. Toolkit, Drive workflow, QA checklist. |
| `references/model-choice.md` | Farhan asks which AI model to use, or a build session runs on Auto. |

Paths in this skill use `~` = your home folder. The installer copies the brand assets to
`~/.kiro/ics-assets/ics-brand/`. The build toolkit is in `toolkit/` next to this file.

## Workflow

1. **Agree scope first.** Ask (or infer from context): audience, purpose (decision, pitch,
   update), presented live or **read alone**, slide count, language (deck content is English by
   default, chat stays Bahasa Indonesia). If Farhan asks for "1 slide", build one slide only.
   Do not rebuild a whole deck when he asks for one new slide.
2. **If a deck already exists on Drive, download it first and diff it** against your local build
   (`references/build-and-qa.md` §Drive). Farhan edits on Drive; his copy is the source of truth.
   When he says "I edited it, save for your information", sync your build script to his edits,
   update notes, and do **not** re-upload.
3. **Write the story before the slides.** Draft the sequence of message titles (one sentence
   each). Reading only the titles must tell the whole story. Show Farhan the outline for a big
   deck before building.
4. **Build with the toolkit** (`toolkit/`), on the white/red/black ICS style, with dark graphic
   background on cover, dividers and key-point slides, and the 3 template slides copied as-is at
   the end.
5. **QA before handing over:** text-fit audit, Pillow preview read back by you, zip/OOB/ratio
   QA. Then state honestly that the real render (Instrument Sans, contrast over the red glow)
   needs Farhan to open the file, since this host has no LibreOffice.
6. **Upload** to the project subfolder in Shared Drive "ICS Data Analytics"; on later revisions
   overwrite the same file ID (`update_file`) so the link stays stable. Give the file ID.
7. **Record** what changed in the project steering/notes so the next session starts from the
   current version.

## Hard rules (most common past mistakes)

- One red focal point per slide. Equal-priority items are all black. Red never for small body text.
- Logo ICS is always **red**, also on dark slides. Respect its native ratio (secondary 3.383:1, primary 1:1).
- No brand-name footer at bottom-left. Only the two-digit slide number at bottom-right.
- Never invent numbers, competitor names, or product feature names/status. Unsourced = leave as an element or placeholder.
- Every research claim carries a visible `Research sources:` line or per-card `Source:`.
- Do not attempt speculative visual redesigns you cannot see. Keep changes literal to the request; if Farhan rejects a redesign, revert to the last good build at once.
- When rebuilding part of a slide, identify chrome (logo, kicker, title, page number) by role, not shape index, and re-check it is still there.
- Native PPT boxes and red arrows for diagrams. Farhan rejected awsdac PNGs and hand-placed AWS-icon slides.
