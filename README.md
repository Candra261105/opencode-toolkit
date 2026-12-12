# opencode-toolkit

Skills, agents, commands, MCP servers, dan plugins untuk
[OpenCode](https://opencode.ai) — kurasi personal `@Candra261105` yang
diterbitkan bertahap selama 7 hari (12–18 Desember 2026), lengkap dengan
kontrak installer berizin agar agent (OpenCode dll.) memasangnya dengan aman
di mesin pengunjung: baca rencana → minta izin → backup → pasang → verifikasi.

> **Status: sedang diterbitkan bertahap.** Lihat
> [`docs/roadmap-7-days.md`](docs/roadmap-7-days.md) untuk progres per hari.
> Bagian yang belum terbit akan muncul sesuai jadwal roadmap.

## Isi repo

| Folder | Isi | Terbit |
|---|---|---|
| `skills/custom/` | Skills buatan lokal pemilik | H2 |
| `skills/third-party/` | Skills pihak ketiga (LICENSE + atribusi asli dipertahankan) | H3–H4 |
| `agents/` | Subagent kustom OpenCode | H4 |
| `commands/` | Slash commands kustom | H4 |
| `mcp/` | Template konfigurasi MCP (disanitasi, tanpa secret) | H5 |
| `plugins/` | Dokumentasi plugin npm + contoh konfigurasi | H5 |
| `manifest.yaml` | Katalog semua item: asal, lisensi, tujuan instalasi | H1 |
| `profile/` | Draf README profil GitHub pemilik | H1 (final H6) |

Beberapa skills upstream tidak memiliki lisensi yang mengizinkan
penyalinan ulang — untuk itu repo hanya menyediakan **tautan + metadata**
(link-only). Lihat [`docs/attribution.md`](docs/attribution.md).

## Memakai

- **Manusia:** ikuti [`INSTALL.md`](INSTALL.md).
- **AI agent:** wajib ikuti [`AGENTS.md`](AGENTS.md) — tampilkan rencana,
  minta izin per kategori, backup dulu, jangan timpa tanpa izin.

## Lisensi

- Konten orisinal repo ini: **MIT** — lihat [`LICENSE`](LICENSE)
  (Copyright © 2026 Candra261105).
- Folder `skills/third-party/` mengikuti lisensi masing-masing upstream,
  dicatat per item di [`docs/attribution.md`](docs/attribution.md).
