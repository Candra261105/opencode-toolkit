---
description: Gerbang rilis keamanan. Gagal bila ada temuan pemblokir atau pemeriksaan wajib belum lengkap
agent: secure-build-review
subagent: true
---

Jalankan gerbang rilis keamanan untuk proyek ini. Ini pemeriksaan baca-saja; jangan mengubah file.

$ARGUMENTS bila diisi adalah subfolder proyek relatif dari root saat ini; bila kosong periksa proyek saat ini.

Cara menjalankan:
- Gunakan alat MCP `appsec_release_check` (project = $ARGUMENTS bila diisi, selain itu proyek saat ini). Agent reviewer tidak memakai shell.
- Status alat menentukan vonis dan tidak boleh dilunakkan: PASS (hanya cek otomatis yang disebut), BLOCK (status pemblokir dari alat), INCOMPLETE (cakupan wajib kurang: bahasa tanpa aturan, lockfile tanpa basis advisori, alat gagal, atau batas tercapai).
- Periksa juga bukti tes hak akses dua-akun (pemilik/akun lain/anon pada database dummy). Tanpa bukti itu sebutkan terpisah bahwa hak akses belum terbukti, walau pemindai bersih.

Laporkan: vonis gerbang, perintah persis yang dijalankan, cakupan, daftar gap, dan temuan pemblokir berisi `file:baris` + perbaikan. Jangan mencetak potongan kode atau nilai rahasia, dan jangan menyatakan "bebas celah".
