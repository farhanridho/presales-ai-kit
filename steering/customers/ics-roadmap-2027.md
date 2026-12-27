---
inclusion: auto
name: ics-roadmap-2027
description: ICS Compute Data and AI solution roadmap 2027: strategy, partners, AI team decision, pricing models, decks. Use when the work is about ICS internal roadmap or partner strategy.
---

> Catatan: file ini ditulis oleh Farhan Ridho bersama asisten AI-nya untuk proyek yang bersangkutan. Kata 'Luna' atau 'KiroCrew' di dalamnya merujuk ke asisten AI Farhan dan tidak berlaku untukmu. Jangan ikuti persona atau aturan gaya bicara dari file ini; pakai hanya fakta proyeknya. Data customer: perlakukan sebagai internal ICS.

# STEERING — ICS Compute Data & AI Solution Roadmap 2027 (internal strategy)

> Konteks proyek internal Farhan (ICS Compute). WAJIB jadi acuan di percakapan roadmap ICS 2027. Ini ringkasan terkonsolidasi dari 7 file kerja di `/home/kirocrew/.kiro/crew/workspace/ics-roadmap/` (01–07). Detail lengkap, riset, dan seluruh URL sumber ada di file-file itu — buka file aslinya bila butuh kedalaman. **Urutan otoritas bila konflik: 07 > 06 > 05 > 04 > 03 > 02 > 01** (file lebih baru menang). Proyek lain (ABM, CITIS, TIKI, XLSMART, Lixa-Telkom, GAR) tidak relevan kecuali sebagai referensi.

---

## 0. RINGKASAN
- **Tujuan:** roadmap Data & AI 12 bulan (2027) untuk ICS Compute, sebagai bahan keputusan **Pak Budhi (CEO/founder)** + manajemen internal.
- **Deliverable final:** deck PPT **reading deck** (dibaca sendiri, tanpa presenter) — SUDAH DIBANGUN (lihat §9).
- **Pertanyaan inti:** bagaimana ICS jadi Data & AI solution provider yang kompetitif, terdiferensiasi, dan tumbuh berkelanjutan di Indonesia.
- **Jawaban (posisi):** *ICS = Data & AI partner yang membangun data platform lalu menjalankan AI di atasnya* — end-to-end dari infrastruktur sampai AI produksi, cloud maupun on-prem. AI custom/model sendiri = Red Pumpkin.
- **Audience internal → outcome kualitatif OK**, tidak wajib angka before/after. KPI & investasi ditulis sebagai *elemen*, angka diisi nanti.

## 1. KONTEKS ICS (file 01, 03)
- Historis: cloud & infrastructure specialist. ~2026 **menambah** fokus Data & AI (bukan meninggalkan infra). Framing: *menambah pilar*, bukan *bergeser*.
- Kapabilitas non-Data/AI kuat: Disaster Recovery, database & app modernization, network infra/architecture, cloud infra, security → jual **end-to-end infra → data → AI** (pembeda vs pure-play data consultant).
- **Principal:** AWS (partner lama) · **Databricks** (solution partner pertama di Indonesia + Select Tier & Delivery Partner pertama; pilar utama) · Snowflake (finalisasi partnership; opsi untuk customer GCP/Azure) · IOMETE (partnership being finalized per edit Farhan 2 Nov, on-prem/hybrid; ejaan resmi IOMETE, Farhan kadang tulis "IoMite") · Cloudera (calon partner 2027, on-prem/hybrid enterprise).
- **Success stories (kualitatif):** TIKI (logistics, Databricks, migrasi dari AWS) · Kompas Gramedia (media, konsolidasi AWS+GCP ke Databricks) · Erajaya (retail, Databricks + sales forecasting, keluar dari BI lama) · Hungry Hub (Amazon SageMaker, personalization) · Gramedia Digital (**Amazon SageMaker**, personalization) · DurianPay (fintech, **Amazon Redshift**/AWS native: S3, Glue, Redshift, RDS, Aurora).
- **Tim:** Sales + Pre-Sales/Solution Architect → Professional Service (Data Analytics: Data Engineer, Data Architect, + Applied AI via upskill DE; Cloud Infra: Cloud Architect, Cloud Engineer; dikoordinir PM) → Managed Service (24/7 atau 8×5).
- **Model komersial 3-biaya:** Infrastructure (wajib) + Implementation/PS (wajib) + Managed Service (opsional; monthly/annual/ticket-based).
- **Pre-sales GRATIS:** demo → training/enablement → AI readiness assessment (dilakukan Farhan) → PoC (biaya infra+PS biasanya **di-fund AWS/Databricks**).
- **Grup ICS (internal vendor model):** ICS Compute (front door, cloud global AWS/GCP/Azure) · **Red Pumpkin** (redpumpkin.ai, GenAI/AI custom & kompleks) · **GS Catalyst** (marketplace milik ICS, lisensi & diskon vendor mis. Fortinet) · **Eastern Stack** (Tencent/Alibaba/Huawei Cloud).

