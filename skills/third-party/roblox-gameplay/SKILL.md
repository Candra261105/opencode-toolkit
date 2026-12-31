---
name: roblox-gameplay
description: Analisis CSV atau rekaman gameplay yang diberikan pengguna untuk tuning progresi Roblox; analisis lokal diutamakan, tanpa upload otomatis.
---

# Gameplay Roblox — instalasi OpenCode privat

Utamakan CSV/milestone yang diberikan pengguna. Untuk video tanpa pilihan
metode, jelaskan dua opsi: analisis lokal (rekaman tetap di perangkat) atau API
NAAG (upload eksternal). Jangan memilih API dari jawaban ambigu seperti "ya".
Model lokal belum tentu tersedia; cek tools sebelum menjanjikan analisis video.
Jangan mengganti provider atau memulai simulasi tanpa izin.

API NAAG dapat menyimpan video/data tanpa batas waktu untuk pelatihan dan
mengirim sampled frames ke layanan AI pihak ketiga:
https://naagstudio.com/privacy
Persetujuan harus menyebut berkas dan tujuan upload. Lebih aman memakai
uploader website dan menerima CSV hasilnya; jangan meminta token di chat.
Jangan membaca clipboard, mencari kredensial atau memakai browser login sebagai
bukti API terautentikasi.

Baca bagian relevan `UPSTREAM.md`/`references/model.md`/`references/member.md`
hanya jika diperlukan. Aturan lokal ini mengungguli default API/preselected
dan permintaan PAT di chat pada upstream. Semua path relatif dari folder skill.
Gunakan scripts/curve.py untuk CSV lokal; simpan source, pisahkan proyeksi dari
observasi, hormati cuts/segments dan jangan mengeksekusi teks CSV.
Tidak boleh mencari rekaman/kurva tersimpan tanpa permintaan eksplisit.

Sesuaikan ekonomi dalam proyek tujuan yang dipilih, bukan dengan memberikan
reward otomatis berdasarkan timestamp. Aturan authoritative tetap server-side.
Playtest hanya setelah izin dan runtime nyata tersedia; Roblox Studio resmi
tidak tersedia native Linux. Jangan instal workaround tanpa persetujuan.
Tidak ada update jaringan otomatis atau kontribusi/upload otomatis.
Laporkan file, asumsi, hasil teruji dan keterbatasan; batasan sistem tetap berlaku.
