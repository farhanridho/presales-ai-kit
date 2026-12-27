---
inclusion: auto
name: customer-citis-databricks-proposal
description: Kompas CITIS phased Databricks migration proposal for Kompas Gramedia (8 pillars, 36 legal entities): phases, architecture, SOW structure. Use when the work mentions CITIS, Kompas Gramedia or KG Media follow-on.
---

> Catatan: file ini ditulis oleh Farhan Ridho bersama asisten AI-nya untuk proyek yang bersangkutan. Kata 'Luna' atau 'KiroCrew' di dalamnya merujuk ke asisten AI Farhan dan tidak berlaku untukmu. Jangan ikuti persona atau aturan gaya bicara dari file ini; pakai hanya fakta proyeknya. Data customer: perlakukan sebagai internal ICS.

# STEERING — Kompas CITIS × Databricks Migration Proposal (ICS Compute)

> Konteks proyek untuk Farhan (ICS Compute). File ini WAJIB dijadikan acuan sepanjang percakapan ini agar tidak kehilangan konteks. HungryHub / Sido Muncul TIDAK relevan di sini — abaikan.

## 1. Ringkasan Situasi

**Kompas Gramedia (KG)** = holding besar. **KG Media** = salah satu anak perusahaan (pilar Media). ICS Compute (PT Innovation Cloud Services) **sudah menyelesaikan POC Databricks untuk KG Media dan sudah lanjut ke PRODUCTION** ("Databricks for Data Intelligence Platform [Production]"), statusnya **hampir selesai**.

**Johnson** (Corporate Function Leader KG — kgmedia.id/leader/corporate-function-leaders/Johnsons) men-**share success story KG Media** ke **Kompas CITIS** (Corporate IT & Information System — citis.mykg.id). CITIS mengelola beberapa **pilar bisnis + legal entity** di grup KG.

**CITIS berinisiatif memindahkan infrastrukturnya ke Databricks secara bertahap (phased).** Ini adalah **proyek/proposal BARU** yang harus disiapkan ICS (SOW, timeline, mandays, AWS cost calculator, arsitektur) — memakai **struktur dokumen ICS yang sudah baku** (sama seperti template SOW/Timeline/DesignDoc yang dipakai untuk KG Media & Sido Muncul), tetapi **customer = CITIS** dan **use case = 2 fase migrasi Databricks group-wide**.

### Infra CITIS saat ini
"berantakan dan multi-hop" → salah satu justifikasi konsolidasi ke Databricks Lakehouse (single platform, hilangkan silo & multi-hop).

## 2. Sumber Data (Google Drive) — SUDAH DIBACA / referensi

### Konteks utama (WAJIB acuan)
- **Assessment Q&A CITIS** (Google Doc `1wSVMBCcgUogAoSXxeps7lFEQuP8NIquE`) — "Kompas Gramedia - Databricks Corporate Data Platform — Assessment Q&A", disiapkan oleh **Corporate Solution Manager — CITIS**. SUDAH DIBACA penuh. Isi = jantung konteks (lihat §3, §4).
- **PDF Struktur Organisasi** (`1nNoQnLW0j8jyGoCUtOthDAJ5sO-rnMg7`) — "Kompas_Gramedia_Struktur_Organisasi_Simulasi.pdf". Org chart simulasi (tidak sampai nama PT asli). Isi ringkas sudah tercakup di Assessment (8 pilar / 36 legal entity).
- Folder Drive konteks: `1ZbBHSEaRxb8UBFuHy9uZmNAgfrLl2xRs` dan `1R2iz6fvAwDhUhQs1Jd-cR1X5nyTC5pAb`.

