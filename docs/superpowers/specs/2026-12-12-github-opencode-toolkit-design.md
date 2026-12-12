# Desain: Profil GitHub Profesional + Repo opencode-toolkit (7 Hari)

Tanggal: 12 Desember 2026 · Akun: `Candra261105` · Status: menunggu persetujuan

## 1. Intent & Mengapa

Profil GitHub saat ini kosong (bio/company/location/website null, 7 repo tanpa
deskripsi, pinned campur repo orang lain), padahal aktivitas nyata besar:
35 skills, 12 agents, 6 commands, 18 MCP servers, dan beberapa plugin npm
di OpenCode lokal (`~/.config/opencode`), plus proyek Rust/Dart/PHP/HTML.

Tiga tujuan sekaligus (keputusan pemilik, 12 Des 2026):
1. **Portofolio kerja/freelance** — rekruter/klien langsung paham keahlian.
2. **Komunitas open-source** — toolkit yang bisa dipakai ulang orang lain.
3. **Arsip pribadi yang rapi** — backup terstruktur config OpenCode sendiri.

## 2. Goals / Non-Goals / Anti-Goals

Goals:
- Profil `Candra261105` terlihat profesional, bilingual ringkas (ID/EN).
- Satu repo publik `opencode-toolkit` berisi skills/agents/commands/MCP/plugins,
  terkirim bertahap 1 batch/hari selama 7 hari (12–18 Des 2026) via automation.
- Pengunjung (manusia atau agent seperti OpenCode) bisa memasang isi repo
  dengan aman: baca manifest → tampilkan rencana → minta izin → backup → pasang → verifikasi.

Non-goals:
- Menulis ulang/mereplikasi isi skill pihak ketiga sebagai karya sendiri.
- Memublikasikan token, kredensial, path pribadi absolut, atau cache npm mentah.
- Mengubah repo `chess-autoplay` lokal (belum ada remote) dalam tugas ini.

Beresiko/gagal bila:
- Secret ikut ter-push, LICENSE pihak ketiga hilang, atau installer agent
  menimpa `~/.config/opencode` pengguna lain tanpa izin/backup.

## 3. Constraints (terverifikasi 12 Des 2026)

- `gh` login aktif: `Candra261105`, scopes `repo, workflow, gist, read:org`.
- Skills lokal: 35 folder di `~/.config/opencode/skills` (~8 MB total,
  terbesar `designing-canvas-art` 5,6 MB — font bawaan skill, bukan secret).
- Agents: 12 file `.md`; Commands: 6 file `.md`; `plugins/` lokal kosong —
  plugin aktif berasal dari npm (Superpowers via git cache, opencode-agent-memory,
  opencode-snip, opencode-dir-tree-tui, opencode-gemini-auth,
  opencode-models-discovery, opencode-skills-tui) dan tercatat di `opencode.jsonc`.
- MCP: 18 server di `opencode.json` (exa, context7, sequential-thinking,
  markitdown, playwright, tradingview, fetch, huggingface, arxiv, scholar,
  serena, yahoo-finance, ccxt, pdf, video-analyzer, edge-tts, audio, sqlite).
  Berisi path absolut `~/...` → wajib disanitasi ke placeholder
  `${HOME}` / nama biner saja sebelum publik.
- Banyak SKILL.md mengandung kata token/secret dalam konteks keamanan materi,
  bukan kredensial asli — tetap wajib scan pola kredensial (`ghp_`, `sk-`,
  `Bearer`, dsb.) per file sebelum push, bukan scan nama file saja.
- Origin tiap skill wajib diaudit per item (ada/tidak `LICENSE.txt`, metadata,
  folder asal di `~/.local/share/opencode/repos/`) sebelum klasifikasi.

## 4. Approaches yang Dipertimbangkan

- **A. Satu repo `opencode-toolkit`, kurasi + atribusi, installer berizin,
  automation harian. (DIPILIH)** — lengkap, aman lisensi, mudah ditemukan,
  riwayat commit 7 hari sesuai permintaan.
- B. Semua sekaligus hari ini — ditolak: melanggar ritme bertahap, audit
  lisensi/secret terburu-buru.
- C. Repo terpisah per skill — ditolak: 35+ repo, maintenance berat, profil berantakan.

## 5. Struktur Repo `opencode-toolkit`

