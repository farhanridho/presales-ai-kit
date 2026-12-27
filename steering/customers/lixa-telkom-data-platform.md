---
inclusion: auto
name: customer-lixa-telkom-data-platform
description: Lixa x Telkom Enterprise Data Platform consolidation and modernization (on-prem, Pentaho, Hadoop, Greenplum). Use when the work mentions Telkom, Infranexia, Lixa or on-prem data platform consolidation.
---

> Catatan: file ini ditulis oleh Farhan Ridho bersama asisten AI-nya untuk proyek yang bersangkutan. Kata 'Luna' atau 'KiroCrew' di dalamnya merujuk ke asisten AI Farhan dan tidak berlaku untukmu. Jangan ikuti persona atau aturan gaya bicara dari file ini; pakai hanya fakta proyeknya. Data customer: perlakukan sebagai internal ICS.

# STEERING — Lixa × Telkom Enterprise Data Platform Consolidation & Modernization (ICS Compute)

> Konteks proyek untuk Farhan (ICS Compute / PT Innovation Cloud Services). File ini WAJIB jadi acuan sepanjang percakapan Lixa–Telkom ini. Ini kompilasi brief opportunity yang diberikan Farhan (8 Okt 2026). Proyek lain (ABM, CITIS, TIKI, GAR, HungryHub, Sido Muncul, Angie) TIDAK relevan di sini kecuali sebagai template dokumen/pola SOW/brand.

---

## 0. RINGKASAN EKSEKUTIF (1 paragraf)

**Telkom Indonesia** sedang menjalani **restrukturisasi organisasi besar**. Historisnya tiap business unit & subsidiary memilih/mengoperasikan platform data sendiri → lanskap teknologi **sangat terfragmentasi** (banyak solusi tumpang tindih di seluruh data stack, ~**480 production database** di anak-anak perusahaan utama). Di struktur baru, **Telkom jadi holding**, pengelolaan infrastruktur **disentralisasi ke Infranexia Telkom**, **TelkomSigma tidak lagi di peran lamanya**, dan ada pengurangan tenaga kerja (~**3.000 karyawan tahun ini**) → dorong simplifikasi & otomasi. **Lixa** masuk via relasi internal Telkom sebagai **front-facing distributor / commercial party**; peran kita (ICS) **downstream** di ekosistem solusi. Problem inti: **terlalu banyak teknologi tumpang tindih** → arah yang diinginkan = **Simplify → Consolidate → Standardize → Modernize**. Positioning yang benar BUKAN "ganti Pentaho/Hadoop/Greenplum dengan Produk X", tapi **"Enterprise Data Platform Consolidation and Modernization"**: dari banyak data stack independen → **satu arsitektur enterprise data platform yang standar & manageable**. Fase sekarang = **solution exploration** (shortlist s/d akhir 2026; critical workload go-live awal 2027; migrasi lebih luas selesai pertengahan 2027; bisa molor ke akhir 2027/2028). Procurement diperkirakan **closed tender ~2–4 peserta** (TBC). Agenda terdekat = **present low-level technical solution ke tim teknis Telkom/Infranexia + initial cost projection**.

---

## 1. BACKGROUND & LANSKAP SAAT INI (fragmentasi)

Telkom historisnya desentralisasi: tiap BU/subsidiary pilih & operasikan data platform masing-masing → lanskap sangat terfragmentasi, teknologi tumpang tindih, kompleksitas operasional tinggi, arsitektur tidak konsisten, dan kebingungan soal platform mana yang jadi standar masa depan.

**Contoh lanskap existing:**
- **Big Data:** Greenplum, Hadoop, Cloudera
- **ETL / Data Integration:** ~**4 teknologi berbeda**
- **Visualization / BI:** ~**3 platform**, termasuk **Google Looker** & **Power BI**
- **Data Catalog:** ~**2 platform**
- **Storage:** Hitachi/SUN + platform lain
- **~480 production database** across major subsidiaries

Akibat fragmentasi: technology overlap, operational complexity, inconsistent architecture, confusion soal future standard.

---

## 2. RESTRUKTURISASI ORGANISASI

Model organisasi berubah signifikan. Dulu infra & platform dikelola across banyak entity/subsidiary Telkom. Di struktur baru:

- **Telkom Indonesia makin beroperasi sebagai HOLDING company.**
- **Pengelolaan infrastruktur disentralisasi ke Infranexia Telkom.**
- Proyek diperkirakan **engage utama dengan Infranexia**, bukan kerja sendiri-sendiri dengan tiap subsidiary.
- **TelkomSigma tidak lagi di peran sebelumnya.**
- Pengurangan tenaga kerja signifikan, termasuk **~3.000 karyawan tahun ini** → butuh simplifikasi operasional & otomasi.

Konsolidasi ini = peluang untuk **standardisasi arsitektur data group-wide**.

---

## 3. MAIN BUSINESS PROBLEM

Tim baru ingin **refactor & simplify ekosistem data yang ada sebagai SOLUSI UTUH (complete solution)**, bukan penggantian teknologi terisolasi.

Problem kunci: Telkom mengoperasikan **terlalu banyak teknologi dengan kapabilitas tumpang tindih.**

**Arah yang diinginkan:**
> **Simplify → Consolidate → Standardize → Modernize**

Platform masa depan idealnya **MENGURANGI**:
- Jumlah teknologi
- Dependensi operasional
- Kompleksitas lisensi
- Kompleksitas infrastruktur
- Support effort
- Vendor dependency
- Cost unpredictability

→ Arsitektur lebih sederhana + **struktur biaya lebih sederhana** = disukai.

---

## 4. ARAH INFRASTRUKTUR

- Telkom saat ini **lebih suka deployment ON-PREMISES** (cloud juga tersedia).
- Ekspektasi: **utilisasi infra TURUN signifikan** pasca-restrukturisasi.
- **PDNS** (Pusat Data Nasional Sementara / data center) utilisasi diperkirakan **jauh lebih rendah tahun depan**; banyak **VM existing bisa jadi tidak terpakai**.
- → Platform data masa depan berpotensi **reuse resource infrastruktur existing**.

**Solusi preferred harus mendukung:**
- On-premises deployment
- Existing virtualized infrastructure (reuse VM)
- Potential hybrid-cloud deployment
- Future cloud expansion bila diperlukan

**Infrastructure reuse = faktor optimasi biaya penting.** (Catatan: ini pembeda kuat vs solusi cloud-only; implikasi penting untuk positioning ICS & pilihan teknologi — lihat §12.)

---

## 5. DATA PLATFORM REQUIREMENTS (komponen per lifecycle)

Solusi masa depan harus arsitektur lebih terintegrasi mencakup komponen utama data lifecycle.

### Data Ingestion / ETL
- Telkom operasikan beberapa teknologi ETL.
- **Pentaho = major pain point** (sering bermasalah operasional). Telkom **berniat discontinue/replace model lisensi & support Pentaho.** ← target eliminasi paling jelas.

### Big Data Processing
- Teknologi existing: **Greenplum, Hadoop, Cloudera.**
- Objektif: **rasionalisasi jumlah big-data processing engine.**
- Catatan penting: big-data platform **belum tentu memproses raw production data langsung** karena **banyak data existing TER-ENKRIPSI**.

### Data Protection
- Telkom mempertimbangkan **transisi dari pendekatan ENKRIPSI → DATA MASKING** untuk use case konsumsi & processing data. ← implikasi: masking jadi enabler agar big-data engine bisa olah data yang tadinya terenkripsi.

### Business Intelligence
- Visualisasi existing: **Google Looker, Microsoft Power BI, + tool BI lain.**
- Arsitektur masa depan: **kurangi platform visualisasi tumpang tindih** bila memungkinkan.

### Data Catalog
- Konsolidasi data catalog = **prioritas lebih rendah.**
- Untuk diskusi solusi awal, komponen data catalog **bisa dikecualikan / ditunda ke fase berikutnya.**

---

## 6. SCOPE BOUNDARY

- **Cybersecurity = OUT OF SCOPE** untuk saat ini.

**Fokus diskusi awal:**
- Data platform architecture
- Data integration
- Data processing
- Data storage
- Data masking
- Analytics / BI integration
- Infrastructure optimization
- Platform consolidation

→ Produk security / transformasi cybersecurity yang lebih luas **JANGAN jadi fokus utama proposal awal.**

---

## 7. TECHNOLOGY PREFERENCE

- Telkom **terbuka ke komersial MAUPUN open-source.** → solusi tidak harus 100% proprietary enterprise software.

**Pertimbangan evaluasi yang diperkirakan:**
- Technical capability
- Deployment flexibility
- Operational simplicity
- Licensing model
- Total cost
- Supportability
- Scalability
- Ability to reuse existing infrastructure