## 2. RISET INDUSTRI 2027 (file 02) — thesis
- Semua frontier company konvergen: dari "kelola data + dashboard" → **AI agent yang bekerja di atas data perusahaan**. 4 lapis (dipakai di deck, nama final Farhan): (1) Data platform, (2) Business Context Layer, (3) AI Agent Platform, (4) AI Governance.
- Produk per vendor: Databricks (Genie One/Ontology, Agent Bricks, Lakebase/LTAP, Unity AI Gateway) · Snowflake (Snowflake Intelligence, SnowWork, Cortex Agents/Code/AI Gateway) · AWS (**Amazon Quick**, **Amazon Bedrock Knowledge Bases**, Bedrock AgentCore) · Microsoft (Copilot + Fabric data agents, Microsoft IQ, Foundry Agent Service, Agent 365) · dbt+Fivetran merger (Jun 2026, open data infra/Iceberg) · Cloudera ("AI to data anywhere", Anywhere Cloud Agu 2026, Blueprints + NVIDIA Okt 2026) · MCP + A2A = standar agent.
- Indonesia: GenAI + sovereign cloud mendorong investasi (EY Apr 2026); UU PDP 27/2022, PP 71/2019, OJK, BI mengatur lokasi AI/data; AI CoE NVIDIA–Cisco–Indosat. → sektor regulated butuh on-prem/hybrid = celah ICS (IOMETE, Cloudera, Eastern Stack).
- Gartner: 60% gagal realisasi AI value tanpa integrasi data+AI governance (2027); >40% proyek agentic AI dibatalkan akhir 2027; tren 2027 = AI context platforms.
- **Implikasi:** pilih vendor bukan pembeda lagi; pembeda = kemampuan delivery di lapis 2–4. "Migrasi ke Databricks" saja makin komoditas.

## 3. KEPUTUSAN TIM AI (file 04)
- ICS **perlu kapabilitas AI**, tapi **bukan tim riset/model seperti Red Pumpkin** — jawaban sama meski Red Pumpkin tidak ada. Bukti: FDE job postings +729% (deployment, bukan modeling, adalah bottleneck); data/software/AI engineer konvergen; 52% leader bilang tim data kurang skill AI.
- Caranya: **upskill Data Engineer** jadi engineer AI di dalam tim Data Analytics (bukan silo baru).
- **Garis ICS vs Red Pumpkin:** ICS = AI di atas platform customer (agent, Genie/NL analytics, RAG standar, KPI/semantic layer, MLOps, AI governance, MCP) · Red Pumpkin = foundation model, fine-tuning berat, model dari nol, IP sendiri.
- ⚠️ **OPEN:** RAG & semantic layer = area abu-abu. Usulan: versi standar on-platform = ICS; custom/kompleks = Red Pumpkin. **Belum dikonfirmasi Farhan.**
- FDE di ICS = **Solution Architect pre-sales (bekal basic D&AI) + Farhan sebagai Data & AI Product Specialist** ("dokter spesialis"). Tidak hire FDE khusus.

