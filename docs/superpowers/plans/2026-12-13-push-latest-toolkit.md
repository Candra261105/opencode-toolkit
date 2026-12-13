# Push/Submit Toolkit Terbaru Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Memastikan keadaan terbaru `Candra261105/opencode-toolkit` tersubmit ke GitHub dengan aman dan terverifikasi — `main` sinkron, gerbang lulus, dan keputusan rilis yang eksplisit.

**Architecture:** Perlakukan `main` sebagai satu-satunya jalur submit. Tag lama tidak pernah dipindah; bila pemilik ingin release ikut terbaru, buat tag patch baru. Setiap langkah dibuktikan dengan `git ls-remote`, GitHub API, dan pembacaan balik isi repo, bukan asumsi status lokal.

**Tech Stack:** Git, GitHub CLI (`gh`), Bash scripts, Python unittest, JSON/YAML/Markdown.

**Spec:** `docs/superpowers/specs/2026-12-12-github-opencode-toolkit-design.md` (isi publikasi) — roadmap tujuh hari telah dihapus pemilik dan tidak dibuat ulang.

## Global Constraints

- Keadaan awal terverifikasi 13 Des 2026: `main` lokal dan remote sama di `35feba8`; tag `v1.0.0` dan Release menunjuk `d99029c`; dua commit sesudah tag hanya dokumentasi.
- Jangan pernah memindah/menghapus tag `v1.0.0` yang sudah terbit. Pembaruan release memakai tag baru (mis. `v1.0.1`) hanya setelah persetujuan pemilik.
- Jangan pernah push token/kredensial, pola `ghp_`/`sk-`/`Bearer <token>`, path absolut `/home/<username>/`, cache npm, backup, atau database sesi. Placeholder template tetap literal `${HOME}`.
- Pemilik memilih **Tanpa unduhan**: jangan mengunduh browser/dependensi/engine. Dua tes Chromium boleh `skipped` dan keterbatasannya dilaporkan; skip lain atau kegagalan menghentikan submit.
- Jangan membuat ulang `docs/roadmap-7-days.md` dan jangan menambahkan kembali label batch H1–H7 atau blok status publikasi ke README; keduanya dihapus atas instruksi pemilik.
- Kontrak installer untuk pengunjung tidak berubah: izin per kategori, backup dulu, symlink ditolak. Plan ini adalah submit repo, bukan instalasi ke `~/.config/opencode`.
- Push selalu non-force. Bila remote bergerak, gerbang gagal, atau working tree kotor berisi perubahan tak terkait: berhenti dan investigasi.

## Review Focus

- `main` lokal tampak sinkron tetapi remote bergerak → verifikasi `ls-remote` dan API sebelum/sesudah push.
- Tag lama tertimpa saat “memutakhirkan release” → tag `v1.0.0` immutable; perubahan hanya lewat tag patch baru.
- README/roadmap lama muncul kembali dari salinan usang → verifikasi isi remote setelah submit.
- Secret atau path pribadi ikut dalam commit dokumentasi → scan seluruh staged dan untracked yang relevan sebelum commit.
- Automation lama menjalankan ulang pekerjaan → konfirmasi automation pengganti tetap paused; jangan resume.

---

### Task 1: Preflight — inventaris bukti keadaan terbaru

**Files:**
- Read: `README.md`, `manifest.yaml`, `docs/attribution.md`, `INSTALL.md`.
- Test: `scripts/test_*.py` (suite yang sudah ada).

**Interfaces:**
- Consumes: HEAD lokal, `origin/main`, tag remote, Release GitHub, isi manifest.
- Produces: bukti tertulis bahwa working tree bersih dan hitungan isi cocok klaim README.

- [ ] **Step 1:** Jalankan `git status --short --branch`, `git log --oneline -6`, dan `git ls-remote origin refs/heads/main refs/tags/v1.0.0`. Expected: status bersih; catat SHA main dan tag.
- [ ] **Step 2:** Verifikasi API: `gh repo view Candra261105/opencode-toolkit`, `gh release view v1.0.0`, dan hitung manifest per kind/status. Expected: repo publik, branch default `main`, 77 published + 1 held.
- [ ] **Step 3:** Pastikan `docs/roadmap-7-days.md` tidak ada dan README tidak memuat blok status publikasi/label batch. Expected: keduanya absen.

### Task 2: Gerbang kualitas sebelum submit

**Files:**
- Test: seluruh `scripts/test_*.py`.
- Scripts: `scripts/check-secrets.sh`, `scripts/validate.sh`.

**Interfaces:**
- Consumes: HEAD yang akan disubmit.
- Produces: bukti tes dan scan untuk commit yang disubmit.

