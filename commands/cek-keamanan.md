---
description: Pemeriksaan keamanan mendalam proyek lokal (Semgrep, Gitleaks, OSV offline, SQL/TLS) plus review hak akses
agent: secure-build-review
subagent: true
---

Jalankan pemeriksaan keamanan mendalam untuk proyek ini dan laporkan hasilnya.

$ARGUMENTS bila diisi adalah subfolder proyek relatif dari root saat ini; bila kosong periksa proyek saat ini.

Cara menjalankan:
- Gunakan alat MCP `appsec_check` (project = $ARGUMENTS bila diisi, selain itu proyek saat ini). Agent reviewer tidak memakai shell.
- Ikuti metode skill `reviewing-security`: konfirmasi keterjangkauan tiap temuan di kode nyata, nilai bukti tes hak akses dua-akun, dan pisahkan temuan terkonfirmasi dari observasi.

Laporkan per temuan: `file:baris`, aturan, jalur input→sink→dampak, dan perbaikan. Sebutkan cakupan yang benar-benar diperiksa dan yang belum (bahasa di luar aturan paket, lockfile tanpa basis advisori, dan sebagainya). Jangan mencetak potongan kode atau nilai rahasia. Akhiri dengan status persis dari alat: PASS (bersih tanpa gap), WARN (temuan non-pemblokir pada cek), BLOCK (ada pemblokir), atau INCOMPLETE (cakupan wajib kurang).
