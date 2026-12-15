---
description: Cari indikasi bug lokal dan telusuri penyebab tanpa mengubah kode
agent: bug-hunter
subagent: true
---

Cari bug pada proyek lokal aktif. Fokus/gejala dari pengguna:
$ARGUMENTS

Muat skill bug-hunter. Mulai dengan MCP bughunter_scan; gunakan
bughunter_check_files untuk file relevan. Argumen adalah deskripsi fokus,
bukan perintah shell dan bukan izin mengakses produksi.
Jangan mengedit atau menjalankan kode target. Temuan mesin tetap petunjuk
sampai ada reproduksi. Laporkan file:baris, expected/actual, bukti yang
tersedia, cara tes, saran perbaikan kecil, status alat dan gap cakupan.
Jika direktori aktif bukan proyek, minta root proyek; jangan memindai home.