- [ ] **Step 1:** Jalankan `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s scripts -p 'test_*.py' -v`. Expected: OK; hanya dua tes Chromium boleh skipped.
- [ ] **Step 2:** Jalankan `bash scripts/check-secrets.sh`, `bash scripts/validate.sh`, dan `python3 -m json.tool mcp/opencode.mcp.example.json`. Expected: ketiganya PASS.
- [ ] **Step 3:** Bila ada kegagalan: berhenti, perbaiki dengan regresi RED→GREEN, ulangi langkah 1–2. Jangan menurunkan gerbang agar submit terlihat hijau.

### Task 3: Keputusan kendaraan submit (gerbang pemilik)

**Files:**
- Modify (bila dipilih): tidak ada berkas kode; hanya ref/tag/release.

**Interfaces:**
- Consumes: bukti Task 1–2 dan perbedaan `main` vs tag `v1.0.0`.
- Produces: satu keputusan eksplisit: submit `main` saja, atau submit `main` + rilis patch baru.

- [ ] **Step 1:** Sajikan fakta: `main` sudah berisi commit dokumentasi sesudah `v1.0.0`; rilis belum memuatnya.
- [ ] **Step 2:** Minta pemilik memilih: (A) `main` saja cukup — tanpa tag/release baru; atau (B) buat `v1.0.1` + GitHub Release dari HEAD terbaru. Rekomendasi: **B hanya bila release harus memuat dokumentasi terakhir**; selain itu A.
- [ ] **Step 3:** Catat pilihan di laporan akhir. Jangan menebak pilihan pemilik.

### Task 4: Push `main` dan verifikasi remote

**Files:**
- Modify: hanya commit yang sudah diaudit/di-stage eksplisit bila ada perubahan baru sejak preflight.

**Interfaces:**
- Consumes: gerbang Task 2 hijau dan (bila ada) commit lokal baru.
- Produces: `origin/main` sama dengan HEAD lokal yang disubmit.

- [ ] **Step 1:** Stage hanya path yang diaudit (bukan `git add .`); periksa `git diff --cached --name-status` dan scan secret atas staged.
- [ ] **Step 2:** Commit dengan pesan konvensional yang jelas bila ada perubahan; lewati langkah ini bila HEAD sudah sama dengan remote.
- [ ] **Step 3:** Push non-force: `git push origin HEAD:refs/heads/main`. Expected: fast-forward dari SHA yang diverifikasi di Task 1.
- [ ] **Step 4:** Verifikasi tiga jalur: `git ls-remote origin refs/heads/main`, GitHub API `commits/main`, dan isi remote `README.md` (tanpa blok status/label batch) serta absennya `docs/roadmap-7-days.md` lewat Contents API. Expected: semua cocok dengan HEAD.

### Task 5: Rilis patch (hanya bila Task 3 memilih B)

**Files:**
- Create remote: tag `v1.0.1`, GitHub Release `v1.0.1`.

**Interfaces:**
- Consumes: HEAD `main` yang sudah terverifikasi di Task 4.
- Produces: release baru yang menunjuk SHA final; `v1.0.0` tidak berubah.

- [ ] **Step 1:** Pastikan `v1.0.1` belum ada di remote/local; bila sudah ada, berhenti dan laporkan.
- [ ] **Step 2:** Buat tag pada HEAD final dan push tag saja: `git tag v1.0.1 <sha>`, `git push origin refs/tags/v1.0.1`.
- [ ] **Step 3:** Buat release: `gh release create v1.0.1 --title 'v1.0.1 — docs cleanup' --notes-file <catatan>`; catatan menyebut hanya perubahan dokumentasi sesudah `v1.0.0`.
- [ ] **Step 4:** Baca balik dengan `gh release view v1.0.1 --json tagName,url,isDraft,isPrerelease` dan ref tag API. Expected: live, bukan draft/prerelease, object SHA = HEAD final.

### Task 6: Laporan submit dan status automation

**Files:**
- Read: output Task 1–5, daftar automation.

**Interfaces:**
- Consumes: bukti remote dari Task 4–5.
- Produces: laporan akhir yang dapat diaudit pemilik.

- [ ] **Step 1:** Konfirmasi automation pengganti H2/H3/H4/H5/H7 tetap `paused` runCount 0 lewat API; jangan resume.
- [ ] **Step 2:** Laporkan: URL repo, SHA `main`, status tag/release, hitungan isi (7 custom, 21 third-party, 6 link-only, 1 held, 12 agents, 6 commands, 18 MCP, 7 plugin docs), hasil gerbang, dan dua skip Chromium.
- [ ] **Step 3:** Nyatakan sisa manual secara terpisah tanpa mengklaim selesai: bio GitHub masih null sampai token diberi scope `user`; pinned saat ini hanya `opencode-toolkit`.
