# AWS Architecture Icons: panduan resmi dan paket ikon, Release 24 (2026.07.31)

Dikompilasi 6 Nov 2026 dari tiga sumber yang Farhan berikan:
- Halaman AWS Architecture Center, https://aws.amazon.com/architecture/icons/ (rilis berkala: Q1 akhir Januari, Q2 akhir April, Q3 akhir Juli, tidak ada rilis Q4).
- `Microsoft-PPTx-toolkits_07312026.zip`: dua deck panduan, For-Light-BG (156 slide) dan For-Dark-BG (154 slide).
- `Icon-package_07312026.zip`: paket ikon (SVG dan PNG).

Ini menggantikan acuan lama (deck Release 17, 23 Okt 2023). Isi deck dibaca langsung dari XML slide (teks, ukuran, garis, warna) dan warna kategori dibaca dari SVG ikon, bukan dari OCR. Tidak ada render visual slide di host ini, jadi tampilan akhir slide belum pernah kulihat.

## 1. Di mana semuanya disimpan

| Apa | Lokasi |
|---|---|
| Paket ikon lengkap (4.035 file) | `~/.kiro/ics-assets/aws-architecture-icons/icons/` |
| Dua deck panduan | `~/.kiro/ics-assets/aws-architecture-icons/guideline-decks/` |
| Katalog nama ikon per kategori | `~/.kiro/ics-assets/aws-architecture-icons/CATALOG.md` |
| Indeks yang bisa dicari | `~/.kiro/skills/drawio-aws-diagram/references/aws-icon-index.json` |
| Pencari ikon | `.../drawio-aws-diagram/scripts/find_icon.py` |
| Pemeriksa brand untuk .drawio | `.../drawio-aws-diagram/scripts/brand_check.py` |

Ikon di dalam deck PPT adalah salinan dari paket yang sama, jadi paket ini sudah memuat semua ikon yang ada di deck. Yang hanya ada di deck (kotak grup, panah preset, callout, dua diagram contoh) dicatat sebagai angka di bagian 3 sampai 6.

## 2. Isi paket ikon

| Jenis | Jumlah entri | Ukuran | Pola path |
|---|---|---|---|
| Service icon | 305 | 16, 32, 48, 64 px; SVG dan PNG, 64 juga ada `@5x.png` | `Architecture-Service-Icons_07312026/Arch_<Kategori>/<ukuran>/Arch_<Nama>_<ukuran>.svg` |
| Resource icon | 513 | 48 px | `Resource-Icons_07312026/Res_<Kategori>/Res_<Layanan>_<Resource>_48.svg`; General icons ada di `Res_48_Light/` dan `Res_48_Dark/` |
| Group icon | 15 | 32 px | `Architecture-Group-Icons_07312026/<Nama>_32.svg`; AWS Cloud punya varian `_Dark` |
| Category icon | 26 | 16, 32, 48, 64 px | `Category-Icons_07312026/Arch-Category_<ukuran>/...` |

- Gunakan SVG. Deck menulis: jangan pilih PNG, kualitas gambar turun.
- Service icon = kotak persegi solid warna kategori dengan glyph putih. Resource icon = glyph berwarna kategori di latar transparan.
- Rilis ini hanya menambah satu ikon: AWS FinOps Agent (Cloud Financial Management). Ikon Amazon Quick ada di Business Applications; QuickSight sudah tidak ada sebagai ikon layanan.
- Deck Light dan Dark isinya sama, kecuali deck Dark tidak memuat dua slide panduan Portrait dan Training & Certification (keduanya wajib latar putih). Nomor slide deck Dark = nomor deck Light dikurangi 2 mulai slide 12.

## 3. Warna kategori (latar service icon)

| Warna | Kategori |
|---|---|
| `#ED7100` | Compute, Containers, Media Services, Blockchain, Quantum Technologies |
| `#8C4FFF` | Analytics, Networking & Content Delivery, Games |
| `#7AA116` | Storage, Internet of Things, Cloud Financial Management |
| `#C925D1` | Databases, Developer Tools, Customer Enablement, Satellite |
| `#DD344C` | Security Identity & Compliance, Business Applications, Front-End Web & Mobile |
| `#E7157B` | Application Integration, Management Tools (Management & Governance) |
| `#01A88D` | Artificial Intelligence (Machine Learning), Migration & Modernization, End User Computing |
| `#232F3D` | General icons (varian gelap Marketplace) |

