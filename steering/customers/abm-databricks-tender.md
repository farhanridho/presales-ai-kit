---
inclusion: auto
name: customer-abm-databricks-tender
description: ABM Investama (PT ABM Investama Tbk, Cipta Kridatama, Cipta Krida Bahari) Databricks data platform tender RFQ/038: scope, PoC rundown, timeline, mandays and team. Use when the work mentions ABM, CK, CKB, VIMS or this tender.
---

> Catatan: file ini ditulis oleh Farhan Ridho bersama asisten AI-nya untuk proyek yang bersangkutan. Kata 'Luna' atau 'KiroCrew' di dalamnya merujuk ke asisten AI Farhan dan tidak berlaku untukmu. Jangan ikuti persona atau aturan gaya bicara dari file ini; pakai hanya fakta proyeknya. Data customer: perlakukan sebagai internal ICS.

# STEERING — ABM Investama × Databricks Data Platform Tender (ICS Compute)

> Konteks proyek untuk Farhan (ICS Compute / PT Innovation Cloud Services). File ini WAJIB jadi acuan sepanjang percakapan ABM ini. Ini kompilasi SEMUA yang Luna pelajari dari internet + folder Drive tender + tambahan konteks Farhan (16 Sep 2026). Proyek lain (CITIS, TIKI, HungryHub, Sido Muncul) TIDAK relevan di sini kecuali sebagai template dokumen/pola SOW.

---

## 0. RINGKASAN EKSEKUTIF (1 paragraf)

**PT ABM Investama Tbk** menerbitkan tender **RFQ/038/ABM/IX/2026 — "Pengadaan Jasa Implementasi Teknologi Data Platform"** (15 Sep 2026) untuk membangun **platform data scalable ber-Private-GenAI** sebagai fondasi visi **"ABM 2030 Agentic AI"**. Ini tender **kompetitif tapi sudah tahap akhir**: teknologi kandidat awalnya Microsoft Fabric, AWS Redshift, Databricks, Snowflake — **Fabric & Redshift SUDAH DIELIMINASI**, tinggal **2 finalis: Databricks (dibawa ICS Compute) vs Snowflake (dibawa Berca)**. ICS = implementer/proven-partner Databricks. Deliverable RFQ = **PoC sizing teknis + implikasi komersial, provisi/subscription, workshop training, implementasi + dokumentasi**. Tiga use case PoC per subsidiary (ABM Management Reporting, CK Data Event/Production + VIMS Converter, CKB Uninvoiced DA). **Tenggat kritikal**: PoC Jumat 18 Sep 2026, submission penawaran Senin 21 Sep 2026 (< pukul 15:00 WIB), sounding ke Board 28 Sep 2026.

---

## 1. PROFIL PERUSAHAAN ABM INVESTAMA (dari sumber resmi internet)

- **PT ABM Investama Tbk** (IDX: **ABMM**) — perusahaan investasi terintegrasi berbasis di Indonesia, bagian dari grup **PT Tiara Marga Trakindo (TMT)**. Kantor pusat: Gedung TMT 1, 18th Fl, Suite 1802, Jl. Cilandak KKO No. 1, Jakarta Selatan 12560. corporate.secretary@abm-investama.co.id, +62 21 2997-6767.
- **Visi**: menjadi perusahaan investasi strategis untuk **integrated mining solution** yang mengelola seluruh *mining value chain* — dari **mining (tambang) sampai trading**.
- **Tiga segmen inti**: mining resources, mining services, mining infrastructure — didukung logistik & engineering.
- **Value chain / anak perusahaan utama**:
  - **Resource**: PT Reswara Minergi Hartama (holding batubara → PT Mifa Bersaudara, PT Tunas Inti Abadi, PT Bara Energi Lestari) — coal mining & trading.
  - **Services**: **PT Cipta Kridatama (CK)** — *mining contractor* one-stop terintegrasi dengan alat berat modern (deskripsi resmi web ABM). CK inilah entity dengan armada alat berat ber-telemetry **VIMS** yang jadi sumber use case IoT/health-monitoring di tender ini (dari slide PoC & questionnaire CK).
  - **Infrastructure**:
    - **PT Cipta Krida Bahari (CKB / CKB Logistics)** — logistik terintegrasi (multimodal darat/laut/udara, warehousing, freight forwarding), fokus industri energi (web ABM). Web ABM juga menyebut beberapa "member of CKB Logistics": penyedia port management, coal trading & marketing (dry bulk/tug & barge), dan industrial shipping.
    - PT Sanggar Sarana Baja (SSB) — engineering & fabrication.
    - PT Prima Wiguna Parama (PWP) — (fuel/lubricant & sebagai kontak procurement di RFQ ini).
  - Afiliasi TMT lain: Trakindo Utama, Mahadana Dasha, CSUL Finance, Chakra Jawara, Chitra Paratama.
- **Sertifikasi grup**: ISO 9001:2015, 14001:2015, 45001:2018, 37001:2016.
- **Implikasi untuk proposal**: ABM = grup mining/energi besar, multi-entity, data-heavy dari IoT alat berat tambang + ERP (SAP, RAMCO) + logistik. RFQ kriteria #9 menuntut **referensi implementasi platform data di industri mining/energi Indonesia 2-3 tahun terakhir** → ICS harus tonjolkan track record Databricks mining/energi (mis. KG Media bukan mining, tapi TIKI/pola lakehouse relevan; siapkan referensi mining kalau ada).

---

## 2. DOKUMEN TENDER RESMI — RFQ/038/ABM/IX/2026 (SUDAH DIBACA PENUH, 15 hlm)

**Judul**: Pengadaan Jasa Implementasi Teknologi Data Platform. **Terbit** 15 Sep 2026.

### Maksud & Tujuan (hlm 5)
Menyediakan **platform data scalable dengan kemampuan Private Generative AI (GenAI)** untuk mendukung analisis data, dashboard, dan pengambilan keputusan yang lebih cepat/akurat/aman. Sejalan visi teknologi **ABM 2030** membangun **arsitektur Agentic AI**, dengan platform data sebagai fondasi utama agar AI bisa mengakses/menganalisis/memanfaatkan data perusahaan.

