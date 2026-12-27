---
version: alpha
name: ICS Compute
description: White page, black type, one touch of Bright Red. The ICS Brand Kit 2026 for web and app interfaces, a calm enterprise surface where red marks the one thing that matters.
source: "ICS Brand & Presentation Kit 2026 (icscompute.com/ics-kit-guideline, updated 2 Oct 2026) + Farhan's deck colour preferences. Values marked [proposed] in the prose are web adaptations not written in the kit."

colors:
  primary: "#EC1C24"
  primary-deep: "#BC1823"
  on-primary: "#FFFFFF"
  ink: "#000000"
  ink-secondary: "#5A5852"
  ink-on-dark: "#FFFFFF"
  canvas: "#FFFFFF"
  paper: "#F3F0E9"
  inverse-canvas: "#000000"
  hairline: "#D9D6CF"
  hairline-strong: "#5A5852"

typography:
  display:
    fontFamily: "Instrument Sans, Helvetica Neue, Arial, sans-serif"
    fontSize: 48px
    fontWeight: 500
    lineHeight: 1.1
    letterSpacing: -0.5px
  headline:
    fontFamily: "Instrument Sans, Helvetica Neue, Arial, sans-serif"
    fontSize: 32px
    fontWeight: 500
    lineHeight: 1.2
    letterSpacing: -0.2px
  title:
    fontFamily: "Instrument Sans, Helvetica Neue, Arial, sans-serif"
    fontSize: 22px
    fontWeight: 500
    lineHeight: 1.3
    letterSpacing: 0
  subhead:
    fontFamily: "Instrument Sans, Helvetica Neue, Arial, sans-serif"
    fontSize: 18px
    fontWeight: 400
    lineHeight: 1.45
    letterSpacing: 0
  body:
    fontFamily: "Instrument Sans, Helvetica Neue, Arial, sans-serif"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 1.55
    letterSpacing: 0
  body-sm:
    fontFamily: "Instrument Sans, Helvetica Neue, Arial, sans-serif"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: 0
  emphasis:
    fontFamily: "Instrument Sans, Helvetica Neue, Arial, sans-serif"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 1.55
    letterSpacing: 0
  kicker:
    fontFamily: "Instrument Sans, Helvetica Neue, Arial, sans-serif"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: 1.5px
  caption:
    fontFamily: "Instrument Sans, Helvetica Neue, Arial, sans-serif"
    fontSize: 13px
    fontWeight: 400
    lineHeight: 1.4
    letterSpacing: 0
  button:
    fontFamily: "Instrument Sans, Helvetica Neue, Arial, sans-serif"
    fontSize: 15px
    fontWeight: 500
    lineHeight: 1.2
    letterSpacing: 0.1px

rounded:
  none: 0px
  sm: 2px
  md: 4px

spacing:
  xxs: 4px
  xs: 8px
  sm: 12px
  md: 16px
  lg: 24px
  xl: 32px
  xxl: 56px
  section: 96px

components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-primary}"
    typography: "{typography.button}"
    rounded: "{rounded.sm}"
    padding: 12px 24px
  button-primary-hover:
    backgroundColor: "{colors.primary-deep}"
    textColor: "{colors.on-primary}"
  button-secondary:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.on-primary}"
    typography: "{typography.button}"
    rounded: "{rounded.sm}"
    padding: 12px 24px
  button-ghost:
    backgroundColor: "{colors.canvas}"
    textColor: "{colors.ink}"
    typography: "{typography.button}"
    rounded: "{rounded.sm}"
    padding: 11px 23px
  card:
    backgroundColor: "{colors.canvas}"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    padding: 24px
  card-paper:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    padding: 24px
  input:
    backgroundColor: "{colors.canvas}"
    textColor: "{colors.ink}"
    typography: "{typography.body}"
    rounded: "{rounded.sm}"
    padding: 10px 12px
    height: 44px
  nav:
    backgroundColor: "{colors.canvas}"
    textColor: "{colors.ink}"
    height: 64px
  footer-dark:
    backgroundColor: "{colors.inverse-canvas}"
    textColor: "{colors.ink-on-dark}"
---

# ICS Compute: design system for web and app interfaces

## Overview

**Creative North Star: "The Red Pin on a White Map."** The page is quiet and precise, like an enterprise architecture drawing. One red mark shows the reader where to look: a number, a call to action, or the main path of a flow.

ICS Compute is a data and AI partner that builds the data platform and then runs AI on top of it, for enterprise and regulated customers in Indonesia. The interface should feel trustworthy and engineered, not trendy. The brand guideline describes the logo's geometry as "enterprise-grade precision, stability and trust". The UI carries the same character through flat surfaces, a strict grid, and restraint with colour.

Principle in one line: **white + black + one touch of red.** Minimal but finished, never empty.

This file adapts the ICS Brand Kit 2026, which was written for decks, print and social, to web and app UI.
- Colours, typeface, weights, logo rules, icon style and chart rules come straight from the kit.
- Web type sizes, corner radius, spacing steps and component sizes are marked **[proposed]**. The kit does not define them, so they are reasonable web values. Confirm or replace them when a real ICS web page or design file is available.

