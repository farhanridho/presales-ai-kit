---
inclusion: auto
name: design-skills-routing
description: Use impeccable and hallmark for web or app UI work. Use when building, redesigning, critiquing or polishing a landing page, dashboard, form, component, HTML/CSS/React page, or when asked to make it look better, modern, or like a known brand.
---

# Design skills: load them without being asked

Applies to any web or app interface you build, change or judge: landing page, website, web dashboard, demo app, admin panel, form, component, HTML/CSS/React/Vue/Tailwind page, Streamlit/Gradio UI, mobile screen.

Not for: PPT decks (`ics-ppt`), SOW/Word (`sow-generator`), Excel timelines (`timeline-mandays-dataai`), draw.io topology (`aws-topology-house-style`), PDF reports (`pdf`).

| Situation | Load |
|---|---|
| Any UI work: build, redesign, critique, audit, polish, accessibility, responsive | `impeccable` |
| New page from scratch where no brand is fixed and a distinct look matters | `impeccable` and `hallmark` |
| ICS-branded or customer-branded UI | `impeccable` plus the brand's `DESIGN.md` (ICS: `~/.kiro/ics-assets/ics-brand/DESIGN.md`). Do not let `hallmark` pick a random direction over a fixed brand |
| "Look like Stripe / Linear / IBM" | Copy that brand's `DESIGN.md` (collection: github.com/VoltAgent/awesome-design-md) into the project root, then `impeccable` |
| Checking finished UI | Run the static detectors that ship with the skills: `sh ~/.kiro/skills/impeccable/scripts/impeccable detect <file-or-dir>` and `node ~/.kiro/skills/hallmark/scripts/sloplint.mjs <file>`, then fix |

Notes: `impeccable` telemetry stays off. `hallmark` image generation needs an image API key; do not ask for one unless the user wants generated images. Say in one line which design skill you used.