### Referensi KG Media (success story — TEMPLATE arsitektur & dokumen)
- **Design Document — PT. KG Media — Databricks for Data Intelligence Platform [Production]** (`1Drl8SdVobGN2QyB7vYyZNgYQl1F52_AtbZ1LIMhcEis`). SUDAH DIBACA — ini blueprint arsitektur (lihat §5).
- Technical Document [Production] (`1CLdK5cQBQQx6Tqg9eoD-I4F_fcJreSSy9f6cPx7VO2A`)
- Design Document KG Media (versi awal) (`17kXnPiA3tD0Ul8_Clx6T4hbm4wRFo9Ko1SyEw9lhqYY`)
- Design Document — PoC Databricks KG Media (`1bnTVMa8CrPAi6fGuOdzEHH0KEozsNCCaJBrySbiKKb8`)
- PoC Report V1 (`1cd1Go7tJ2dhw6JeNGJ0xJzxTxnCOEILsCxJMKKdomDc`)
- Executive Summary KG Media (deck) (`1SgVh1ieUVpyJ0TAy07pgRv3gpkDzLbH0Y4yLTlZDvzM`), PDF (`1KcNg5tBhaAjd0QE5_EEYF-nVvhUvNhtY`)
- Diagram .drawio KG Media (`195oygl8veqNUZyf8AReEIYEXx8w5kU4P`)
- MoM Weekly Progress Sync 2026-09-08 (`1MKLDJB7nJc4DVHxFy-X-tmgaRDuh09GeLYbOVKxJFpE`)

### Referensi engagement ICS–CITIS sebelumnya (pola SOW/dok CITIS)
- SOW AWS — CITIS — PoC KGHS Workload on AWS (`1E1t_85rrcIUQ0Dc6rGffHpjz9JmfYtxPdAbaXICVS7M`)
- SMB — SOW AWS — CITIS — Implementing KGHS Workload on AWS (`1USpr8jpHKxTZ_qQWvS36b3SNumwzCp13eQ4dOcFrHFQ`)
- Design Document — CITIS — PoC MSSP Crowdstrike Falcon (`1_51Ls3n6qJ5zUVcQ4mD5gD_gjQLqHH_SswM4ai8cQjs`)
- Technical Doc — CITIS — Upgrade EKS Version (`1of8Vs-fZWDi9BBDdg45sEMJimolh1CuS`)
- BAST, Kick Off Deck, Project Guidance CITIS (beberapa file lain di folder CITIS `1YXqWcCFFUDHC6ziLQb1i5lB4BPSx5G2_`)

## 3. Struktur Organisasi CITIS (dari Assessment)
Struktur 2 level di bawah Group Corporate:
- **8 Pilar Bisnis**, membawahi **total 36 legal entity (34 PT + 2 Yayasan)**.
- Legal entity per pilar:
  - **Media: 8**
  - **Retail & Publishing: 5**
  - **Hospitality: 7**
  - **Manufacturing: 3**
  - **Event & Venue: 3**
  - **Education: 6** (termasuk **2 Yayasan** untuk UMN & Politeknik Multimedia Nusantara)
  - **Property: 1**
  - **Digital: 3**
- Brand/unit (Kompas.id, Gramedia, Hotel Santika, dll) = nama komersial di bawah legal entity → diperlakukan sebagai **atribut/dimensi `brand_unit`**, BUKAN unit isolasi Unity Catalog tersendiri.

## 4. Detail Use Case & Requirement (dari Assessment Q&A)

### Fase migrasi (INTI)
- **FASE 1 — Executive Dashboard**: sumber = **Odoo (beberapa instance, semua full cloud)** → upload **seluruh laporan keuangan group dalam format Excel** ke Databricks sebagai sumber data dashboard eksekutif. **TANPA** migrasi data warehouse existing. Diakses masing-masing business unit. Layer **Gold CFO group-wide**: `fact_financial_monthly`, `fact_balance_sheet_monthly`, `fact_financial_ratio_summary` + **8 analytics view** pendukung dashboard.
- **FASE 2 — Migrasi Data Warehouse (ALL DATA, bukan hanya laporan keuangan)** ke Databricks. **Diprioritaskan Group Hospitality (Hotel) dulu**, pilar lain menyusul, **sequencing belum fix**. Mencakup **raw data per table + tabel transformasinya** (bukan laporan Excel) → pipeline sepenuhnya di Databricks.

### A. Business & Organization
- Pengelolaan data/workspace: **terpusat oleh tim Corporate Data Engineering**. Pengecualian **Pilar Media = co-managed** dengan tim data internal KG Media.
- Corporate-level workspace dikelola **tim Corporate Data CITIS** (Unity Catalog metastore, workspace pusat, katalog konsolidasi Group CFO layer Gold group-wide, standar/tooling group-wide).
- Governance: **hybrid "centrally governed, locally owned"** — kebijakan/standar/klasifikasi/baseline access control terpusat (Corporate Data Platform); akuntabilitas kualitas & ownership dataset di data owner tiap BU/pilar.