**Design detectors versus the brand.** Impeccable and Hallmark flag some ICS brand rules as "AI defaults". Keep these four, because they are deliberate brand decisions:
- the Instrument Sans typeface;
- pure True White and True Black (`#FFFFFF`, `#000000`);
- the red uppercase kicker above a headline;
- the Bright Red button contrast (see Colors).

Their other findings still apply: missing `:active`/`:disabled` states, headline length, `text-wrap: balance`, off-scale spacing, middle-dot strings.

## Colors

Six brand colours. Red is the accent, not the theme.

| Token | Hex | Role |
|---|---|---|
| `primary` (Bright Red) | `#EC1C24` | The single focal element per view: primary CTA, one KPI number, the main path line in a diagram, the kicker label, the active nav marker. |
| `primary-deep` (Dark Red) | `#BC1823` | Hover/pressed state of red elements and inline links. Support only. |
| `ink` (True Black) | `#000000` | Headlines and body text. Maximum readability. |
| `ink-secondary` (Cool Grey) | `#5A5852` | Lead paragraphs, captions, metadata, sources, table headers on white, borders that need weight. |
| `canvas` (True White) | `#FFFFFF` | Default background of every page and card. |
| `paper` (Paper) | `#F3F0E9` | Sparingly: one highlighted band, a "what this means" note box, an empty state. Never the default page colour. |
| `hairline` | `#D9D6CF` | [proposed] Dividers, table row lines, card borders. Paper darkened, so it stays on-palette. |

Rules:
- **One dominant red element per screen region.** Never red title + red icon + red line together. Red guides the eye.
- **Red text only at large sizes** (headline, display, KPI numbers, and the short uppercase kicker). Measured contrast:
  - Bright Red on white is 4.41:1, just below WCAG AA (4.5:1) for normal-size text. That is fine for large text, not for body copy.
  - Body text and links in running text use `ink`, or `primary-deep` (Dark Red on white is 6.38:1).
  - Cool Grey on white is 7.11:1 and on Paper 6.25:1, so it is safe for captions.
- **Primary button contrast:** white text on Bright Red is also 4.41:1. Keep the red fill, because it is the brand. To stay inside WCAG AA, set the label at 18 px or more, or use Dark Red as the fill (6.38:1) on accessibility-critical products such as government or banking portals. This is a decision for Farhan or the brand owner; the kit itself does not address it.
- **Peers share one colour.** Three equal cards, vendors in a comparison, or chart series of equal rank are all black or grey. Red on one of them reads as an arbitrary preference.
- Dark surfaces (`inverse-canvas` black) are for the footer, a single hero or section break, and full-bleed key-message bands. The kit's dark slides use a graphic background with a red glow on the right (`assets/ics-brand/backgrounds/ics-dark-bg.png`); on the web, use it only as a hero image, with text kept away from the glow.
- The old ICS palette (navy `#13151F`, red `#D0021B`) is retired. Never use it.

## Typography

**Instrument Sans** for everything (Google Fonts; Regular 400, Medium 500, SemiBold 600). Fallback `Helvetica Neue, Arial, sans-serif`. Use a monospace face only for code and IDs.

- **Weight ceiling: SemiBold (600).** No Bold, no ExtraBold, no synthetic bold. Body Regular, titles Medium, emphasis SemiBold.
- **[proposed] Web scale**, derived from the kit's deck hierarchy (cover, title, subheading, body, source) and scaled for screens:
  - display 48;
  - headline 32;
  - title 22;
  - subhead 18;
  - body 16;
  - body-sm 14;
  - caption 13;
  - kicker 12 uppercase, tracked 1.5 px.

  Body text never goes below 14 px on the web. The kit's floor is 12 px on a 960 px slide.
- **Headlines are message titles:** a full sentence stating the point ("One platform replaces four ETL tools"), not a label ("Our Solution").
- Pattern for a content block: red uppercase **kicker** → black **headline** → grey **lead paragraph** → content.
- Line length for body copy 60–75 characters. Left-aligned. Avoid long paragraphs, as in the kit.
- Numbers in tables use tabular figures (`font-variant-numeric: tabular-nums`).

## Layout

- **Safe margin.** The kit's deck grid keeps content 56 px from every edge. On desktop the page gutter is 56 px (`spacing.xxl`); [proposed] 24 px on tablet, 16 px on mobile.
- **[proposed] Container and grid:** max content width 1200 px, 12-column grid, 24 px gutters. Spacing steps 4 / 8 / 12 / 16 / 24 / 32 / 56 / 96.
- **Content patterns** (from the ICS deck kit, all valid on the web):
  - two-column comparison with neutral headers of the same colour;
  - horizontal process band of 3–5 steps with small red connectors (more than four stages: split the band);
  - row of 3–4 equal cards;
  - topology + narrative: business story on the left, diagram on the right;
  - 2×N capability grid;
  - Q1–Q4 roadmap columns;
  - a Paper "What this means" box under evidence.