### Komersial & administrasi
- **Lokasi**: Gedung TMT 1 (kantor pusat ABM).
- **Waktu pelaksanaan / period of contract**: **3 (tiga) bulan — Oktober s.d. Desember 2026**.
- **Deadline penawaran (submission)**: **Senin, 21 September 2026, sebelum 15:00 WIB**, via email ke Procurement: erna.setyo@abm-investama.co.id, andrianchandra@pwp.co.id, yudha.rakasiwi@pwp.co.id.
- **Mata uang**: Rupiah. Harga sudah termasuk PPN & pajak lain (PPh dipotong Pemberi Kerja).
- **Pembayaran**: **100% setelah BAST** (bukan termin bertahap default), proses invoice 45 hari kalender. *Catatan: ada "termin pembayaran yang tertera pada kerja di bawah" — bisa dinegosiasi/disesuaikan pekerjaan.*
- Penawaran berlaku 30 hari kalender. Wajib TTD direktur/kuasa direksi + Pakta Integritas.
- **Wajib 1 Project Manager** yang bisa ambil keputusan saat diskusi dengan ABM.
- Maintenance & Insurance: **N/A**.

### 9 KRITERIA EVALUASI TEKNOLOGI (LAMPIRAN A — INTI PENILAIAN)
Platform data dinilai "robust & scalable" berdasarkan 9 kapabilitas ini — **ini checklist yang harus dijawab/dibuktikan proposal Databricks-ICS**:
1. **Performa ingestion data** — konsisten & cepat untuk volume tinggi 1x proses; fleksibel ke banyak sumber: **SQL Server, ERP system, SharePoint list, flatfile/CSV/Excel**; mampu interpretasi tipe data otomatis. → Databricks: Lakeflow/Auto Loader, ingestion connectors.
2. **Performa stored procedure** — analisis execution plan, tuning query, optimasi indeks, penanganan parameter; metrik: waktu eksekusi, CPU, logical/physical reads, latensi I/O, wait stats. → *(catatan: ini bahasa dunia SQL Server; di Databricks setara-kan ke optimasi Spark/Photon/DLT, dan konversi SP ke pipeline.)*
3. **Data governance** — arsitektur **medallion (raw→business-ready)** + **role-based access (RBA/RBAC)**. → Unity Catalog.
4. **User governance** — RBAC di workspace, catalog, akses GenAI, dashboard; segregation of duties. → Unity Catalog + SSO.
5. **Multi-Cloud Platform Tenancy** — SATU platform, multi-tenant (BU/anak perusahaan/pelanggan), tersebar di beberapa cloud provider, tetap jaga isolasi data/keamanan/governance/biaya. Dokumen: cloud yang harus didukung "tidak terbatas pada, antara lain: AWS cloud, Azure cloud" (verbatim RFQ — bukan "hanya AWS+Azure"). → **INI PEMBEDA KUNCI**: Databricks bisa deploy di AWS & Azure dengan Unity Catalog + Delta Sharing lintas cloud ("universal commit / integrate AWS & Azure" — bahasa Farhan). Snowflake juga multi-cloud → harus dibedakan pada governance & lakehouse openness.
6. **UI/UX** — pengguna bisa temukan/pahami/akses/analisis data intuitif & aman tanpa kompleksitas teknis. → Databricks SQL, Genie, Lakeview, Catalog Explorer.
7. **AI Capability** — data + infra + tools + governance + layanan AI terintegrasi; develop/deploy/monitor/pakai model AI cepat/aman/scalable. → Mosaic AI, Model Serving, Agent Bricks, ai_query, Genie.
8. **Model komersial & skalabilitas** — **pay-per-use transparan**, dihitung dari kebutuhan teknis: computing power, jenis & lokasi cloud provider, storage, AI untuk end-user & developer. → DBU consumption model.
9. **Model implementasi & referensi klien** — bukti implementasi platform data di **mining/energi Indonesia 2-3 tahun terakhir**; sebagai product-holder atau via **proven partner** (sertifikasi vendor, staf ahli bersertifikat, ≥3× pengalaman implementasi). → **ICS = proven partner Databricks**; siapkan sertifikasi + CV + daftar pengalaman (Lampiran D & E).

### Cakupan aktivitas & ruang lingkup (hlm 8-9)
Empat aktivitas: **(a) PoC sizing teknis + implikasi komersial, (b) provisi/subscription platform, (c) workshop pelatihan tim data science ABM+subsidiary, (d) implementasi data platform.**

**Tiga use case PoC (per entity):**
1. **PT ABM Investama Tbk** → **Management Reporting System**.
2. **PT Cipta Kridatama (CK)** → **Data Event dan Production** + **VIMS (Vital Information Management System) Converter**.
3. **PT Cipta Krida Bahari (CKB)** → **Uninvoiced Delivery Advice (DA) Report**.

**Produk yang dihasilkan**: (1) PoC sizing teknis + implikasi komersial, (2) workshop training, (3) dokumentasi implementasi: blueprint, training material, testing doc (unit test, SIT, UAT), migration plan, support plan, laporan progress.

### Lampiran
- **Lamp A**: 9 kriteria + scope (di atas).
- **Lamp B**: Tabel Harga — 1 Lot "Jasa Implementasi Teknologi Data Platform". Lampirkan analisa harga.
- **Lamp C**: Tabel Dokumen — N/A.
- **Lamp D — DATA PERSONIL INTI**: minimal **1 Tim** pakar dgn pengalaman **≥5 tahun** implementasi datalake & analytics, kompetensi: (1) Data Lake Architecture (Data Lake/DW/Lakehouse, arsitektur ingestion/storage/processing/consumption, batch & real-time streaming, data modeling, partitioning/indexing, metadata & catalog), (2) Big Data Processing (distributed computing, **Spark architecture**, Spark tuning, transformation framework, data quality), (3) Data Engineering & Integration (ETL/ELT design pattern, orchestration, ingestion framework, **CDC**, API integration, streaming), (4) Data Governance & MDM (framework, catalog, lineage, ownership, MDM). **Wajib lampirkan CV.**
- **Lamp E**: Daftar pengalaman pekerjaan serupa (sebagai penyedia jasa utama) — nama pekerjaan, lokasi, pemberi kerja, nilai kontrak, durasi, JO.
- **Lamp F**: Tabel konfirmasi kesesuaian RFQ (7 baris).

---

## 3. TAMBAHAN KONTEKS DARI FARHAN (16 Sep 2026) — STATUS KOMPETISI & KEPUTUSAN

