---
description: Buat atau perbaiki video/film motion, web video, motion graphics, remake template, dan QA video dengan stack Cinetic v3/OpenMotion lokal
---

Gunakan skill `motion-video-studio` sebagai router, lalu pilih engine yang sesuai
(`cinetic-studio`, `cinetic`, atau workflow `openmotion-*`; untuk animasi web
interaktif gunakan GSAP/Three.js). Jika katalog skill belum terlihat (mode hemat),
aktifkan profil `motion` lewat `/hemat aktif motion` atau tool `demand`
(`action: "activate"`, `profiles: ["motion"]`).

Permintaan:
$ARGUMENTS

Aturan:
1. Jalankan preflight (`motion_preflight` atau skrip
   `~/.config/opencode/skills/motion-video-studio/scripts/motion_preflight.py`).
   Jangan memasang paket/aplikasi global atau membuat akun tanpa izin.
2. Perjelas/nyatakan brief: tujuan, audiens, pesan, durasi, rasio, bahasa, aset,
   fakta produk, dan batas biaya. Jangan mengarang fakta, logo, angka, atau kredit.
3. Kerjakan source dan output di folder proyek baru di luar folder skill; simpan
   `BRIEF.md`, `BEATS.md`/storyboard, aset, dan `CREDITS.md`. Mulai dari proof
   pendek/storyboard, bukan langsung render panjang.
4. Untuk OpenMotion Cloud/`openmotion-media`: jangan login/OAuth, memanggil
   generasi berbayar, atau mengunggah media privat tanpa persetujuan eksplisit.
   Jangan mengklaim MCP terhubung bila tool `openmotion_*` tidak merespons.
5. Verifikasi hasil dengan `video_qa` atau skrip
   `~/.config/opencode/skills/motion-video-studio/scripts/video_qa.py`
   (`--loudness`, `--sheet`, `--accurate` sesuai kebutuhan) dan tonton frame
   representatif. Laporkan path MP4, source, spesifikasi, kredit/lisensi, biaya
   bila ada, serta keterbatasan yang belum diverifikasi. Jawab dalam bahasa Indonesia.
