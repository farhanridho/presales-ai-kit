# Prompt library

Starting prompts for common presales tasks. Replace the words in [brackets]. In Kiro the right skill loads on its own; in other tools attach the skill named in the first line.

## SOW (skill: sow-generator)
Ini SOW terakhir kita untuk [customer/proyek mirip]: [file atau link]. Buat SOW untuk [customer baru] dengan mengedit file itu, jangan bikin dari nol. Yang berubah: [scope], [platform], [durasi]. Bagian lain biarkan. Tandai "to confirm" untuk fakta yang belum ada. Tampilkan dulu daftar perubahan sebelum menulis file.

## Timeline and mandays (skill: timeline-mandays-dataai)
Ini assessment customer: [file/link]. Buat timeline dan mandays PoC [AWS/Databricks/Huawei], region [Jakarta/Singapore]. Tanyakan dulu data yang kurang (jumlah sumber data, batch atau streaming, jumlah dashboard). Pakai rate card ICS. Jelaskan tiap asumsi mandays dalam satu baris.

## Architecture diagram (skill: aws-topology-house-style)
Gambar topologi AWS dari desain ini: [teks atau link]. Format .drawio, gaya topologi ICS, ikon AWS resmi. Setelah selesai, jalankan validasi dan sebut apa yang tidak bisa kamu cek.

## AWS cost estimate (MCP: aws-pricing-calculator)
Buat estimasi AWS Calculator untuk [arsitektur], region [ap-southeast-3 / ap-southeast-1]. Setelah dibuat, buka ulang estimasinya dan cocokkan jumlah service dengan daftar di bawah sebelum memberi link.

## Deck (skill: ics-ppt)
Buat deck [tujuan] untuk [audience]. Ini deck sebelumnya atau outline: [file]. Pakai template ICS, satu pesan per slide, judul berupa kalimat kesimpulan. Jangan ubah slide About ICS, Customers, dan Thank You.

## Animated HTML presentation (skill: frontend-slides)
Ubah outline ini menjadi presentasi HTML satu file yang interaktif: [outline]. Gaya ICS (putih, merah satu titik, Instrument Sans). Tanpa kontrol video. Teks tidak boleh bertumpuk di layar 1280x720 dan 1920x1080.

## Check a file (skill: ics-validator)
Validasi file ini sebelum saya kirim: [path]. Jenisnya [SOW/timeline/deck/topology], untuk [customer/internal]. Beri verdict, blocker, dan hal yang tidak bisa kamu verifikasi.

## Email (MCP: gmail)
Buat DRAFT email ke [nama] soal [topik]. Tampilkan subject, penerima, dan isi, lalu berhenti. Jangan kirim sampai saya bilang kirim.

## Find in Drive (MCP: gdrive)
Cari di Google Drive file terbaru tentang [customer/topik], dan ringkas 5 poin utama beserta nama file sumbernya.

## Make a skill from something you repeat
Saya sering melakukan [pekerjaan]. Saya akan kasih 2 contoh hasil yang bagus. Buat skill dari itu: deskripsi yang jelas (apa yang dilakukan + "Use when" + kata yang orang ketik), langkah, contoh, dan checklist hasil. Ikuti skill skill-creator.