- **Status tender**: **close tender** (undangan terbatas, bukan open).
- **Eliminasi**: awalnya ada **Microsoft Fabric** & **AWS Redshift** → **sudah dieliminasi**. Tersisa **2 finalis**:
  - **DBX (Databricks)** — dibawa **ICS Compute** (kita).
  - **SNF (Snowflake)** — dibawa **Berca** (kompetitor).
- **Sebaran cloud existing per entity**:
  - **ABM di AWS**
  - **CK (Cipta Kridatama) di AWS**
  - **CKB (Cipta Krida Bahari) di Azure**
- **Pemisahan account/workspace: FIX per 17 Sep 2026 (keputusan Farhan untuk SOW Production):**
  - **ABM + CK = SATU Databricks account bersama** (di AWS), dipisah **beda workspace + beda metastore** per entity.
  - **CKB = Databricks account SENDIRI** (di Azure), karena beda cloud.
  - **ABM, CK, CKB masing-masing punya 2 workspace** = **DEV + PROD** (pemisahan environment sesuai Databricks best practice) → **total 6 workspace**.
- **"Universal commit, bisa integrate AWS & Azure"** — nilai jual Databricks: satu governance/komitmen lintas AWS+Azure (Unity Catalog + Delta Sharing multi-cloud). Ini menjawab RFQ kriteria #5 (Multi-Cloud Tenancy).
- **Pertanyaan ABM ke kita: ada berapa environment (DEV, PRD, dst)?** → **Posisi ICS: propose DEV & PROD saja**, dipisah **by workspace dan catalog** (bukan bikin banyak env). Ini juga selaras jawaban questionnaire CK ("dev/uat/prod" disebut, tapi arah kita 2 env).
- **Environment dikelola oleh ABM dan MSP** (Managed Service Provider) — bukan sepenuhnya ICS; ICS implement, ABM+MSP manage/operate.
- **PoC kemungkinan dahulukan CK dan CKB dulu** (ABM management reporting menyusul). **PIC belum diketahui** dari siapa.

### TIMELINE KRITIKAL (paku bumi diskusi)
> ⚠️ **DIPERBARUI 17 Sep 2026** dari file baru **PoC Use Case V02** + **BAPP Pre-Bid**. Jadwal PoC "18 Sep" LAMA sudah TIDAK berlaku — jadwal resmi PoC = **21–24 Sep 2026** (lihat tabel jadwal PoC di bawah).

| Milestone | Tanggal |
|---|---|
| RFQ terbit | 15 Sep 2026 |
| Pre-Bid meeting (via MS Teams, BAPP `ABM/BAPP/SCP/012/IX/2026`) | 16 Sep 2026 |
| **PoC (jadwal resmi, lihat rincian di bawah)** | **21–24 Sep 2026** |
| **Submission penawaran + pengembalian dokumen RFQ** | **Senin, 21 Sep 2026 (< 15:00 WIB)** |
| **Sounding ke Board** | **28 Sep 2026** |
| Period of contract (jika menang) | Okt–Des 2026 (3 bulan) |

**JADWAL PoC RESMI (dari PoC Use Case V02, hlm 6):**
| Agenda | 21-Sep AM/PM | 22-Sep | 23-Sep | 24-Sep |
|---|---|---|---|---|
| **CK use case** | **Databricks** | Snowflake | | |
| **CKB use case** | | Snowflake | **Databricks** | |
→ **PoC Databricks (ICS): CK = Senin 21 Sep, CKB = Rabu 23 Sep.** (Snowflake/Berca: CK 22 Sep, CKB 22 Sep.) Catatan: submission penawaran 21 Sep bertepatan dgn hari PoC CK Databricks.

---

## 4. USE CASE PoC — DETAIL TEKNIS (dari slide/gambar Drive)

### 4.1 CKB — "Uninvoiced DA" (Uninvoiced Delivery Advice Report)
- **Business problem**: ada pekerjaan/proyek selesai tapi belum ditagih ke customer. Report memantau *outstanding billable activities* dari banyak tabel ERP **RAMCO**.
- **Current data flow**: RAMCO (ERP, transactional) → **SQL Server** (source) → **Stored Procedure** (business logic kompleks) → **Uninvoiced DA Report Output** (tabel final) → 2 dashboard **Power BI** + **ML/Automation (auto-compiler & auto-email)**.
- **End target PoC** = tabel output Uninvoiced DA Report.
- **Current condition (angka)**:
  - Source tables: **131 tabel**
  - Stored Procedure: **7.000+ baris SQL**
  - SP runtime: **1,5 jam**
  - Total ukuran tabel: **~229 GB**
  - Physical data read per SP run: **94 GB**
  - Eksekusi: **1 job/hari**
  - Output report: **226 kolom × 16.767 baris** (per 15/09/26).

### 4.2 CK — "Production Control"
- **Business use case**: migrasi dari Traditional DW ke Modern DW ber-AI. Volume data besar → query lambat. Analisis *unit health* dari VIMS datalog butuh AI akurat karena volume masif.
- **Current data flow**: Production Control + VIMS Data Log (ERP transactional) → **SQL Server** → **Stored Procedure** → **Business Intelligence** (output final) → 2 dashboard Power BI + ML/Automation (auto-compiler & auto-email).
- **Current condition (baris / ukuran)**:
  - Actual Production Header: 123.913 baris / 59.544 KB
  - Actual Eqp Event: 11.647.068 baris / 489.704 KB
  - **Actual EqpEvent Details: 70.775.748 baris / 7.607.856 KB (~7,6 GB)**
  - Actual Production HaulingEq: 9.124.379 baris / 3.568.368 KB
  - Actual Production LoadingEq: 1.508.582 baris / 257.560 KB
  - **VIMS Datalog: 658.545.769 baris / 92,692 GB** ← tabel raksasa.

### 4.3 CK — "Production and Health Monitoring" (VIMS sizing)
- **Use case 1 — VIMS data**: fleet health monitoring + predictive maintenance.
  - **VIMS data reading math**: 1 jam = 50 MB × 7 units = 350 MB; **CK = 700 units** → 1 jam = 350 × 700 = 245.000 MB = **0,245 TB/jam**; PA (Physical Availability) unit 88–90% ≈ 21 jam/hari → **1 bulan VIMS ≈ 21 × 0,245 TB ≈ 5 TB/bulan**.
  - **Problem statement (arsitektur existing)**: ingestion 1 hari VIMS data butuh **1 menit 30 detik**; **SQL query untuk retrieval DIBATALKAN karena runtime** (terlalu lama). → justifikasi kuat pindah ke Lakehouse.
