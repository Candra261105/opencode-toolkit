# Opencode Toolkit + Profil GitHub 7 Hari Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Publikasikan repo `opencode-toolkit` (skills/agents/commands/MCP/plugins OpenCode milik `@Candra261105`) secara bertahap 12–18 Des 2026, dan rapikan profil GitHub agar profesional untuk portofolio, komunitas, dan arsip pribadi.

**Architecture:** Satu repo publik dengan pemisahan `skills/custom/` vs `skills/third-party/` (LICENSE + atribusi asli dipertahankan), satu `manifest.yaml` sebagai sumber kebenaran semua item, `AGENTS.md` sebagai kontrak installer berizin untuk agent pengunjung, dan automation harian yang menjalankan satu batch per hari dengan gerbang secret-scan sebelum setiap push.

**Tech Stack:** Git + `gh` CLI (login `Candra261105`), Bash scripts (`scripts/check-secrets.sh`, `scripts/validate.sh`), YAML/JSON contoh, Markdown.

**Spec:** `docs/superpowers/specs/2026-12-12-github-opencode-toolkit-design.md`

## Global Constraints

- Akun GitHub: `Candra261105`; repo toolkit publik bernama `opencode-toolkit`; repo profil khusus: `Candra261105/Candra261105`.
- Ritme wajib: H1 12 Des, H2 13 Des, H3 14 Des, H4 15 Des, H5 16 Des, H6 17 Des, H7 18 Des 2026; satu batch per hari via automation.
- Jangan pernah push: token/kredensial asli, pola `ghp_`, `sk-`, `Bearer <token>`, path absolut `~/` (ganti `${HOME}`), cache `~/.cache/opencode/npm`, file backup `*.bak-*`, database sesi.
- Klasifikasi origin per item hanya dari bukti audit (Task 1): `LICENSE.txt`/file lisensi, `metadata.json`, kredit README/SKILL.md, atau keberadaan di clone upstream `~/.local/share/opencode/repos/github.com/` — bukan tebakan nama folder.
- Skills pihak ketiga wajib mempertahankan file LICENSE asli dan entri di `docs/attribution.md`; tidak boleh diklaim sebagai karya pemilik.
- Installer untuk pengunjung wajib: baca manifest → tampilkan rencana → izin eksplisit → backup `~/.config/opencode/backup-toolkit-<timestamp>` → salin → verifikasi → laporan rollback. Dilarang menimpa config pengguna tanpa izin.
- Bio GitHub final (tanpa mengarang identitas): `AI agent workflows with OpenCode on Linux · Rust, Dart & Web · Building in public` (≤160 karakter). Location/company/website tetap kosong sampai pemilik memberikannya.
- Setiap batch: `scripts/check-secrets.sh` dan `scripts/validate.sh` harus lulus sebelum commit/push; bila gagal, batch berhenti dan dilaporkan, tidak dipaksa.

## Review Focus

- Config MCP pengunjung berisi token/path pribadi sendiri → template contoh wajib memakai placeholder/env, tidak menyalin `opencode.json` asli (diuji Task 5).
- Agent pengunjung menimpa `~/.config/opencode/opencode.json` pengguna → `AGENTS.md` wajib mewajibkan merge + backup + izin (diuji Task 1 & 7).
- Skill third-party tanpa LICENSE yang terlanjur masuk `custom/` → audit Task 1 + scan Task 7 memeriksa ulang pemisahan.
- File besar/font skill (`designing-canvas-art` 5,6 MB) atau `__pycache__` ikut ter-commit → `.gitignore` + validate Task 1/2.
- Automation harian mendorong commit yang belum terverifikasi saat pemilik offline → gerbang check-secrets/validate di setiap task + stop-on-fail.

## File Structure

```
opencode-toolkit/
├── README.md / AGENTS.md / INSTALL.md / manifest.yaml
├── .gitignore                          # __pycache__, *.bak-*, backup dirs
├── skills/custom/<name>/               # H2 — hanya item berstatus origin: custom
├── skills/third-party/<name>/          # H3–H4 — origin: third-party, LICENSE dipertahankan
├── agents/ commands/                   # H4
├── mcp/opencode.mcp.example.json       # H5 — 18 MCP disanitasi
├── plugins/README.md                   # H5 — daftar plugin npm + contoh jsonc
├── scripts/check-secrets.sh            # H1 — gerbang pre-push
├── scripts/validate.sh                 # H1 — frontmatter + manifest + struktur
├── docs/attribution.md                 # H1 dibuat, H3–H4 dilengkapi
├── docs/roadmap-7-days.md              # H1 dibuat, dicentang tiap batch
└── profile/README.profile.md           # H1 draf, H6 final → repo profil
```

