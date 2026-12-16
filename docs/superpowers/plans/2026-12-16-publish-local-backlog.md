# Publish Local Backlog Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Push paket yang diminta pemilik: find-skills/cari-skill, amv-gmv-editor tersanitasi, backlog berlisensi/custom yang lolos audit, dan sinkronisasi custom yang aman.

**Architecture:** Batch manifest `backlog-2026-12-16`. Salinan statis utuh untuk item berlisensi; held untuk tanpa lisensi; adaptasi publikasi minimal dicatat di attribution. Test batch memeriksa lisensi, secret, path absolut, symlink, dan inventaris README.

**Tech Stack:** Markdown/YAML, Python unittest, Git, GitHub CLI, OpenCode automation API.

**Spec:** `docs/superpowers/specs/2026-12-16-publish-local-backlog-design.md`.

## Global Constraints

- Tanpa lisensi di folder/SOURCE: tidak disalin (held), kecuali `amv-gmv-editor` atas deklarasi eksplisit pemilik.
- Tidak ada secret, path `/home/<user>/`, symlink, `__pycache__`/`.pyc`, atau eksekusi skrip paket.
- Snapshot Apache terpin (`impeccable`, `playwright-*`) dan hardening permission agent tidak ditimpa versi lokal yang lebih lemah.
- Push non-force; `v1.0.0` immutable; `v1.0.1` tetap due 21 Des 2026 11.17.31,754 WIB.
- Tanpa unduhan/instalasi browser atau dependensi; dua skip Chromium tetap satu-satunya skip.

## Review Focus

- Placeholder kredensial lolos sebagai secret asli.
- Folder besar membawa `.git`, cache, atau binary tak dikenal.
- Lisensi terdeteksi salah tipe (BSD-2 vs BSD-3, Apache tanpa NOTICE).
- Sinkronisasi custom menghapus perbaikan yang sudah diterbitkan.
- Main berubah setelah push tetapi prompt automation tetap menunjuk SHA lama.

---

### Task 1: Tes batch RED + bundle find-skills/cari-skill/amv

**Files:**
- Create: `scripts/test_publish_backlog.py`, `skills/third-party/find-skills/`, `skills/custom/amv-gmv-editor/`, `commands/cari-skill.md`
- Modify: `manifest.yaml`

**Interfaces:**
- Consumes: audit `.superpowers/sdd/2026-12-16-publish-backlog/audit.json`.
- Produces: kontrak batch 53 skills (52 third-party berlisensi + amv custom), 36 agents, 12 commands, held 76+motion-director.

- [ ] Tulis/generate tes batch dari audit; jalankan, expected RED (paket belum ada).
- [ ] Salin `find-skills` utuh (termasuk SOURCE/LICENSE) dan `cari-skill.md`.
- [ ] Sanitasi `amv-gmv-editor`: `/home/<user>/amv-toolkit` → `~/amv-toolkit`, tambah LICENSE MIT root, catatan backend tidak disertakan.
- [ ] Commit: `feat(workflows): publish find-skills bundle and sanitized amv editor`.

### Task 2: Skills backlog berlisensi + held entries

**Files:**
- Create: 51 folder `skills/third-party/<name>/` dari audit (di luar find-skills), termasuk redaksi placeholder `claude-api`.
- Modify: `manifest.yaml`, `README.md`, `docs/attribution.md`, `scripts/test_completion_packages.py` (held expectation).

**Interfaces:**
- Consumes: Task 1 batch contract.
- Produces: third-party copied 73, custom 11, held tercatat lengkap.

- [ ] Salin folder berlisensi utuh tanpa symlink/.pyc; redaksi hanya placeholder kredensial `claude-api`.
- [ ] Tambahkan manifest entries + held entries tanpa lisensi.
- [ ] Perbarui README/attribution; jalankan suite penuh GREEN (2 skip Chromium).
- [ ] Commit: `feat(skills): publish licensed local backlog with attribution`.

### Task 3: Agents/commands backlog + sinkronisasi custom aman

**Files:**
- Create: 36 `agents/*.md`, 11 `commands/*.md` baru (di luar cari-skill Task 1).
- Modify: `skills/custom/craft-studio/`, `skills/custom/nothing-design/`, `manifest.yaml`, `README.md`.

**Interfaces:**
- Consumes: audit agents/commands (tanpa kredit upstream, kecuali motion-director).
- Produces: agents 52, commands 26; pinned snapshots dan hardening tetap.

- [ ] Salin agents/commands backlog sebagai custom MIT; `motion-director` held.
- [ ] Sinkronkan `craft-studio` (tanpa .pyc) dan `nothing-design` (references baru) dari lokal; pertahankan `create-migration` terbit dan snapshot terpin.
- [ ] Jalankan suite; expected GREEN termasuk craft safety tests.
- [ ] Commit: `feat(workflows): publish remaining agents commands and sync custom skills`.

### Task 4: Review, push, dan sinkronisasi automation

**Files:** No new tracked files; local evidence in plan workspace.

**Interfaces:**
- Consumes: commits Task 1–3, fresh gates.
- Produces: remote main = final SHA; satu job `v1.0.1` aktif dengan prompt final.

- [ ] AppSec/Bug Hunter dari arsip /tmp; satu reviewer final read-only; fix pass bila Important.
- [ ] Ulangi suite/secret/validate/JSON; verifikasi remote masih `e5e5b98`.
- [ ] Push non-force `HEAD:refs/heads/main`; verifikasi ls-remote/API/isi remote/tag.
- [ ] Buat replacement automation terverifikasi (due sama), pause+delete job lama; verifikasi global legacy paused.
- [ ] Fast-forward checkout utama; task-done; laporkan SHA, inventaris, gap scanner, dan minors.