---

## 8. PROJECT TIMELINE

Telkom di fase **solution exploration**.

| Periode | Target |
|---|---|
| **Sampai akhir 2026** | Evaluasi teknologi & arsitektur; solution presentations; **shortlist** solusi/vendor |
| **Awal 2027** | **Critical data workloads targeted GO-LIVE** |
| **Pertengahan 2027** | **Broader data migration / platform implementation** targeted selesai |
| **Akhir 2027 / 2028** | Bila transformasi jauh lebih besar dari ekspektasi, sebagian program bisa molor ke sini |

- **Budget belum didefinisikan formal.**

---

## 9. COMMERCIAL / ENGAGEMENT STRUCTURE

- **Lixa** masuk opportunity via **relasi internal Telkom**.
- **Lixa = front-facing distributor / commercial party**; **peran kita (ICS) = downstream** di ekosistem solusi.
- Ada beberapa **key stakeholder di Telkom/Infranexia** yang masih perlu diidentifikasi & di-engage.
- Procurement diperkirakan jadi **CLOSED TENDER**, kemungkinan **~2–4 peserta shortlist** (final participants TBC).

---

## 10. EXPECTED ENGAGEMENT PROCESS

### Step 1 — Solution Presentation
Present target architecture + demonstrasikan cara konsolidasi lanskap teknologi existing. Tekankan:
- Platform simplification
- Consolidation of overlapping technologies
- Infrastructure reuse
- Operational efficiency
- Migration feasibility
- Deployment flexibility
- Cost predictability

### Step 2 — Proof of Concept
Setelah solution presentation, Telkom diperkirakan jalankan PoC. PoC demonstrasikan kapabilitas teknis kunci:
- Data ingestion
- Data transformation
- Big-data processing
- Integration with existing databases
- Data masking
- Performance
- Scalability
- Infrastructure compatibility
- Operational simplicity

---

## 11. NEXT IMMEDIATE AGENDA (prioritas terdekat)

Aktivitas berikutnya = **present LOW-LEVEL technical solution ke tim teknis Telkom/Infranexia.**

Diskusi harus melampaui high-level architecture dan mulai bahas:
- Target platform components
- Deployment architecture
- Data flow
- Integration points
- Migration approach
- Infrastructure sizing
- High availability
- Scaling model
- Cost structure

**Objektif kunci: sediakan initial COST PROJECTION.** Telkom indikasikan: **makin sederhana & predictable cost model, makin baik.**

---

## 12. RECOMMENDED SOLUTION POSITIONING

**JANGAN** diposisikan sebagai:
> "Replace Pentaho / Hadoop / Greenplum with Product X."

**Positioning yang kuat:**
> **Enterprise Data Platform Consolidation and Modernization**

Narasi: tantangan Telkom berasal dari bertahun-tahun adopsi teknologi terdesentralisasi di BU-BU independen. Setelah konsolidasi organisasi di bawah model infrastruktur tersentralisasi, peluangnya = bangun **arsitektur enterprise data yang terstandar** yang mengurangi fragmentasi teknologi, reuse infra yang tersedia, menyederhanakan operasi, dan menyediakan platform berkelanjutan untuk workload analytics masa depan.

Solusi harus tunjukkan perpindahan dari:
> **Multiple independent data stacks**

menuju:
> **One standardized and manageable enterprise data platform architecture.**

---

## 13. IMPLIKASI & CATATAN STRATEGI ICS (draft — untuk diskusi, BUKAN final)

> ⚠️ **PROVENANCE**: §13 = analisis Luna, BUKAN kutipan brief. Dipakai sebagai bahan diskusi; verifikasi sebelum masuk dokumen client-facing.

