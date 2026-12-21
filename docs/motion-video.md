# Motion & video stack (Cinetic v3 + OpenMotion)

Tambahan 2026-12-21 ini memasang instruksi berlisensi dan alat bantu lokal
untuk produksi video/film motion. Tidak ada runtime cloud, akun, model lokal,
atau generasi media berbayar yang diaktifkan otomatis.

## Isi paket

| Item | Jenis | Lisensi | Sumber |
|---|---|---|---|
| `motion-video-studio` | skill custom | MIT | local `~/.config/opencode/skills` |
| `cinetic-studio` | skill pihak ketiga | MIT | [Leonxlnx/cinetic](https://github.com/Leonxlnx/cinetic) tag `v3.0.0`, commit `ba59853731b5c1a8053fcdc979120f62921ce040` |
| `cinetic` | skill pihak ketiga (Remotion kit) | MIT | commit yang sama, folder `skills/cinetic` |
| `openmotion`, `openmotion-design`, `openmotion-director`, `openmotion-game`, `openmotion-media`, `openmotion-production`, `openmotion-recreate`, `openmotion-template-to-video`, `openmotion-video-to-template` | 9 skill pihak ketiga | Apache-2.0; `openmotion-game` menyertakan porsi handbook MIT Higgsfield + `PROVENANCE.md` | [nexu-io/openmotion](https://github.com/nexu-io/openmotion) commit `056d8855a794922838407415eeeec470f2392a02` |
| `motion-video-director` | agent custom | MIT | local `~/.config/opencode/agents` |
| `motion-video` | command custom | MIT | local `~/.config/opencode/commands` |
| `motion-tools-local` | plugin lokal tanpa dependensi | MIT | `plugins/motion-tools-local` |

Semua skill upstream disimpan dengan `LICENSE`/`LICENSE.txt` dan `SOURCE.md`
yang mencatat commit sumber. File skill upstream tidak diubah; `SOURCE.md` dan
salinan `LICENSE` root OpenMotion ditambahkan saat instalasi. Rujukan upstream
ke `docs/transcripts.md` atau path `scripts/...` relatif proyek kit tetap
merupakan konteks repo/proyek, bukan file yang ikut disalin ke folder skill.

## Kapan memakai apa

- **Cinetic Studio (`cinetic-studio`)** — film launch, iklan, motion graphics,
  kinetic typography, visual article, VFX ringan, render lokal Python + FFmpeg.
  Butuh Python 3.10+, FFmpeg/ffprobe, NumPy, OpenCV, Skia, HarfBuzz.
- **Cinetic Remotion (`cinetic`)** — proyek video web React/TypeScript, komponen
  UI produk, 3D/Three.js di video. Butuh Node 22+; `new-film.mjs` menyalin kit
  Remotion ke folder proyek baru.
- **OpenMotion** — direksi film orisinal, storyboard, sound design, remake
  referensi, template, edit terbatas, atau generasi aset. Skill tetap berguna
  sebagai panduan lokal; tool Cloud MCP hanya aktif jika pengguna menyetujui
  koneksi dan autentikasi. Generasi media berbayar wajib persetujuan eksplisit.
- **Animasi web interaktif** — gunakan skill GSAP/Three.js (`animate`,
  `gsap-*`, `threejs-3d`, `review-animations`) jika kebutuhan berupa UI web,
  bukan file video.
- **`motion-video-studio`** — router dan quality gate yang memilih engine di
  atas, menjalankan preflight, dan memverifikasi file output.

## Profil hemat

Plugin `demand-loader` memiliki profil `motion` (tanpa MCP default). Aktifkan
manual dengan `/hemat aktif motion` atau tool `demand` (`action: "activate"`,
`profiles: ["motion"]`). Prompt tugas yang mengandung action verb dan kata
kunci motion juga dapat memilih profil ini otomatis; pertanyaan biasa seperti
"Jelaskan apa itu Cinetic" tidak membuka apa pun.

## Dependensi lokal (tidak disertakan repo)

- FFmpeg/ffprobe dan Node.js 22+ adalah prasyarat sistem. Repo tidak memasang
  paket global.
- Runtime Python Cinetic Studio disiapkan lokal di luar folder skill dengan
  `uv` di `~/.local/share/opencode-motion/venv` dan paket pinned di
  `~/.local/share/opencode-motion/requirements.txt`:
  `numpy==2.5.5`, `opencv-python-headless==5.1.0.95`, `pybind11==3.1.0`,
  `skia-python==144.1`, `uharfbuzz==0.57.0`.
- `cinetic` Remotion tidak membawa `node_modules` atau Chromium. Jalankan
  `node .../skills/cinetic/kit/scripts/new-film.mjs <folder> --name "<Produk>"`
  di folder proyek kosong; `npm install` akan mengunduh Remotion + Chromium
  headless (beberapa ratus MB). Beri tahu pengguna sebelum menjalankannya.
- Runtime OpenMotion lokal penuh (clone repo sekitar 1 GB + `npm ci` + build +
  Chromium) **tidak** dipasang. Skrip Python di `openmotion-recreate/scripts/`
  dapat diimpor dengan venv motion; skrip `.mjs` hanya diperiksa sintaksnya.

## Plugin `motion-tools-local`

Plugin tanpa dependensi (Node.js stdlib + `ffmpeg`/`ffprobe` sistem) yang
menambah dua tool baca/QA:

- `motion_preflight` — cek baca-saja ffmpeg/ffprobe, Node, npm, python3, git,
  uv, venv motion beserta paketnya, skrip inti Cinetic, skill OpenMotion, sisa
  disk dan RAM tersedia. Tidak pernah memasang paket.
- `video_qa` — QA teknis file video lokal via ffprobe/ffmpeg: codec, resolusi,
  fps, frame count (`accurate` men-decode penuh), pixel format, tag warna,
  stream audio, loudness EBU R128 opsional, cek resolusi yang diharapkan, dan
  contact sheet opsional di `/tmp/opencode`. Path wajib absolut; file input
  tidak pernah ditimpa.

Daftarkan folder lokal plugin di array `plugins` OpenCode (path absolut):

```jsonc
{
  "package": "~/.local/share/opencode-motion-tools",
  "options": {}
}
```

`~` pada contoh hanyalah placeholder; ganti dengan path absolut rumah Anda.
Setelah konfigurasi berubah, buka sesi baru/muat ulang OpenCode agar plugin dan
profil terbaca. Tes plugin: `node --test plugins/motion-tools-local/tests/plugin.test.mjs`.

## OpenMotion Cloud MCP (opsional, nonaktif)

Endpoint resmi Cloud adalah Streamable HTTP `https://apps.open-design.ai/mcp`
dengan OAuth 2.1 atau fallback PAT `om_pat_*`. Konfigurasi lokal pengguna dapat
memuat entri `openmotion` dengan `disabled: true`; **jangan** mengaktifkannya,
login/OAuth, menyalin token, atau memanggil generasi media berbayar tanpa
persetujuan eksplisit. Setelah izin diberikan: aktifkan entri, jalankan
`opencode mcp auth openmotion`, lalu verifikasi tool `openmotion_*` benar-benar
merespons sebelum mengklaim MCP terhubung. Repo ini tidak menyertakan token,
akun, atau kredensial.

## Verifikasi yang sudah dijalankan

- Tes unit plugin `motion-tools-local` (Node test runner) dan tes skrip
  `motion_preflight.py`/`video_qa.py` (Python unittest) lulus.
- `sound.py suggest` Cinetic Studio berjalan dengan venv motion; seluruh modul
  Python Cinetic Studio dan skrip ledger OpenMotion berhasil diimpor.
- Tes `demand-loader` (Node dan Python) lulus setelah penambahan profil `motion`.
- `scripts/validate.sh`, `scripts/check-secrets.sh`, dan seluruh unittest repo
  toolkit lulus.

## Belum diverifikasi / batasan

- Render film penuh Cinetic Studio (ratusan frame) belum dijalankan.
- `npm install` Remotion + unduhan Chromium dan render film Remotion belum
  dijalankan karena berat dan mengunduh komponen.
- Runtime OpenMotion lokal penuh, koneksi Cloud MCP, OAuth/PAT, dan generasi
  media berbayar belum dijalankan.
- `video_qa` hanya memeriksa teknis; penerimaan visual/estetika tetap butuh
  menonton hasil dan memeriksa frame/contact sheet.
