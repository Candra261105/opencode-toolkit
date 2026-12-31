---
description: Replica deploy — preflight lengkap dan rilis live hanya dengan izin eksplisit user
---

Muat skill `replica-deploy` (pakai tool skill), lalu siapkan deploy untuk: $ARGUMENTS

1. Jalankan `replica-gate .` (atau `replica-gate --web-only .` untuk web saja) dan tampilkan hasilnya apa adanya. Jangan lanjut bila ada GAGAL/KURANG.
2. Baca `replica/deploy.md`/`preflight.md` dan lengkapi `replica/deploy.md`. Cek manual: test suite proyek lulus, build produksi lulus, tidak ada bug S1/S2 terbuka, halaman legal live, hapus akun berfungsi, favicon/OG/email milik sendiri.
3. Jangan membeli domain, membuat akun, mengetik kartu/password/live key, atau menekan deploy live tanpa persetujuan eksplisit user saat itu juga. Tulis instruksi langkah akun untuk user.