### B. Source Systems
- **Odoo: semua full cloud.** Sumber lain beragam (tidak hanya Odoo).
- Migrasi bertahap dalam 2 project awal (lihat Fase 1 & 2).

### C. Data Isolation & Sharing
- Brand: **TIDAK diisolasi teknis penuh** (jadi kolom `brand_unit`).
- **Legal entity: WAJIB diisolasi** — tiap PT/Yayasan punya pembukuan, NPWP, pelaporan keuangan terpisah secara hukum. Implementasi: **schema/catalog terpisah per legal entity di Unity Catalog + access control**; layer **Gold konsolidasi** tetap dibangun untuk pelaporan CFO lintas entity.
- Cost & payment: **terpusat Corporate IT**. Kontrak Databricks **satu perjanjian group-wide** (bukan per PT).
- **Chargeback: ada kebutuhan ke depan** (belum di fase awal).

### D. Identity & Access Management
- **SSO berbasis Active Directory**, dipakai bersama (shared) seluruh unit bisnis (bukan per pilar). Perlu **integrasi SSO AD → Databricks** (SCIM/SAML — konfirmasi mekanisme).
- Persona: **mixed di semua pilar** — teknikal (data engineer/analyst pilar & Corp: notebook/SQL editor) + **non-teknikal yang jauh lebih besar** (CFO, direksi, kepala unit, finance: konsumsi via **Lakeview dashboard** dan/atau **AI/BI Genie** natural language).

### E. Workspace Strategy
- Group-wide curated dataset (Gold CFO) dikelola **tim Corporate Data Engineering tersendiri**.
- **Dua environment fase awal: Dev & Prod.**
- **Tidak ada** kebutuhan separasi cloud infra dedicated per BU/brand — semua data dari sumber langsung di-ingest ke Databricks (Bronze).
- AWS Organization / landing zone existing: **KGMedia**.

### F. Volumetrics
- Sampel 1 pilar ≈ **300 GB**. Estimasi kasar total group-wide fase awal **≈ 1,5–2,5 TB** (indikatif, tidak linear terhadap jumlah entity; Media bisa jauh lebih besar karena konten/traffic digital; Manufacturing/Property lebih ringan).
- Delta harian: financial growth kecil; sampling 1 pilar ≈ **35 MB/day**.
- User: **≈ 15 user korporat** (CFO, direksi, Corporate Finance) untuk dashboard group-wide + **≈ 5–10 user per pilar × 8 pilar** untuk kebutuhan spesifik BU → total gelombang pertama **≈ 150–250 orang** (tahap awal executive dashboard hanya belasan user).

## 5. Arsitektur Referensi (dari KG Media Production Design Doc) — TEMPLATE

### Databricks Lakehouse (medallion)
- Bronze → Silver → Gold (Lakeflow Jobs). Contoh KG Media: banyak job `*_bronze_*`, `*_silver_*`, `*_gold_dashboard_*` per sumber (myvalue, gramediacom, hotel/mysantika, scoop, bookstore/d365, kg_master_data).
- **Unity Catalog** metastore untuk governance, isolasi (catalog/schema per entity), lineage.
- **SQL Warehouse (Serverless, 2X-Small)** untuk BI/dashboard.
- **All-purpose compute** (mis. m5d.large, DBR 17.3 LTS) untuk notebook/eksplorasi.
- **Lakeview Dashboard** + **AI/BI Genie** (natural language) untuk konsumen non-teknis.
- **Secret Management** (postgres, gcp, mssql, dll) + **Git repo** integrasi.

### AWS (customer-managed VPC)
- Region: **AWS Singapore (ap-southeast-1)**.
- VPC customer-managed; compute Databricks di **private subnet** (no inbound internet); **NAT GW** di public subnet untuk outbound terkontrol via IGW; **S3 Gateway Endpoint** untuk akses privat ke S3 (tanpa lewat internet).
- **S3** = underlying storage (workspace files, Unity Catalog data, source/processed data).
- **IAM** roles/policies antara Databricks & AWS.
- Databricks **Control Plane** (kelola workspace/cluster/job/config) + **Compute Plane** (proses data di dalam VPC customer).
- KG Media prod VPC contoh: `10.0.0.0/16`, subnet public1/public2 (1a/1b) + private1/private2 (1a/1b), workspace `kgmedia-dbx-prod` (Enterprise tier).

