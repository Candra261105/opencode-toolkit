# opencode-toolkit

Skills, agents, commands, MCP servers, dan plugins untuk
[OpenCode](https://opencode.ai) — kurasi personal `@Candra261105`, lengkap
dengan kontrak installer berizin agar agent (OpenCode dll.) memasangnya
dengan aman di mesin pengunjung: baca rencana → minta izin → backup →
pasang → verifikasi.

## Isi repo

| Folder | Isi |
|---|---|
| `skills/custom/` | 11 skills lokal, termasuk workflow kualitas, AMV editor, dan perbaikan panduan migration |
| `skills/third-party/` | 73 skills pihak ketiga lengkap (MIT/BSD/Apache-2.0 per folder) dengan LICENSE + atribusi asli |
| `agents/` | 53 agent kustom OpenCode |
| `commands/` | 28 slash commands kustom |
| `mcp/` | Template konfigurasi MCP (disanitasi, tanpa secret) |
| `plugins/` | Dokumentasi plugin npm + dua plugin lokal beserta tes |
| `manifest.yaml` | Katalog semua item: asal, lisensi, tujuan instalasi |
| `profile/` | Sumber README profil GitHub pemilik (sinkron dengan repo profil) |

Beberapa skills upstream tidak memiliki lisensi yang mengizinkan
penyalinan ulang — untuk itu repo hanya menyediakan **tautan + metadata**
(link-only). Lihat [`docs/attribution.md`](docs/attribution.md).

### Isi lengkap yang terbit

- **Skills custom (11):** clean-code, craft-studio, create-migration,
  media-toolkit, nothing-design, threejs-3d, web-search, toolbox-first,
  bug-hunter, secure-build, amv-gmv-editor.
- **Skills pihak ketiga (73):** bob, impeccable, playwright-cli, playwright-trace,
  17 skills osmontero/opencode-skills, humanize-writing, dan 51 skills
  backlog berlisensi dari salinan lokal (termasuk find-skills). Lisensi
  mengikuti file di setiap folder (MIT, BSD, atau Apache-2.0); lihat
  `UPSTREAM.md`/`SOURCE.md` pada paket snapshot khusus dan
  [`docs/attribution.md`](docs/attribution.md).
- **Link-only (6):** skill Vercel yang hanya ditautkan, tidak disalin.
- **Held (79):** `frontend-design`, `motion-director`, `slack-gif-creator` (advisori dependensi), dan 76 skills lokal
  tanpa lisensi di folder dikecualikan sampai sumber/lisensi valid
  terkonfirmasi.
- **Agents (53), commands (28), MCP template historis (18), plugin docs (7),
  dan dua plugin lokal.**
- **Mode on-demand:** [`plugins/demand-loader/README.md`](plugins/demand-loader/README.md)
  mengatur MCP dan katalog skill/agent sesuai tugas. Plugin opsional lain tidak
  dimuat-bongkar otomatis; inti dan izin keamanan tetap aktif.
- **Pembaruan 19 Desember:** [`docs/refresh-2026-12-19.md`](docs/refresh-2026-12-19.md)
  mencatat Bob (skill saja, engine belum tersedia), coding ringkas, dan
  hambatan startup TradingView/Video Analyzer. Lewati dua entri MCP tersebut.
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