Manifest schema (Task 1, dipakai semua task berikutnya):
`name, kind (skill|agent|command|mcp|plugin), origin (custom|third-party|external-doc), license, source, dest (jalur relatif tujuan di ~/.config/opencode), batch (H1..H7), status (planned|published)`.

---

### Task 1 (H1, 12 Des): Scaffold, Audit Origin, Scripts, Repo Profil Draf, Automation

**Files:**
- Create: `README.md`, `AGENTS.md`, `INSTALL.md`, `manifest.yaml`, `.gitignore`, `scripts/check-secrets.sh`, `scripts/validate.sh`, `docs/attribution.md`, `docs/roadmap-7-days.md`, `profile/README.profile.md`
- Create (dir): `skills/custom/`, `skills/third-party/`, `agents/`, `commands/`, `mcp/`, `plugins/` (dengan `.gitkeep`)

**Interfaces:**
- Consumes: `~/.config/opencode/skills|agents|commands` (35/12/6 item), `opencode.json` (18 MCP — nama saja), `opencode.jsonc` (daftar plugin), clone upstream `~/.local/share/opencode/repos/github.com/`.
- Produces: `manifest.yaml` dengan satu entri per item + field `origin/license/batch/status` (kontrak untuk Task 2–5); `scripts/check-secrets.sh` exit 0/1; `scripts/validate.sh` exit 0/1 mencetak `PASS`.

- [ ] **Step 1: Audit origin semua item.** Untuk tiap folder skill/agent/command catat bukti: ada `LICENSE*`, `metadata.json` (author/repo), kredit di README/SKILL.md, ada di clone upstream. Hasilkan tabel audit di `docs/roadmap-7-days.md` bagian lampiran. Aturan: bukti third-party apa pun → `origin: third-party`; tanpa bukti third-party dan ada bukti dibuat lokal → `custom`; ragu → `third-party` (aman).
- [ ] **Step 2: Tulis failing check.** Jalankan `bash scripts/validate.sh` sebelum file ada → expected: exit bukan 0 / file tidak ditemukan.
- [ ] **Step 3: Implementasi scaffold + scripts.** `check-secrets.sh`: `grep -rInE '(ghp_[A-Za-z0-9]+|sk-[A-Za-z0-9_-]{10,}|Bearer [A-Za-z0-9._-]{10,}|~/)' . --exclude-dir=.git` pada file ter-track → exit 1 bila match. `validate.sh`: cek tiap `skills/**/SKILL.md` punya frontmatter `name:`+`description:`, tiap entri manifest file-nya ada, tidak ada `__pycache__` ter-track. `AGENTS.md` memuat 7 langkah installer berizin dari spec §6 persis. `profile/README.profile.md` draf bilingual: header → keahlian → proyek unggulan (KopiVision_ID, EcoFeedPlanner, RacikQuest, cortex-pst) → toolkit OpenCode → kontak GitHub saja.
- [ ] **Step 4: Verifikasi.** `bash scripts/validate.sh` → PASS. `bash scripts/check-secrets.sh` → bersih (exit 0).
- [ ] **Step 5: Buat repo + push H1.** `gh repo create Candra261105/opencode-toolkit --public --source=. --push` (deskripsi: `Skills, agents, commands, MCP & plugins OpenCode — kurasi + installer berizin`). Commit: `feat: scaffold toolkit, manifest, installer contract & validation scripts`.
- [ ] **Step 6: Jadwalkan automation H2–H7.** Via tool automation (discover dulu dengan `search` di Code Mode): buat 6 job harian 13–18 Des 2026, prompt tiap job self-contained = “Jalankan Task N di plan ini persis: …; wajib check-secrets+validate; bila gagal berhenti & lapor”. Verifikasi dengan list jobs. Bila tool automation tidak tersedia, hentikan langkah ini dan laporkan — jangan mengarang jadwal.

