---
inclusion: auto
name: customer-xlsmart-agentic-ai-rfi
description: XLSMART Agentic AI and Enterprise Data Architecture RFI (Databricks x ICS): 111 requirements, 7 use cases, platform cost, mandays. Use when the work mentions XLSMART or this RFI.
---

> Catatan: file ini ditulis oleh Farhan Ridho bersama asisten AI-nya untuk proyek yang bersangkutan. Kata 'Luna' atau 'KiroCrew' di dalamnya merujuk ke asisten AI Farhan dan tidak berlaku untukmu. Jangan ikuti persona atau aturan gaya bicara dari file ini; pakai hanya fakta proyeknya. Data customer: perlakukan sebagai internal ICS.

# STEERING — XLSMART End-State Agentic AI & Enterprise Data Architecture RFI (ICS Compute × Databricks)

> Konteks proyek untuk Farhan (ICS Compute / PT Innovation Cloud Services). File ini WAJIB jadi acuan sepanjang percakapan XLSMART ini. Dikompilasi 11 Okt 2026 dari folder Drive "XLSMART" (id `1yFTtefkvr4M_acqcZ4l8SDc__rcf7n-O`). Tujuan sekarang per permintaan Farhan: **buat estimasi mandays ICS** untuk engagement ini. Proyek lain (ABM, CITIS, GAR, TIKI, Lixa-Telkom) TIDAK relevan di sini kecuali sebagai template pola SOW/timeline/mandays/brand.

---

## 0. RINGKASAN EKSEKUTIF (1 paragraf)

**PT XLSMART Telecom Sejahtera Tbk** (telco hasil merger XL Axiata × Smartfren) menerbitkan **RFI "End-State Agentic AI & Enterprise Data Architecture" (kode: XLSMART-DGDA-AGENTIC-AI-RFI-2026)**, dirilis **25 Sep 2026** oleh **Dimas Natajiwa** (Dept: Analytics & AI – Data Governance & Architecture; email dimasn@xlsmart.co.id; dokumen disiapkan oleh **Tectura**). Ini **RFI, bukan RFP** — tahap information-gathering untuk shortlist vendor sebelum RFP. **ICS menjawab dengan platform Databricks** sebagai **ICS-managed service** (ICS = managed-service host/implementer; respons co-branded "Databricks × ICS"). Scope RFI = **3 domain arsitektur** dari reference architecture: **Box 3 Data Scaler + Intelligence Layer** dan **Box 6 Control Tower**. Fondasi data (Data Sources, Enterprise Information Factory, Integration Layer) = **di luar scope**, dikerjakan workstream paralel, dibangun di **Tencent Cloud** (COS, DLC, CVM, CKafka, WeData). **Deadline respons tertulis: 12 Okt 2026 jam 12:00 WIB.** Shortlisting 13–15 Okt; demo sessions 19–23 Okt. **Implementasi (jika menang RFP) mulai Januari 2027.** Estimasi existing (cost platform) sudah ada di sheet; yang Farhan minta sekarang = **estimasi MANDAYS implementasi ICS** (effort delivery, belum ada di folder).

---

## 1. PROFIL & KONTEKS CUSTOMER (XLSMART)

- **PT XLSMART Telecom Sejahtera Tbk** — operator telekomunikasi Indonesia (hasil merger XL Axiata & Smartfren). Jutaan subscriber, BSS/OSS masif, jaringan dealer, CLM, aplikasi digital **MyXL, AxisNet, MySF**.
- **Visi**: transisi dari reporting/analytics pasif → **Agentic AI-driven Enterprise Architecture** yang proaktif. Tiga pilar operasional: **Enable & Deliver, Scale, Trust**.
- **Fondasi data existing (DI LUAR SCOPE RFI, dibangun paralel di Tencent Cloud)**:
  - Storage: **DLC + COS** (format **Iceberg**), tiga tier **Bronze / Silver / Gold**.
  - Streaming: **CKafka**.
  - ETL / Data Catalog / DQ: **WeData** (+ WeData Bundle utk CI/CD). **~3.291 pipeline ETL legacy** sedang di fase migrasi ke WeData.
  - FinOps existing: **Cloudverse**.
  - Compute: **CVM / TKE** (Kubernetes).
  - Identity: **Microsoft Entra ID** (SSO + MFA). IAM/RBAC, KMS, secrets = Tencent Cloud native.
  - BI: **Tableau Server + Power BI cloud** (Copilot aktif utk sebagian user).
