# Percepatan Penyelesaian opencode-toolkit Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Menyelesaikan seluruh sisa publikasi `opencode-toolkit` hari ini—batch H3, H4, H5, penghapusan kartu statistik profil, validasi akhir, tag, dan rilis—tanpa menunggu tanggal automation semula.

**Architecture:** Pakai rencana tujuh hari yang sudah disetujui sebagai spesifikasi isi, tetapi jalankan Task 3–7 secara berurutan pada 13 Desember berdasarkan instruksi eksplisit pemilik. Setiap batch dikemas sebagai materi statis yang diaudit dari bukti sumber/lisensi, dimanifestasikan, diuji, di-commit, lalu di-push tanpa force. Profil sumber di repo ini dan profil publik disinkronkan setelah kartu statistik dihapus.

**Tech Stack:** Git, GitHub CLI, Bash, Python unittest, YAML manifest, JSON template, Markdown.

**Spec:** `docs/superpowers/specs/2026-12-12-github-opencode-toolkit-design.md` dan `docs/superpowers/plans/2026-12-12-opencode-toolkit-7days.md`

## Global Constraints

- Pemilik menginstruksikan pada 13 Desember 2026: hapus bagian statistik pada gambar, push semuanya, jangan menunggu hari berikutnya, selesaikan langsung. Instruksi ini menggantikan ritme satu batch per hari untuk sisa pekerjaan; isi, urutan audit, dan gerbang kualitas tidak dilonggarkan.
- H1 dan H2 sudah selesai. H2 dipublikasikan pada commit `5a56f216f87a0cba38ca972923db059cf2d6958f`; jangan mengulang atau mengubahnya kecuali regresi akhir membuktikan cacat.
- Akun dan repo: `Candra261105`, `Candra261105/opencode-toolkit`, branch tujuan `main`; repo profil `Candra261105/Candra261105`.
- Jangan pernah memublikasikan token/kredensial asli, pola `ghp_`, `sk-`, `Bearer <token>`, path absolut `/home/<username>/`, cache npm, backup, database sesi, atau nilai konfigurasi lokal pengguna.
- Klasifikasi mengikuti bukti upstream/source, bukan nama folder atau deklarasi semata. Item pihak ketiga mempertahankan LICENSE/NOTICE asli dan atribusi; item `held` dan `link-only` tidak disalin.
- Pemilik sebelumnya memilih **Tanpa unduhan** untuk Chromium/browser dan dependensi. Jangan mengunduh browser, engine, paket, atau dependensi baru tanpa izin baru. Dua tes browser yang memang memerlukan Chromium boleh `skipped` dan keterbatasannya dilaporkan.
- Kontrak installer tetap berlaku untuk pengunjung: symlink pada root/kategori/berkas/entri bersarang ditolak, bukan diikuti, dihapus, atau ditimpa. Tugas ini adalah publikasi, bukan instalasi ke `~/.config/opencode`.
- Sebelum setiap commit/push jalankan:
  `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s scripts -p 'test_*.py' -v`,
  `bash scripts/check-secrets.sh`, dan `bash scripts/validate.sh`.
- Stage hanya path yang sudah diaudit, bukan `git add .`. Jangan menjalankan skrip/launcher di dalam skill sebagai bagian pemasangan atau pembuatan paket. Tes regresi repo yang sudah ditinjau boleh memakai CLI Craft hanya dengan fixture buatan dan HOME sementara.
- Push harus non-force ke `main`, dengan verifikasi `git ls-remote` dan GitHub API setelah setiap integrasi. Jika remote bergerak atau gerbang gagal, berhenti dan investigasi; jangan reset/force-push.

## Review Focus

- Template MCP dapat mengimpor command/path lokal pemilik → hasil yang wajar adalah JSON valid dengan `${HOME}`/env placeholder dan nol path pribadi atau kredensial.
- Skill lokal hanya berisi `SKILL.md` tetapi mewajibkan referensi lain → fresh install tetap harus dapat mengikuti seluruh rujukan wajib; path literal backtick dan tautan Markdown diperiksa.
- Folder pihak ketiga dapat tampak MIT dari root, tetapi aset/font/komponen di dalamnya berlisensi lain → lisensi dan notice diperiksa per komponen sebelum dinyatakan lengkap.
- Agents/commands dapat memuat path absolut, secret tiruan yang tampak nyata, atau kredit upstream tersembunyi → scan seluruh isi dan koreksi klasifikasi lebih dulu.
- Automation lama dapat menjalankan batch yang sama di tanggal semula → jadwal terkait dijeda sebelum pekerjaan manual dan tidak diaktifkan kembali setelah batch selesai.