### Task 2 (H2, 13 Des): Skills Batch `custom/`

**Files:** Create `skills/custom/<name>/` untuk setiap entri manifest `kind: skill, origin: custom`; Modify `manifest.yaml` (`status: published`), `docs/roadmap-7-days.md` (centang H2).

**Interfaces:** Consumes manifest dari Task 1. Produces folder custom yang lolos validate.

- [ ] **Step 1:** Daftar dari manifest: `grep -A4 'origin: custom' manifest.yaml` → daftar nama untuk batch ini (sumber kebenaran, bukan ingatan).
- [ ] **Step 2:** Salin tiap folder dari `~/.config/opencode/skills/<name>` ke `skills/custom/<name>`, abaikan `__pycache__` via `.gitignore`. Dilarang menyalin `theme-showcase.pdf`/biner besar di luar kebutuhan skill tanpa catatan di manifest.
- [ ] **Step 3:** `bash scripts/check-secrets.sh && bash scripts/validate.sh` → PASS.
- [ ] **Step 4:** Commit + push: `feat(skills): publish custom skills batch (H2)`. Verifikasi `gh repo view Candra261105/opencode-toolkit --json pushedAt`.

### Task 3 (H3, 14 Des): Skills Batch `third-party/` — Frontend/Desain

**Files:** Create `skills/third-party/<name>/` untuk separuh pertama entri `kind: skill, origin: third-party` urut alfabet manifest; Modify `docs/attribution.md` (sumber + lisensi per item), `manifest.yaml`, roadmap.

**Interfaces:** Consumes manifest + bukti audit Task 1. Produces batch H3 dengan LICENSE asli utuh di tiap folder.

- [ ] **Step 1:** Ambil daftar H3 dari manifest (paruh pertama alfabet); pastikan tiap item entri `source`+`license` terisi.
- [ ] **Step 2:** Salin folder utuh termasuk `LICENSE.txt` bila ada; tulis entri attribution.md dari bukti Task 1 (nama upstream, repo/URL bila terbukti, jenis lisensi dari file LICENSE).
- [ ] **Step 3:** `check-secrets.sh && validate.sh` → PASS; cek manual `find skills/third-party -maxdepth 2 -name 'LICENSE*'` cocok jumlah dengan entri ber-LICENSE di manifest.
- [ ] **Step 4:** Commit + push: `feat(skills): publish third-party skills batch A with attribution (H3)`.

### Task 4 (H4, 15 Des): Skills Batch `third-party/` Sisanya + Agents + Commands

**Files:** Create sisa `skills/third-party/<name>/`, `agents/*.md` (12), `commands/*.md` (6); Modify `attribution.md`, `manifest.yaml`, roadmap.

**Interfaces:** Consumes manifest; agents/commands diaudit origin-nya di Task 1 dengan aturan sama (LICENSE/kredit → third-party dicatat di attribution; lokal → custom).

- [ ] **Step 1:** Daftar sisa third-party skills dari manifest (paruh kedua) + semua agents/commands dengan origin terisi.
- [ ] **Step 2:** Salin; agents/commands yang third-party dicatat di attribution.md (file dibagikan apa adanya dengan kredit, folder tujuan tetap `agents/`/`commands/`).
- [ ] **Step 3:** `check-secrets.sh && validate.sh` → PASS; jumlah file agents = 12, commands = 6 (`ls agents | wc -l`).
- [ ] **Step 4:** Commit + push: `feat: publish remaining skills, agents & commands (H4)`.

### Task 5 (H5, 16 Des): MCP Disanitasi + Dokumentasi Plugins

**Files:** Create `mcp/opencode.mcp.example.json`, `plugins/README.md`; Modify `manifest.yaml` (18 entri mcp + entri plugin external-doc), roadmap, `README.md` repo (seksi MCP/plugin).

**Interfaces:** Consumes nama 18 MCP dari `opencode.json` + daftar plugin dari `opencode.jsonc`/cache npm (nama saja). Produces template JSON valid yang bisa di-merge pengunjung.