- **Kebijakan kunci**: data **PII wajib reside di Indonesia** (UU PDP Law No. 27/2022); non-PII boleh di luar. **Tencent Jakarta region** cukup. Produk vendor harus pegang **ISO 27001 / ISO 42001** (roadmap boleh dicatat).
- **AI Governance**: XLSMART sudah terbitkan AI Governance framework (principles, struktur, risk management, AI lifecycle).

---

## 2. DOKUMEN SUMBER (folder Drive "XLSMART", id `1yFTtefkvr4M_acqcZ4l8SDc__rcf7n-O`) — SUDAH DIBACA

Struktur folder (semua file berawalan "Copy of" = salinan kerja):
- **(root)**
  - **XLSMART-DGDA-AGENTIC-AI-RFI-2026 - Databricks x ICS Response (Google Docs working draft)** (Google Doc id `1chu0o2ml1-UJulbxqnO1k2DlMwHOLqrTUX0NUUqkn-A`, 5.2 MB) — DRAFT RESPONS KERJA. Belum dibaca penuh (besar). Berisi 111 jawaban requirement + bagian komersial.
  - **2026-10-11-xlsmart-agentic-ai-platform-estimation** (Google Sheet id `1uszFUFZUSqdu_wWbhm8k7CTdqIG4OUwL5azLlEye5X4`) — **COST estimate PLATFORM** (DBU + token + infra), USD list price. SUDAH DIBACA (§5). INI BUKAN mandays — ini biaya platform/konsumsi.
