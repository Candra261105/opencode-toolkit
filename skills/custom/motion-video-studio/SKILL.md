---
name: motion-video-studio
description: Router dan quality gate untuk produksi video/film motion, motion graphics, kinetic typography, video web/landing, animasi interaktif, serta remake template. Gunakan bersama Cinetic Studio (lokal), Cinetic/Remotion (React web video), OpenMotion (direksi, recreate, template, media BYOK), GSAP/Three.js, atau media-toolkit. Triggers include motion graphics, motion design, video promosi, launch film, product demo, kinetic typography, reels, shorts, storyboard, Remotion, Cinetic, OpenMotion, animasi web, template video.
license: MIT
metadata:
  owner: local
  batch: motion-2026-12-21
---

# Motion & Video Studio

Skill ini adalah **router + quality gate** untuk kebutuhan video dan motion. Jangan
mengarang instruksi engine dari ingatan: pilih engine yang tepat, baca skill engine
terkait, kerjakan proyeknya di folder proyek (di luar folder skill), lalu verifikasi
file hasil decode.

## Pilih engine

| Kebutuhan | Engine / skill | Catatan |
|---|---|---|
| Film launch, iklan, motion graphics, kinetic typography, visual article, VFX ringan dengan render lokal | `cinetic-studio` + Python venv motion | Default 1920×1080 60fps; output MP4 + source; skrip ada di `~/.config/opencode/skills/cinetic-studio/scripts/` |
| Video web/React/Remotion, komponen UI produk nyata, 3D di video, proyek TypeScript | `cinetic` (Remotion kit) | `node ~/.config/opencode/skills/cinetic/kit/scripts/new-film.mjs <folder> --name "<Produk>"`; Node 22+; Chromium diunduh Remotion saat install |
| Original video, remake referensi, template, local edits, storyboard, sound design, media gen | `openmotion` → `openmotion-director` / `openmotion-recreate` / `openmotion-template-to-video` / `openmotion-production` / `openmotion-video-to-template` / `openmotion-media` | Workflow Cloud butuh MCP `openmotion` + OAuth/PAT; tanpa koneksi tetap ikuti panduan direksi/ukurannya. Generasi gambar/video/suara berbayar **wajib izin eksplisit** |
| Animasi web interaktif (DOM/SVG, scroll, hover, timeline) | `animate`, `gsap-core`, `gsap-timeline`, `gsap-scrolltrigger`, `gsap-plugins`, `gsap-react`, `fixing-motion-performance`, `review-animations` | Bukan video offline; tetap jaga aksesibilitas dan `prefers-reduced-motion` |
| 3D web/3D scene | `threejs-3d`, `3dviz-pro-max` | Bisa dipakai untuk web atau sebagai aset visual |
| Gambar/audio/transcode/thumbnail, OCR, PDF | `media-toolkit`, tool bawaan `generate_image`/`generate_video` | Utamakan file lokal; jangan upload media privat tanpa izin |

Jika ragu antara Cinetic Studio dan Remotion: pakai **Cinetic Studio** untuk film
lokal/vector/komposisi Python, dan **Cinetic Remotion** untuk proyek web React /
TypeScript yang perlu library komponen atau 3D Three.js. Untuk template dan
recreate, ikuti **OpenMotion**; bila MCP `openmotion` nonaktif, jangan klaim
sebagai terhubung—pakai pendekatan lokal Cinetic atau minta izin koneksi.

## Alur kerja

1. **Preflight.** Panggil tool `motion_preflight` (atau
   `python3 ~/.config/opencode/skills/motion-video-studio/scripts/motion_preflight.py`).
   Cek ffmpeg/ffprobe, Node, venv `~/.local/share/opencode-motion/venv`, dan ketersediaan skill.
2. **Brief singkat.** Tulis tujuan, audiens, pesan utama, durasi/format, bahasa,
   tone, aset yang diberikan, sumber/kredit, dan batasan biaya. Jika kosong, ambil
   asumsi wajar dan sebutkan. Jangan mengarang fakta produk, angka, logo, atau kutipan.
