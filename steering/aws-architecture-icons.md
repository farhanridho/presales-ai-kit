---
inclusion: auto
name: aws-architecture-icons
description: AWS Architecture Icons guideline (Release 24): icon sizes, label rules, group colors. Use when drawing or reviewing an AWS architecture diagram in draw.io, PPT or a document.
---

# STEERING: AWS Architecture Icons brand guideline (Release 24, 2026.07.31)

Berlaku untuk setiap diagram arsitektur AWS yang dibuat AI untuk tim ICS (draw.io, PPT, dokumen). Menggantikan acuan lama deck Release 17 (23 Okt 2023).

- Acuan resmi: deck dan paket ikon AWS dari https://aws.amazon.com/architecture/icons/ (unduhan Farhan, 6 Nov 2026).
- Berkas lokal: `~/.kiro/ics-assets/aws-architecture-icons/` (`icons/`, `guideline-decks/`, `CATALOG.md`, `README.md`).
- Aturan lengkap dan angka: `~/.kiro/skills/drawio-aws-diagram/references/aws-brand-guideline-r24.md`.
- Alur kerja ada di skill `drawio-aws-diagram`: generate dengan `aws-drawio-topology` > `validate.py` tim exit 0 > `brand_check.py` > upload ke Drive. Cari ikon dengan `find_icon.py`, jangan menebak nama file.
- Skill tim `aws-drawio-topology` tidak diubah. Perbedaan warna grup antara katalog tim dan Release 24 dilaporkan oleh `brand_check.py`; perbaikannya selalu ke file salinan, tidak menimpa diagram yang sudah disetujui.
- Ikon: pakai SVG, ukuran bawaan (32, 48, 64 px), jangan crop, flip, rotate, atau resize tidak proporsional. Label Arial 12, maksimal dua baris.
- Tidak ada render visual di host ini: katakan apa yang diperiksa (gaya, bukan tata letak) dan minta screenshot untuk tampilan.
- Diagram di dalam slide PPT tetap kotak polos dengan panah merah kecuali Farhan minta ikon AWS (preferensi Erela).
