---
name: toolbox-first
description: Use when a task involves mechanical conversion, CSV/JSON processing, arithmetic, OCR, sprite sheets, simple assets, audio/video editing, repetitive batches, or the user asks for hemat token and alih tugas ke alat.
---

# Toolbox First

AI memilih tujuan; alat lokal mengerjakan operasi mekanis. Ini referensi
pengarah terpasang, bukan jaminan penghematan token atau pengganti kreativitas.

1. Temukan namespace MCP `toolbox` lewat `search` di Code Mode.
2. Cari `toolbox_catalog(query=...)`, lalu `operation=...` untuk parameter.
3. Panggil `toolbox_run(operation, params)` atau `toolbox_batch(tasks)`
   untuk maksimal 8 tugas independen. Batch berantai harus menunggu path hasil.
4. Jawab dengan **status, ringkasan, path artefak, bukti validasi**.
   Baca hanya cuplikan/halaman yang perlu dinilai, bukan seluruh file.

Contoh input batch:
```json
{"tasks":[
  {"operation":"data.profile","params":{"source":"sales.csv","column":"sales"}},
  {"operation":"data.dedupe","params":{"source":"sales.csv"}}
]}
```

| Kebutuhan | Cari katalog |
|---|---|
| CSV/hitungan | `data`, `calc` |
| Dokumen/PDF/OCR | `document`, `pdf`, `ocr` |
| Gambar/desain/aset | `image`, `design`, `sprites`, `mesh`, `texture` |
| Media/animasi | `video`, `audio`, `animation` |

`OK` berarti operasi dan validasi disebut berhasil. `ROUTE` hanya petunjuk
alat lain; `UNAVAILABLE`, `REFUSED`, `ERROR`, `INCOMPLETE` bukan sukses.
AppSec/Bug Hunter tetap dipanggil terpisah; temuan tidak boleh disembunyikan.

Tidak memasang paket, menimpa sumber, mengunggah file pribadi, atau memakai
layanan berbayar. Blender/rigging lanjut belum tersedia. Pertahankan izin
pengguna dan skill domain. Tugas singkat dijalankan langsung, bukan otomatis
meluncurkan subagent. Jika MCP gagal, laporkan atau gunakan CLI terdokumentasi
di `~/.local/share/opencode-toolbox/README.md` melalui izin shell yang berlaku.