- [ ] **Step 1: Gagal dulu.** `python3 -m json.tool mcp/opencode.mcp.example.json` sebelum dibuat → error file tidak ada.
- [ ] **Step 2: Implementasi.** Hasilkan JSON dengan struktur `mcp.servers` yang sama bentuknya, semua command absolut `~/...` diganti biner relatif/`uvx`/`npx` + komentar placeholder `${HOME}` di `plugins/README.md` pendamping (JSON tidak mendukung komentar — placeholder ditulis sebagai nilai `${HOME}/...` agar tetap valid JSON). `plugins/README.md`: daftar plugin npm (Superpowers, agent-memory, snip, dir-tree-tui, gemini-auth, models-discovery, skills-tui) + contoh potongan `opencode.jsonc`, dengan peringatan “jangan salin cache; pasang lewat konfigurasi resmi”.
- [ ] **Step 3: Verifikasi.** `json.tool` → valid; `grep -c ikandilinux mcp/opencode.mcp.example.json` → 0; `check-secrets.sh && validate.sh` → PASS.
- [ ] **Step 4:** Commit + push: `feat(mcp,plugins): sanitized MCP template & plugin docs (H5)`.

### Task 6 (H6, 17 Des): Poles Profil GitHub

**Files:** Modify `profile/README.profile.md` (final); Create repo `Candra261105/Candra261105` berisi README itu; Modify metadata repo lama via `gh`.

**Interfaces:** Consumes draf Task 1 + daftar 7 repo publik lama. Produces profil live terverifikasi via `gh api user`.

- [ ] **Step 1:** Finalkan README profil dari draf (tanpa data identitas baru yang tidak diberikan pemilik).
- [ ] **Step 2:** `gh repo create Candra261105/Candra261105 --public` lalu push README final; commit `docs: professional profile README`.
- [ ] **Step 3:** Terapkan bio final persis dari Global Constraints: `gh api -X PATCH user -f bio='AI agent workflows with OpenCode on Linux · Rust, Dart & Web · Building in public'`.
- [ ] **Step 4:** Deskripsi + topics 7 repo lama: baca README tiap repo (`gh repo view <name> --json description,url`), tulis description akurat 1 baris + topics relevan via `gh api -X PUT repos/Candra261105/<repo>/topics`. Jangan mengubah kode repo lama.
- [ ] **Step 5:** Pinned: query node-id tiap repo target (`gh api graphql` `repository(owner,name){id}`), pasang maksimal 6 (opencode-toolkit + terkuat), unpin repo milik orang lain. Verifikasi `pinnedItems` via GraphQL.
- [ ] **Step 6:** Commit tracker di repo toolkit (`docs(profile): finalize GitHub profile (H6)`), push. Roadmap H6 dicentang.

### Task 7 (H7, 18 Des): Validasi Akhir, Showcase, Rilis v1.0.0

**Files:** Modify `README.md` repo (showcase lengkap + badge link repo nyata), `docs/roadmap-7-days.md` (H7 + laporan), tag `v1.0.0`.

**Interfaces:** Consumes seluruh hasil Task 1–6. Produces rilis terverifikasi.

- [ ] **Step 1:** Tes menyeluruh: `bash scripts/check-secrets.sh && bash scripts/validate.sh` → PASS; `grep -rIn ikandilinux . --exclude-dir=.git` pada file publik → 0 match di luar atribusi yang memang menyebut path upstream (bila ada, justifikasi tertulis di roadmap).
- [ ] **Step 2:** Ulangi klasifikasi: setiap folder `skills/custom/` tidak memiliki LICENSE pihak ketiga & tidak ada di clone upstream; setiap `third-party/` punya entri attribution. Ketidakcocokan → pindah folder + perbaiki sebelum rilis.
- [ ] **Step 3:** Verifikasi profil live: `gh api user --jq '{bio,public_repos}'` cocok; `gh repo view` untuk toolkit + repo profil.
- [ ] **Step 4:** Commit `docs: showcase & v1.0.0 release notes (H7)`, `git tag v1.0.0 && git push origin v1.0.0` (via gh release bila tersedia: `gh release create v1.0.0 --title 'v1.0.0 — 7-day publish complete'`).
- [ ] **Step 5:** Laporan akhir ke pemilik: URL repo+profil, isi per hari, status automation, sisa risiko (lisensi item tanpa LICENSE tertulis, dsb.).
