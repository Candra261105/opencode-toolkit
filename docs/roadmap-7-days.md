# Roadmap 7 hari — publikasi bertahap (12–18 Des 2026)

Rencana awal memakai satu batch per hari, tetapi pemilik mempercepat
penyelesaian pada 13 Desember 2026. Setiap batch tetap wajib lulus
`scripts/check-secrets.sh` + `scripts/validate.sh` dan seluruh regresi
sebelum push; bila gagal, batch berhenti dan dilaporkan.

- [x] **H1 (12 Des)** Scaffold repo, `manifest.yaml`, kontrak installer
  (`AGENTS.md`), scripts validasi, audit origin, draf profil.
- [x] **H2 (13 Des)** 10 skill lengkap: 7 di `skills/custom/` dan 3 upstream
  Apache-2.0 di `skills/third-party/`. Koreksi asal/lisensi disetujui pemilik;
  rincian sumber dan pemeriksaan ada di bagian H2 di bawah.
- [x] **H3 (14 Des, dipercepat 13 Des)** `skills/third-party/` batch A (9)
  lengkap byte-identical terhadap clone upstream; 2 folder tanpa LICENSE
  lokal dilengkapi LICENSE root MIT upstream. Dokumentasi link-only Vercel
  (6) berstatus published tanpa menyalin isi skill.
- [x] **H4 (15 Des, dipercepat 13 Des)** `skills/third-party/` batch B (9)
  lengkap; `humanize-writing` dilengkapi referensi dan LICENSE dari snapshot
  upstream. `agents/` (12) dan `commands/` (6) terpasang sebagai materi statis
  tanpa temuan kredensial/path pribadi.
- [x] **H5 (16 Des, dipercepat 13 Des)** `mcp/opencode.mcp.example.json`
  (18 MCP disanitasi dengan placeholder `${HOME}`) + `plugins/README.md`
  (7 plugin, tanpa menyalin cache npm).
- [x] **H6 Profil final — dipercepat ke 12 Des** (atas permintaan
  pemilik; dapat diperbarui berkelanjutan, lihat
  `docs/profile-maintenance.md`): repo `Candra261105/Candra261105`
  terbit, deskripsi + topics 7 repo lama terpasang. Tersisa manual:
  bio (butuh scope `user` pada token `gh`: `gh auth refresh -h
  github.com -s user`, lalu bio diterapkan) dan pinned (GraphQL publik
  tidak menyediakan mutasi pin — lewat UI web profil).
- [x] **H7 (18 Des, dipercepat 13 Des)** Validasi akhir, showcase README,
  tag `v1.0.0`, dan GitHub Release.

## Jadwal lanjutan (09:00 Asia/Jakarta)

- H2 13 Des — dikerjakan manual atas permintaan pemilik;
  `aut_26b1446f200149os7QvD731L0t` dijeda agar tidak berjalan dua kali.
- H3 14 Des — dikerjakan manual dipercepat 13 Des;
  `aut_26b1446f8001n5C0SS7uEDiNeJ` dijeda agar tidak berjalan dua kali.
- H4 15 Des — dikerjakan manual dipercepat 13 Des;
  `aut_26b1446fe0016M5co5EuvmUnx3` dijeda agar tidak berjalan dua kali.
- H5 16 Des — dikerjakan manual dipercepat 13 Des;
  `aut_26b144703001h2kNKFeog5WHXT` dijeda agar tidak berjalan dua kali.
- H6 17 Des — `aut_26913eb56001q4f2lNGSo37k3v` **dibatalkan 12 Des**
  karena profil final dipercepat selesai hari ini (sisa bio/pinned
  manual mengikuti `docs/profile-maintenance.md`).
- H7 18 Des — dikerjakan manual dipercepat 13 Des;
  `aut_26b14470700180BjpMNIdXZWTq` dijeda agar tidak berjalan dua kali.

Lima jadwal lama yang berakhir `S2If`, `6N9U`, `ijB8`, `b8xy`, dan
`vF9l` dijeda pada 12 Desember ketika chat dipulihkan; bukan jadwal aktif.
Jadwal pengganti menarget chat lanjutan pada lokasi yang tersedia.
Pada 13 Desember pemilik mengganti ritme tersebut: seluruh batch yang
tersisa diselesaikan hari yang sama; jadwal H3/H4/H5/H7 pengganti dijeda
setelah pekerjaan manual selesai agar tidak ada eksekusi ulang.

## Audit origin (12 Des 2026, bukti hash SHA-256 vs clone upstream lokal)

- `custom` (7 setelah koreksi H2): clean-code, craft-studio,
  create-migration, media-toolkit, nothing-design, threejs-3d, web-search.
- `third-party` copy (21): 17 exact-match ke osmontero/opencode-skills
  (MIT) + humanize-writing exact-match ke jpeggdev/humanize-writing (MIT),
  serta impeccable, playwright-cli dan playwright-trace dari snapshot
  upstream Apache-2.0 yang diverifikasi pada 13 Desember.
- `link-only` (6): exact-match ke vercel-labs/agent-skills yang tanpa
  LICENSE — hanya tautan + metadata, isi skill tidak disalin.
- `held` (1): frontend-design — file LICENSE lokal hanya berisi
  `404: Not Found`, sumber upstream tidak terkonfirmasi; dikecualikan
  sampai bukti valid ada.
- Agents (12) & commands (6): diklaim pemilik sebagai karya sendiri
  (custom) per keputusan 12 Des 2026.

## Rulings

