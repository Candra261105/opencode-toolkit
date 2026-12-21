# Engine motion/video yang terpasang

Semua skill upstream disimpan apa adanya dengan lisensi dan `SOURCE.md` di folder
masing-masing. Tidak ada runtime cloud/akun yang diotentikasi otomatis.

## 1. Cinetic v3 — `cinetic-studio` (MIT)

- Sumber: https://github.com/Leonxlnx/cinetic, tag `v3.0.0`,
  commit `ba59853731b5c1a8053fcdc979120f62921ce040`.
- Lokasi lokal: `~/.config/opencode/skills/cinetic-studio/`.
- Isi: panduan `SKILL.md`, `references/` (launch, directing, effects, type/VFX,
  tools), `assets/` HTML review, dan 12 skrip Python (`stage`, `fx`, `kinetic`,
  `lettering`, `listen`, `motion`, `review`, `rhythm`, `sound`, `study`, `tempo`,
  `fx_preview`).
- Dependensi: Python 3.10+, FFmpeg + ffprobe (sudah ada). NumPy untuk timing/render/mixer;
  OpenCV untuk compositor/preview; Skia + HarfBuzz untuk `lettering.py`.
- Venv siap pakai: `~/.local/share/opencode-motion/venv/bin/python` dengan paket
  di `~/.local/share/opencode-motion/requirements.txt` (numpy, opencv-python-headless,
  skia-python, uharfbuzz). Jalankan skrip memakai venv ini, atau buat venv proyek
  sendiri. Jangan memodifikasi folder skill untuk menyimpan output.
- Katalog musik/fx: `sound.py suggest ...` (skill `cinetic-studio`) membaca katalog
  offline di folder skill tersebut dan hanya memberi ide audisi; verifikasi lisensi
  rekaman yang benar-benar dipakai.
- Review hasil: `review.py <file> --web` (cek color tags, frame, audio) dan
  `study.py` (frame/gerak); `tools.md` memuat perintah lengkap.
- Catatan: default film 1920×1080 60fps; jangan menyebut tool ini sebagai engine
  cloud. Semua render terjadi lokal dan memakai CPU/RAM sebanding durasi/resolusi.

## 2. Cinetic Remotion kit — `cinetic` (MIT)

- Sumber sama dengan di atas, folder `skills/cinetic/` (372 file, sekitar 4,7 MiB).
- Lokasi: `~/.config/opencode/skills/cinetic/`.
- Isi: `kit/` proyek Remotion (React 19, Remotion 4, Three.js/R3F, font, logo,
  library komponen gerak, skrip `new-film.mjs`/`frames.mjs`/`sfx.mjs`), referensi
  `film-grammar.md`, `kit.md`, `taste.md`, dan panduan suara.
- Dependensi: Node 22+ (terpasang v26.15.1), ffmpeg 6+; `npm install` di folder
  proyek akan mengunduh Remotion + Chromium headless (beberapa ratus MB). Tidak
  ada `node_modules` yang disalin ke folder skill.
- Alur: `node .../kit/scripts/new-film.mjs <folder> --name "<Produk>"` (folder harus
  kosong; tambah `--no-install` bila ingin install manual). Setelah itu tulis
  `BRIEF.md`, `BEATS.md`, `src/films/main/Film.tsx`, lalu `node scripts/frames.mjs
  sheet|render|final`. Satu render sekaligus; preview setengah ukuran dulu.
- Output dan kredit: MP4, sheet, source, `CREDITS.md`; aset musik/fx diambil lewat
  `sfx.mjs` dan wajib dicatat lisensinya.

## 3. OpenMotion — 9 skill Apache-2.0

- Sumber: https://github.com/nexu-io/openmotion, commit
  `056d8855a794922838407415eeeec470f2392a02`; lisensi Apache-2.0 (folder memuat
  `LICENSE` + `SOURCE.md`).
- Lokasi: `~/.config/opencode/skills/openmotion*/`:
  `openmotion` (router), `openmotion-director` (original film/storyboard/sound),
  `openmotion-production` (edit lokal, preview, export, verifikasi),
  `openmotion-template-to-video`, `openmotion-recreate` (rekonstruksi referensi),
  `openmotion-video-to-template`, `openmotion-media` (generasi BYOK),
  `openmotion-design`, `openmotion-game` (game browser; memuat lisensi MIT
  Higgsfield + `PROVENANCE.md`).
- **MCP Cloud:** endpoint resmi `https://apps.open-design.ai/mcp` (Streamable HTTP,
  OAuth 2.1; fallback PAT `om_pat_*`). Entri `openmotion` di konfigurasi OpenCode
  dibuat `disabled: true` agar tidak mencoba koneksi tanpa izin. Untuk memakai:
  minta persetujuan pengguna, lalu `opencode mcp auth openmotion`; setelah itu baru
  aktifkan/daftarkan di profil. Jangan menyalin token ke repo/chat.
- **Alternatif lokal (berat, belum dipasang):** repo penuh OpenMotion sekitar 1 GB
  (clone + npm ci + build + Chrome/Chromium); MCP stdio lokal memakai
  `MOTION_DATA_DIR`. Jangan pasang tanpa permintaan dan persetujuan karena beban
  disk/RAM besar. Skill OpenMotion tetap berguna sebagai panduan direksi/ukur lokal.
- Skrip Python di `openmotion-recreate/scripts/` kompatibel dengan venv motion
  (NumPy/OpenCV). Skrip `.mjs` hanya butuh Node untuk pemeriksaan sintaks; rendering
  penuh memerlukan runtime HyperFrames/OpenMotion yang belum dipasang.
- **Biaya:** `openmotion-media` dapat memanggil model gambar/video/suara berbayar
  melalui akun OpenDesign atau provider BYOK. Wajib minta izin eksplisit sebelum
  generasi; jangan menganggap akun/kredit tersedia.

## 4. Skill web/motion existing

Gunakan bila kebutuhan utamanya web interaktif, bukan file video:
`animate`, `gsap-core`, `gsap-timeline`, `gsap-scrolltrigger`, `gsap-plugins`,
`gsap-react`, `gsap-performance`, `fixing-motion-performance`, `review-animations`,
`threejs-3d`, `3dviz-pro-max`, `media-toolkit`, `ui-designer`/`frontend-craft-lead`.
Untuk video web (MP4 untuk landing/hero), gunakan Cinetic Remotion atau Cinetic
Studio lalu embed file hasilnya; jangan mengklaim animasi DOM sebagai video jadi.

## 5. QA & batasan

- `video_qa.py` membaca metadata via ffprobe, menghitung frame (opsional `--accurate`),
  mengukur loudness EBU R128, dan membuat contact sheet lewat ffmpeg. Ini pemeriksaan
  teknis; penerimaan visual/estetika tetap perlu menonton hasil.
- `motion_preflight.py` hanya memeriksa lingkungan secara baca-saja (tidak install).
- Jangan menghapus atau menimpa file input pengguna; semua output baru di folder
  proyek atau `/tmp/opencode` dengan nama berbeda.
