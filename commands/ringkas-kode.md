---
description: Sederhanakan kode terbatas tanpa mengubah perilaku
agent: lean-coder
subagent: false
---

Sederhanakan target berikut dengan skill clean-code: $ARGUMENTS

Jika target kosong, tanyakan file atau fungsi yang dimaksud; jangan menyapu
seluruh proyek. Gunakan model saat ini. Catat kontrak dari callers dan tes.
Pastikan tes karakterisasi sebelum refactor. Hilangkan pengulangan/wrapper
yang tidak perlu, bukan validasi, otorisasi, cleanup, tes atau error.
Pertahankan API dan efek samping, jangan minifikasi atau mengubah file lain.
Jalankan cek relevan. Laporkan perilaku terjaga, tes, dan ukuran sebelum/sesudah
jika benar-benar diukur. Jika kode sudah sederhana, biarkan tanpa perubahan.
