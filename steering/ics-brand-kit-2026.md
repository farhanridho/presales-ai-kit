---
inclusion: auto
name: ics-brand-kit-2026
description: ICS Compute Brand and Presentation Kit 2026: colors, Instrument Sans, logo rules, deck rules, SOW template structure. Use when creating or reviewing any ICS-branded deck, document or collateral.
---

# STEERING — ICS Compute Brand & Presentation Kit 2026 (standar resmi)

> Acuan brand/deliverable RESMI ICS Compute, dikompilasi 2 Okt 2026 dari halaman internal
> **ICS Brand & Presentation Kit** (https://icscompute.com/ics-kit-guideline, last updated 2 Okt 2026)
> dan 5 file sumbernya (Brand Guideline 2026 PDF, SOW template DOCX, Deck Guide PPTX, Full Deck Prompt, Review Prompt).
> Ini **menggantikan** gaya deck/brand lama (navy `#13151F` + red `#D0021B` + Calibri/Cambria).
> Dokumentasi referensi lengkap ada di skill `ics-ppt` (references/brand.md).

> **Untuk SEMUA pekerjaan PPT/deck ICS: load skill `ics-ppt`** (`~/.kiro/skills/ics-ppt/SKILL.md`) — berisi brand, struktur executive/reading deck, layout, aturan tulisan, toolkit build + QA, dan rekomendasi model AI. Utamakan skill ini di atas `pptx-maker` generik.

---

## 0. RINGKAS

ICS Compute = full-stack enterprise AI consultancy (Data Foundation | AI Development | Application Development).
Kit ini = single source of truth untuk logo, warna, font, deck, SOW, dan collateral. Pakai file-file ini sebagai
titik awal setiap materi ICS baru. Halaman kit punya 5 bagian: 01 Brand Guideline · 02 Brand Assets ·
03 Presentation Kit · 04 Content Template (folder Drive) · 05 Corporate Collateral.

---

## 1. WARNA BRAND (WAJIB — ganti palet lama)

| Nama | HEX | RGB | CMYK |
|---|---|---|---|
| Bright Red | `#EC1C24` | 236,28,36 | 1,99,97,0 |
| Dark Red | `#BC1823` | 188,24,35 | 18,100,100,9 |
| True Black | `#000000` | 0,0,0 | 75,68,67,90 |
| Cool Grey | `#5A5852` | 90,88,82 | 61,54,59,31 |
| Paper | `#F3F0E9` | 243,240,233 | 3,3,7,0 |
| True White | `#FFFFFF` | 255,255,255 | 0,0,0,0 |

- Merah = emphasis / main path saja (jangan dominan). Satu komposisi dominan per slide.
- (Catatan: di halaman "Graphic Elements" PDF, Paper tertulis `#F4F1EA` — gunakan `#F3F0E9` dari color section resmi.)

### 1.1 ARAH WARNA DECK — PREFERENSI FARHAN (WAJIB untuk presentation/PPT)

> Preferensi Farhan (2 Okt 2026) untuk SEMUA file presentasi ICS. Ini mempersempit 6 background approved
> kit jadi satu arah konsisten: **light, bersih, high-contrast, merah minimalis.** Terapkan default kecuali Farhan minta lain.

- **Background default = True White `#FFFFFF`.** Pure white, bukan Paper, bukan dark. Konsistensi putih > variasi.
  Paper `#F3F0E9` boleh dipakai HEMAT (1–2 slide data/penjelasan untuk pembeda section) — bukan keharusan. Dark/red-gradient hanya bila Farhan minta eksplisit.
- **Aksen = Bright Red `#EC1C24`, minimalis.** Satu titik merah DOMINAN per slide saja (1 angka KPI / 1 ikon focal / 1 garis main-path / 1 kata kunci judul). JANGAN judul+ikon+garis merah sekaligus. Merah = "mata" slide yang mengarahkan perhatian.
- **Teks hierarki 3-tingkat:**
  - **Primary = True Black `#000000`** → body & judul default (keterbacaan maksimal).
  - **Emphasis = Bright Red `#EC1C24`** → 1 kata/angka penekanan per slide, HANYA untuk judul/angka/teks BESAR.
  - **Sekunder = Cool Grey `#5A5852`** → subheading, caption, source/footer (bikin layout "bernapas", tidak flat).
- **Warna lain (Dark Red, Cool Grey, Paper) = pendukung saja**, bukan pemain utama.
- **⚠️ Kontras merah:** Bright Red di atas putih ≈ 4.0:1 — cukup untuk teks BESAR/judul/angka, TAPI di bawah ambang WCAG AA untuk body text kecil. **JANGAN pakai merah untuk body text kecil** — body kecil tetap hitam (atau Cool Grey untuk sekunder).
- **Logo & ikon menyesuaikan:** di bg putih → logo **primary red** (`assets/ics-brand/logo/ics-logo-primary-red.png`; cover tetap secondary red); ikon outline **hitam**, dengan 1 ikon focal **merah**.
- Prinsip ringkas: **putih + hitam + satu sentuhan merah.** Minimalis tapi matang, bukan kosong.

## 2. TIPOGRAFI (WAJIB — ganti Calibri/Cambria)

- Typeface resmi = **Instrument Sans** (Google Fonts). Weights: Regular, Medium, Semibold, Bold.
- **Deck rule: Semibold = berat MAKSIMAL.** JANGAN Bold / ExtraBold / synthetic bold di slide.
  - Body = Regular, Title = Medium, Emphasis = Semibold.
- Ukuran deck (canvas 960×540 px / 16:9 = 10×5.625 inch): cover 36–40px · slide title 24–28px ·
  subheading 16–18px · body 12–14px · source/footer 10–11px. **Body minimal 12px.**
- Konversi px→pt: ×0.75 (40px=30pt, 28px=21pt, 14px=10.5pt).

## 3. LOGO

- File resmi: primary red (konten/diagram/divider/closing), secondary red (COVER saja). Varian black/mono/white
  masing-masing, + 1 source SVG. Download dari halaman kit (CDN webflow).
- **Secondary red = cover only; primary red = semua slide lain** (termasuk divider, diagram, closing), di bg terang/gelap.
- Placement: top-left di cover & closing; top-right di content slides.
- Ukuran minimal: primary tinggi 50px, secondary lebar 100px. Clear space: ikuti metrik 1x/4x di guideline.
- **Larangan (logo misuse):** jangan stretch/distort, recolor, outline, ubah bentuk, ubah placement internal,
  kasih effect, atau rotate. Selalu pakai file asli.
- **Co-brand/partner:** letakkan logo partner tepat di KANAN logo ICS di SETIAP slide; samakan tinggi optik;
  gap 12–18px; pakai file logo partner resmi. (mis. AWS Premier/Advanced badge untuk proyek AWS.)

## 4. DECK (Presentation Guide — 23 slide)

- Kit menyediakan: Deck Guide PPTX, Editable Template PPTX (8 slide), Deck Tutorial HTML, + 2 prompt teks (build & review).
- **Alur bikin deck:** (01) pilih layout (cover/content/comparison/process/proof/topology) → (02) ganti konten
  (satu poin utama per slide, pertahankan font/margin/warna/posisi logo) → (03) cek sebelum share
  (klaim, foto, sumber, urutan, keterbacaan). Hapus slide panduan dari deck final client.
- **Background approved:** dark cover (opening/closing), Paper (data/penjelasan), pure white (konten/topologi terang),
  solid black (use case/diagram), dark focus (key point/section), red gradient (system/summary).
  (Prompt: EXCLUDE split background lama 03/04; pertahankan red blade asli.)
- **Grid:** safe content area 56px dari tepi canvas.
- **Nomor slide:** dua digit, kanan-bawah, HANYA di content slides (bukan cover/divider/closing).
- **Ikon:** thin-outline SVG satu warna (library 275 ikon/16 kategori), stroke 1.5–2px, node 32px (min 24px),
  focal max 40px. Merah untuk focus/main path. Dashed = relasi/boundary opsional. Kredit **UIcons by Flaticon**.
- **Topology/use case (Template 7/Guide 17):** narasi bisnis di KIRI (challenge/solution/where-it-works/limit),
  diagram di KANAN (2–4 input di atas → kapabilitas utama di tengah → max 3 outcome di bawah), alur atas→tengah→bawah.
- **Chart:** bar=kategori, column=periode, pie=bagian (max 5 segmen), line=tren, progress=target. Axis mulai 0,
  tanpa 3D/shadow, cantumkan unit/periode/sumber. Chart tetap editable (native), bukan gambar.
- **AI-tell / larangan desain:** hindari baris kartu/badge/pill, shadow berat, dekorasi di luar pola template;
  judul langsung ke poin (bukan slogan kosong), tanpa paragraf panjang.
- Template dimensi: **16:9, 10×5.625 inch (960×540px)** — jangan diubah.

## 5. SOW TEMPLATE RESMI (DOCX)

Struktur SOW resmi ICS (DOCX di kit — pakai sebagai master, selaraskan SOW ABM/CITIS/GAR):
Cover → **1 Document Control** (tabel Date|Created By|Version|Description) → **2 Confidentiality Notice** →
TOC → **About ICS** (vision/mission/solutions 3 pilar: Cloud & Surrounding Ecosystems, Cybersecurity, GenAI & Analytics)
→ **About Principal (AWS)** (global infra, Gartner leader) → **3 Cloud Adoption Framework** (3.1 6 CAF perspectives:
Business/People/Governance/Platform/Security/Operations; 3.2 cloud journey) → **4 Introduction** (klausa Agreement 2026) →
**5 Project Overview** (5.1 Exec Summary: Current condition/Objective/High-level approach/Business value; 5.2 Stakeholders/
ICS team/Escalation; 5.3 Success Criteria: Clear-Measurable-Aligned-Agreed; 5.4 Assumptions Technical+Project; 5.5 Out of Scope)
→ **6 Scope of Work - High Level Technical Project Plan** → **7 Solution Architecture** (Network/Compute/Security/Operations layer)
→ **8 AWS Cost Estimated** (link calculator + Term & Condition) → **9 Milestone & Deliverables** (RACI; 9.1 Delivery Plan
legend PM/SA; 9.2 Change Management) → **Acceptance** (TTD First/Second Party + additional signatories + Resources) →
**11 Appendix** (11.1 Attachment/Sign-Off, 11.2 Change Request Form).

- **Legal/komersial boilerplate (dari template):**
  - ICS = PT Innovation Cloud Services, **Menara Caraka, 7th Floor**, Jl. Dr. Ide Anak Agung Gde Agung Kuningan Timur, Jakarta 12950.
  - Bank: BCA KCP Menara Palma, Swift CENAIDJA, acct **5425440338** (PT Innovation Cloud Services).
  - **Currency IDR**; harga **exclude VAT 11%**, **include PPh 23 2%**; konversi kurs jual BCA saat invoice;
    biaya AWS ditagih bulan berikutnya (n+1); **payment term 14 hari** setelah invoice diterima.
  - SOW No format: **ICS-SOW/PS/XXX**.
  - AWS cost = indikatif (AWS Pricing Calculator), bukan quote final.
- **Kontak tim di template** (contoh default — ganti per proyek): Amna Munajib (PM), Chris Tantiono (Lead Cloud Architect),
  Wanda Vernandhes (Solution Architect); escalation Henry Tedja (CTO t.henry@), Ahmad Faiz (Proserv Manager).
- Template body contoh = "Migration IIS Web Server On-Prem → AWS" (dummy/Lorem Ipsum di Exec Summary — ganti).
- RACI legend: R=Responsible, A=Accountable (sign off, tepat 1 per baris), C=Consulted, I=Informed.

## 6. CORPORATE COLLATERAL

Letterhead (A4 & F4 DOCX), SOW template DOCX, business card + envelope F4 (PDF), LinkedIn cover (company+personal PNG),
email footer PNG. Content template → folder Google Drive (akses ikut sharing folder).
Kontak closing deck: (+62) 21 5088 6328 · www.icscompute.com · sales@icscompute.com · Menara Caraka 3rd Floor,
Jl. Mega Kuningan Barat Blok E.4.7 No.1, Kuningan Timur, Setiabudi, Jakarta Selatan 12950.
(Catatan: deck closing sebut lantai 3, SOW sebut lantai 7 — konfirmasi ke Farhan jika relevan.)

## 7. CHECKLIST "BEFORE PUBLISHING"

1. Pakai file logo asli; jangan stretch/recolor/outline/rotate/redraw.
2. Clear space; min primary 50px tinggi, secondary 100px lebar.
3. Secondary red hanya di cover; primary red di slide lain.
4. Kontras logo vs background cukup.
5. Deck pakai Instrument Sans Regular/Medium/≤Semibold.
6. Cek klaim, angka, sumber, dan sample placeholder sebelum share.
