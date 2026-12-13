# opencode-toolkit

Skills, agents, commands, MCP servers, dan plugins untuk
[OpenCode](https://opencode.ai) — kurasi personal `@Candra261105`, lengkap
dengan kontrak installer berizin agar agent (OpenCode dll.) memasangnya
dengan aman di mesin pengunjung: baca rencana → minta izin → backup →
pasang → verifikasi.

> **Status: Selesai diterbitkan.** Rencana awal 12–18 Desember 2026
> dipercepat dan diselesaikan pada 13 Desember 2026 atas instruksi pemilik.
> Lihat [`docs/roadmap-7-days.md`](docs/roadmap-7-days.md) untuk catatan
> audit, lisensi, dan keputusan di setiap batch.

## Isi repo

| Folder | Isi | Terbit |
|---|---|---|
| `skills/custom/` | 7 skills lokal, termasuk perbaikan panduan migration | H2 |
| `skills/third-party/` | 21 skills pihak ketiga lengkap (H2 Apache-2.0; H3–H4 campuran MIT/Apache-2.0 per folder) dengan LICENSE + atribusi asli | H2–H4 |
| `agents/` | Subagent kustom OpenCode | H4 |
| `commands/` | Slash commands kustom | H4 |
| `mcp/` | Template konfigurasi MCP (disanitasi, tanpa secret) | H5 |
| `plugins/` | Dokumentasi plugin npm + contoh konfigurasi | H5 |
| `manifest.yaml` | Katalog semua item: asal, lisensi, tujuan instalasi | H1 |
| `profile/` | Sumber README profil GitHub pemilik (sinkron dengan repo profil) | H1/H6 |

Beberapa skills upstream tidak memiliki lisensi yang mengizinkan
penyalinan ulang — untuk itu repo hanya menyediakan **tautan + metadata**
(link-only). Lihat [`docs/attribution.md`](docs/attribution.md).

### Isi lengkap yang terbit

- **Skills custom (7):** clean-code, craft-studio, create-migration,
  media-toolkit, nothing-design, threejs-3d, web-search.
- **Skills pihak ketiga (21):** impeccable, playwright-cli, playwright-trace,
  17 skills osmontero/opencode-skills, dan humanize-writing. Lisensi mengikuti
  file di setiap folder (MIT atau Apache-2.0); lihat `UPSTREAM.md` pada paket
  snapshot khusus dan [`docs/attribution.md`](docs/attribution.md).
- **Link-only (6):** skill Vercel yang hanya ditautkan, tidak disalin.
- **Held (1):** `frontend-design` dikecualikan sampai sumber/lisensi valid
  terkonfirmasi.
- **Agents (12), commands (6), MCP template (18), dan plugin docs (7).**

Profil publik tidak lagi menampilkan bagian **Statistik GitHub**; animasi
snake kontribusi dan bagian profil lainnya dipertahankan.

Isi skill disalin sebagai berkas statis. Dependensi runtime tidak ikut dipasang.
Launcher Impeccable dapat mengunduh engine saat pertama digunakan; pemasangan
skill bukan izin untuk menjalankan launcher atau mengunduhnya.

Backup instalasi sengaja menolak symlink agar salinan tidak tetap menunjuk
isi yang akan diubah. Craft menolak output ikon yang sama dengan input,
termasuk hardlink, meskipun memakai `--force`. Render HTML/SVG hanya untuk
konten tepercaya, bukan sandbox untuk dokumen berbahaya.

Pemeriksaan repo:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s scripts -p 'test_*.py' -v
bash scripts/check-secrets.sh
bash scripts/validate.sh
```

Tes browser nyata bersifat opsional dan memerlukan Chromium yang sudah ada.
Jika Chromium tidak tersedia, dua tes tersebut dilewati; keberhasilan tes
lain tidak boleh dianggap sebagai bukti isolasi browser yang sudah diuji.

## Memakai

- **Manusia:** ikuti [`INSTALL.md`](INSTALL.md).
- **AI agent:** wajib ikuti [`AGENTS.md`](AGENTS.md) — tampilkan rencana,
  minta izin per kategori, backup dulu, jangan timpa tanpa izin.

## Lisensi

- Konten orisinal repo ini: **MIT** — lihat [`LICENSE`](LICENSE)
  (Copyright © 2026 Candra261105).
- Folder `skills/third-party/` mengikuti lisensi masing-masing upstream,
  dicatat per item di [`docs/attribution.md`](docs/attribution.md).