- **Client Docs/** (id `1ejfhkiy-BGM1YSd5l_KhwigFe3h_0gAw`)
  - **Functional Requirement Document.pdf** (id `1SYx2Cje95Yw2YmTn0Xxc1pIxPyBJdtXw`, 17 hlm) — RFI RESMI XLSMART. SUDAH DIBACA PENUH (§3, §4).
  - **XLSMART RFI Clarification - Consolidated vShared.xlsx** (id `10iI7D8NhB5v12eRkRnxUxpArjxCcbYv5`) — 318 pertanyaan klarifikasi dari 12 responden, 22 tema + jawaban XLSMART. SUDAH DIBACA (§6).
- **Archive/** (id `1S224yyw7ROgaF5K08oMTF5zHASww26MF`)
  - **XLSMART-DGDA-AGENTIC-AI-RFI-2026 - Databricks Response v0.2 (ICS managed).html** (id `1rPzJKu4jofwjjwHSavuzyk8JMgsOVdUr`) — respons final v0.2, ~39 hlm A4.
  - **XLSMART RFI - Client-lens review and gaps (v0.2).md** (id `1bf6Zrswy5IanIqihA5wGAaGl33IoW4L4`) — review internal + gap list. SUDAH DIBACA (§7).
  - **XLSMART-DGDA-AGENTIC-AI-RFI-2026 - Databricks Response DRAFT.html** (id `1cCFCDs4faCxh9Nx3-r4dY2T0qWjtEC67`) — draft v0.1.
  - **Telco credentials** (Google Slides id `1X-5KBJYl_qMWgLlr7QihX2x8KDmSa5QylrlCnhG16X8`) — deck referensi/kredensial telco.
  - **YS Customer Reference** (Google Doc id `1BTJNRVTUZRD9wG3pQ1zlHn_JnveGPsNX15CNQZSqrgY`) — customer reference.
- **Diagram/** (id `1p2fkWmWurqmDNyqumYFQ5bGorsIkz6Lc`) — 6 arsitektur PNG (drawio): d0 solution-overview, d1 tencent-integration, d2 governance, d3 agentic-platform, d4 ai-governance-finops, d5 residency-genie-flow.

---

## 3. SCOPE RFI (Box 3 + Box 6) — INI YANG DI-DELIVER & DASAR MANDAYS

RFI minta vendor jawab per-requirement untuk 3 domain. **111 requirement** total (prioritas Must/Should/Could). Fondasi (Box 1/2/4/5) di luar scope.

### 3.1 Data Scaler (Box 3.1)
- **3.1.1 Data Product (DP-01…DP-13)** — data product catalog/marketplace, machine-readable data contracts, certification workflow (draft→certified→deprecated), DQ score + column-level lineage, schema evolution/versioning, multi-interface (SQL/REST/GraphQL/streaming), integrasi RBAC/column/row security, link ke KPI/glossary, master/reference data, batch+streaming, usage metering/chargeback. Contoh produk: **Subscriber 360, Network Usage Product, Dealer Settlement Product** (ILUSTRATIF, belum fix). KPI contoh: ARPU, Churn Rate, Churn Risk, NPS, Usage, Revenue.
- **3.1.2 Semantic Layer (SL-01…SL-13)** — semantic/metrics registry version-controlled, single metric definition ke banyak channel (SQL/MDX/DAX/REST/GraphQL), business+code-first (Git/CI-CD), metric certification workflow, lineage metric→data product→physical, query acceleration/caching, row/object security propagation, expose semantic ke AI agent/copilot (grounding), usage telemetry. XLSMART belum punya enterprise ontology, tapi **sudah punya Business Glossary + KPI Definitions** yang harus di-align.
- **3.1.3 Knowledge Layer (KL-01…KL-11)** — domain ontology (Subscriber↔SIM↔IMEI↔Cell Tower↔Dealer↔Campaign), cross-domain entity resolution/linkage (BSS/CLM, utk RFI **BSS cukup**), graph store + GraphRAG, knowledge base + vector search (RAG), AI-assisted entity extraction (human review), version history, consistency checks, API expose, access control + cegah cross-domain leakage, retrieval eval (relevance/groundedness).

### 3.2 Intelligence Layer (Box 3.2)
- **3.2.1 AI Assisted for Analytics (AA-01…AA-16)** — NL query (text-to-insight) grounded semantic, auto insight/anomaly, multi-turn copilot embedded di Power BI/Tableau + standalone chat, narrative summaries, confidence+citation (no hallucination), **Bahasa Indonesia + English** (termasuk code-switching + telco vocab), prompt versioning/approval, guardrails (prompt injection/unauthorized access/hallucinated metrics), data classification/masking respect, observability (token/cost/latency), audit trace, API/SDK embedding.
- **3.2.2 AI Assisted for Data Transformation (AT-01…AT-13)** — generate transformation code (SQL/Spark/PySpark/WeData) dari NL + human review, schema mapping, DQ rule suggestion, reverse-engineer legacy ke dokumentasi, anomaly/SLA-breach prediction, impact analysis, **integrasi WeData (bukan ganti)**, **legacy-to-target code conversion** (~3.291 pipeline ETL di WeData), integrasi source-control/CI-CD, human review/diff/rollback, secret protection, ticketing integration. **UC-05** = migrasi 1 pipeline legacy representatif.
- **3.2.3 Agentic Platform (AS-01…AS-07)** — low-code/no-code agent builder, orchestration multi-agent (supervisor/sub-agent, task routing, hand-off, long-running workflow), open standard **MCP + A2A** (harus integrate ke Box 4 provider, bukan sediakan sendiri), permissioned tool/function registry, human-in-the-loop approval, observability reasoning/tool-call, sandbox/test env.
- **3.2.4 Model Services (MS-01…MS-07)** — centralized metered model gateway "token factory" (multi-provider, per-consumer cost/quota), model registry + lifecycle (fine-tune/eval/version/rollback), low-code GenAI studio (user: data scientist/ML eng/MLOps/AI citizen), **in-country/sovereign model hosting (MS-04 = Must, data residency)**, prompt/version mgmt + A/B, model perf/drift monitoring + cost dashboard, central guardrails (content filter/PII redaction). Model provider open (Hunyuan/open-weight/global API); GPU in-country via Tencent Jakarta; fine-tuning in scope.

### 3.3 Control Tower (Box 6)
- **3.3.1 Autonomous Data Governance (DG-01…DG-12)** — active metadata harvest + real-time column-level lineage, DQ quality gates (block/quarantine, kebijakan: critical=stop pipeline, non-critical=alert), policy-based data sharing + approval, fine-grained access (RBAC/ABAC + dynamic masking + row/col security, integrasi Entra ID), auto classification/PII tagging, policy-as-code, data-steward workflow, governance dashboard/KPI, glossary sync, product certification criteria, policy via API, federated governance (domain own + central standard). **Enforcement di DLC itu sendiri; semantic/API/BI punya RBAC masing-masing.**
- **3.3.2 AI Governance (AG-01…AG-15)** — inventory setiap AI/agent use case + risk tier, use-case registration pre-prod (**AG-02 = MUST**), risk assessment aligned NIST AI RMF / ISO 42001, risk tiering, auditable usage policy + human oversight, runtime guardrails (content safety/PII leak/prompt injection/hallucination), bias/fairness testing, explainability (XAI), production monitoring + drift + **kill-switch/rollback**, immutable audit trail, roadmap regulasi AI Indonesia, agent memory controls (poisoning/retention/isolation/deletion), governance metrics dashboard, governance AI-generated code/config, CI/CD release gates.
- **3.3.3 FinOps AI (FO-01…FO-05)** — unified cost-observability dashboard (compute/storage/model, chargeback/showback ke data product/domain/BU), budget/quota + alert + throttle/approval, cost anomaly detection, optimization recommendations, FinOps Foundation Inform/Optimize/Operate. Dimensi cost-allocation sangat granular (BU/domain/use case/data product/agent/model/environment/cloud resource/consumer/usage metric).

---

## 4. 7 USE CASE WAJIB (demo + evidence) — DRIVER EFFORT PoC/DEMO

Semua **Mandatory**. Demo 19–23 Okt (per vendor, online preferred, ~2 jam/sesi; dummy data disediakan ke shortlisted vendor setelah proposal awal, khususnya UC-04).

| ID | Skenario | Kapabilitas utama |
|---|---|---|
| **UC-01** | Governed Data Product Onboarding (buat data product, metadata+contract, validasi quality/lineage/security, certify, publish, request access, observe usage) | Data Product + Semantic + Data Governance |
| **UC-02** | Enterprise KPI / Semantic Standardization (definisi KPI sekali, map ke data, approval, expose ke BI/API/AI, lineage, deteksi perubahan definisi inkompatibel) | Semantic Layer + Data Governance |
| **UC-03** | Cross-Domain Knowledge & Impact Discovery (search konsep bisnis, navigasi linked data product/metric/system/lineage/dokumen, grounded Q&A dgn source + permission) | Knowledge Layer + Semantic Layer |
| **UC-04** | Conversational Analytics Copilot (15 contoh pertanyaan NL multi-turn: churn by region, network factor, revenue report, PII detection, KPI definition, lineage trace, dll) | AI Assisted Analytics |
| **UC-05** | AI-Assisted Transformation / Migration (ingest pipeline legacy, reverse-engineer, propose target transform, generate test, reconciliation, PR, review before promote) | AI Assisted Transformation + Data Governance |
| **UC-06** | Autonomous Governance Event (deteksi kolom sensitif baru, classify, update lineage, impact, trigger policy, steward task, cegah publikasi uncertified) | Autonomous Data Governance |
| **UC-07** | AI / Agent Release Governance (register agent, classify risk, connect tool/data, eval/red-team, guardrails, approve release, monitor, kill-switch/containment) | AI Governance + Security |

Evidence yang diminta per UC: user journey + admin/governance journey (approval/policy/audit), ≥1 negative scenario (unauthorized query/prompt injection/broken contract/high-risk action), measurable result (latency/eval score/engineering time saved/governance coverage/unit cost), status tiap step (out-of-the-box / configured / custom / third-party).

---

## 5. ESTIMASI PLATFORM EXISTING (cost sheet) — BUKAN mandays, tapi dasar sizing

Sheet "2026-10-11-xlsmart-agentic-ai-platform-estimation" = **biaya platform (konsumsi), USD list price**, ICS-managed, hosted Indonesia (AWS Jakarta + Databricks). **Bukan effort/mandays.**
- **Total 2027 ramp-up: ~$1.00 juta; full year: ~$1.58 juta; ~$132k/bulan.** Komposisi full year: Platform/Databricks compute 50% ($787k), AI model use 29% ($453k), Infrastructure (storage+network) 21% ($340k).
- Komponen: Lakeflow pipelines, Notebooks, SQL warehouses (BI + Genie/agent), **Databricks Apps 100 instance (hosting 100 custom agent) = $460k/thn**, Lakebase, AI Search, Unity Gateway, Genie One/Agents, Genie Code, custom-agent models, guardrails, MLflow judges, document parsing, **in-country GPU model (A10G 4-GPU, always-on, Jakarta) $95k/thn**, S3 storage (~1 PB) $295k/thn, egress ke Tencent, PrivateLink, serverless network.
- **Sizing baseline (dari T12 / jawaban XLSMART, dipakai di sheet)**: **100 power user + 1.000 business user; 20 engineer; 500 agent (400 Genie Agent + 100 custom agent); ~100 miliar token/tahun 2027; ~1 PB data** ready for data products. Ramp 25/50/75/100% per kuartal 2027.
- **DIPISAH dari estimate ini (per sheet)**: **ICS managed-service fee (fixed bulanan) + implementasi (fixed price per fase)** ← **INI YANG BERKAITAN DENGAN MANDAYS ICS**; model eksternal yang bill langsung; AWS account service lain; biaya Tencent XLSMART.

> ⚠️ Catatan residency vs sheet: review v0.2 (§7) framing ICS host di **AWS Jakarta** (ap-southeast-3) + AI services zone **Singapore** (non-PII) + in-country GPU utk PII. Tapi RFI T07 bilang **"other-cloud not accepted"**, hosting preferred di Tencent. Ini risiko terbuka #1/#3 (lihat §7). Untuk mandays, lokasi hosting tidak mengubah besar effort implementasi, tapi perlu konfirmasi arah final ke Farhan.

---

## 6. RINGKAS JAWABAN KLARIFIKASI XLSMART (dari 318 Q, yang relevan ke scope/effort)

- **Delivery model**: boleh single-vendor, SI-led multi-product, ATAU modular (subset Box 3/Box 6). Vendor/SI **akuntabel end-to-end** atas scope yang disepakati; XLSMART sediakan governance, business ownership, akses internal, approval, SME.
- **Hosting**: semua komponen WAJIB bisa connect ke Tencent (CVM/TKE/native); hosting preferred di Tencent; **vendor-hosted SaaS OK; other-cloud TIDAK diterima**.
- **Integrasi existing (tetap, jangan ganti)**: DLC+COS (Iceberg), WeData (transform/catalog/DQ), Cloudverse (FinOps), Entra ID (SSO/MFA), Tableau+Power BI.
- **Legacy ETL**: ~**3.291 pipeline** di WeData, CI/CD = WeData Bundle. AT-08/UC-05 konversi legacy→target.
- **Residency**: PII di Indonesia (UU PDP); non-PII boleh di luar; Tencent Jakarta cukup.
- **Model**: tak ada preferensi/eksklusi provider; GPU in-country via Tencent Jakarta; fine-tuning in scope.
- **AI Governance**: XLSMART sudah punya framework; AG-02 = MUST; data steward tersentralisasi + perwakilan per BU.
- **Timeline implementasi**: RFI selesai akhir Okt 2026 → RFP Nov 2026 → award Des 2026 → **implementasi mulai Jan 2027** → rollout use-case bertahap (sequence belum fix).
- **Komersial yang diminta**: visibility License cost + variabel (per user/tier), biaya infra & token (included/separated), sizing baseline = T12. Preferensi cost sederhana/predictable.
- **Use case roadmap**: 7 UC = referensi RFI; XLSMART punya **58 use case** teridentifikasi di roadmap AI/analytics; prioritas 12 bulan pertama belum fix (revenue & subscriber/churn di antara prioritas awal).
- **Out of scope eksplisit**: autonomous NOC/"Dark NOC" (BUKAN RFI); AI marketing/sales agent (bukan produk utama, boleh jadi contoh use case).

---

## 7. ISU/RISIKO TERBUKA (dari client-lens review v0.2, 6 Okt) — konteks, bukan dasar mandays

1. **Partner-hosted (ICS-hosted) model** apakah masih diizinkan Databricks untuk customer baru — perlu approval account team/Legal/Deal Desk (belum terverifikasi).
2. **Standing formal ICS** sebagai partner (ISO 27001, PSE, Databricks-certified engineers, 2 referensi) — placeholder di respons.
3. **AWS vs "other cloud"** (T07): ICS-on-AWS diframing sbg vendor-hosted SaaS; risiko dibaca sebagai other-cloud → bisa gugur di shortlist.
4. **AI layer tidak di Indonesia**: beberapa fitur Databricks (Model Serving, Unity Gateway, AI Search, Knowledge Assistant, DQM, Predictive Optimization) **belum tersedia di AWS Jakarta** → butuh "AI services zone" Singapore (non-PII) + in-country GPU utk PII. Ini memengaruhi desain, bukan langsung mandays RFI.
5. Komersial & referensi masih banyak placeholder (86 placeholder tersisa di v0.2).

---

## 8. YANG DIMINTA FARHAN SEKARANG & YANG MASIH PERLU DIKONFIRMASI

**Permintaan**: buat **estimasi MANDAYS ICS** untuk engagement ini. (Cost platform sudah ada di sheet; mandays = effort delivery ICS, belum ada file-nya.)

**Perlu dikonfirmasi ke Farhan sebelum menghitung mandays:**
1. **Scope mandays**: untuk tahap mana — (a) effort menyusun **respons RFI + demo 19–23 Okt** (jangka pendek, sekarang), atau (b) estimasi **implementasi penuh** (Jan 2027+, untuk bagian komersial RFP), atau keduanya? Sheet menyebut "implementasi fixed price per fase" dipisah dari cost platform.
2. **Cakupan domain**: full Box 3 + Box 6 (111 requirement, 7 UC), atau subset modular?
3. **Format mandays**: pakai format low-level ICS biasa (NO | TASK LIST | RACI ICS/Customer/DBX | Timeline Week | Architect Days | Engineer Days + rate card) seperti CITIS/ABM, atau format lain? RACI 2-kolom atau 3-kolom (ICS/XLSMART/Databricks)?
4. **Rate card & roles**: pakai rate card ICS standar (Architect Rp4.4jt/hr, Engineer Rp3.2jt/hr, PM +30%) atau rate khusus (seperti ABM: DE Rp5.16jt, Cloud Eng Rp4.2jt, dll)? Role apa saja (Solution Architect, Data Architect, Data/AI Engineer, Governance Specialist, Cloud Engineer, PM)?
5. **Durasi implementasi**: Jan 2027 mulai; berapa bulan? Phasing per use-case?
6. **Hosting final**: AWS Jakarta + Singapore AI zone (arah respons v0.2) vs tuntutan Tencent-only RFI — memengaruhi deskripsi task, bukan besar effort.

---

## 9. STRUKTUR DOKUMEN & TOOLING ICS (acuan deliverable mandays)

- **Format mandays/timeline low-level ICS** (dari HungryHub/Sido Muncul/CITIS/ABM, identik): kolom NO | TASK LIST | RACI(ICS) | RACI(Customer) [| RACI DBX] | Timeline (Week) | Architect (Days) | Engineer (Days). PARENT = whole number (fase, title only); SUB-TASK = decimal (3.1, 3.2…) dgn RACI per row (ICS='RA', Customer='CI'); Timeline Week + Architect/Engineer Days di row pembuka fase. Lalu Total, Note (min half-day; 09:00–18:00 Mon–Fri; OOH ×1.5; Minggu ×2; mandays indikatif difinalkan di SOW), rate card block.
- **Rate card ICS standar**: Technical Architect Rp4.400.000/hari, Engineer Rp3.200.000/hari, PM +30%. (ABM pakai rate lebih tinggi per role — konfirmasi mana dipakai.)
- Buat via **system python3 + openpyxl** (atau gdrive venv python). Hard constraint mandays: per-person per fase ≤ hari kerja kalender fase; total pre-go-live ≤ hari kerja window.
- **Brand**: ICS Kit 2026 (`.kiro/steering/ics-brand-kit-2026.md`) — bg True White, aksen Bright Red `#EC1C24`, Instrument Sans. Co-brand Databricks bila deck.
- **Upload Drive**: default folder "ICS Data Analytics" (Shared Drive, writable SA) → buat/pakai subfolder "XLSMART". Beri Farhan File ID + pola URL (dashboard meredaksi link Drive penuh). File native .xlsx download pakai get_media.

---

## 10. CATATAN PENTING

- Ini **RFI**, bukan pekerjaan yang sudah dimenangkan. Estimasi mandays kemungkinan untuk **bahan komersial RFP** (implementasi Jan 2027) atau untuk **internal costing effort respons/demo**. Pastikan arah ke Farhan.
- Working draft respons (Google Doc 5.2 MB id `1chu0o2ml1-...`) BELUM dibaca penuh — kalau butuh detail jawaban per-requirement atau struktur komersial section 8, baca dari situ.
- Deadline respons RFI 12 Okt 2026 sudah/hampir lewat (sekarang 11 Okt) → fokus mandays kemungkinan ke estimasi implementasi untuk RFP, bukan ke respons RFI itu sendiri. Konfirmasi.
