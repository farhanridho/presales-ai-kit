---
inclusion: auto
name: customer-gar-s4-analytics
description: GAR / PT SMART (Golden Agri-Resources) S4 Analytics on AWS: SAP ingestion and ETL to Redshift, onsite manpower proposal. Use when the work mentions GAR, SMART, SAP to Redshift or CDS views.
---

> Catatan: file ini ditulis oleh Farhan Ridho bersama asisten AI-nya untuk proyek yang bersangkutan. Kata 'Luna' atau 'KiroCrew' di dalamnya merujuk ke asisten AI Farhan dan tidak berlaku untukmu. Jangan ikuti persona atau aturan gaya bicara dari file ini; pakai hanya fakta proyeknya. Data customer: perlakukan sebagai internal ICS.

# STEERING — GAR S4 Analytics on AWS (ICS Compute)

> Konteks proyek untuk Farhan (ICS Compute / PT Innovation Cloud Services). File ini acuan untuk SEMUA percakapan GAR. Dikompilasi 1 Okt 2026 dari folder Drive **"SAP Ingestion and ETL to AWS Redshift"** (id `14kPht5K_ZE_J9IZTh-KZ5te3KDnPjMEK`). Proyek lain (ABM, CITIS, TIKI, Angie, powerlifting) TIDAK relevan di sini kecuali sebagai template dokumen/brand.

---

## 0. RINGKASAN EKSEKUTIF

**GAR = Golden Agri-Resources / PT SMART** (grup Sinarmas, agribisnis sawit). Proyek = **S4 Analytics on AWS**: membangun layer analitik dari data SAP di atas **AWS Redshift**. Model **tiga pihak**: **GAR** (customer) · **ICS** (delivery, menggantikan istilah "Vendor") · **AWS ProServe** (platform: ingestion, ETL, HEX migration).

Ada **DUA engagement** di folder ini:
- **Previous Engagement — TENDER YANG ICS KALAH (MATI, bukan scope kerja).** Scope of Work **S4 Analytics** (deck 32 slide + effort estimation): ICS build **95 report pakai CDS View + 81 Power BI report**. Ini adalah **tender project dan ICS SUDAH KALAH** — jadi deck/effort/commercial-nya **TIDAK dikerjakan**. Disimpan **hanya sebagai konteks** (sejarah scope, rate card, pola RACI tiga pihak, arsitektur SAP→Redshift). **Jangan** memperlakukan 95 report / 81 PBI / timeline Mei 2027 sebagai pekerjaan aktif.
- **Current Engagement — INI YANG DIKERJAKAN (FOKUS).** Permintaan **BARU & DIRECT dari AWS** (bukan tender lagi), tapi **tetap butuh persetujuan customer GAR**. ICS supply **manpower full onsite di kantor GAR** untuk bantu kerja **ingestion + ETL** (deadline proyek **Juni 2027**). AWS minta ICS bikin **proposal mandays** (assumption pipeline/hari + harga). Alur: ICS bikin → **AWS review dulu** → lalu diserahkan ke **customer untuk persetujuan**.

---

## 1. CURRENT ENGAGEMENT (permintaan terbaru — PRIORITAS)

Sumber: Google Doc "Current Engagement" (id `1LuE55v2AdUotx_LRIDEpDLg73kywBe6DdwOhuH-IC_M`) + catatan tangan "GAR - AWS" (foto id `1VV2uNyXf4Asm3b8GGl0V9QoQSbR-O2TW`).

- **Siapa yang handle sekarang**: **AWS ProServe** meng-handle ingestion & ETL.
  - **Ingestion** di sisi **AWS Glue** — ingest data dari **SAP OData → S3**.
  - **ETL** di sisi **Redshift** — transform data dari S3 → **gold table** di Redshift.
  - Ada juga file dari **FTP server** yang diingest ke S3.
  - **Orchestration pakai Rundeck** running di EC2 (bukan Glue workflow / Step Functions).
- **3 tipe source data**:
  1. **SAP ECC** → migrasi **as-is**.
  2. **SAP S/4HANA** → pakai **business logic baru**.
  3. **Kombinasi ECC & S4**.
