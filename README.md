# opencode-toolkit

Skills, agents, commands, MCP servers, dan plugins untuk
[OpenCode](https://opencode.ai) — kurasi personal `@Candra261105`, lengkap
dengan kontrak installer berizin agar agent (OpenCode dll.) memasangnya
dengan aman di mesin pengunjung: baca rencana → minta izin → backup →
pasang → verifikasi.

## Isi repo

| Folder | Isi |
|---|---|
| `skills/custom/` | 10 skills lokal, termasuk workflow kualitas dan perbaikan panduan migration |
| `skills/third-party/` | 21 skills pihak ketiga lengkap (MIT/Apache-2.0 per folder) dengan LICENSE + atribusi asli |
| `agents/` | 16 subagent kustom OpenCode |
| `commands/` | 14 slash commands kustom |
| `mcp/` | Template konfigurasi MCP (disanitasi, tanpa secret) |
| `plugins/` | Dokumentasi plugin npm + contoh konfigurasi |
| `manifest.yaml` | Katalog semua item: asal, lisensi, tujuan instalasi |
| `profile/` | Sumber README profil GitHub pemilik (sinkron dengan repo profil) |

Beberapa skills upstream tidak memiliki lisensi yang mengizinkan
penyalinan ulang — untuk itu repo hanya menyediakan **tautan + metadata**
(link-only). Lihat [`docs/attribution.md`](docs/attribution.md).

### Isi lengkap yang terbit

- **Skills custom (10):** clean-code, craft-studio, create-migration,
  media-toolkit, nothing-design, threejs-3d, web-search, toolbox-first,
  bug-hunter, secure-build.
- **Skills pihak ketiga (21):** impeccable, playwright-cli, playwright-trace,
  17 skills osmontero/opencode-skills, dan humanize-writing. Lisensi mengikuti
  file di setiap folder (MIT atau Apache-2.0); lihat `UPSTREAM.md` pada paket
  snapshot khusus dan [`docs/attribution.md`](docs/attribution.md).
- **Link-only (6):** skill Vercel yang hanya ditautkan, tidak disalin.
- **Held (1):** `frontend-design` dikecualikan sampai sumber/lisensi valid
  terkonfirmasi.
- **Agents (16), commands (14), MCP template (18), dan plugin docs (7).**
- **Workflow kualitas:** [`docs/quality-workflows.md`](docs/quality-workflows.md)
  menjelaskan tiga bundle Toolbox, Bug Hunter, dan Secure Build. Backend
  Toolbox/Bug Hunter/AppSec serta skill Superpowers yang dirujuk tidak ikut
  disertakan.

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
