---
name: amv-gmv-editor
description: Use when the user wants an AMV, GMV, or beat-synced music video edit; cutting video clips or images to the rhythm/beats of a song they provide; CapCut/Alight Motion/After Effects style edits (punch zoom, Ken Burns, shake, flash, strobe cuts) rendered by OpenCode. Indonesian triggers include "buat AMV", "buat GMV", "edit video ikut irama lagu", "video klip mengikuti beat", "AMV dari lagu ini".
---

# AMV / GMV Beat-Synced Editor

Toolkit terpasang di `~/amv-toolkit/` (venv: `venv/bin/python`
dengan librosa, PySceneDetect, OpenCV, edge-tts, Pillow; ffmpeg sistem).
Jangan timpa file sumber. Output selalu file baru; laporkan path + bukti
validasi (ffprobe + frame/contact-sheet yang diperiksa).

> Paket ini hanya berisi instruksi. Toolkit backend di `~/amv-toolkit` (venv, skrip, aplikasi GUI) tidak disertakan dalam repo ini; sesuaikan path dengan instalasi lokal Anda.

## Tools dan kapan dipakai

| Tool | Path | Pakai untuk |
|---|---|---|
| Wrapper utama (video + gambar) | `~/amv-toolkit/make_amv.py` | Default. Dukung video **dan gambar**, gaya punch/kenburns/chill, judul teks, laporan per-segmen |
| beatsync-engine | `tools/beatsync-engine`, CLI `venv/bin/beatsync --config x.json` | Multi-sumber vertikal 9:16, mode strobe/drill/float/cascade/epic, BPM librosa + grade ffmpeg khusus |
| Bounce | `tools/Bounce/bounce.py` | Alternatif 1 video + 1 lagu, potong di downbeat. **Catatan:** panggil dengan `PATH=~/amv-toolkit/venv/bin:$PATH` agar sub-prosesnya memakai venv; demo pernah gagal di langkah Scene Alignment — perlakukan sebagai fallback, bukan utama |
| AMV-Tools (GUI) | `apps/AMV.Tools-0.5.0-beta.4.AppImage` | Editor AMV GUI: analisis beat/bar/drop, usulan edit, cari shot mirip, upscale. Pertama dibuka akan mengunduh engine PyTorch (1–5 GB) — beri tahu pengguna sebelum menjalankan pertama kali |
| Kdenlive | Flatpak `org.kde.kdenlive` | Editor GUI manual multi-track (alternatif CapCut di Linux) untuk finishing tangan |

## WAJIB sebelum membuat video: minta aset ke pengguna (satu folder)

Sebelum video apa pun dibuat (AMV/GMV, meme, lirik, rekreasi/reinterpretasi
tema baru), agen **wajib menanyakan dan meminta bahan ke pengguna terlebih
dahulu** — jangan langsung merender dengan bahan karangan sendiri.

1. Tanya konsep bila belum jelas: tema/isi video dan bagian-bagiannya, gaya,
   teks yang tampil, serta kanvas (default 576x768 @30 fps; AMV vertikal
   720x1280 @30 fps).
2. Susun daftar aset sesuai konsep sebagai spec JSON: tiap aset bernama
   bernomor (`gambar_1`, `png_1`, `video_1`, `audio_1`, …) dengan jenis
   (gambar/png/video/audio/teks/font), wajib atau opsional, format yang
   diizinkan, ukuran yang disarankan, apakah png harus transparan, dan
   deskripsi isinya. Untuk konsep sederhana spec bawaan skrip boleh dipakai.
3. Jalankan:
   `venv/bin/python asset_brief.py baru <folder-proyek> --judul "<judul>" --kanvas <LxT> [--spec specku.json]`
   Skrip membuat folder proyek berisi `asset/` (satu folder untuk semua
   bahan), `PERINTAH_ASSET.md` (perintah untuk pengguna), dan `spec_aset.json`.