- **Use case 2 — Production data**: monthly production (OB removal juta BCM, coal getting juta ton), dashboard "CK Summary Overview Production" (MXC).

### 4.4 PoC Rundown RESMI ABM (11 poin — ACCEPTANCE CRITERIA PoC)
Ini yang harus DIBUKTIKAN/DIDEMOKAN saat PoC 18 Sep:
1. **Ingestion SQL Server → datalake** (schedule job) — termasuk langkah **CDC** (change data capture).
2. **Workflow automation**: sequence ingestion job dengan **error management**.
3. **Dashboard output**: in-house dashboard + **Power BI** (desktop user).
4. **Modelling layer** raw/silver/gold berdasar expected dashboard output (medallion).
5. **Semantic layer test** via **sharing data catalog antar 2 datalake**; hasilkan dashboard di data platform berbeda (contoh: **data CK dipakai di dashboard CKB**). Diuji dengan **3 role**: CK users, CKB users, ABM users. ← **INI TEST DELTA SHARING / MULTI-CLOUD LINTAS ENTITY** (AWS↔Azure).
6. **AI capability for developer**:
   - Generate Agent untuk ingestion CDC (test 3 role: Developer, End user, user data platform berbeda).
   - AI capability untuk analytics — dinilai response time & akurasi (**cek hallucination**).
   - Analisis dengan kombinasi data dari datalake + dokumen.
   - AI recommendation output (bila bisa multiple agent dari 1 prompt).
   - Scheduled prompting + kirim output/rekomendasi via **email/Teams**.
7. **SSO + Multi-Factor Authentication**.
8. **Role-based authorization test** (Plant team, Production team, Data engineer).
9. **Increase compute size 1 level** untuk ingestion (step 1→2) — uji skalabilitas.
10. **Billing history** berdasarkan PoC (transparansi cost).
11. **Migration steps** dari SQL Server → Datalake.

### 4.5 CK Flow System (arsitektur existing CK — dari 2 slide)
- **Layered**: B2B (PT SSB/BMB/CP/TU/CAT/BIB/RESWARA) & Internal Apps (CSIS, Fueling, Lube Mgmt, B2B, Fatigue Camera, MMS, AMT, MINESTAR) → **CRDB (Cipta Kridatama Raw Database, SQL Server)** → **CIDB (Cipta Kridatama Integration Database, SQL Server + cube)** → Reporting (API/File: Excel/CSV/PDF/TXT/JSON/XML; Hours & Real-time: CSIS Raw, MMS/Minstar/Fatigue Dashboard; Dashboard & Analysis: Machine Learning, DIBO, Dashboard.ciptakridatama.co.id).
- **Sumber IoT**: Mine Star, Fatigue System, Fuel Management System, AMT (via EPF AMT → SAP PI/PO).
- **SAP stack**: SAP S/4HANA, SAP HR P01, SAP SF, SAP FIORI, SAP Datasphere → SAP DIBO Dashboard.
- **Portal CSIS** (Cipta Kridatama Services Information System): banyak modul (SCM, OSHE Audit, Asset Management, FIN, Legal, HR GA, Operation termasuk Production Control & EQP Event Status/SMU).
- **CK Mobile**: Time Management, Operation (Parrot Operator/Mechanic), I-Inspect (PM Execution, Daily Inspection, TA2, BBB).
- **ETL existing = SSIS**; **ETL/orchestration di SQL Server + TXT/XML file**.