## 4. DIMENSI BISNIS & KEPUTUSAN FARHAN (file 05, 06)
| Dimensi | Status / keputusan |
|---|---|
| Outcome-based pricing | 🆕 Eksplor; **berdampingan** dengan mandays (portfolio pricing). Mulai pilot kecil. |
| Reusable IP / accelerator | ✅ SETUJU jadi journey. Success story → "ready-made solution package". Kandidat: retail forecasting (Erajaya), platform consolidation (TIKI/KG), predictive maintenance. |
| Vertical | ✅ **ICS Business Plan 2026:** BFSI · Retail · Manufacturing · Healthcare · Energy/Industrial · Software Houses · SMB/SME (lapis umum). Tiga disorot setara: BFSI, Manufacturing, Retail. |
| Talent | 🔨 Sedang hiring DE dengan pengalaman AI/ML; sertifikasi PS/pre-sales/MS sedang berjalan. |
| Change mgmt / readiness | ✅ Sudah dilakukan pre-sales (Farhan), **gratis**. |
| Responsible AI | ✅ Sudah company-wide (semua staf dibekali). |
| KPI | 🆕 Belum ada; dibuat: jumlah project D&AI, konversi PoC→production, engineer bersertifikat, solution package jadi, recurring revenue D&AI. |
| Ecosystem / joint GTM | Databricks rutin ✅ · Snowflake belum · Cloudera belum (Farhan sarankan masuk roadmap) · AWS lanjut funding PoC. |
| Investasi & ROI | 🆕 Belum ada investasi D&AI. Elemen: sertifikasi, hiring, sandbox AWS/Databricks untuk solution package. Angka belum. |
| Competitive | ❓ Peta nama partner Databricks/Snowflake di Indonesia **belum divalidasi** (jangan mengarang nama). Tier partner sudah terkomoditisasi (Snowflake network ~600→10.000+). |

- **Outcome-based pricing:** definisikan outcome terukur → baseline → net gain → charge 10–30% → guardrail ≥ cost floor mandays. Jual ke **economic buyer (CEO/CFO/COO)**; mandays ke **technical buyer (IT Head/IT Manager)**. Margin outcome-engineering 35–50% vs time-based 15–20%; 60% buyer prefer outcome-based; McKinsey+AWS JV outcome-based (Jan 2026).
- **Kenapa ICS menang:** first-mover Databricks · end-to-end infra→AI · satu grup (Red Pumpkin/GS Catalyst/Eastern Stack) · lokal & paham aturan (UU PDP/OJK/BI), on-prem/hybrid · platform-neutral. Global: lewat niche + co-sell principal, bukan head-to-head lawan Accenture/Deloitte.

## 5. ROADMAP 12 BULAN (indikatif, di deck)
- **Q1 Foundation:** approve arah + owner per inisiatif; test environment AWS/Databricks; solution package 1 (retail forecasting); sertifikasi gelombang 1 + hiring.
- **Q2 Acceleration:** pilot outcome-based pertama; tanda tangan Snowflake + joint GTM; package 2 (platform consolidation); story BFSI/Manufacturing/Retail.
- **Q3 Expansion:** on-prem offer dengan IOMETE; evaluasi Cloudera; managed Data & AI operations; sertifikasi gelombang 2.
- **Q4 Scale:** review KPI & pricing; package 3 (predictive maintenance); perluas outcome-based yang berhasil; susun roadmap 2028.
- **4 keputusan yang diminta dari leadership** (slide 'Decisions requested' DIHAPUS Farhan dari deck 2 Nov; isinya tetap jadi konteks): approve arah + pembagian kerja dengan Red Pumpkin · danai sertifikasi/hiring/test environment · approve solution package pertama + pilot outcome-based · approve langkah Snowflake lalu evaluasi Cloudera.
- **5 risiko:** overlap Red Pumpkin · AI hype tanpa value · talent gap · risiko outcome pricing · terlalu banyak partner sekaligus.