---

### Task 1: Selesaikan H3 — third-party batch A dan link-only

**Files:**
- Create: `skills/third-party/<name>/` untuk 9 skill copy batch H3.
- Modify: `manifest.yaml`, `docs/attribution.md`, `docs/roadmap-7-days.md`, `README.md`.
- Test: `scripts/test_completion_packages.py`.

**Interfaces:**
- Consumes: entri manifest `batch: H3`, sumber lokal `~/.config/opencode/skills/<name>`, clone upstream `osmontero/opencode-skills`, dan audit H1.
- Produces: 9 paket lengkap ber-LICENSE MIT asli; 6 item Vercel tetap link-only tetapi berstatus `published` sebagai dokumentasi; roadmap H3 tercentang.

- [ ] **Step 1: Jeda automation H3 lama.** Pakai API resmi untuk `aut_26b1446f8001n5C0SS7uEDiNeJ`; pastikan status menjadi `paused` dan runCount tetap 0.
- [ ] **Step 2: Tulis tes yang gagal.** Tambahkan tes yang membaca manifest dan menegaskan: tepat 9 item H3 copy berstatus published, tepat 6 item H3 link-only berstatus published dan tidak memiliki folder paket, setiap paket copy memiliki `SKILL.md`, frontmatter benar, LICENSE MIT, tidak ada symlink/cache, dan semua rujukan wajib lokal ada.
- [ ] **Step 3: Jalankan tes dan verifikasi RED.** Run: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s scripts -p 'test_completion_packages.py' -v`. Expected: FAIL karena batch H3 masih planned/belum dikemas.
- [ ] **Step 4: Audit sumber setiap item.** Bandingkan pohon lokal dengan clone upstream; catat berkas hilang, symlink, biner besar, path pribadi, kredit tambahan, dan file lisensi per folder. Bila folder lokal tidak lengkap, ambil dari upstream terverifikasi pada commit yang dicatat dan jangan mengarang isi.
- [ ] **Step 5: Kemas dan atribusikan.** Salin hanya 9 paket copy secara utuh; pertahankan LICENSE asli atau tambahkan LICENSE root MIT upstream sebagai `LICENSE.txt` bila audit membuktikan itu lisensi paket. Tambahkan `UPSTREAM.md` hanya bila paket lokal perlu catatan snapshot/adaptasi; jangan mengubah isi upstream secara diam-diam. Perbarui attribution hanya dengan bukti.
- [ ] **Step 6: Perbarui manifest dan roadmap.** Ubah status H3 copy dan link-only menjadi `published`; centang H3 dengan catatan “dipercepat 13 Des”.
- [ ] **Step 7: Jalankan seluruh gerbang.** Run: suite unittest penuh, `bash scripts/check-secrets.sh`, `bash scripts/validate.sh`, dan audit jumlah LICENSE. Expected: PASS (Chromium skips lama tetap dua).
- [ ] **Step 8: Commit dan push.** Commit `feat(skills): publish third-party skills batch A with attribution (H3)`; fast-forward/push non-force ke `main`; verifikasi SHA remote lewat `git ls-remote` dan GitHub API.

### Task 2: Selesaikan H4 — third-party batch B, agents, dan commands

**Files:**
- Create: sisa 9 `skills/third-party/<name>/`, 12 `agents/<name>.md`, 6 `commands/<name>.md`.
- Modify: `manifest.yaml`, `docs/attribution.md`, `docs/roadmap-7-days.md`, `README.md`.
- Test: `scripts/test_completion_packages.py`.

**Interfaces:**
- Consumes: manifest H4, clone upstream osmontero/humanize-writing, sumber lokal skills/agents/commands.
- Produces: total 18 skill third-party copy MIT berlisensi; 12 agents dan 6 commands terverifikasi sebagai paket statis.

- [ ] **Step 1: Jeda automation H4 lama.** Pastikan `aut_26b1446fe0016M5co5EuvmUnx3` paused dengan runCount 0.
- [ ] **Step 2: Tulis tes yang gagal.** Tambahkan assertions untuk 9 skill H4 copy published, tepat 12 agents, tepat 6 commands, setiap berkas ada, tidak ada symlink/cache, tidak ada `/home/<username>/`, dan tidak ada pola kredensial. Run tes completion; expected FAIL karena H4 masih planned.
- [ ] **Step 3: Audit lisensi/asal per berkas.** Untuk agents/commands, cari kredit upstream, lisensi, URL asal, path pribadi, token, dan instruksi yang bertentangan dengan kontrak installer. Bila bukti menunjukkan pihak ketiga, pindahkan klasifikasi/atribusi sebelum menyalin; bila tidak dapat diverifikasi, tahan item tersebut dan laporkan—jangan memaksa batch hijau.
- [ ] **Step 4: Kemas skill dan berkas statis.** Salin 9 skill dengan LICENSE asli; salin agents/commands apa adanya sebagai materi statis. Jangan menjalankan script di dalamnya.
- [ ] **Step 5: Perbarui manifest, attribution, roadmap, README.** Tandai H4 published dan centang roadmap dengan catatan dipercepat.
- [ ] **Step 6: Verifikasi dan push.** Jalankan suite penuh + kedua script; commit `feat: publish remaining skills, agents & commands (H4)`; push non-force dan verifikasi remote.

### Task 3: Selesaikan H5 — MCP tersanitasi dan dokumentasi plugin

**Files:**
- Create: `mcp/opencode.mcp.example.json`, `plugins/README.md`.
- Modify: `manifest.yaml`, `docs/roadmap-7-days.md`, `README.md`, `INSTALL.md` bila contoh perlu disinkronkan.
- Test: `scripts/test_completion_packages.py`.

**Interfaces:**
- Consumes: nama dan struktur 18 MCP dari konfigurasi lokal, daftar 7 plugin dari manifest/konfigurasi dokumentasi, dokumentasi OpenCode V2 terkini untuk bentuk konfigurasi.
- Produces: template JSON valid yang dapat di-merge pengunjung dan dokumentasi plugin tanpa cache/secret/path pribadi.

- [ ] **Step 1: Jeda automation H5 lama.** Pastikan `aut_26b144703001h2kNKFeog5WHXT` paused dengan runCount 0.
- [ ] **Step 2: Tulis tes yang gagal.** Tambahkan assertions: file template ada dan JSON valid; tepat 18 server sesuai manifest; tidak ada `/home/<username>/`, username absolut, token, atau pola kredensial; setiap nilai command absolut yang dipertahankan memakai placeholder `${HOME}`; `plugins/README.md` memuat ketujuh nama plugin dan peringatan jangan menyalin cache. Jalankan tes; expected FAIL karena file belum ada.
- [ ] **Step 3: Inspeksi struktur lokal tanpa mengekspos nilai rahasia.** Baca hanya skema/nama server dan bentuk command/env yang diperlukan. Jangan mencetak nilai token/header/cookie ke log atau laporan.
- [ ] **Step 4: Hasilkan template yang dapat di-merge.** Pertahankan struktur `mcp.servers` dan timeout yang didukung OpenCode V2. Ganti path home absolut menjadi literal `${HOME}`, command absolut menjadi nama biner `uvx`/`npx` bila setara, dan secret menjadi placeholder env eksplisit atau dihapus bila tidak wajib untuk contoh. Jangan menjalankan MCP server untuk membuat template.
- [ ] **Step 5: Tulis dokumentasi plugin.** Daftar ketujuh plugin manifest, contoh konfigurasi resmi, cara mengganti `${HOME}`, dan larangan menyalin `~/.cache/opencode/npm`.
- [ ] **Step 6: Tandai H5 published dan verifikasi.** Perbarui manifest/roadmap/README; jalankan JSON tool, suite penuh, check-secrets, validate; commit `feat(mcp,plugins): sanitized MCP template & plugin docs (H5)`; push non-force dan verifikasi remote.

### Task 4: Hapus kartu Statistik GitHub dari profil

**Files:**
- Modify: `profile/README.profile.md`.
- Modify remote: `Candra261105/Candra261105:README.md` melalui GitHub Contents API.
- Modify: `docs/roadmap-7-days.md`.
- Test: `scripts/test_profile_stats.py`.

**Interfaces:**
- Consumes: sumber profil yang dipertahankan di repo toolkit dan README profil publik.
- Produces: profil tanpa heading **Statistik GitHub** dan tanpa kedua kartu `github-readme-stats` pada gambar pengguna; snake kontribusi dan isi profil lain tetap dipertahankan.

- [ ] **Step 1: Tulis tes yang gagal.** Tes membaca `profile/README.profile.md` dan menegaskan tidak ada string `Statistik GitHub`, `github-readme-stats`, atau alt kedua kartu. Jalankan tes; expected FAIL karena section masih ada.
- [ ] **Step 2: Verifikasi remote sebelum perubahan.** Ambil isi dan SHA README profil melalui GitHub API; bandingkan dengan sumber lokal dan berhenti bila remote berubah tak terduga.
- [ ] **Step 3: Hapus hanya section gambar.** Hapus heading dan `<div>` berisi dua kartu statistik. Perbarui komentar header yang menyebut “stats cards” agar dokumentasi sumber tidak menyesatkan. Jangan menghapus snake, typing header, tech stack, proyek, atau toolkit.
- [ ] **Step 4: Push profil publik.** Perbarui README remote melalui Contents API dengan SHA yang baru saja dibaca; jangan force-push. Ambil kembali remote dan verifikasi ketiga string target tidak ada.
- [ ] **Step 5: Catat dan verifikasi toolkit.** Perbarui roadmap dengan ruling pemilik; jalankan suite penuh, check-secrets, validate; commit `docs(profile): remove GitHub stats cards`; push non-force ke toolkit `main` dan verifikasi SHA remote/source sync.

### Task 5: H7 — validasi akhir, showcase, tag, dan rilis

**Files:**
- Modify: `README.md`, `docs/roadmap-7-days.md`, `docs/attribution.md`, `INSTALL.md` bila masih menyebut tahap mendatang.
- Test: seluruh `scripts/test_*.py`, `scripts/check-secrets.sh`, `scripts/validate.sh`.
- Create remote: tag `v1.0.0` dan GitHub Release `v1.0.0 — 7-day publish complete`.

**Interfaces:**
- Consumes: hasil Task 1–4 dan H1/H2.
- Produces: repo toolkit lengkap, manifest tanpa item planned/link-only yang belum terdokumentasi selain held yang disengaja, profil tanpa kartu statistik, dan rilis GitHub terverifikasi.

- [ ] **Step 1: Jeda automation H7 lama.** Pastikan `aut_26b14470700180BjpMNIdXZWTq` paused sebelum rilis manual.
- [ ] **Step 2: Audit kesesuaian akhir.** Semua item selain `frontend-design` held harus published. Setiap folder `skills/custom/` tidak boleh berisi LICENSE/kredit pihak ketiga yang belum teratribusi; setiap `skills/third-party/` harus memiliki LICENSE dan entri attribution. Periksa rujukan wajib, symlink, cache, dan path pribadi pada pekerjaan dan staged.
- [ ] **Step 3: Finalkan dokumentasi.** Ubah status “sedang diterbitkan bertahap” menjadi selesai pada 13 Desember karena percepatan atas instruksi pemilik. Roadmap mencatat tanggal batch asli dan tanggal penyelesaian aktual secara jujur; jangan menulis ulang sejarah seolah automation harian yang menjalankannya.
- [ ] **Step 4: Jalankan gerbang penuh.** Suite unittest, check-secrets, validate, `python3 -m json.tool mcp/opencode.mcp.example.json`, audit profil lokal/remote, dan `git diff --check` untuk berkas authored/custom. Expected: PASS; hanya dua tes Chromium boleh skipped sesuai pilihan Tanpa unduhan pemilik.
- [ ] **Step 5: Review fresh-context satu branch.** Hasilkan review package dari base sebelum percepatan ke HEAD; reviewer tidak mengubah kode dan tidak menjalankan materi skill berbahaya. Perbaiki Critical/Important dalam satu pass, masing-masing dengan RED→GREEN; Minor dicatat di ledger.
- [ ] **Step 6: Commit dan push final.** Commit `docs: showcase & v1.0.0 release notes (H7)`; push non-force ke `main`; checkout utama di-fast-forward tanpa reset.
- [ ] **Step 7: Buat tag dan rilis.** Pastikan tag `v1.0.0` belum ada; buat tag pada commit final, push tag, lalu `gh release create v1.0.0 --title 'v1.0.0 — 7-day publish complete'`. Verifikasi tag dapat di-resolve ke SHA final dan release URL dapat dibaca.
- [ ] **Step 8: Nonaktifkan sisa automation percepatan.** Pastikan automation H3, H4, H5, dan H7 pengganti tetap paused setelah selesai agar tidak menjalankan ulang. Jangan menghapus definisi lama; statusnya dilaporkan apa adanya.
- [ ] **Step 9: Verifikasi profil dan batas yang tersisa.** Konfirmasi remote profil tidak memuat kartu statistik. Bio/pinned hanya diklaim selesai bila API live membuktikannya; bila scope/UI masih memblokir, laporkan sebagai sisa manual tanpa mengubah profil di luar bukti.