- R1: `frontend-design` ditahan — LICENSE lokal rusak (“404: Not Found”)
  dan tanpa sumber terkonfirmasi. Biaya bila salah: satu skill populer
  absen dari repo sampai verifikasi berikut.
- R2: Link-only Vercel diperluas ke 6 skill (termasuk
  web-design-guidelines & writing-guidelines) — upstream sama, sama-sama
  tanpa lisensi. Biaya bila salah: dua skill kurang yang ikut disalin.
- R3: Task H2–H7 tidak dikerjakan sekaligus hari ini; dijadwalkan
  automation harian sesuai permintaan ritme 7 hari. Biaya bila salah:
  selesai lebih lambat, sesuai desain yang disetujui.
- R4 (13 Des): tiga item H2 dikoreksi dari custom/MIT menjadi upstream
  Apache-2.0; deklarasi awal pemilik tidak mengalahkan bukti sumber.
  Biaya: H2 berisi 7 custom + 3 pihak ketiga, bukan 10 karya orisinal.
- R5 (13 Des): salinan lokal yang tidak lengkap diganti dengan snapshot
  upstream lengkap dan dipin pada commit; tidak ada config lokal diubah.
  Biaya: paket Impeccable mengikuti versi upstream 4.13.8, bukan dokumen
  lokal 4.12.0 yang tidak lengkap.
- R6 (13 Des): `create-migration` difokuskan ulang pada pola dan validasi
  proyek sasaran; contoh skill lain dan skrip yang tidak ada dikeluarkan.
  Biaya: contoh di luar tugas migration tidak ikut didistribusikan.
- R7 (13 Des): validator memeriksa paket di repo, bukan `dest` instalasi;
  resep backup tidak lagi menyalin direktori ke dalam dirinya sendiri.
  Biaya: perubahan kecil pada gerbang validasi dan contoh instalasi,
  masing-masing disertai regresi yang dijalankan RED lalu GREEN.
- R8 (13 Des): renderer tidak lagi mengaktifkan bypass akses file lokal;
  ikon memeriksa seluruh target dan identitas input, termasuk hardlink,
  sebelum menulis. Biaya: halaman yang bergantung pada XHR lintas file
  lokal tidak mendapat pelonggaran keamanan; render tetap hanya untuk
  konten tepercaya, bukan sandbox untuk markup berbahaya.
- R9 (13 Des): backup/instalasi menolak symlink pada root, kategori,
  berkas dan entri bersarang. Biaya: pengguna dengan konfigurasi symlink
  perlu menyelesaikan jalurnya secara eksplisit sebelum instalasi.
- R10 (13 Des): Nothing Design menjadi panduan mandiri berdasarkan aturan
  yang sudah ada, bukan membuat sumber referensi atau spesifikasi merek
  yang tidak tersedia. Biaya: detail token/platform perlu disesuaikan
  dengan proyek sasaran.
- R11 (13 Des): pemilik memilih **Tanpa unduhan** ketika Chromium tidak
  tersedia. Dua tes browser nyata dilewati; tes batas argumen renderer
  tetap dijalankan. Biaya: isolasi file pada browser nyata belum dibuktikan
  pada mesin ini; tidak ada browser atau dependensi yang diunduh.
- R12 (13 Des): atas permintaan pemilik, bagian **Statistik GitHub**
  (kedua kartu `github-readme-stats` pada gambar) dihapus dari sumber
  profil dan repo profil publik. Animasi snake kontribusi dipertahankan.
  Biaya: profil tidak lagi menampilkan ringkasan bintang/bahasa otomatis.
- R13 (13 Des): pemilik menghapus ritme 7 hari untuk sisa batch dan
  memerintahkan penyelesaian langsung. Biaya: riwayat commit tidak lagi
  menunjukkan satu batch per hari; audit dan gerbang kualitas tetap penuh.

## Hasil H2 — 13 Desember 2026

- Sepuluh item manifest H2 berstatus `published`; H3–H5 kemudian diselesaikan
  pada percepatan yang sama di 13 Desember.
- Tiga paket upstream memuat LICENSE, NOTICE bila disediakan, dan
  `UPSTREAM.md`. Sebanyak 83 blob upstream unik diverifikasi dengan hash Git.
- Paket Impeccable menyertakan referensi, launcher sumber, serta metadata
  font-index JSON yang diperlukan; tidak menyertakan engine biner.
- Tidak ada launcher upstream atau migration yang dijalankan; tidak ada
  dependensi dipasang atau konfigurasi OpenCode lokal diubah. Tes perbaikan
  Craft menjalankan CLI hanya pada gambar/dokumen buatan dan HOME sementara,
  bukan artefak pengguna. Browser nyata tidak dijalankan.
- Pemeriksaan meliputi kelengkapan paket dan referensi, atribusi, secret scan,
  struktur, regresi validator, dan resep backup pada HOME sementara.
  Ini bukan klaim bahwa seluruh fitur runtime setiap tool telah diuji.
- Review fresh-context menemukan empat masalah penting: bypass akses file
  renderer, backup symlink, ikon menimpa input, dan referensi Nothing yang
  hilang. Semuanya ditindaklanjuti dalam satu pass dengan regresi.
  Hasil suite setelah perbaikan: 26 kasus, **24 lulus, 2 dilewati**
  karena Chromium tidak tersedia; check-secrets dan validate lulus.
- `create-migration` diuji dengan dua konsumen ber-konteks baru. Baseline
  menemukan skrip wajib yang hilang; versi perbaikan memakai validator proyek
  yang tersedia tanpa referensi wajib hilang atau penerapan database.