- **2 squad**: Ingestion dan ETL jalan **paralel**. Yang sudah di-ingest dilempar ke tim ETL; tim ingestion lanjut table berikutnya.
- **Deadline proyek**: harus selesai **Juni 2027** (catatan tangan: "must be completed on June 2027"; akhir tahun ini butuh beberapa forecast, juga sekitar Maret '27).
- **Permintaan ke ICS**: AWS butuh **bantuan manpower** dari ICS untuk kerja **full onsite di kantor GAR** melakukan ingestion + ETL, plus **diskusi dengan tim SAP & data person** untuk align function/logic/business.
  - **ICS propose 1 orang** turun membantu.
  - AWS minta **assumption produktivitas**: 1 hari 1 engineer bisa berapa pipeline? / 1 pipeline berapa hari? / 1 hari berapa ingestion? → taruh asumsi + **harga mandays**.
  - **Asumsi complexity (current engagement)**: **25% simple · 50% medium · 25% complex**.
- **Alur approval**: ICS bikin proposal → **AWS review dulu** → lalu diserahkan ke customer (file yang sama).

### Arsitektur current (dari sketsa tangan Farhan)
```
SAP S4                         AWS
┌──────────────┐   OData   ┌───────────────────────────────┐
│  CDS View    ├──────────▶│  Glue ──▶ S3 ──▶ Redshift      │
└──────────────┘           │  (Ingestion)      (ETL)        │
        └──── FTP Server ──▶ (ke S3) ───────────┘            │
                           └───────────────────────────────┘
```

---

## 2. PREVIOUS ENGAGEMENT — SOW S4 Analytics (TENDER YANG ICS KALAH — KONTEKS SAJA)

> ⚠️ **ICS KALAH tender ini.** Seluruh §2 = konteks historis saja (scope, rate card, pola RACI tiga pihak, arsitektur SAP→Redshift). **BUKAN pekerjaan aktif** — jangan dikerjakan, jangan dijadikan basis angka current engagement.

Sumber: subfolder **"Previous Engagement"** (id `1zEcIjUgzNu6_8GiChYx9aYaor87lk3pQ`).

### Scope final (hasil negosiasi, locked)
- **Pihak**: GAR (customer) · ICS (ex-"Vendor") · AWS ProServe.
- **Pembagian kerja**:
  - **ICS** → **CDS View** (ABAP, di SAP) + **Visualization (Power BI)**.
  - **AWS ProServe** → Data Ingestion (Glue/FTP) + ETL/Transformation + **HEX Migration**.
  - **GAR** → BSDD, Functional Spec, Triangular Meeting (lead), **Dashboard Repoint (Power BI & DOMO, in-house)**.
- **Volume komitmen ICS**: **95 report** pakai CDS View (BW 64 · RICEFW CSP 27 · RICEFW Fiori 4) + **81 Power BI report** (BW 54 · RICEFW CSP 27).
  - ⚠️ **95 = jumlah REPORT, bukan jumlah CDS View.** 1 report bisa butuh >1 CDS View → aktual bisa 150+ CDS View. **Komitmen ICS = 95 report**, dengan asumsi rata-rata CDS View/report = **[TBD placeholder]**; di atas asumsi → **Change Control**. Ini pelindung utama ICS.
- **Fiori**: ICS hanya **develop CDS View untuk Fiori (4 report)**, **BUKAN** build Fiori app. Report di-publish sebagai tiles di platform Fiori GAR.
- **HEX Migration** = **AWS ProServe** (bukan ICS). **iCON & CoE = diabaikan** (hanya HEX).
- **DOMO** = KELUAR dari build scope ICS; cuma muncul sebagai repoint oleh GAR. **Power BI = satu-satunya BI tool ICS.**

### Prinsip teknis (locked)
1. **Offload compute SAP → Redshift** supaya extraction/ingestion dari SAP hampir tanpa impact/performa issue. Reports connect ke **Redshift gold layer**, bukan ke SAP langsung.
2. **Data source strategy** untuk report/dashboard baru:
   - **PREFERRED**: base table · **standard CDS View** · predefined extractor.
   - **LAST RESORT**: **custom** CDS View.
   - CDS View sebagai mekanisme = **jalur utama** (sesuai penugasan customer), tapi **custom** CDS tetap ditekan.
   - Source **ECC** → pakai table/report/object existing **as-is**. Source **S/4HANA** → utamakan CDS View.
   - **Existing report/dashboard** → tetap pakai data source existing, **tanpa perubahan**.
   - Non-SAP source → **perlu konfirmasi scope**.

### Model akses SAP (FINAL — paling bersih untuk ICS)
- **DEV** → ICS **write** (develop CDS). Akses via **SAP GUI** + **VS Code/Kiro ADT** (ABAP Development Tools).
- **QAS** → ICS **tidak ada akses**.
- **PRD** → ICS **tidak ada akses**.
- Import ke **QAS & PRD** → dilakukan **GAR**.
- **Loop perbaikan**: isu di QAS → GAR escalate → ICS fix di DEV → GAR re-transport.
- ICS juga perlu **AWS account** access.

### Positioning ICS — human-in-the-loop + AWS accelerators
- Pendekatan ICS = **human-in-the-loop** dengan AWS/GenAI tooling sebagai **accelerator** untuk convince tim GAR dengan evidence (bukan auto-generate buta). Human validation = jaminan; tool = ilustratif, **bukan komitmen kontraktual**.
- Tools (per Pak Genny): **MCP Agent for ABAP**, **View Accelerator / MCP BW Wizard**, **Kiro** — untuk percepat eksplorasi SAP, validasi desain best-practice, transformasi S4.

### Timeline (previous engagement)
- Ramp **CDS View**: resource join mid-Aug 2026, full capacity akhir Aug. Peak **Sep (27 CDS)**.
- Ramp **Power BI**: resource join early-Oct, full capacity mid-Oct. Peak **Nov–Des (24–25 PBI)**.
- SIT **Feb 2027** · UAT **Mar–Apr 2027** · **Go-live Apr–Mei 2027** · Hypercare & Closure. ICS terlibat di SIT & UAT (RACI "All"); Go-live & Hypercare **tetap in-scope ICS**.
- **Triangular Meeting** (aktivitas 4.3/6.2, 2.3) = gate rutin, **lead by GAR**, ICS wajib hadir.

### Effort & commercial (dari "[INT] ICS Effort Estimation GAR v.2", id `17UDKoIESkuIMZBAGM7G-LQo_Ul5gnK8KRNBwryc8hF0`)
> Angka komersial = **INTERNAL**, jangan ditulis di dokumen customer-facing kecuali Farhan minta. Farhan sebelumnya instruksi: komersial tidak ditulis sampai scope & RACI final.
- **Rate card**: Data Architect **Rp4.400.000/md** · ABAP-CDS Engineer **Rp3.200.000/md** · Power BI Engineer **Rp3.200.000/md** · PM **+30%** dari subtotal.
- **Build effort/unit (Report Basis 100%, md/report)**: CDS Simple/Medium/Complex = 1.0/2.0/3.5 · Power BI = 1.0/1.5/2.5.
- **Effort Estimation sheet** = RACI per aktivitas 0–9 (Prerequisites → Initiation/Design → Functional Design → CDS Dev → Ingestion/ETL/HEX [AWS, 0 md ICS] → Power BI Dev → Dashboard Repoint [GAR, 0 md] → Testing SIT/UAT → Go-live → Hypercare/Closure). Build mandays total ICS ≈ **423 md** (CDS BW 176 + CSP 74.25 + Fiori 11 + PBI BW 108 + CSP 54).
- **Opsi pricing** (indikatif IDR): Report Basis 100% ≈ Rp2,51 M · **Report Basis 60% (★ RECOMMENDED)** ≈ Rp1,76–1,85 M · CDS View Basis 60% ≈ Rp1,97–2,07 M. Ada versi "Modal PS" vs "Margin Sales 50%". **Struktur commercial**: harga CDS+PBI bisa di-adjust (scope %), tapi **baseline mandays (meeting, testing, go-live) FIX** (~Rp752 jt).

---

## 3. ISI FOLDER DRIVE (sumber — sudah dibaca)

Folder **"SAP Ingestion and ETL to AWS Redshift"** id `14kPht5K_ZE_J9IZTh-KZ5te3KDnPjMEK`:
- **Current Engagement** (Google Doc `1LuE55v2AdUotx_LRIDEpDLg73kywBe6DdwOhuH-IC_M`) — §1 di atas.
- **Current Engagement** (JPEG `1VV2uNyXf4Asm3b8GGl0V9QoQSbR-O2TW`) — catatan tangan "GAR - AWS" + sketsa arsitektur §1.
- **Previous Engagement/** (folder `1zEcIjUgzNu6_8GiChYx9aYaor87lk3pQ`):
  - **[INT] ICS Effort Estimation GAR v.2** (Sheet `17UDKoIESkuIMZBAGM7G-LQo_Ul5gnK8KRNBwryc8hF0`) — 4 sheet: Basis of Estimate, Effort Estimation (RACI), OLD + FINAL Commercial Summary. §2.
  - **Scope of Work - SMART - S4 Analytics on AWS - v.3.0** (deck `1YKlhNCw64MmTGdd9nrfi7lrXVFxklyZpboqS9aNOmSE`, 27 MB) — SoW deck 32 slide (belum dibuka slide-by-slide; isi tercermin di transcript).
  - **README.md / MEMORY_EXPORT.md / CONVERSATION_TRANSCRIPT.md / _RAW.txt** — export percakapan Claude lain soal pembuatan deck S4 (bukan dokumen tender; berguna sebagai rekam jejak keputusan scope).

Catatan: folder ini milik Farhan, **readable** oleh gdrive SA. `search_files` mengembalikan seluruh Drive — untuk list folder spesifik pakai Drive API `files().list` dengan filter parent + `supportsAllDrives=True`.

---

## 4. YANG MASIH PERLU DIKONFIRMASI KE FARHAN (fokus: CURRENT ENGAGEMENT)

1. **Bentuk deliverable** proposal manpower untuk AWS: deck ICS brand / Excel mandays / Word? (AWS review dulu → lalu ke customer GAR untuk persetujuan.)
2. **Asumsi produktivitas** — ICS perlu set: 1 engineer berapa pipeline/hari (atau 1 pipeline berapa hari) untuk ingestion & ETL, dipecah complexity 25% simple / 50% medium / 25% complex. Farhan tentukan angkanya atau Luna usulkan draft dulu?
3. **Role & jumlah orang**: ICS propose **1 orang** — role apa (data engineer ingestion+ETL? merangkap dua squad?), full onsite di kantor GAR. Durasi engagement (sampai Juni 2027 = berapa bulan onsite)?
4. **Harga mandays**: pakai rate card lama (Data Engineer / Architect) atau rate khusus manpower-onsite? Komersial ditulis atau tidak di proposal ini?
5. **Scope kerja detail current**: cuma bantu eksekusi ingestion+ETL yang sudah di-design AWS, atau termasuk design/mapping + diskusi SAP/data person untuk align function/logic/business?

> Catatan: PREVIOUS ENGAGEMENT (tender S4 Analytics) sudah KALAH → tidak ada lagi open question soal 95 report / CDS / Fiori / dashboard repoint. Diabaikan.

---

## 5. BRAND & TOOLING (acuan deliverable)

- **ICS deck brand** (company style, bukan personal Farhan): PptxGenJS, LAYOUT_WIDE, bg navy `#13151F`, red `#D0021B`, logo ICS + AWS Premier Partner badge, Calibri/Cambria, footer tanpa page number, kartu/chip/arrow connector, dark table, RACI coloring, spotlight 4-zone. Footer default proyek ini: **"GAR · ICS · AWS ProServe"**.
- **ICS document brand**: light palette, body `#1A1A1A`, red accent.
- **Preferensi Farhan**: align asumsi dulu sebelum generate file; kalau minta slide baru → **generate slide itu saja** (standalone .pptx), jangan rebuild deck penuh; semua konten deck **bahasa Inggris** walau chat bahasa Indonesia; komersial jangan ditulis di dokumen customer-facing sampai diminta.
- Upload Drive: default folder **"ICS Data Analytics"** (Shared Drive, writable SA) → buat subfolder per-proyek dulu. Beri Farhan File ID + pola URL (dashboard meredaksi link Drive penuh).