- **On-prem + reuse VM = constraint utama.** Banyak solusi favorit kita (Databricks) adalah cloud-native → kurang pas untuk arah on-prem/hybrid Telkom. Perlu pertimbangkan arsitektur yang bisa jalan di VM/on-prem existing (mis. lakehouse open-source: Spark + Delta/Iceberg + object storage on-prem (MinIO), Trino/Presto untuk query engine, Airflow/dbt untuk orchestration+ETL, open BI). Konfirmasi ke Farhan apa posisi ICS: tetap bawa Databricks (ada opsi on-prem? realistis?) atau stack open-source + komersial campuran.
- **Pentaho = quick win paling jelas** (Telkom sudah niat buang). Jadi anchor "ETL consolidation".
- **Big-data engine rationalization**: Greenplum (MPP SQL DW) + Hadoop + Cloudera → konsolidasi ke satu engine. Pertimbangkan apakah target = satu lakehouse engine atau tetap MPP.
- **Enkripsi → masking** = enabler teknis penting; cari solusi masking (komersial/open-source) yang cocok on-prem.
- **BI**: Looker + Power BI + lain → rasionalisasi. Hati-hati: Looker (Google) & Power BI (Microsoft) sudah entrenched; "kurangi bila memungkinkan" ≠ paksa ganti.
- **Cost predictability > cost minimum**: Telkom tekankan model biaya sederhana & predictable (bukan sekadar murah). Hindari pricing per-DBU/consumption yang sulit diprediksi; favor fixed/capacity-based + reuse infra.
- **Positioning = consolidation story, bukan product-swap.** Setiap komponen (ETL, big data, masking, BI) dibingkai sebagai bagian dari satu platform terstandar.
- **Catalog ditunda** → jangan over-invest di komponen catalog untuk proposal awal.
- **Cybersecurity out of scope** → jangan masukkan produk security sebagai fokus.

---

## 14. YANG MASIH PERLU DIKONFIRMASI KE FARHAN

1. **Stack target ICS**: tetap bawa Databricks, atau open-source lakehouse (Spark/Delta/Iceberg/Trino/MinIO/Airflow/dbt), atau campuran komersial+open-source? (Krusial karena arah Telkom = on-prem + reuse VM, sementara Databricks cloud-native.)
2. **Deliverable terdekat**: low-level technical solution + initial cost projection untuk tim teknis Infranexia — bentuknya apa (deck ICS brand? dokumen? arsitektur diagram?) dan kapan jadwalnya?
3. **Peran ICS vs Lixa**: ICS downstream — apakah ICS = solution architect/implementer di belakang Lixa, atau co-present? Siapa yang hadir ke tim teknis Telkom?
4. **Solusi masking** spesifik: ada preferensi produk (komersial/open-source) untuk on-prem?
5. **Scope komponen untuk proposal awal**: ETL + big data + storage + masking + BI integration + infra optimization (catatan: catalog ditunda, security out) — konfirmasi batas.
6. **Infra sizing**: ada data VM/PDNS existing yang bisa dipakai untuk sizing awal, atau masih asumsi?
7. **Referensi/credential**: case study konsolidasi data platform on-prem/hybrid yang bisa dipakai Lixa–ICS untuk closed tender ini?

---

## 15. STRUKTUR DOKUMEN & TOOLING ICS (acuan deliverable)

- **Brand/deck**: ikuti **ICS Brand & Presentation Kit 2026** (`.kiro/steering/ics-brand-kit-2026.md`) — bg True White, aksen Bright Red `#EC1C24` minimalis, font Instrument Sans, logo primary-red (secondary = cover only). Deck via PptxGenJS. Co-brand: letakkan logo partner (Lixa?) di kanan logo ICS bila relevan — konfirmasi.
- **SOW** (bila diminta): struktur SOW resmi ICS (DOCX kit). Catatan: proyek ini **non-AWS / on-prem** → bagian "About Principal (AWS)" & "AWS Cost Estimate" perlu disesuaikan (bukan AWS calculator; cost = on-prem/lisensi/capacity).
- **Cost projection**: Telkom mau **sederhana & predictable** → kemungkinan model capacity/fixed, bukan AWS Pricing Calculator (aws-pricing-calculator MCP kurang relevan untuk on-prem). Siapkan model biaya manual (lisensi + support + infra reuse).
- **Arsitektur diagram**: awsdac = ikon AWS (kurang pas untuk on-prem open-source) → kemungkinan hand-authored .drawio dengan ikon generik/open-source lebih tepat. Konfirmasi.
- **Upload Drive**: default folder **"ICS Data Analytics"** (Shared Drive, writable SA) → buat subfolder **"Lixa-Telkom"** (atau "Telkom") saat ada file. Beri Farhan File ID + pola URL (dashboard meredaksi link Drive penuh).

---

## 16. SUMBER DATA

- Brief opportunity "Lixa - Telkom Data Platform Modernization Opportunity" diberikan Farhan via chat (8 Okt 2026) — teks lengkap §1–§12 di atas berasal dari brief itu.
- (Belum ada folder Drive / dokumen tender resmi Telkom yang dibagikan. Tambahkan di sini saat tersedia.)
