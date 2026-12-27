# ICS brand for decks (ICS Brand & Presentation Kit 2026 + Farhan's preferences)

Source of truth: ICS Brand & Presentation Kit page (icscompute.com/ics-kit-guideline, updated
2 Oct 2026). Full notes: `~/.kiro/crew/workspace/memory/notes/ics-brand-kit-2026.md` and steering
`~/.kiro/steering/ics-brand-kit-2026.md`. This kit replaces the old navy
`#13151F` + red `#D0021B` + Calibri/Cambria style. Do not use the old style.

## Colours

| Name | HEX | Use |
|---|---|---|
| Bright Red | `#EC1C24` | The single accent. Kicker, one focal number/word/icon/line, connector triangles. |
| Dark Red | `#BC1823` | Support only. |
| True Black | `#000000` | Titles and body text. |
| Cool Grey | `#5A5852` | Lead paragraph, captions, sources. |
| Paper | `#F3F0E9` | Fill of the "What this means for ICS" box; sparingly as a section pad. |
| True White | `#FFFFFF` | Default slide background. |

Principle: **white + black + one touch of red.**
- One dominant red element per slide. Never title + icon + line all red at once.
- Red on white is ~4.0:1 contrast: fine for large text/numbers, not for small body text.
- Items of equal priority (e.g. three focus verticals) get the **same colour (black)**. Highlighting
  one of them red reads as an arbitrary priority.
- On neutral/multi-vendor decks keep every vendor column header the same colour. Red on one
  vendor reads as bias.

## Typography
- **Instrument Sans** only. Regular body, Medium titles, **Semibold is the maximum** (no Bold/ExtraBold in the kit; the toolkit uses `bold=True` for card titles and kickers, which renders acceptable).
- Talk deck sizes (960×540 canvas): cover 36–40 px, title 24–28 px, subheading 16–18 px, body 12–14 px, source 10–11 px. px→pt ×0.75.
- Reading deck sizes (toolkit defaults): title 19–22 pt, kicker 9.5–10 pt, lead 10.5 pt, card body 9.5–11 pt, sources 8 pt. Never below ~8 pt.

## Logo (files in `assets/ics-brand/logo/`)
- `ics-logo-secondary-red.png` = wordmark, **5745×1698 = 3.383:1**. Use on cover and, in Farhan's decks, the content-slide header (top-right, about 1.15×0.34 in).
- `ics-logo-primary-red.png` = **square 1:1** mark.
- Always the **red** version, including on dark slides. Do not swap to white/mono.
- Never stretch, recolour, outline, rotate or add effects. Set w/h from the native ratio, then verify cx/cy in the XML.
- Placement: top-left on cover and closing, top-right on content slides.
- Co-brand: partner logo directly to the right of the ICS logo, same optical height, 12–18 px gap, official partner file.

## Backgrounds and rhythm
- Default content slide = pure white.
- Deck must not be monotone. Cover, section dividers, "the question"/key-point slides and closing
  use the **dark graphic background** `assets/ics-brand/backgrounds/ics-dark-bg.png` (black left,
  red glow right), full-bleed. Not flat black. Keep text away from the right-side glow.
- Aji's FORGE deck is the reference for the rhythm Farhan likes: dark high-impact slides alternating with white content slides.

## Slide chrome
- Small ALL-CAPS red **kicker** top-left (e.g. `INITIATIVE 1 · ACCELERATORS`), then the
  **message title** (a full sentence), then a grey lead paragraph.
- Slide number: two digits, bottom-right, content slides only (not cover/divider/closing).
- **No brand footer text at bottom-left.** It collided with footnotes ("ICSGompute"). One element per bottom corner.
- Safe margin 56 px (~0.56 in) from the edges. Canvas 16:9, 10 × 5.625 in. Do not change it.

## The 3 mandatory template slides
Every ICS deck ends with **About ICS → Customers → Thank You**, copied **as-is**, never rebuilt.
- Source: the last 3 slides of `assets/ics-brand/presentation-kit/ics-template-slides-source.pptx`
  (Farhan's revised versions from the Lixa-Telkom deck, Drive id `1LN6LvjKNlIC-oWkIuRdwgfApdvplK_U1`, slides 21–23).
- About ICS headline: "A Data and AI company built for secure enterprise execution". Not the old "...track record behind ICS Consulting".
- The About ICS slide has one shape that extends past the bottom edge. That is Farhan's own edit; leave it.
- Use ICS Compute naming, not "ICS Consulting", on Farhan's decks. Do not copy internal speaker notes (they can leak customer names).

## Icons
277 thin-outline SVG icons in `assets/ics-brand/icons/` (17 categories, 24×24 viewBox). Black outline,
one focal icon red, stroke 1.5–2 px, node ~32 px. Rasterise SVG to PNG before embedding. Credit UIcons by Flaticon.

## Other kit files
`assets/ics-brand/presentation-kit/`: `ICS_Compute_Deck_Guide.pptx` (23-slide rules), `ICS_Compute_Deck_Template.pptx` (8 editable layouts: dark cover, white photo cover, divider, content, use-case topology, Thank You), `Deck_Tutorial.html`.
Closing contact: (+62) 21 5088 6328 · www.icscompute.com · sales@icscompute.com · Menara Caraka 3rd Floor, Jl. Mega Kuningan Barat Blok E.4.7 No.1, Jakarta Selatan 12950.