- **Topology/use case layout:** 2–4 inputs at the top → main capability in the middle → at most 3 outcomes at the bottom; flow top to bottom.
- Whitespace is part of the brand: sections breathe at 96 px vertical spacing on desktop. Dense is fine inside a table or dashboard; cramped is not.
- [proposed] Breakpoints: 640 / 960 / 1280 px. Touch targets at least 44 px.
- Rhythm: mostly white sections, with a single dark band or Paper band to separate major parts. The deck rule "not monotone, but not decorated" applies.

## Elevation & Depth

**Flat.** ICS surfaces separate by colour and hairlines, not by shadow.
- Cards: white with a 1 px `hairline` border, or Paper fill. No drop shadows by default.
- The kit bans heavy shadows, 3D and decorative effects (deck guide "AI-tell" list, chart rules "no 3D/shadow").
- [proposed] One exception: overlays (menus, dialogs, toasts) may use a single soft shadow `0 8px 24px rgba(0,0,0,0.08)` so they read as above the page.
- No glassmorphism, no glow, no gradients on UI elements. The red glow exists only inside the official dark background image.

## Shapes

- **[proposed] Near-square geometry**, echoing the logo's bold square mark: radius 0 for bands and tables, 2 px for buttons and inputs, 4 px for cards. Never pill buttons, never large rounded cards.
- **Icons:** thin-outline, single colour, 1.5–2 px stroke, 24 px grid.
  - Size: node icons 32 px (min 24 px), focal icon max 40 px.
  - Colour: black outline, with one focal icon in red.
  - Source: the ICS library (277 SVG in `assets/ics-brand/icons/`). Credit UIcons by Flaticon.
- **Lines:** straight arrows for the main path, red when it is the main path. Dashed lines only for optional relations or boundaries.
- **Logo:**
  - Primary red mark on content pages; secondary red wordmark (3.38:1) in the header or hero.
  - Minimum size: primary 50 px tall, secondary 100 px wide.
  - Clear space per the guideline's 1x/4x metric.
  - Never stretch, recolour, outline, rotate or add effects.
  - Partner logo sits directly to the right of the ICS logo, same optical height, 12–18 px gap.

## Components

- **Buttons:**
  - **Primary** (red fill, white text, 2 px radius) is used for one main action per view. Hover turns it Dark Red.
  - **Secondary** is black fill.
  - **Ghost** is white with a 1 px black border.
  - Labels are verbs in sentence case ("Book an assessment"), Medium weight.
  - [proposed] Focus ring: 2 px `primary-deep` outline, 2 px offset.
- **Cards:** white with a hairline border or Paper fill, 24 px padding. Content order is kicker or icon → title (Medium) → a full-sentence body in grey or black. Equal cards keep equal height and identical styling; no "featured" card in red.
- **Inputs:** white, 1 px `hairline-strong` border, 2 px radius, 44 px height. Focus border `primary-deep`. Labels above the field in body-sm Medium. Errors are written in `primary-deep` text with an icon, never colour alone.
- **Navigation:** white bar, 64 px tall, logo top-left, links in `ink`. The active item has a 2 px red underline, the only red in the bar.
- **Tables:**
  - Header row in black with white text (the house style in ICS documents), or a grey header on Paper.
  - Hairline row dividers.
  - Numbers right-aligned in data tables and centred in RACI or timeline tables.
  - Units in the header.
- **KPI tiles:** big number in Medium, one tile's number red at most, label in grey caption below, source line under the group.
- **Charts:**
  - Type follows the data: bar for categories, column for periods, pie for parts (max 5 segments), line for trends, progress for targets.
  - The axis starts at 0. No 3D, no shadows.
  - Always state the unit, period and source.
  - Series in black and greys, with red only for the one series being argued.
- **Footer:** black band, white text, red logo. Contact: (+62) 21 5088 6328 · www.icscompute.com · sales@icscompute.com · Menara Caraka 3rd Floor, Jl. Mega Kuningan Barat Blok E.4.7 No.1, Jakarta Selatan 12950. Verify against the website before publishing.

## Do's and Don'ts

**Do**
- Keep each view to one red focal point; let everything else be black, grey and white.
- Write headlines as full sentences that state the point; give every number a source.
- Use plain business English that Indonesian managers read easily. Explain a technical term once.
- Use the official logo files and the ICS icon library; keep icons thin-outline.
- Keep surfaces flat; separate with hairlines and Paper, not shadows.
- Give equal items equal treatment (same colour, size and weight).

**Don't**
- Don't use Bold or ExtraBold; SemiBold is the ceiling.
- Don't use red for small body text, or red on more than one element of a group.
- Don't use gradients, glows, glassmorphism, neon, purple/violet accents or heavy drop shadows. These are the look of generic AI-made pages.
- Don't use pill-shaped buttons, rows of badges or pills, or decorative blobs outside these patterns.
- Don't use the old navy `#13151F` / red `#D0021B` palette, or Calibri/Cambria.
- Don't use buzzwords in copy: unlock, seamless, leverage, robust, cutting-edge, game-changer, frontier, governed, accelerator, sovereign-ready. Don't say "fully compliant"; write "aligned with UU PDP".
- Don't put a brand footer and a page number in the same bottom corner, or text over the red glow of the dark background.