4. Sampaikan ke pengguna isi PERINTAH_ASSET.md: jelaskan tiap aset harus
   seperti apa (isi gambarnya, ukuran/formatnya, png harus transparan,
   videonya harus seperti apa, tanpa teks/watermark orang lain), bahwa semua
   file masuk ke folder `asset/` dengan nama persis. Lalu **berhenti dan
   tunggu pengguna mengisi folder itu** — jangan membuat video dulu.
5. Setelah pengguna berkata selesai, jalankan
   `venv/bin/python asset_brief.py cek <folder-proyek>` dan sampaikan hasil
   per aset (OK / KURANG / PERINGATAN ukuran atau transparansi). Bila ada yang
   kurang atau salah, minta dilengkapi lalu periksa ulang. Video **hanya**
   dibuat setelah cek lulus (semua aset wajib ada dan terbaca).
6. Pakai file-file di folder `asset/` sebagai bahan video (path persis dari
   spec); jangan diam-diam mengganti/mengarang penggantinya. Bila pengguna
   meminta agen membuatkan aset tertentu, buat file itu ke `asset/` dengan
   nama yang sama (mis. gambar hasil generate → `gambar_1.png`, sprite →
   `png_1.png`), lalu cek ulang dan laporkan hasilnya.
7. Hak cipta lagu/gambar/video milik pengguna tetap tanggung jawab pengguna
   (sebutkan di laporan akhir, sama seperti checklist kualitas di bawah).

## Workflow wrapper (make_amv.py)

1. Konfirmasi lagu + daftar sumber (video dan/atau folder gambar) dari pengguna.
   Jika belum ada, jalankan alur minta aset di atas (folder `asset/` +
   `asset_brief.py cek` lulus) sebelum merender; jangan mengarang sumber.
2. Analisis otomatis: tempo/downbeat dari librosa, adegan dari PySceneDetect.
   Potongan dirender **per bar** (downbeat) agar transisi tepat di ketukan.
3. Pilih gaya: `punch` (zoom berdenyut per beat + shake + flash), `kenburns`
   (zoom masuk/keluar bergantian), `chill` (drift lembut). `--title` untuk teks pembuka.
4. Perintah:
   `~/amv-toolkit/venv/bin/python ~/amv-toolkit/make_amv.py --music <lagu> --sources <video...> --images <folder/file...> --out <hasil.mp4> --style punch --seed 7`
5. Hasil vertikal 720x1280 30fps. Tambahkan `--max-seconds` untuk potongan pendek.
6. Verifikasi wajib: `ffprobe` (durasi/resolusi/stream audio) + ekstrak
   contact-sheet dan baca frame-nya. Baca juga `<out>.report.txt`
   (tempo, daftar segmen per bar dengan sumber dan energi).

## beatsync-engine (config JSON)

```json
{"config_name": "edit_1", "config_version": "1.0", "mode": "drill",
 "sources": ["media/clip1.mp4"], "audio": "media/lagu.mp3"}
```
Jalankan: `venv/bin/beatsync --config <path> --output-dir <folder> --seed 7`
dari root `tools/beatsync-engine` (path media relatif terhadap direktori kerja).

## Checklist kualitas sebelum lapor selesai

- Durasi output = cakupan downbeat yang dirender (laporkan bila lagu dipotong)
- Transisi jatuh di bar/beat (bukti: report.txt), bukan di tengah frasa
- Tidak ada segmen gagal/ffmpeg error yang disembunyikan — ulangi atau laporkan
- Frame hasil diperiksa visual: crop tidak memotong subjek penting secara fatal,
  teks judul terbaca, tidak ada frame hitam/kosong berkepanjangan
- Sebutkan batas: hak cipta lagu/sumber adalah tanggung jawab pengguna

## Mode meme (make_meme.py)

Untuk video meme ala TikTok: teks besar beroutline yang muncul per fragmen
kata lalu melengkap, potongan cepat dengan zoom-punch/shake/zoom-blur,
segmen hitam-putih, flash, dan sound effect (whoosh, pop, boom, ding,
record scratch, fail wah — semua disintesis orisinal, bukan audio curian).

