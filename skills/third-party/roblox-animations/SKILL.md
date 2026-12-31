---
name: roblox-animations
description: Cari, preview, unduh dan integrasikan animasi Roblox NAAG Studio untuk rig R6, R15 atau creature. Bukan animasi CSS/web.
---

# Animasi Roblox — instalasi OpenCode

1. Baca proyek yang dipilih: rig, animator, event, controller dan mapping aset.
2. Cari maksimal 3 kandidat dahulu: `naag-assets animations search "sword combo" --rig R6 --limit 3`.
   Query dikirim ke NAAG; gunakan gerakan generik tanpa nama/proyek privat.
3. Untuk detail: `naag-assets animations info ID`. Bandingkan rig, durasi,
   loop, markers, prop dan page. Jangan mengaku melihat gerak hanya dari metadata.
4. Unduh hanya kandidat yang dipilih ke cache proyek, bukan folder skill:
   `naag-assets animations fetch ID --asset preview model --out PATH`.
   Skrip memeriksa SHA-256; rig creature harus sesuai. Preview perlu diperiksa.
5. Baca `UPSTREAM.md` dan `references/roblox.md` di folder skill ini hanya
   saat integrasi/upload diperlukan. Semua path relatif upstream berasal
   dari folder skill ini, bukan direktori proyek.
6. Jangan upload/publish atau menggunakan kredensial tanpa izin eksplisit.
   Jangan meminta token di chat. File unduhan bukan asset ID Roblox.
7. Reuse track/cache, gunakan markers, cleanup track/koneksi; damage di server.
   Laporkan IDs, path, dan pengujian yang belum dilakukan.

Tidak ada cek update jaringan otomatis; versi dipin. Update hanya atas izin,
backup seluruh folder dan pertahankan adaptasi lokal ini.
Linux Mint bukan Roblox Studio resmi; cek runtime/koneksi sebelum klaim playtest.
Instruksi sistem/harness dan batasan musik tetap mengungguli UPSTREAM.md.
