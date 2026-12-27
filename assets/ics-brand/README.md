# ICS Compute Brand Assets (local) — logo + icon library

> Diunduh 2 Okt 2026 dari ICS Brand & Presentation Kit (https://icscompute.com/ics-kit-guideline).
> Pakai file-file ini saat membangun **PPT / dokumen / diagram ICS**. Aturan brand lengkap:
> `/home/kirocrew/.kiro/crew/workspace/.kiro/steering/ics-brand-kit-2026.md`.

## Lokasi
- Logo: `/home/kirocrew/.kiro/crew/workspace/assets/ics-brand/logo/`
- Icons: `/home/kirocrew/.kiro/crew/workspace/assets/ics-brand/icons/<Category>/<name>.svg`
- Presentation kit: `/home/kirocrew/.kiro/crew/workspace/assets/ics-brand/presentation-kit/`
  - `ICS_Compute_Deck_Template.pptx` — 8 slide editable, 15 media embedded (logo+bg+foto); BASIS buat bikin deck baru (duplikat layout, pertahankan 960x540 + posisi logo).
  - `ICS_Compute_Deck_Guide.pptx` — 23 slide, panduan aturan + contoh layout.
  - `Deck_Tutorial.html` — alur 5 langkah brief -> PPTX.
  - Prompt pack (build + review) ada di dokumentasi note ics-brand-kit-2026.md (bukan file lokal).

## Logo (8 PNG + 1 SVG source)

| File | Varian | Pakai untuk |
|---|---|---|
| `ics-logo-secondary-red.png` | Secondary · Red | **COVER slide saja** |
| `ics-logo-primary-red.png` | Primary · Red | **Semua slide lain** (content/divider/diagram/closing), dokumen |
| `ics-logo-primary-black.png` | Primary · Black | Di atas bg terang bila merah tidak cocok |
| `ics-logo-primary-white.png` | Primary · White | Di atas bg gelap |
| `ics-logo-primary-mono.png` | Primary · Mono | Grayscale/1-warna |
| `ics-logo-secondary-black.png` | Secondary · Black | Cover bg terang (varian) |
| `ics-logo-secondary-white.png` | Secondary · White | Cover bg gelap (varian) |
| `ics-logo-secondary-mono.png` | Secondary · Mono | Cover grayscale (varian) |
| `ics-logo-source.svg` | Source vector | Scaling tajam / editing vektor |

**Aturan logo (dari guideline):**
- Secondary = **cover only**; primary = slide lain.
- Placement: top-left di cover & closing; top-right di content.
- Min size: primary tinggi 50px, secondary lebar 100px. Jaga clear space.
- JANGAN stretch/distort, recolor, outline, ubah bentuk, kasih effect, atau rotate — selalu pakai file asli.
- Di background gelap pakai logo terang; di background terang pakai logo gelap/merah.
- Co-brand: logo partner di KANAN logo ICS, samakan tinggi optik, gap 12–18px.

## Icon library (277 SVG, thin-outline, viewBox 0 0 24 24)

Kategori (folder): AI (12) · All basic icons (55) · Analytics (15) · BFSI (15) · Business (15) ·
Communication (15) · Data (15) · FMCG (15) · Healthcare (15) · Logistics (15) · Manufacturing (14) ·
Marketing (15) · Media (15) · Networking (15) · Retail (15) · Technology (15) · Uncategorized (1).

- Format: inline SVG, single-color, thin outline. Warna bisa di-set via `fill`/`stroke`.
- **Aturan pakai (deck):** stroke 1.5–2px; node 32px (min 24px); focal max 40px; merah `#EC1C24` untuk focus/main path; hitam/abu di bg terang, putih di bg gelap.
- **Kredit WAJIB:** UIcons by Flaticon — flaticon.com/uicons/interface-icons (cantumkan di slide/footer saat ikon dipakai). Setiap SVG sudah memuat metadata sumber Flaticon di dalam filenya.

## Catatan untuk PPT (PptxGenJS)
- PptxGenJS `addImage` butuh PNG/JPEG untuk raster → pakai PNG logo di sini.
- Untuk SVG icon: rasterize dulu ke PNG (mis. via cairosvg/rsvg bila tersedia) atau pakai sebagai referensi bentuk; PptxGenJS tidak meng-embed SVG langsung di semua versi.
- Palet brand: Bright Red `#EC1C24`, Dark Red `#BC1823`, Black `#000000`, Cool Grey `#5A5852`, Paper `#F3F0E9`, White `#FFFFFF`. Font: Instrument Sans (≤Semibold).
