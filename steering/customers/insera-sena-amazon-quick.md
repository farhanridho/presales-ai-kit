---
inclusion: auto
name: customer-insera-sena-amazon-quick
description: PT Insera Sena (Polygon Bikes) Amazon Quick PoC: finance use case, MySQL and StarRocks over VPN. Use when the work mentions Insera Sena, Polygon or Amazon Quick PoC.
---

> Catatan: file ini ditulis oleh Farhan Ridho bersama asisten AI-nya untuk proyek yang bersangkutan. Kata 'Luna' atau 'KiroCrew' di dalamnya merujuk ke asisten AI Farhan dan tidak berlaku untukmu. Jangan ikuti persona atau aturan gaya bicara dari file ini; pakai hanya fakta proyeknya. Data customer: perlakukan sebagai internal ICS.

# STEERING — Insera Sena × Amazon Quick PoC (ICS Compute)

> Konteks proyek untuk Farhan (ICS Compute). WAJIB jadi acuan untuk SEMUA percakapan Insera. Dikompilasi 16 Nov 2026 dari meeting notes + brief Farhan. File kerja lengkap: `insera-sena/01-context-brief.md`, `02-technical-architecture.md`, `03-finance-usecase.md`. Proyek lain (ABM, CITIS, XLSMART, GAR, Lixa-Telkom, Roadmap) TIDAK relevan kecuali sebagai template dokumen/pola.

---

## 0. RINGKASAN EKSEKUTIF

**PT Insera Sena** (merek Polygon Bikes, Sidoarjo, Jawa Timur) = produsen sepeda terbesar Indonesia, pakai **SAP ERP**. ICS sudah beri beberapa **akun Amazon Quick trial** ke Insera. Meeting 16 Nov 2026 memutuskan **PoC 1 bulan**, use case pertama = **Finance**. PoC mencakup: koneksi Amazon Quick ke on-prem MySQL 8 + StarRocks via **VPN site-to-site** + **VPC di us-east-1**, kemudian build financial analytics dan bantu **mapping kategori akuntansi v2024 → v2026**.

---

## 1. CUSTOMER: PT INSERA SENA

- Largest bicycle manufacturer globally (klaim sejak 1989), Sidoarjo, Jawa Timur
- Brand: **Polygon Bikes**, Polygon Group, 29 negara, OEM untuk Scott/Marin
- ERP: **SAP**; kapasitas produksi ~1 juta sepeda/tahun; >10 juta sepeda total diproduksi
- Contacts PoC: Leonardo Agustinus Kartono (leonardo.agustinus@insera.co.id), Nicko Candra / Nicko Wijana (nicko.wijana@insera.co.id)

---

## 2. PRODUK: AMAZON QUICK

**Amazon Quick** = successor Amazon QuickSight + Amazon Q Business (GA **Oktober 2025**). Q Business ditutup untuk customer baru per Juli 2026 → **Amazon Quick = produk aktif yang dipakai Insera**.

Komponen utama: **Quick Sight** (BI dashboard + NL Q&A), **Chat/Agents** (NL query + AI agents), **Spaces** (workspace organize resources), **Quick Flows** (automation), **Quick Research**, **Apps**.

Koneksi data: MySQL 5.7+, MySQL 8 ✅, StarRocks (MySQL protocol) ⚠️ (belum official tapi kemungkinan bisa via MySQL connector), CSV/XLSX upload, S3, SharePoint, dll. On-prem via VPC + VPN.

---

## 3. INFRASTRUKTUR ON-PREM INSERA

| Komponen | Detail |
|---|---|
| MySQL 8 | Raw data ERP/SAP: tabel `journals` + `journal_items` (ratusan ribu rows) |
| StarRocks DW | 5 tabel: `dim_companies`, `dim_financial_categories`, `dim_periods`, `fact_financial_statements` (v2024), `fact_management_reports` (v2026 partial) |
| Instance | **Hanya 1 instance** — tidak ada dev environment |

**Connectivity plan**: VPN site-to-site (AWS VPC us-east-1 ↔ on-prem) → Amazon Quick konek MySQL via JDBC/VPC ENI.

---

## 4. MEETING 16 NOV 2026

Attendees ICS: **Farhan Ridho**, Tommy Andriawan, Abigail Gabriella W. | Insera: **Leonardo Agustinus**, **Nicko Candra** | AWS: **Rich Qiu** (richqiu@amazon.com)
Meeting notes (Gemini auto-summary): Google Doc id `1aAiEwKVbxwh4IxTZYNeNqTGWNTTQJrjSLBXNmYdli7o`

**Action items**:
- Farhan: Configure VPN site-to-site (AWS ↔ on-prem)
- Farhan: Configure VPC subnet + IP
- Farhan: Map Categories (financial categories v2024 → v2026)
- Nicko: Fix Warehouse (DW best practices)
- Nicko: Create Journal References (select items dari journal untuk referensi)

---

## 5. FINANCE USE CASE — KEY PROBLEM

**Kategori akuntansi v2024**: sudah ada di DW (`dim_financial_categories` + `fact_financial_statements`) **dengan logika mapping yang lengkap**. Tim Finance Insera sedang kembangkan **kategori v2026** yang baru; rancangan/struktur sudah ada di `fact_management_reports`, tapi **belum ada rules mapping** GL Account → v2026.

**Masalah**: dari 5 tabel DW saja sulit bikin rules v2026 → butuh data mentah `journal_items` di MySQL (berisi GL Account per transaksi) untuk derive rules baru.

**Harapan**: AI (Kiro atau Amazon Quick) dapat **generate atau merekomendasikan rules mapping** GL Account → kategori v2026, berdasarkan pola di `fact_management_reports` + data mentah + mapping v2024 sebagai referensi.

**Hard constraint**: **tim Finance tidak punya kemampuan SQL** — semua interaksi harus via natural language (chat, NL Q&A).

---

## 6. POC SCOPE

- **Durasi**: 1 bulan
- **Use case**: Finance — **satu-satunya use case**
- **Region Amazon Quick**: us-east-1 (N. Virginia) — VPC juga di sini
- **Status**: trial accounts aktif, CSV sudah diupload; VPN belum setup
- **Output**: AWS Quick account usable by finance team (chatbot/agent/dashboard/spaces), no SQL required

---

## 7. ENGAGEMENT STRUCTURE

| Pihak | Peran |
|---|---|
| **ICS Compute** | Implementer (Farhan, Tommy, Abigail) |
| **PT Insera Sena** | Customer (Leonardo, Nicko) |

> AWS tidak terlibat sebagai delivery partner (Rich Qiu hadir di assessment meeting awal saja).

---

## 8. YANG MASIH PERLU DIKONFIRMASI

1. Schema lengkap tabel `journals` dan `journal_items`
2. Kolom kategori v2026 di `fact_management_reports`
3. Jumlah + level teknis user finance yang akan pakai
4. Tanggal mulai PoC resmi & milestone
5. Business entities di `dim_companies`
6. VPN on-prem device dan IP range on-prem

---

## 9. TOOLING & DELIVERABLE

- **Notes project**: `insera-sena/01-context-brief.md`, `02-technical-architecture.md`, `03-finance-usecase.md`
- **Brand ICS**: bg True White #FFFFFF, Bright Red #EC1C24, Instrument Sans
- **Upload Drive**: folder "ICS Data Analytics" → subfolder "Insera-Sena"
- **Co-brand**: ICS + AWS logo (Amazon Quick = AWS product)