```
opencode-toolkit/
├── README.md                  # showcase bilingual, cara pakai, peta isi
├── AGENTS.md                  # kontrak untuk AI agent yang membaca repo ini
├── INSTALL.md                 # cara manual + cara untuk agent (izin & backup)
├── manifest.yaml              # semua item: nama, jenis, sumber, lisensi, path tujuan
├── skills/
│   ├── custom/                # karya lokal pemilik (hasil audit: tanpa LICENSE pihak ketiga)
│   └── third-party/           # karya orang lain, LICENSE asli + atribusi dipertahankan
├── agents/                    # 12 agents lokal (audit origin sama seperti skills)
├── commands/                  # 6 commands lokal
├── mcp/
│   └── opencode.mcp.example.json   # 18 MCP disanitasi, placeholder ${HOME}, token via env
├── plugins/
│   └── README.md              # daftar plugin npm + contoh potongan opencode.jsonc (bukan cache)
├── scripts/
│   ├── check-secrets.sh       # gagalkan push bila pola kredensial ditemukan
│   └── validate.sh            # cek frontmatter SKILL.md, manifest, struktur folder
├── docs/
│   ├── attribution.md         # sumber & lisensi tiap item third-party
│   └── roadmap-7-days.md      # checklist harian yang dicentang tiap batch
└── profile/
    └── README.profile.md      # draf README profil (review sebelum push ke repo profil)
```

Repo profil terpisah: `Candra261105/Candra261105` (repo khusus profil GitHub).

## 6. Installer Berizin untuk Pengunjung + Agent Mereka

Alur wajib di `AGENTS.md` repo (dibaca agent sebelum bertindak):
1. Baca `manifest.yaml` + `INSTALL.md`. Jangan pasang apa pun pada langkah ini.
2. Tampilkan rencana: item yang akan dipasang, tujuan di `~/.config/opencode/…`,
   konflik (file sudah ada & berbeda), dan perubahan config MCP/plugin.
3. Minta izin eksplisit per kategori (skills / agents / commands / MCP / plugins).
   Tanpa izin = berhenti.
4. Backup folder tujuan ke `~/.config/opencode/backup-toolkit-<timestamp>`
   sebelum menyalin apa pun.
5. Salin hanya yang diizinkan; template MCP digabung (merge), tidak menimpa
   `opencode.json` utuh; lewati file identik; jangan timpa file berbeda tanpa izin terpisah.
6. Verifikasi: jalankan validasi frontmatter/struktur, laporkan sukses/gagal per item.
7. Beri cara rollback (salin kembali dari folder backup) di laporan akhir.

## 7. Desain Profil GitHub (3 Tujuan Sekaligus)

- Bio profil (≤160 char, bilingual ringkas): AI agent workflows dengan OpenCode
  di Linux · Rust, Dart/Flutter, Web. Contoh final disiapkan di `profile/`
  dan dipilih pemilik sebelum diterapkan via `gh api`.
- `websiteUrl`/location/social: hanya diisi dari data yang pemilik berikan;
  tidak mengarang nama asli, kota, email, atau LinkedIn.
- README profil: header singkat → fokus keahlian → proyek unggulan →
  bagian toolkit OpenCode untuk komunitas → arsip/kontribusi → kontak GitHub saja.
- Pinned (6): `opencode-toolkit` + proyek publik terkuat yang sudah ada
  (calon: KopiVision_ID, EcoFeedPlanner, RacikQuest, cortex-pst) — repo milik
  orang lain dikeluarkan dari pinned.
- 7 repo lama: tambahkan `description` + `topics` yang akurat per repo via `gh`.

## 8. Rencana 7 Hari (Automation Harian)

- **H1 — 12 Des:** scaffold repo + manifest + AGENTS/INSTALL + scripts +
  repo profil draf. Push skeleton.
- **H2 — 13 Des:** skills batch `custom/` (hasil audit origin).
- **H3 — 14 Des:** skills batch `third-party/` grup frontend/desain.
- **H4 — 15 Des:** skills batch `third-party/` grup sisanya + agents (12) + commands (6).
- **H5 — 16 Des:** MCP disanitasi (18) + dokumentasi plugins npm.
- **H6 — 17 Des:** poles profil: push README profil final, bio, deskripsi/topics
  7 repo lama, pinned.
- **H7 — 18 Des:** validasi penuh (secrets, frontmatter, link), README showcase,
  topics repo toolkit, tag `v1.0.0`, laporan akhir.

Automation: satu job terjadwal per hari menjalankan prompt batch hari itu
(commit + push + verifikasi `gh repo view`). Job berhenti & melapor bila
scan secret menemukan pola kredensial, LICENSE hilang, atau push ditolak —
tidak memaksa lanjut.

## 9. Yang Diputuskan di Dokumen Ini (call builder)

- Nama repo: `opencode-toolkit`, publik.
- Klasifikasi custom vs third-party berdasarkan audit LICENSE/metadata per item,
  bukan tebakan nama folder.
- Plugin dipublikasikan sebagai dokumentasi instalasi, bukan copy cache
  `~/.cache/opencode/npm`.
- Bahasa repo & profil: Indonesia utama, istilah teknis EN, ringkasan EN di README.

## 10. Bila Disetujui → Langkah Berikutnya

1. Builder-check dokumen ini (reviewer baca sebagai pelaksana).
2. Skill `writing-plans`: buat rencana eksekusi per-batch yang bisa dijalankan automation.
3. Eksekusi H1–H7 sesuai ritme di atas.