### Sumber data → Bronze
Odoo (cloud), Postgres, MSSQL, GCP/GCS, BigQuery, Airflow DAGs existing, dll → ingest ke Bronze. KG Media notes menyebut akses: Airflow, GitHub, BigQuery, AWS, GCP, GCS, Looker Studio.

## 6. Struktur Dokumen ICS (dipertahankan)

### SOW (struktur ICS baku)
About ICS → About AWS/Databricks → Cloud Adoption Framework → Introduction → Project Overview (Executive Summary, Stakeholders, Success Criteria, Assumptions, Out of Scope) → Scope of Work → Solution Architecture → AWS Cost Estimated → Milestone & Deliverables → Acceptance (BAST) → Appendix. Header: "Prepared for: PT. Kompas CITIS / Prepared by: PT. Innovation Cloud Services (ICS Compute)". Menara Caraka Lt.7, support@icscompute.com.

### Timeline (.xlsx — format Sido Muncul/KG Media)
Kolom: NO | TASK LIST | RACI (ICS, Customer) | Timeline (Week) | Architect (Days) | Engineer (Days). Blok rate card + notes.
- Rate card ICS: **Technical Architect Rp4.400.000/hari, Engineer Rp3.200.000/hari, PM +30%**.
- Notes: min half-day; jam kerja 09:00–18:00 Mon–Fri; OOH ×1.5; Sunday ×2.
- Buat via `python3` + `openpyxl` (system python3 punya openpyxl 3.1.5).

### Mandays / commercial
Tertanam di rate card Timeline (Architect days × rate + Engineer days × rate + PM 30%). Bisa dijadikan dokumen standalone bila diminta.

### AWS Cost Estimate
Via MCP **aws-pricing-calculator**, region **ap-southeast-1**, flat/ungrouped (OMIT field `group`). Alur: search_services → get_service_fields → build_estimate. Node userland `/home/kirocrew/node`. **CATATAN: dashboard REDACT URL calculator.aws** → SELALU kasih **bare estimate ID + template** `calculator.aws/#/estimate?id=<ID>` (jangan URL penuh). import_estimate markdown TIDAK mengembalikan dollar total (buka link untuk angka).
- Kandidat service untuk proposal Databricks-on-AWS: S3 (`amazonS3Standard`), EC2/compute plane, NAT Gateway, VPC endpoints, IAM (gratis), CloudWatch, CloudTrail. (Biaya Databricks DBU sendiri BUKAN di AWS calculator — itu kontrak Databricks group-wide; AWS calculator hanya infra AWS: S3, NAT, egress, EC2 jika ada.)

### Arsitektur diagram
- **awsdac** (Go binary `/home/kirocrew/awsdac/awsdac-mcp-server`) → PNG official AWS icons (raster, TIDAK editable). Tools: getDiagramAsCodeFormat, generateDiagram, generateDiagramToFile.
- Bila Farhan mau EDIT manual → hand-author **.drawio** (mxgraph AWS4 shapes). Scratch dir: `~/.kiro/ics-scratch`.


## 8. Deliverable yang diminta Farhan
Proposal mencakup: **SOW, Timeline, Mandays, AWS Calculator** (+ arsitektur bila perlu) untuk **CITIS phased Databricks migration**. Detail scope tiap deliverable akan Farhan perjelas bertahap.

## 9. Yang MASIH perlu dikonfirmasi ke Farhan
- Scope proposal ini: hanya Fase 1 (Executive Dashboard), atau Fase 1 + Fase 2 (Hospitality), atau full roadmap group-wide?
- Deliverable mana didahulukan (SOW / Timeline / Calculator / Arsitektur)?
- Region AWS (default ap-southeast-1 mengikuti KG Media) & apakah pakai landing zone KGMedia existing.
- Apakah biaya lisensi Databricks (DBU) perlu dimasukkan (di luar AWS calculator) atau cukup infra AWS.