```
~/amv-toolkit/venv/bin/python ~/amv-toolkit/make_meme.py --out <hasil.mp4>
~/amv-toolkit/venv/bin/python ~/amv-toolkit/make_meme.py --config <meme.json> --music <lagu.mp3> --out <hasil.mp4>
```

- Tanpa config: memakai contoh bawaan (panel wajah digambar bebas oleh skrip).
- Config JSON: daftar segmen `[durasi, panel, ekspresi, efek, teks_atas, teks_bawah, [sfx]]`.
  Panel boleh berupa path gambar milik pengguna; ekspresi: tired/surprised/happy/scream/deadpan;
  efek: zoomin/zoomout/punch/shake/bw. Ulangi panel yang sama dengan teks fragmen lalu lengkap
  untuk meniru gaya lirik meme ("SANTAI-" → "SANTAI AJA").
- `--music` mengganti loop musik sintetis bawaan dengan lagu pengguna.
- Verifikasi sama: ffprobe + contact sheet. Contoh terverifikasi: `demo/meme_example.mp4`.
- Replika detail video referensi (kolase foto yang menumpuk satu per satu di atas
  background putih, kartu teks meme, zoom final): `build_meme_ref2_v2.py` — elemen muncul
  bergantian dengan pop-in elastis + rotasi, tremor zoom mikro (offset sinus frekuensi
  campuran), punch zoom di tiap potongan, motion blur dari pencampuran frame sebelumnya
  saat transisi/pop/zoom akhir, roll kamera ±0,35°, blur menajam di 0,6 detik pertama dan
  blur ramp di 0,8 detik terakhir. Bedah gerakan mikro referensi memakai
  `analyze_moment`/`get_frame_burst` (video-analyzer) per rentang waktu.

## Mode lirik melayang (make_lyric_video.py)

Video lirik karaoke di atas background AMV: kata-kata lirik melayang (float/bounce/rotate),
menyala kuning kata-per-kata mengikuti progres nyanyian, pop di awal kata, glow berdenyut
di setiap downbeat, partikel + not musik beterbangan, baris sebelumnya memudar ke atas dan
baris berikutnya muncul samar di bawah. **Tidak ada teks selain lirik.**

```
~/amv-toolkit/venv/bin/python ~/amv-toolkit/make_amv.py --music <lagu> --images <folder_foto> --out demo/amv_bg_lyric.mp4 --style punch --seed 23
~/amv-toolkit/venv/bin/python ~/amv-toolkit/make_lyric_video.py
```

- Background: terlebih dahulu render AMV dari lagu yang sama (make_amv.py) dengan foto-foto
  bebas teks terpasang di dalamnya agar tidak ada teks selain lirik.
- Timing lirik: Whisper umumnya gagal mentranskrip vokal yang dinyanyikan; ambil baris lirik
  dari teks yang terbakar di referensi / sumber lirik, lalu pasangkan waktu tiap baris ke grid
  beat lagu (librosa) dan bagi rata per kata di dalam baris.
- Ganti lagu/tema: sunting daftar `LINES` (mulai, selesai, teks) di `make_lyric_video.py` dan
  path `BG`/`AUDIO` di atasnya. Contoh terverifikasi: `demo/lyric_floating_amv.mp4`
  (lirik "Rapsodi" — JKT48, dari audio referensi pengguna).

## Contoh prompt pengguna

- "Buatkan AMV dari lagu ini <path> pakai video di folder <path>, gaya punch, judul namaku."
- "Buatkan video tentang <konsep>" → agen bertanya konsepnya, lalu meminta aset
  (`gambar_1`, `png_1`, `video_1`, …) ke satu folder `asset/` sesuai
  PERINTAH_ASSET.md, memeriksa isinya (`asset_brief.py cek`), baru membuat video.
- "GMV 30 detik vertikal dari gameplay ini dan lagu ini, potong tiap bar."
