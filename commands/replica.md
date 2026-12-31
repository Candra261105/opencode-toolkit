---
description: Jalankan atau lanjutkan pipeline Replica (clone app) dan cek gate kesiapan dengan cepat
---

Jalankan alur Replica untuk permintaan berikut: $ARGUMENTS

Muat skill `replica-orchestrator` lebih dulu (pakai tool skill). Jangan memuat
11 skill replica-* sekaligus; muat hanya skill tahap yang sedang dikerjakan.

1. Tentukan folder proyek dan target (URL/aplikasi) dari argumen atau isi
   proyek saat ini. Jika target belum ada dan belum bisa disimpulkan dari
   `replica/recon.md`, tanyakan satu pertanyaan singkat; jangan mengarang.
2. Periksa artefak `replica/` yang sudah ada. Jika ada kata `gate`, `cek`,
   `preflight`, atau `kesiapan` di argumen, jalankan
   `replica-gate .` (tambahkan `--web-only` bila proyek hanya web) dan
   laporkan hasilnya; fokus perbaiki item FAIL/MISSING yang aman dikerjakan
   otomatis, tanpa akun/pembayaran/deploy.
3. Jika tidak sedang mode gate, lanjutkan dari tahap paling awal yang belum
   selesai sesuai urutan di `replica-orchestrator`:
   recon → (architect || design || entrepreneur) → build → backend → test →
   diff → brand → launch → deploy.
   Kerjakan tahap yang diminta bila user menyebut tahap tertentu. Untuk
   pekerjaan paralel, hanya jalankan hal yang tidak mengedit file yang sama.
4. Wajib patuhi aturan bersih: clean-room (jangan salin kode/aset/logo/copy
   aplikasi asli), hanya sumber publik dan akun milik user, kutipan review
   harus nyata dan bertaut, jangan pernah membuat akun/membeli domain/
   mengetik kartu/live key/menjalankan deploy tanpa izin eksplisit user.
5. Simpan semua artefak di `replica/` dan jaga `replica/features.csv` tetap
   akurat. Di akhir, laporkan ringkas: tahap yang selesai, file yang dibuat/
   diubah, hasil `replica-gate` bila dijalankan, dan satu langkah berikutnya.
