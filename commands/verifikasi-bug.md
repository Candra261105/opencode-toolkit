---
description: Audit baca-saja bukti perbaikan bug dan cakupan pengujiannya
agent: bug-hunter
subagent: true
---

Verifikasi bukti perbaikan bug berikut tanpa mengubah kode:
$ARGUMENTS

Muat bug-hunter. Baca perubahan dan tes regresinya. Periksa apakah bukti
RED sebelum fix, GREEN sesudah fix, dan suite relevan tersedia.
Gunakan bughunter_check_files untuk cek statis terkini; alat ini tidak
menjalankan ulang tes runtime. Jika bukti run tidak tersedia, jelaskan
perintah tes yang harus disetujui/dijalankan lalu simpulkan BELUM TERBUKTI.
Jangan menganggap linter bersih atau file tes yang sekadar ada sebagai
bukti perbaikan; sebutkan kegagalan dan cakupan yang belum diperiksa.