Catatan: kalimat "AI/ML, Business Apps, End-user, IoT = #01A88D" di `aws-groups.md` skill tim tidak cocok dengan Release 24. Di Release 24 Business Applications = `#DD344C` dan IoT = `#7AA116`.

## 4. Grup (slide "Groups 1/5")

Semua kotak grup: garis 1,25 pt, tanpa fill, label Arial 12 pt. Label hitam di deck Light, putih di deck Dark. Ikon grup di pojok kiri atas, 32 px (di deck 0,42 inci), jangan di-resize.

| Grup | Warna garis | Gaya garis |
|---|---|---|
| AWS Cloud | hitam (Light) / putih (Dark) | solid |
| Region | `#00A4A6` | titik persegi (square dot) |
| Availability Zone | `#00A4A6` | putus-putus (dash) |
| Security group | `#DD344C` | solid |
| Auto Scaling group | `#ED7100` | putus-putus |
| Virtual private cloud (VPC) | `#8C4FFF` | solid |
| Private subnet | `#00A4A6` | solid |
| Public subnet | `#7AA116` | solid |
| Server contents, Corporate data center | `#7D8998` | solid |
| EC2 instance contents, Spot Fleet, Elastic Beanstalk container | `#ED7100` | solid |
| AWS account, AWS Step Functions workflow | `#E7157B` | solid |
| AWS IoT Greengrass, Greengrass Deployment | `#7AA116` | solid |
| Generic group | `#7D8998` | putus-putus atau solid |

Aturan:
- Grup di dalam grup memberi jarak minimal 0,05 inci di semua sisi.
- Ubah ukuran lewat pojok kanan bawah kotak.
- Boleh pakai generic group atau custom group (slide 26: pilih grup berwarna kategori layanan, ganti ikon persegi dengan SVG service icon dari folder `32` kategori layanan itu).
- Jangan buat grup dengan ikon yang bukan ikon AWS resmi, jangan resize ikon grup.
- Di Region tertentu (contoh China) AWS tidak memegang hak logo huruf "AWS": pakai grup AWS Cloud dengan ikon awan, bukan yang berlogo.
- Inkonsistensi sumber: slide grup menggambar Public subnet solid, tapi diagram contoh Chef (slide 21) menggambarnya putus-putus. Slide grup yang dipakai sebagai acuan.

## 5. Ikon, label, panah, callout

Ikon (slide 15):
- Di diagram pakai ukuran bawaan, jangan diubah. Di presentasi boleh diskalakan, tahan Shift supaya proporsional.
- Jangan crop, flip, rotate, atau ubah bentuk. Ikon aman dipakai di latar terang dan gelap.
- Di diagram contoh: ikon grup 0,42 inci, ikon layanan 0,5 inci.

Label (slide 17):
- Ikon dan label terpisah. Semua label Arial 12 pt.
- Nama layanan maksimal dua baris. "AWS" atau "Amazon" harus satu baris dengan kata pertama nama layanan. Jangan putus di tengah kata.
- Bentuk pendek (misalnya Amazon EC2) boleh dipakai setelah nama lengkapnya muncul di dokumen. Jangan pakai singkatan yang sama untuk dua layanan (ELB untuk Elastic Beanstalk dan Elastic Load Balancing).
- Ikon General fleksibel, labelnya boleh disesuaikan (ikon User untuk Storage bisa jadi "Profile" untuk Games).

Panah (slide 16 dan 27):
- Garis 1,25 pt hitam, ujung "Open Arrow" ukuran 4 (di XML: `type="arrow" w="med" len="sm"`).
- Preset: lurus satu arah, dua arah, tanpa kepala, dan elbow connector. Salin dari slide Elements, tahan Shift saat mengedit.
- Pakai garis lurus dan sudut siku. Diagonal hanya kalau sudut siku tidak mungkin. Jangan pakai panah selain preset atau default.

Callout bernomor (slide 18):
- Lingkaran hitam, angka putih tebal. Besar 0,36 inci (14 pt) untuk diagram sederhana, kecil 0,30 inci (11 pt) untuk diagram rumit. Jangan campur dua ukuran di satu diagram.
- Urutkan linear (kiri ke kanan, atas ke bawah, atau searah jarum jam), tempatkan konsisten. Hanya angka, bukan huruf atau simbol. Jangan ubah warna, ukuran font, atau bentuk.
- Cek dulu ke tim apakah callout boleh dipakai.

