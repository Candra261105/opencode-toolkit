---
name: replica-orchestrator
description: >-
  Router and accelerator for the Replica app-clone workflow in OpenCode: picks
  only the needed replica-* skill, runs stages in a fast safe order, keeps
  artifacts in replica/, and runs one-shot preflight checks with replica-gate.
  Use when the user says clone/rebuild an app, continue a replica project,
  check parity/rebrand/deploy readiness, asks for /replica, or mentions
  "replica-skill".
---

# Replica Orchestrator (OpenCode)

Jalankan alur Replica secara hemat konteks dan cepat. Jangan memuat 11 skill
sekaligus; muat hanya tahap yang sedang dibutuhkan. Semua artefak proyek
disimpan di `replica/` pada folder proyek.

Command siap pakai di OpenCode: `/replica <tujuan>` untuk router, lanjutkan
proyek, atau mode `gate`; dan `/replica-<tahap>` (misal `/replica-recon`,
`/replica-build`, `/replica-deploy`) untuk lompat langsung ke satu tahap.

## Peta tahap (muat satu per satu)

| Tahap | Skill | Input utama | Output utama |
|---|---|---|---|
| 1 | `replica-recon` | URL / toko aplikasi / akun sendiri | `replica/recon.md`, `replica/features.csv` |
| 2 | `replica-architect` | recon + features | `replica/architecture.md`, `replica/schema.sql` |
| 3 | `replica-design` | recon + `replica/screens/` | `replica/design/tokens.json`, `tokens.css`, `components.md` |
| 4 | `replica-build` | recon, arsitektur, desain | layar jadi, `replica/build-log.md`, update `features.csv`, screenshot |
| 5 | `replica-backend` | arsitektur | auth/DB/payment/integrasi, `replica/backend.md`, `.env.example` |
| 6 | `replica-test` | flows di recon | `replica/test-plan.md`, `e2e/`, `replica/bugs.md` |
| 7 | `replica-diff` | `features.csv`, screenshot | `replica/parity.md`, `replica/diffs/*` |
| 8 | `replica-entrepreneur` | review publik nyata | `replica/reviews.csv`, `feedback.md`, `fixes.md` |
| 9 | `replica-brand` | fixes, tokens, kode | `replica/brand.md`, `replica/brand.json`, sweep bersih |
| 10 | `replica-launch` | brand, fixes, diff | `replica/launch/` + listing lolos |
| 11 | `replica-deploy` | semua di atas | `replica/deploy.md`, rilis live (butuh izin eksplisit) |

## Urutan cepat dan paralel

1. **Recon dulu** (`replica-recon`) bila `replica/recon.md` atau
   `replica/features.csv` belum ada. Tanyakan target bila belum disebut.
2. Setelah recon, pekerjaan yang boleh paralel (read-only / file berbeda):
   - `replica-architect` dan `replica-design` bersamaan;
   - `replica-entrepreneur` (riset review) bersamaan selama tidak menulis file
     yang sama dengan tahap lain.
3. `replica-build` setelah arsitektur + desain siap; `replica-backend` boleh
   mulai setelah kontrak API di `architecture.md` ada, jangan edit file yang
   sama bersamaan dengan `replica-build`.
4. `replica-test` setelah build + backend, lalu `replica-diff`.
5. `replica-brand` setelah `fixes.md` dan kode ada, lalu `replica-launch`
   (review brand + fixes + diff siap), terakhir `replica-deploy`.
6. Jika proyek sudah berjalan, cek artefak yang ada dan **lanjutkan dari tahap
   paling awal yang belum selesai**; jangan mengulang riset yang sudah bagus.

## Aturan kecepatan

- Jangan baca seluruh isi repo atau 11 `SKILL.md`; buka file yang relevan saja.
- Semua tool Python memakai standard library, tanpa install paket dan tanpa
  jaringan. Panggil langsung dengan path terpasang:
  `python3 ~/.config/opencode/skills/replica-<tahap>/<tool>.py ...`
- Preflight cepat (parity + bug S1/S2 terbuka + kontras + rebrand sweep +
  listing) cukup satu perintah: `replica-gate .` atau
  `replica-gate --json .`. Cek instalasi: `replica-gate --doctor`.
- Jalankan `replica-gate` hanya saat menilai kesiapan, bukan setiap edit.
- Update `replica/features.csv` saat fitur selesai, supaya `replica-gate`
  berikutnya langsung memberi angka terbaru.
- Untuk proyek web tanpa rilis App Store/Play, pakai `replica-gate --web-only .`.
- Jangan menyalin seluruh laporan panjang ke chat; ringkas: status, angka
  penting, file yang berubah, langkah berikutnya.

## Aturan bersih (tidak bisa ditawar)

- **Clean-room:** tiru fitur dan alur UX, bukan kode sumber, aset, logo,
  merek, copy, atau API privat aplikasi asal. Tulis ulang semuanya.
- **Sumber:** hanya halaman publik, ToS yang diizinkan, dan akun milik user
  sendiri. Jangan login ke akun orang lain, jangan lewati paywall, jangan
  scrape agresif.
- **Kredensial & uang:** user yang membuat akun, kunci, pembelian domain,
  pembayaran, dan deploy. Agent tidak pernah mengetik password, kartu, atau
  live key; tulis nama env var di `.env.example` saja.
- **Data review:** kutipan harus nyata, verbatim, dan bertaut sumber. Jangan
  mengarang review, angka, atau klaim.
- **Deploy:** hanya setelah preflight lolos **dan** user memberi izin
  eksplisit. Jangan pernah deploy otomatis diam-diam.
- **Legal:** pemeriksaan merek/domain di `replica-brand` adalah daftar yang
  harus dijalankan user; bukan jaminan bebas hukum. Sarankan konsultasi ahli
  bila ada uang/komersialisasi.

## Gate dan diagnosa

- `replica-gate [folder_proyek]` menjalankan:
  1. `parity.py` → skor fitur & must-have;
  2. parser `replica/bugs.md` → S1/S2 yang masih `open`;
  3. `contrast.py` → kegagalan WCAG AA;
  4. `sweep.py --config replica/brand.json` → sisa nama/domain/warna asli;
  5. `listing.py` → error listing App Store/Play (lewati dengan `--web-only`).
- Status `SIAP PREFLIGHT` tetap menyisakan cek manual: test suite proyek,
  build produksi, halaman legal live, hapus akun, favicon/OG/email milik
  sendiri.
- Jika `replica-gate` menemukan FAIL/MISSING, kerjakan dulu tahap yang
  ditunjuk di baris `LANGKAH BERIKUTNYA`, lalu ulangi gate.
