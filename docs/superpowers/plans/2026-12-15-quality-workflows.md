# Quality Workflows Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Push tiga paket instruksi yang diaudit dan selaraskan target rilis tertunda tanpa memajukan waktunya.

**Architecture:** Tambahkan paket statis ke struktur repo yang ada; backend tetap terpisah. Kebijakan agent divalidasi sebagai data menurut aturan last-match OpenCode V2; jangan menganggapnya bukti sandbox atau perilaku model.

**Tech Stack:** Markdown/YAML, Python unittest, Git, GitHub CLI, API automation OpenCode.

**Spec:** `docs/superpowers/specs/2026-12-15-quality-workflows-design.md`.

## Global Constraints

- Scope tepat 3 skills + 4 agents + 8 commands yang disebut spec.
- Tidak ada unduhan, instalasi, eksekusi skrip paket, perubahan config/profil,
  overwrite skill lama, penyalinan link-only/held, force push atau tag/rilis baru.
- Konten instruksi lokal: deklarasi pemilik, MIT repo; backend tidak disertakan.
- Pertahankan jadwal satu kali `v1.0.1` pada 21 Desember 2026 11.17.31,754 WIB.
- Dua skip Chromium yang sudah ada diperbolehkan; gap lain dilaporkan.

## Review Focus

- Backend tidak tersedia: panduan harus berhenti, bukan mengarang PASS atau instalasi.
- Reviewer menemukan input berbahaya: konfigurasi harus menolak efek tulis/eksekusi.
- Agent/tool diakses melalui Code Mode: nested permissions tetap harus sesuai allowlist.
- Paket tambahan tidak memiliki metadata/lisensi atau command menunjuk agent hilang.
- Push mengubah main: automation tidak boleh tetap terikat SHA/jumlah tes lama.

### Task 1: Paket statis dan kebijakan agent

**Files:** Create `skills/custom/{toolbox-first,bug-hunter,secure-build}/`, empat
agent dan delapan command pada spec; create `scripts/test_quality_workflows.py`;
modify `manifest.yaml`, `scripts/test_completion_packages.py`.

**Interfaces:**
- Consumes: snapshot dokumen lokal yang sudah dibaca dan kontrak spec.
- Produces: 15 item manifest published, paket berlisensi, command target valid,
  kebijakan default-deny yang dapat dievaluasi.

- [ ] Tulis tes sebelum salin: manifest/paket lengkap dan routing command; tes
  evaluasi kebijakan menolak write/execute/leak pada reviewer dan fixer.
- [ ] Jalankan `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s scripts -p 'test_quality_workflows.py' -v`; expected RED karena paket belum ada.
- [ ] Salin dokumen statis, tambahkan MIT untuk skill dan metadata manifest.
  Jalankan ulang; expected RED untuk kebijakan lokal yang terlalu luas.
- [ ] Perketat reviewer ke allowlist, larang edit PEM/key di fixer. Ubah tes
  total historis menjadi cakupan manifest keseluruhan tanpa mengurangi tes batch.
- [ ] Jalankan seluruh suite; expected GREEN dengan dua skip Chromium saja.
- [ ] Commit path eksplisit: `feat(workflows): publish toolbox bug and security instructions`.

### Task 2: Panduan prasyarat dan inventaris

**Files:** Create `docs/quality-workflows.md`; modify `README.md`, `INSTALL.md`,
`docs/attribution.md`.

**Interfaces:**
- Consumes: 15 item Task 1; scope runtime yang tidak disertakan.
- Produces: inventaris 10 custom skills, 21 third-party, 16 agents, 14 commands;
  MCP 18/plugin docs 7/link-only 6/held 1 tidak berubah; panduan jujur.

- [ ] Jelaskan paket, dependensi backend/skill, penghentian saat alat hilang,
  izin pemasangan terpisah, keterbatasan uji dan adaptasi kebijakan.
- [ ] Perbarui hitungan/atribusi dan tautan panduan; tanpa roadmap/status batch.
- [ ] Jalankan suite, `bash scripts/check-secrets.sh`, `bash scripts/validate.sh`,
  `python3 -m json.tool mcp/opencode.mcp.example.json`; expected exit 0.
- [ ] Commit: `docs(workflows): document prerequisites and publication scope`.

### Task 3: Review, push dan sinkronisasi jadwal

**Files:** No new tracked files required; local evidence under this plan's workspace.

**Interfaces:**
- Consumes: commits Task 1–2 and fresh gate results.
- Produces: main remote/API = final SHA; automation same ID/due with updated action.

- [ ] Jalankan AppSec/Bug Hunter lokal, nilai temuan dan gap tanpa menyembunyikan
  keterbatasan. Dispatch satu reviewer final read-only untuk diff dan panduan;
  satu pass perbaikan dengan RED→GREEN bila ada temuan Important/Critical.
- [ ] Ulangi suite/secret/validate/JSON dan pastikan remote main masih base
  `a94036281d2807c9ab856cc45ffeead1ba499d27`.
- [ ] Push non-force `HEAD:refs/heads/main`; verifikasi SHA melalui ls-remote/API,
  isi remote, dan `v1.0.0` tidak berubah/`v1.0.1` belum ada.
- [ ] Baca automation `aut_272c52277001Rms49qavMsGW0Q`, backup payload lokal,
  PATCH hanya action setelah SHA remote terverifikasi. Ganti target dan jumlah
  tes/catatan perubahan aktual; jangan sentuh trigger/waktu atau buat job baru.
- [ ] Verifikasi ulang ID/due/status/runCount/target dan old jobs tetap paused.
  Fast-forward checkout utama bila bersih; simpan hasil, laporkan SHA dan jadwal.