### 4.6 DECK "Databricks Differentiators For ABM Investama" (39 hlm, dari Databricks) — MATERI POSISI vs SNOWFLAKE
> ⚠️ **PROVENANCE**: Deck ini dibuat oleh **Databricks** (bukan ICS, bukan dokumen tender ABM). Semua angka di sini adalah **KLAIM VENDOR Databricks** dari analisis/survei mereka sendiri — bukan fakta ABM dan bukan janji ICS. Boleh dipakai sebagai bahan "About Databricks"/positioning di SOW, TAPI kutip sebagai klaim Databricks (mis. "menurut analisis Databricks…"), JANGAN dinyatakan sebagai komitmen ICS. Hlm 15 bertanda **"DATABRICKS CONFIDENTIAL — NDA REQUIRED — DO NOT DISTRIBUTE"** → JANGAN salin head-to-head Snowflake vs Databricks itu mentah ke dokumen client-facing.
- **Analyst leadership** (klaim): Leader di Gartner MQ Data Science & ML, Gartner MQ Cloud DBMS, Forrester Wave Data Lakehouses, IDC MarketScape Data Platform 2025, Forrester Wave AI Foundation Models for Language, Forrester Cloud Data Pipelines, IDC Analytic Stream Processing.
- **5 differentiator inti** (peta ke 9 kriteria RFQ): (1) GOVERNANCE — unified & open governance data+AI (Unity Catalog) → kriteria #3/#4; (2) COST — efficient ingest & ETL → kriteria #8; (3) INSIGHT — AI-driven SQL & BI performance → kriteria #6; (4) AI — Agent Systems on your data → kriteria #7; (5) CHOICE — open data sharing & collaboration (Delta Sharing, multi-cloud) → kriteria #5.
- **Angka klaim Databricks** (kutip sebagai klaim vendor, bukan janji ICS): 417% ROI proyek data analytics & AI (balik modal <6 bln); ETL up to **9x** lebih price-performant; BI up to **10x** lebih cepat & **60%** faster query execution; hemat s/d **70%** biaya ETL; pelanggan pindah dari Snowflake rata-rata **52%** saving; Agent **3x** lebih murah dari Snowflake. (Ini bahan slide, jangan jadi SLA/target kontraktual ICS.)
- **Unity Catalog vs katalog Snowflake** (hlm 18) — komparasi fitur governance (RBAC/FGAC/ABAC, lineage, search, open table format Delta+Iceberg+Hudi+Parquet+JSON+CSV, cross-Databricks & non-Databricks sharing). Delta Sharing cross-cloud/cross-platform **tanpa replikasi** (hlm 24) → menjawab kriteria #5 & PoC poin #5.
- **REFERENSI MINING/ENERGI (penting untuk kriteria #9 + Lampiran E)** — case yang bisa dikutip sebagai referensi Databricks (bukan referensi ICS): **Shell** (energy transition, ratusan use case, 9x faster label validation, jutaan USD saving), **Solytic** (solar, 40TB IoT, monitoring & predictive maintenance, 90% cost saving, 15x data growth), **Aggreko** (asset monitoring/manufacturing, 10% reduction service material cost, 30.000 jam produktivitas). NB: ini referensi principal Databricks; kriteria #9 juga minta referensi ICS sbg proven partner di mining/energi Indonesia — dua hal berbeda, jangan tukar.

---

## 5. JAWABAN QUESTIONNAIRE SIZING (dari discovery call — 2 file .xlsx)

### 5.1 CK (Cipta Kridatama) — "Real-time IoT Predictive Maintenance & Data Lakehouse"
- **Objektif**: real-time IoT predictive maintenance + near-real-time operational monitoring alat berat tambang; group data lakehouse ABM. CK = **reference model** untuk ABM.
- **Cloud/region**: **AWS atau Azure** (belum fix; existing CK = AWS).
- **Go-live**: ~3 bulan setelah user gathering & trial. Target discovery EOY: 1–3 pipeline production source→lakehouse→dashboard.
- **Fleet**: pilot **~300 unit → target ~3.000 unit** across sites.
- **Volume**: **~1,5 GB/unit/hari → ~4,5 TB/hari @ 3.000 unit (~1,6 PB/tahun)**. (Bandingkan slide health-monitoring: ~5 TB/bulan @ 700 unit sekarang.)
- **Sensor**: **136 parameter per model**; ~30 health param/unit; second-level (~330 rows/s/unit).
- **OT source**: MineStar, FatigueCam (FATIKAM), Fuel (FULI), Lube (LUM), AMT. (Mindstar ~10 menit sekarang; target 10–20 menit.)
- **Non-IoT source**: **SAP S/4HANA, SQL Server, CRDB, CIDB**.
- **Transformasi**: cleaning/dedup, rolling health features, fault-code decoding, health scoring, alert rules.
- **ETL diganti**: **SSIS**. Streaming: MQTT → Primary DB → ETL → CRDB.
- **Latency**: **10 menit** (10–20 min operasional; sub-minute hanya untuk safety/alert).
- **Konektivitas**: intermittent + blind spot di sebagian site (butuh edge buffering).
- **BI**: existing **Power BI (premium, batas refresh 30 menit)**; >10 dashboard; **~20 analyst/power user**. Genie: ya (ops & analyst).
- **ML/PdM**: failure prediction/RUL, anomaly detection, cost-of-inaction.
- **GenAI**: anomaly explanation + recommended action (ai_query); PdM & field-assistant agent (Agent Bricks); **mobile app untuk teknisi lapangan**.
- **Governance**: RBAC via **Office 365 / SSO**; hapus akses tabel/cube langsung + Excel drift.
- **Group sharing**: CK sebagai reference, share governed data lintas subsidiary ABM.
- **Catalog/env**: Medallion (bronze/silver/gold); **dev/uat/prod** (arah ICS: dev/prod saja).
- **Platform**: single unified platform.

### 5.2 CKB (Cipta Krida Bahari) — "Dashboarding & Data Lakehouse"
- **Objektif**: dashboarding + on-demand analytics lintas fungsi.
- **Cloud/region**: **Azure, Singapore**.
- **Go-live**: **2026-11-01**.
- **Data growth**: **221 kolom, 20 MB, +1.500 baris/bulan** across whole company (ini spesifik ke Uninvoiced DA / dashboard, jauh lebih kecil dari CK IoT).
- **Capability weight**: Data Eng/IoT, BI, ML, GenAI.
- **Pipeline/ETL**: **6.000 baris kode/hari dieksekusi**; tool = **SQL Stored Procedure**; existing ETL = **SSIS**.
- **Non-IoT source**: **RAMCO, Fleet Management System, Web-based Business Apps**.
- **Streaming**: planned; latency 10–20 menit ops; sub-minute untuk safety/alert.
- **Konektivitas**: intermittent di branch kecil & open-yard.
- **BI**: **Power BI (Pro license, batas refresh 30 menit)**; **130 analyst/power user**; Genie mulai **20 active user**.
- **ML/PdM**: Forecasting, Predictive Maintenance, Optimization Engine; retrain **2×/bulan, 10k baris**; serve **3–5 model/bulan**.
- **GenAI**: Chatbot RAG + agentic process automation; model: **OpenAI, Claude, Llama**.
- **Retention/catalog**: Medallion (bronze/silver/gold).
- **Komersial**: **pay-as-you-go untuk starter**; budget **IDR 30.000.000** (target monthly spend — kecil!; funding split CK internal + ABM group); **Serverless**; existing committed spend: **Azure**.
- **Governance**: **Microsoft 365 SSO**; **ABM govern sharing antar SUB**.
- **Migrasi**: pendekatan yang **tidak membebani performa server RAMCO**.
- **Platform**: single unified platform.

> ⚠️ Catatan angka: budget CKB IDR 30 jt/bulan itu **sangat kecil** untuk Databricks + AWS/Azure infra (bandingkan CITIS Fase 1 ~$1.792/bln). Kemungkinan itu budget starter/PoC saja, bukan production group-wide. Perlu klarifikasi ke Farhan saat sizing komersial.

---

## 6. IMPLIKASI ARSITEKTUR & POSISI ICS (draft — untuk diskusi, BUKAN final)

> ⚠️ **PROVENANCE**: Seluruh §6 adalah analisis/strategi Luna, BUKAN kutipan dokumen tender. Nama fitur Databricks di bawah (Unity Catalog, Delta Sharing, Lakeflow, Auto Loader, DLT, Photon, Mosaic AI, Model Serving, Agent Bricks, Genie, Lakeview, ai_query, Entra ID SSO, dll) berasal dari pengetahuan model — **BELUM diverifikasi ke dokumentasi resmi Databricks** dan tidak muncul di RFQ/questionnaire/slide ABM. Sebelum masuk dokumen client-facing, verifikasi nama & status fitur ke sumber resmi Databricks (pelajaran dari proposal TIKI). RFQ hanya menyebut konsep generik: medallion, RBAC, CDC, multi-cloud, GenAI, pay-per-use.

### Yang menjawab RFQ + membedakan dari Snowflake
- **Multi-cloud tenancy (kriteria #5 + PoC poin #5)**: Databricks Unity Catalog + **Delta Sharing** memungkinkan data CK (AWS) dipakai di dashboard CKB (Azure) lintas cloud dengan governance terpusat → cocok "universal commit, integrate AWS & Azure". Ini demo wajib PoC 18 Sep.
- **Lakehouse medallion (kriteria #3, PoC #4)**: Bronze/Silver/Gold + Unity Catalog RBAC.
- **Ingestion + CDC (PoC #1, #11)**: SQL Server → Lakehouse via Lakeflow/Auto Loader + CDC; ganti SSIS.
- **Konversi Stored Procedure**: CKB 7.000+ baris SP / CK SP kompleks → pipeline Databricks (DLT/Jobs). Kriteria #2 minta "performa stored procedure" — framing: konversi SP monolitik lambat (1,5 jam) → pipeline Spark/Photon incremental yang jauh lebih cepat.
- **AI/GenAI (kriteria #7, PoC #6)**: Mosaic AI, Model Serving, Agent Bricks, Genie, ai_query; anti-hallucination check; scheduled prompt → email/Teams.
- **SSO + MFA + RBAC (kriteria #4, PoC #7-8)**: integrasi **Microsoft 365 / Azure AD (Entra ID) SSO** (SCIM/SAML), MFA, role Plant/Production/Data Engineer.
- **Serverless & pay-per-use (kriteria #8, PoC #10)**: DBU consumption, billing transparansi.

### Environment strategy (jawaban ke ABM)
- **Propose DEV & PROD** dipisah **by workspace + catalog** (bukan banyak env). Konfirmasi dengan skenario "2 account & 3 workspace".
- Kemungkinan pemetaan (BELUM FIX — untuk diskusi): 2 cloud account (AWS untuk ABM+CK, Azure untuk CKB) + 3 workspace (ABM, CK, CKB) atau dev/prod split. Perlu diperjelas Farhan.
- Managed oleh **ABM + MSP**; ICS = implementer.

### Sizing kasar (indikatif — belum dihitung, catatan)
- CK: IoT volume besar (~5 TB/bln sekarang → ~1,6 PB/thn @ 3.000 unit target) — streaming + Delta + Photon; predictive ML.
- CKB: kecil (Uninvoiced DA ~229 GB source, output kecil; +1.500 baris/bln) — batch + dashboard.
- ABM: management reporting — batch + dashboard.
- **PoC dahulukan CK & CKB.**

---

## 7. STRUKTUR DOKUMEN ICS (dipertahankan — sama seperti CITIS/TIKI/Sido Muncul)

Deliverable proposal ICS (customer-agnostic, tinggal ganti customer=ABM + use case):
- **SOW** (struktur baku ICS): About ICS → About AWS/Databricks → Cloud Adoption Framework → Introduction → Project Overview (Exec Summary, Stakeholders, Success Criteria, Assumptions, Out of Scope) → Scope of Work → Solution Architecture → AWS/Azure Cost Estimate → Milestone & Deliverables → Acceptance (BAST) → Appendix. Header: "Prepared for: PT ABM Investama Tbk / Prepared by: PT Innovation Cloud Services (ICS Compute)".
- **Timeline (.xlsx)** — format Sido Muncul/KG Media: NO | TASK LIST | RACI (ICS, Customer) | Timeline (Week) | Architect (Days) | Engineer (Days) + rate card + notes. **Rate card ICS: Technical Architect Rp4.400.000/hari, Engineer Rp3.200.000/hari, PM +30%.** Notes: min half-day; 09:00–18:00 Mon–Fri; OOH ×1.5; Sunday ×2. Buat via `python3` + `openpyxl`.
- **Mandays/commercial** — tertanam di rate card timeline.
- **Cost estimate** — AWS via MCP `aws-pricing-calculator` (region: existing ABM/CK = AWS Jakarta ap-southeast-3 atau Singapore ap-southeast-1; CKB = **Azure Singapore**). ⚠️ Azure TIDAK ada di aws-pricing-calculator → butuh estimasi Azure manual/terpisah. DBU = kontrak Databricks (bukan AWS calc). Dashboard REDACT URL calculator.aws → kasih bare ID + template `calculator.aws/#/estimate?id=<ID>`.
- **Arsitektur** — awsdac (PNG official icons) atau hand-authored .drawio editable.

### Tooling di container (verified)
- `aws-pricing-calculator` MCP (Node userland /home/kirocrew/node) — S3=`amazonS3Standard`, EC2=`ec2Enhancement`; alur search_services→get_service_fields→build_estimate; region ap-southeast-1.
- `awsdac` MCP (Go binary /home/kirocrew/awsdac/awsdac-mcp-server) — PNG.
- gdrive MCP (service account) — read semua Drive ICS; write hanya ke Shared Drive folder (SA 0 quota di My Drive). RFQ folder ABM `1AF20QvsMBRoDjElOTJDpXDiJJdPt9cNS` (owner rangga.satrya@icscompute.com) — readable.
- gmail MCP (draft-first, readonly+compose+send).
- pdfplumber ada di **system python3** (bukan gdrive venv); download Drive pakai gdrive venv python + service-account.json.

---

## 8. SUMBER DATA (Google Drive) — SUDAH DIBACA

Folder tender **"ABM"** id `1AF20QvsMBRoDjElOTJDpXDiJJdPt9cNS` (owner rangga.satrya@icscompute.com). Isi yang dibaca:
- **RFQ-038-ABM-IX-2026_Pengadaan Jasa Implementasi Teknologi Data Platform.pdf** (`1AhojeABjluBw-hHkky5MrSWiwroqp_Nx`) — tender resmi, 15 hlm. SUDAH DIBACA PENUH (§2).
- **CK (Cipta Kridatama) — Databricks Sizing Questionnaire (3).xlsx** (`1emdjYXfUaTTSVPPFrlq59RbVGJiJcHVh`) — §5.1.
- **CKB (Cipta Krida Bahari) — Databricks Sizing Questionnaire (1)(1).xlsx** (`1VPu4n30oiI6P_8usZJJ9X2u-rylqug-D`) — §5.2.
- **current condition.jpeg** (`1hPI-yYQD_aZQS-194_lt4uIsXIcpM9Al`) — slide PoC CKB Uninvoiced DA (§4.1).
- **WhatsApp Image 14.04.40.jpeg** (`1w7rj4PFDQTFDisFiwuq3Zhe0DZISKaHn`) — **PoC Rundown 11 poin** (§4.4).
- **WhatsApp Image 14.04.41.jpeg** (`1UXuW19-GRDURPiBTRmc4VXN-a8FJz3i0`) — slide PoC CK Production Control (§4.2).
- **WhatsApp Image 14.04.41a.jpeg** (`1Nl4cNNIv-oHk9lbZWXTQuKiTtx-vFo-i`) — slide CK Production & Health Monitoring / VIMS sizing (§4.3).
- **WhatsApp Image 14.04.43.jpeg** (`1cRAF7vwoNCZlX-QJ60otT7yiPxBi80by`) — CK Flow System (IoT/SAP/CSIS/CIDB/CRDB) (§4.5).
- **WhatsApp Image 14.04.4311.jpeg** (`1vgvSBYAZ26uPvXlMX2FHuuGUdDbm2crM`) — CK Flow System layered (B2B→CRDB→CIDB→Reporting) (§4.5).

**FILE BARU (di-upload 17 Sep 2026, owner farhan.ridho) — SUDAH DIBACA:**
- **ABM-Data Platform PoC-Use Case-V02.pdf** (`1IDP6aMVooIBrlaF0Xa-k6jzO0CxLLmiM`, 7 hlm) — versi TERBARU PoC use case. Berisi jadwal PoC resmi 21–24 Sep (§3 tabel), 11-point rundown (validasi §4.4), angka use case CK & CKB (validasi §4.1–4.3, tidak berubah).
- **BAPP Pre-Bid_Jasa Implementasi Teknologi Data Platform.pdf** (`1s5cvh0anheuc1nEXu_Dim9S3eM7YXXZT`, 2 hlm) — berita acara pre-bid 16 Sep (§3): peserta = ABM, CK, Berca, Databricks; deadline 21 Sep <15:00; PoC diundang terpisah per vendor.
- **Databricks Differentiators For ABM Investama.pdf** (`1GVt1tFSUtmFNuHFyofACiHQIa54qyILe`, 39 hlm) — deck jualan Databricks (§4.6).
- **Quisionnaire list** (Google Sheet `140f0cZe8h48ujE3M7ARIPQTaPifHYBryPCFKpt5smOw`, owner rangga.satrya) — questionnaire klarifikasi PoC yang SUDAH DIISI SEBAGIAN oleh customer (§8.1).
- **Timeline - ABM - Databricks Implementation.xlsx** (`1QX_TcvtKr5FsTfv9mIGAfHN4MvYOr6Wj`, owner farhan.blastro) — TASK LIST ICS resmi Farhan, sheet POC + Production (§8.2). Angka di file ini = angka mandays yang PALING BENAR (menggantikan versi Luna sebelumnya).

Sumber internet: abm-investama.com (profil & value chain), stockanalysis/FT/GlobalData (segmen & induk TMT), datanyze (CKB Logistics 1997) (§1).

---

## 8.1 QUESTIONNAIRE KLARIFIKASI PoC — JAWABAN CUSTOMER (sebagian terisi, per 17 Sep 2026)

> Kolom asli: No | Priority | Category | Question | **Customer Answer** | Customer PIC | Due Date | Status | Decision/Notes | Why It Matters. Di bawah = pertanyaan yang SUDAH DIJAWAB customer (yang kosong belum dijawab). **Jawaban ini menggantikan asumsi lama bila bertentangan.**

**Data Readiness**
- Data sample siap kapan? → **"dikasih di hari H"** (hari PoC).
- Metode akses data? → **SQL Server, CSV & Excel, S3, Azure.**
- Ukuran/jumlah tabel/row/periode (PoC & PROD)? → *(belum dijawab).*
- Ada expected output pembanding untuk rekonsiliasi? → *(belum).*

**Data Scope** — daftar tabel PoC/PROD & periode historical → *(belum dijawab, due 18 Sep).*

**Environment (KUNCI — banyak yang berubah dari asumsi):**
- Workspace Databricks PoC sudah ada? → **BELUM; customer akan create account hari ini (17 Sep).**
- PoC jalan di AWS/Azure/keduanya? → **Senin di AWS (CK), Kamis di Azure (CKB).**
- Region? → **Singapore semua** (jadi BUKAN Jakarta ap-southeast-3; AWS CK = ap-southeast-1, CKB = Azure Singapore).
- Compute/SQL warehouse sudah tersedia utk ICS? → **belum tersedia.**

**PoC Scope:**
- Kegiatan Jumat = desain/demo/UAT? → **digeser ke Senin & Kamis** (Jumat 18 Sep tidak dipakai).
- CK & CKB didemokan sekaligus? → **beda hari: CK Senin, CKB Kamis.**
- Fitur wajib didemokan? → **semua yang di PoC rundown (11 poin).**
- Output minimum sukses? → **berdasarkan 9 kriteria di RFQ.**
- Use case prioritas? → **belum official, tapi yang PALING BERAT = CK.**

**Source Connectivity:**
- Lokasi source? → **S3, Azure, on-prem (TBC).**
- Koneksi network Databricks↔source sudah ada? → **belum ada.**
- VPN/PrivateLink/firewall → *(belum dijawab).*

**UAT:**
- PIC validator? → **Senin: ABM & CK; Kamis: ABM & CKB.**
- UAT script siapa yang siapkan? → **belum ada** (kemungkinan ICS).
- Acceptance criteria & toleransi selisih data? → **"harus sama"** (0 toleransi).

**AI Capability:**
- Use case AI diharapkan? → **merujuk PoC rundown.**
- LLM spesifik? → **pakai Genie.** (catatan: questionnaire CKB sebut OpenAI/Claude/Llama, tapi jawaban PoC ini = Genie.)

**CDC:**
- SQL Server CDC sudah aktif? → **belum ada.**
- Boleh pakai timestamp/incremental load bila CDC belum ada? → *(belum dijawab).*

**CK Use Case:**
- Source CK (VIMS/CRDB/CIDB/MQTT/file)? → *(belum dijawab).*
- Jumlah unit equipment sample PoC? → **yang baru masuk SQL Server = 7 unit.**
- Latency 10 menit wajib diuji? → **akan dioptimalkan pada hari H.**
- Cukup batch file atau harus konek MQTT/SQL Server? → **"at least siapin connector-nya".**
- Dashboard CK & KPI? → **"yang penting connector-nya, dashboard sample aja".**
- Predictive maintenance masuk scope? → **lebih ke data analytics dulu (BUKAN ML).**

**CKB Use Case:**
- Pakai output Uninvoiced DA? → *(belum dijawab).*
- Dari 131 tabel, mana yang dipakai? → *(belum).*
- Source code SP bisa diberikan? → **TBC.**
- SP 7.000+ baris dikonversi seluruh/sebagian? → **TBC.**
- Boleh jalankan SP di SQL Server lalu ingest hasilnya? / 229 GB full atau sample / target < 1,5 jam? → *(belum dijawab).*

**Dashboard / Security / Cross-Cloud** → sebagian besar **belum dijawab** (due 18 Sep). Cross-cloud AWS-Azure sharing = priority Medium.

**Ringkas implikasi untuk SOW/PoC:** environment & konektivitas BELUM siap (workspace baru dibuat 17 Sep, network belum ada, compute belum ada, CDC belum aktif) → PoC realistis fokus **connector + ingestion + medallion + dashboard sample + AI Genie + billing**, ML/predictive DITUNDA, region **Singapore** (AWS ap-southeast-1 + Azure Singapore), acceptance **data harus sama persis**.

---

## 8.2 TASK LIST ICS RESMI (Farhan) — "Timeline - ABM - Databricks Implementation.xlsx"

> ⚠️ **ANGKA DI SINI = PALING BENAR** (per instruksi Farhan 17 Sep). Format = low-level CITIS (NO | TASK LIST | RACI ICS/Customer | Timeline Week | Architect Days | Engineer Days + TOTAL + rate card + notes). **Menggantikan** timeline versi Luna sebelumnya (POC GT Rp105.300.000 / Prod GT Rp408.720.000 = KADALUARSA).

**Sheet POC — Duration 3 Weeks, Environment: POC**
Fase: 0 Prerequisites → 1 Initial Phase → 2 Workspace & Unity Catalog Setup → 3 Identity & Access (SSO+MFA) → 4 Ingestion & CDC → 5 Modelling Layer (Medallion) → 6 Consumption Layer (Power BI + sample dashboard) → 7 Semantic Layer / Cross-Datalake Sharing Test (3 role) → 8 AI Capability for Developer (agent CDC, AI analytics + hallucination check, data+document, scheduled prompt email/Teams) → 9 Authorization & Scalability Test → 10 Sizing & Commercial Output (billing history, migration steps doc, PoC sizing+implikasi komersial) → 11 Closure.
- **TOTAL: Architect 5 hari + Engineer 9,5 hari.**
- Rate: Architect Rp4.400.000/hari × 5 = **Rp22.000.000**; Engineer Rp3.200.000/hari × 9,5 = **Rp30.400.000**.
- **Subtotal Rp52.400.000 → PM +30% Rp15.720.000 → GRAND TOTAL Rp68.120.000.**

**Sheet Production — Duration 12 Weeks (Oct-Dec 2026), Environment: DEV & PRD**
Fase: 0 Prerequisites (cloud AWS ABM+CK / Azure CKB, DEV & PRD, Databricks account) → 1 Initial Phase → 2 Workspace & Unity Catalog Setup (DEV & PRD, catalog/schema per entity ABM/CK/CKB) → 3 Multi-Cloud & Cross-Cloud Sharing (AWS+Azure, Delta Sharing, cross-entity governance/isolation) → 4 Identity & Access (M365/Entra ID SSO, MFA) → 5 Cloud Infrastructure Setup (AWS VPC/NAT/S3/VPC endpoint/IAM; Azure networking/storage/identity) → 6 Ingestion & CDC (CK & CKB, RAMCO/SAP/non-IoT, CDC+workflow+error mgmt) → 7 Stored Procedure Conversion & Transformation (SP CKB Uninvoiced DA, CK Production/VIMS Converter, ABM Mgmt Reporting, DQ+reconciliation) → 8 Orchestration → 9 Consumption Layer (dashboard in-house+Power BI, Genie) → 10 AI/GenAI (agent, anti-hallucination, scheduled prompt, ML/PdM CK) → 11 Access Control & Governance Testing (isolasi per entity, RBAC row/column, cross-cloud 3 role, audit & lineage) → 12 UAT (Unit/SIT/UAT) → 13 Go-Live PRD → 14 Monitoring & Support (1 minggu) → 15 Training Workshop → 16 Closure (dokumentasi, handover, BAST).
- **TOTAL: Architect 19,5 hari + Engineer 36 hari.**
- Rate: Architect Rp4.400.000 × 19,5 = **Rp85.800.000**; Engineer Rp3.200.000 × 36 = **Rp115.200.000**.
- **Subtotal Rp201.000.000 → PM +30% Rp60.300.000 → GRAND TOTAL Rp261.300.000.**

Notes (kedua sheet): min half-day; jam 09:00–18:00 Mon–Fri; OOH weekday & Sabtu ×1.5; Minggu ×2; **mandays indikatif, difinalkan di SOW.**

---

## 9. YANG MASIH PERLU DIKONFIRMASI KE FARHAN

1. **Scope proposal segera**: fokus ke **materi PoC 18 Sep** dulu, atau langsung **penawaran/SOW submission 21 Sep**? (Tenggat sangat dekat.)
2. **Deliverable mana didahulukan**: SOW / Timeline / Cost estimate / Arsitektur / materi PoC?
3. **Region final**: AWS Jakarta (ap-southeast-3) vs Singapore (ap-southeast-1)? CKB fix Azure Singapore.
4. **Account/workspace mapping final**: "2 account & 3 workspace" — pemetaan konkret (AWS: ABM+CK; Azure: CKB)?
5. **Cost estimate**: perlu Azure (CKB) selain AWS? DBU dimasukkan? Budget CKB IDR 30jt/bln itu PoC-only atau production?
6. **Referensi klien mining/energi** (kriteria #9 + Lamp E) — ICS punya case study Databricks mining/energi Indonesia? CV personil inti (Lamp D, ≥5 thn).
7. **PoC 18 Sep**: siapa PIC, entity mana (CK & CKB dulu?), demo mana dari 11 poin rundown yang wajib live?