3. **Pilih engine** dari tabel di atas, lalu baca `SKILL.md` engine yang dipilih.
   Untuk film baru, mulai dari effects/storyboard, bukan langsung render.
4. **Bangun di folder proyek.** Buat folder proyek di lokasi yang diminta pengguna
   (jangan menaruh output di dalam folder skill). Simpan source, brief, beat sheet,
   aset, dan `CREDITS.md`. Jalankan preview pendek dulu, periksa visual melalui
   frame/still, baru render final.
5. **Verifikasi hasil decode.** Wajib cek file output memakai tool `video_qa` atau
   `~/.local/share/opencode-motion/venv/bin/python -B ~/.config/opencode/skills/motion-video-studio/scripts/video_qa.py <file> --loudness --sheet <sheet.jpg>`.
   Periksa durasi, resolusi, fps, codec, audio/loudness, frame count, dan minimal
   beberapa frame visual. Jangan menyatakan sukses hanya dari exit code render.
6. **Serahkan.** Laporkan path MP4, source/rebuild path, ringkasan isi/biaya bila ada,
   kredit/lisensi aset, dan hal yang belum diverifikasi.

## Aturan wajib

- **Biaya & akun:** jangan login/OAuth, mengaktifkan MCP cloud, memanggil generasi
  media berbayar, atau mengunggah aset ke layanan remote tanpa persetujuan pengguna.
  OpenMotion Cloud dan provider BYOK dapat memakai kredit/kuota akun.
- **Privasi:** jangan pernah membaca/menampilkan `secrets.json`, API key, token, atau
  `.env`; jangan memasukkan data pribadi ke frame atau prompt remote.
- **Lisensi:** pertahankan `LICENSE`/`SOURCE.md` skill upstream; catat lagu, suara,
  font, logo, footage, dan gambar dalam `CREDITS.md`. Jangan klaim musik/footage
  sebagai milik sendiri. Patuhi syarat atribusi/non-komersial yang berlaku.
- **Tool hemat:** jangan pasang dependensi global baru tanpa izin; venv motion sudah
  tersedia untuk NumPy/OpenCV/Skia/HarfBuzz. Remotion mengunduh Chromium sendiri
  saat proyek pertama dibuat—beri tahu pengguna sebelum menjalankan `npm install`.
- **Kualitas:** cek audio (target web sekitar −15 s.d. −14 LUFS, true peak ≤ −1 dBTP
  bila memungkinkan), teks terbaca di ukuran ponsel, tidak ada frame hitam/rusak,
  dan hasil akhir diputar ulang minimal beberapa detik.
- **Hemat token:** baca hanya referensi engine yang relevan; untuk tugas TV/web
  statis jangan memuat seluruh workflow OpenMotion.

## Perintah cepat

```bash
# Preflight + QA (tanpa aktivasi MCP)
python3 -B ~/.config/opencode/skills/motion-video-studio/scripts/motion_preflight.py
~/.local/share/opencode-motion/venv/bin/python -B \
  ~/.config/opencode/skills/motion-video-studio/scripts/video_qa.py \
  output.mp4 --loudness --sheet /tmp/opencode/qa-sheet.jpg

# Cinetic Studio (film lokal, butuh venv motion)
~/.local/share/opencode-motion/venv/bin/python -B \
  ~/.config/opencode/skills/cinetic-studio/scripts/sound.py suggest music --shortlist 3

# Cinetic Remotion kit (Node 22+, membuat proyek baru di folder kosong)
node ~/.config/opencode/skills/cinetic/kit/scripts/new-film.mjs ~/proyek-film --name "Produk"

# Aktivasi manual profil hemat motion
# /hemat aktif motion   (atau tool demand action:activate profiles:["motion"])
```

Detail engine, batasan, dan verifikasi: [references/engines.md](references/engines.md).