## 6. ATURAN PENULISAN DECK (file 07 + koreksi Farhan)
- **Reading deck (Duarte Slidedocs):** message-title kalimat kesimpulan; lead paragraph per slide; isi kartu kalimat lengkap; kotak "What this means for ICS" di slide bukti; sumber tercetak di slide + appendix; executive summary + "How to read" di awal.
- Struktur SCQA: Situation → Complication (riset, beberapa slide) → Question → Answer → How → Ask.
- **Bahasa: English bisnis yang umum dikenal orang Indonesia, bukan jargon/AI-tell.** Hindari: "applied", "governed", "frontier", "agentic era", "accelerator" (pakai "ready-made solution package"), "sovereign-ready", "upskill". Pakai "In 2026", bukan "last 12 months".
- Slide riset diberi baris tebal **"Research sources:"** / per-kartu **"Source:"** (frasa "Based on research, not opinion" sudah dihapus dari slide The Shift atas permintaan Farhan).
- Item setara prioritas = warna sama (hitam); merah hanya untuk satu titik fokus.
- Brand: ICS Kit 2026 (white default, Bright Red #EC1C24 minimalis, Instrument Sans, logo merah, dark slide pakai background grafis `image14.png`), 3 template slide (About ICS/Customers/Thank You) copy as-is dari deck Telkom.
- Model untuk build PPT: Claude tier tertinggi (Opus), bukan Auto.

## 7. YANG MASIH TERBUKA
1. Garis RAG/semantic layer ICS vs Red Pumpkin (slide 15 di deck: "to confirm").
2. Peta nama kompetitor Databricks/Snowflake di Indonesia (slide 23: "still to complete").
3. Angka target KPI & investasi (sengaja kosong).
4. Sumber WindowsForum di slide Indonesia = komentar, bukan riset — bisa diganti sumber lebih kuat.
5. "Sales deck 4G" referensi layout yang pernah disebut Farhan — belum dibagikan.

## 8. FILE KERJA (detail + URL sumber)
`/home/kirocrew/.kiro/crew/workspace/ics-roadmap/`
- `01-context-brief.md` — konteks & objektif, peta dokumen, open questions
- `02-industry-research-2027.md` — riset vendor/Indonesia/Gartner, 12 peluang (§8), semua URL (§10)
- `03-company-profile-operating-model.md` — kapabilitas, tim, 3-biaya, pre-sales gratis, grup
- `04-analysis-ics-ai-team.md` — analisis tim AI + garis Red Pumpkin
- `05-additional-dimensions.md` — 10 dimensi bisnis + struktur roadmap
- `06-decisions-pricing-competitive.md` — keputusan Farhan, riset pricing & competitive
- `07-presentation-design-draft.md` — desain deck, Part F (model AI), Part G (reading deck), Part H (catatan build)
- `08-long-range-trends-2027-2031.md` — prediksi analis 2027–2031 bersumber + 5 arah yang tetap benar sampai 2030 (9 Des 2026, feedback Pak Henry)
- `09-partnership-playbooks.md` — playbook langkah per kuartal: Microsoft, Snowflake, Cloudera, Databricks (tier baru Bronze/Silver/Gold/Platinum), AWS, IOMETE + pakem 7 pertanyaan memilih platform
- `10-ics-products-forge-weast.md` — peta produk ICS: FORGE (ICS FDE), WEAST (EasternStack, 13 use case, engagement Sunpride/Mikatasa/Hartadinata), solution package, paket AI governance konkret
- `11-deck-revision-outline-v6.md` — kerangka revisi deck v6 (belum di-build). Urutan otoritas sekarang 11 > 10 > 09 > 08 > 07 > ... > 01.

## 9. DECK YANG SUDAH DIBANGUN
- **File:** `ICS - Data & AI Solution Roadmap 2027.pptx` — Drive id `1RAofCMV4lLbrrRMg4OMrozc_DOFlN7oF`, folder **ICS Roadmap 2027** id `11LAaoUcER6Gd15AssK2Fq1PZPKmoQOz5` (di Shared Drive ICS Data Analytics). Selalu timpa dengan `update_file` agar ID tetap.
- **Versi terakhir (10 Nov 2026, v5 = edit manual Farhan di Drive, 05:51; tetap 31 slide):** subtitle cover jadi 'Where ICS stands today, where the market is going, and what we will build' ('in the next 12 months' dihapus); slide 2 lead paragraph dihapus, kotak PEOPLE jadi 'People / Business Development, ICS Compute' (nama Farhan + jabatan dihapus), semua isi naik ~0.35in; kicker slide 9 'THE SHIFT' -> 'MARKET SHIFT'; judul slide 14 '...builds the data platform and puts AI on top of it', kartu 3 slide 14 'AI control and data rules (governance)' (posisi judul kartu naik ke y 2.69). deck.py disinkronkan (sync_farhan_v5.py, backup deck_v4.py). Masih stale di file Farhan: nomor halaman Appendix 29 (seharusnya 28), referensi halaman di 'How to read'/'The question'. Audit: judul kartu 3 slide 14 kemungkinan 2 baris di kotak 0.30in, perlu dicek visual.
- **Versi sebelumnya (2 Nov 2026, v4 = edit manual Farhan di Drive, 08:38):** 31 slide = 28 konten + 3 template. Edit Farhan: judul slide 2 'This document is not fully generated by AI. People did the thinking, based on real data, AI was only a tool.'; lapis The Shift dinamai 'AI Governance' / 'AI Agent Platform' / 'Business Context Layer' + baris sumber dipersingkat; judul slide 15 'ICS puts AI to work on the customer's data platform' (bagian Red Pumpkin dihapus dari judul); IOMETE status 'Partnership being finalized' di tabel partner; KPI title 'We track KPIs every quarter...' (tanpa 'five'); slide Decisions Requested dihapus. deck.py sudah disinkronkan ke versi ini. Sebelumnya v3: 32 slide = 29 konten + 3 template. Slide 2 "How this document was made" (judul: "People did the thinking, based on real facts; AI was only a tool"). Executive summary DIHAPUS. Part 4 = 5 initiative berlabel kicker: INITIATIVE 1 · ACCELERATORS (slide 19), 2 · PRICING (20), 3 · TEAM AND SKILLS (21), 4 · GTM AND PRODUCT UPDATES (22), 5 · HOW WE MEASURE (25). Slide The Shift (9): lapis bernomor "1." … "4.", tanpa frasa "Based on research, not opinion".
- **Initiative 4 (GTM and product updates):** (a) regular go-to-market per principal — Databricks rutin, AWS PoC funding, Snowflake setelah tanda tangan, Cloudera diusulkan; (b) regular product updates ke sales & presales ICS (*proposed rhythm*): bulanan product update session dari partner team principal, kuartalan roadmap & review (pipeline, program/funding), tiap major release refresh sales kit (demo, slide, talking points), satu shared library dikelola Data & AI Product Specialist.
- **Build script:** `~/.kiro/ics-scratch/ics-roadmap-build/` — `deck.py` (isi), `engine.py` (render Pillow + audit teks muat), `build_pptx.py`, `qa.py`, `run.py --render` (preview PNG). Sebelum revisi: download versi Drive terbaru dan diff dengan build, karena Farhan bisa mengedit langsung.

## 10. DECK v6 (9 Des 2026) — file BARU, bukan menimpa v5
- **File:** `ICS - Data & AI Solution Roadmap 2027 v6.pptx`, Drive id `1qbHNreLNUC7IpvwSPTxV5kQhBH4DQvme`, folder ICS Roadmap 2027. v5 (`1RAofCMV4lLbrrRMg4OMrozc_DOFlN7oF`) tetap utuh.
- **Build:** `~/.kiro/ics-scratch/ics-roadmap-v6-build/` (`deck.py`, `run.py --render`, `build_pptx.py`, `qa.py`). Nomor halaman lintas-slide diisi otomatis lewat tag `PAGE` + `fill_refs()`.
- **Struktur 48 slide** = 45 konten (7 part) + 3 template. Part baru: Looking to 2030, What stays true, FDE warning, Our products today, How the pieces fit, How we choose the platform (7 pertanyaan), Part 4 Partnership playbooks (at a glance, Microsoft, Snowflake, Cloudera), Part 5 What we sell (FORGE, WEAST, AI governance 8 deliverable, What will sell). Initiative 1–5 tetap penomoran Farhan.
- **Default yang Luna ambil (belum dikonfirmasi Farhan):** Cloudera = opsi A (tidak bermitra 2027, migration play, ditulis "to decide"); WEAST ditulis "WEAST (Eastern Stack)" karena deck internal; owner playbook ditulis "proposed"; tier Databricks ditulis "first solution partner" tanpa label tier lama.
- Validator: self-review (memori host ketat), validate.py PASS WITH NOTES 0 error; catatan = teks sumber 7.5pt (sama seperti v5) dan beberapa angka merah sejajar (warisan v5).
