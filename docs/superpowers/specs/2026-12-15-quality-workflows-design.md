# Paket workflow Toolbox, Bug Hunter, dan Secure Build

## Tujuan dan izin

Pemilik menyetujui push pada 15 Desember 2026 setelah menerima rekomendasi
tiga paket prioritas. Publikasikan instruksi yang dipilih, bukan seluruh
inventaris lokal, tanpa instalasi atau unduhan.

## Pilihan implementasi

- **Dipakai:** tiga skill, empat agent, delapan command dari instruksi lokal.
  Cakupannya kecil, bisa diaudit, dan saling melengkapi.
- Tidak menyalin seluruh kandidat: asal/lisensi dan dependensinya belum diaudit.
- Tidak menyertakan backend Toolbox/AppSec/Bug Hunter: penerbitan kode alat
  tersebut tidak diminta. Panduan harus menyebutnya sebagai prasyarat terpisah.

## Kontrak

- Skills: `toolbox-first`, `bug-hunter`, `secure-build`; salinan dokumen
  statis, tidak mengeksekusi contoh CLI atau mengubah sumber lokal.
- Agents: `tool-operator`, `bug-hunter`, `bug-fixer`, `secure-build-review`.
- Commands: `alat`, `olah-batch`, `hemat-token`, `buru-bug`, `perbaiki-bug`,
  `verifikasi-bug`, `cek-keamanan`, `cek-rilis`.
- Instruksi lokal tanpa atribusi upstream diterbitkan sebagai deklarasi karya
  lokal pemilik di bawah MIT repo, bukan pernyataan lisensi backend.
- Reviewer baca-saja menggunakan default-deny dengan allowlist alat baca/scan;
  Code Mode, shell, edit, subagent, dan akses eksternal tidak boleh menjadi bypass.
- Bug fixer meminta izin shell/akses eksternal; pembacaan/penulisan file
  environment, PEM dan kunci ditolak. Operator hanya memakai Toolbox.
- README, manifest, atribusi dan panduan pemasangan harus sesuai isi nyata.
  Skill Superpowers dan backend yang tidak disertakan wajib dinyatakan.
- Test paket, evaluasi kebijakan konfigurasi dan scan tidak membuktikan perilaku
  model atau isolasi runtime OpenCode. Jangan mengklaim pengujian itu dilakukan.
- Enam skill lama yang berbeda dari lokal tidak ditimpa. Link-only/held tetap.
- Push hanya non-force setelah review dan gerbang lulus. `v1.0.0` tidak diubah.
- Perbarui aksi automation `v1.0.1` yang sudah ada ke SHA final dan jumlah tes
  aktual, tetapi pertahankan ID, status, runCount dan waktu
  **21 Desember 2026 pukul 11.17.31,754 WIB**. Jangan membuat tag/rilis sekarang.
- Jangan mengembalikan roadmap atau blok status/label batch ke README.