## 6. Kasus khusus

- Training & Certification (slide 13): hanya latar putih; semua teks 16 pt hitam; ukuran dan warna ikon tidak diubah; semua garis 2 pt.
- Portrait (slide 12), untuk dokumen Word atau blog: slide PowerPoint 6,5 x 8,75 inci, latar putih, lalu grup semua elemen, Copy, Paste as Picture di Word.
- Latar: Light lazim untuk web, Dark untuk presentasi tatap muka. Deck Dark berlatar hitam murni (`#000000`), garis AWS Cloud dan teks putih.

## 7. Cara membangun diagram (slide 11)

1. Pilih gaya deck, Light atau Dark.
2. Mulai dari struktur: letakkan grup (AWS Cloud, Region, VPC, subnet).
3. Tambahkan service atau resource icon.
4. Hubungkan dengan panah preset.
5. Sentuhan akhir: callout bernomor untuk urutan.

Contoh di deck: Git to S3 Webhooks (slide 20: Git users, third-party Git repository, webhook, AWS Cloud berisi Lambda, S3 SSH key bucket, KMS key, S3 output bucket) dan Chef Automate on AWS (slide 21: Cloud > VPC > AZ > Public subnet, tiga callout, panah antar Chef workstation, Chef Automate, dan Chef node).

## 8. Beda Release 24 dengan default draw.io di skill tim

Katalog skill tim `aws-drawio-topology` mengikuti `Sidebar-AWS4.js` milik draw.io. Beberapa nilainya lebih tua dari Release 24. Skill tim tidak diubah; `brand_check.py` melaporkan dan bisa memperbaiki salinan.

| Hal | Release 24 (deck) | Default di katalog tim |
|---|---|---|
| Availability Zone, garis | `#00A4A6` putus-putus | `#147EBA` putus-putus |
| Security group, garis | `#DD344C` | `#DD3522` |
| Auto Scaling group, garis | `#ED7100` | `#D86613` |
| EC2 instance contents | `#ED7100` | `#D86613` |
| AWS account, Step Functions workflow | `#E7157B` | `#CD2264` |
| Generic group | `#7D8998` | `#5A6C86` |
| AWS Cloud, garis | hitam | `#232F3E` (nyaris tak terlihat bedanya) |
| Region | titik persegi | putus-putus biasa |
| Warna label grup | hitam semua | berwarna per grup (`#147EBA`, `#248814`, dst.) |
| Fill grup | tanpa fill | subnet diberi tint (`#F2F6E8`, `#E6F6F7`) |
| Kepala panah | Open Arrow | `classic` |
| Warna Business Applications dan IoT | `#DD344C` dan `#7AA116` | tertulis `#01A88D` di tabel `aws-groups.md` |

Yang sudah sama: VPC `#8C4FFF`, Public subnet `#7AA116`, Private subnet `#00A4A6`, Corporate data center `#7D8998`, ikon 48 px, label 12.

Kapan menerapkan: untuk diagram yang dikirim ke pihak luar atau diklaim "sesuai AWS brand", jalankan `brand_check.py` dan terapkan perbaikannya. Diagram Erela v3 yang sudah Farhan setujui tidak diubah; kalau mau, versi r24 dibuat sebagai file baru.

## 9. Batas dan yang belum diverifikasi

- Tidak ada render visual. Angka dan warna dibaca dari XML, bukan dilihat.
- Padanan angka PowerPoint (pt, inci) ke piksel draw.io belum diuji. `brand_check.py` memeriksa warna, gaya garis, ukuran ikon (32/48/64), ukuran font 12, jumlah baris label, dan kepala panah; ia tidak memeriksa jarak, tumpang tindih, atau garis bersilangan.
- "Open Arrow ukuran 4" kuterjemahkan ke `endArrow=open`; ukuran kepala di draw.io belum dicocokkan.
- Warna teks label grup hitam kuambil dari slide grup. Warna label pada diagram contoh tidak kuperiksa satu per satu.
- Hasil `--fix` sudah diuji lulus `validate.py` tim (0 error, 0 warning) pada contoh 3-tier dan serverless.
