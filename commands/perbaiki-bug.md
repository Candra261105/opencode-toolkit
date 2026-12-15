---
description: Reproduksi dan perbaiki bug lokal dengan tes regresi RED lalu GREEN
agent: bug-fixer
subagent: false
---

Perbaiki bug yang dijelaskan pengguna berikut di proyek lokal aktif:
$ARGUMENTS

Muat bug-hunter dan systematic-debugging. Pengguna mengizinkan perubahan
kecil pada file kode dan tes yang relevan, bukan refactor besar/deploy.
Jika gejala/scope belum jelas, tanyakan; jangan menerka seluruh proyek.

Periksa perubahan pengguna dan baseline. Reproduksi, buat tes regresi
yang benar-benar gagal karena bug, catat bukti RED, perbaiki satu penyebab,
jalankan tes itu kembali (GREEN) dan suite relevan lengkap. Ikuti izin
shell; evaluasi efek tes dan gunakan lingkungan dummy, bukan data produksi.
Jangan hapus tes, lemahkan assertion, atau memindah eksekusi ke MCP lain
untuk melewati persetujuan.

Laporkan bukti reproduksi, root cause, file kode/tes yang berubah,
perintah/hasil tes, kegagalan lama dan yang belum diuji. Selesai hanya
bila bukti mendukungnya; hasil scan CLEAR bukan bukti bug runtime fixed.
