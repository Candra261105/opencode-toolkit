# motion-tools-local

Plugin lokal OpenCode tanpa dependensi (Node.js stdlib + `ffmpeg`/`ffprobe` sistem).
Plugin ini **hanya menambah dua tool baca/QA lokal**; tidak memasang paket, tidak
mengubah model, tidak mengunggah file, dan tidak menyentuh izin atau kredensial.

## Tools

- `motion_preflight` — cek baca-saja kesiapan stack motion: ffmpeg/ffprobe, Node,
  npm, python3, git, uv; venv `~/.local/share/opencode-motion/venv` beserta paket
  NumPy/OpenCV/Skia/HarfBuzz; skrip inti Cinetic; jumlah skill OpenMotion; sisa
  disk dan RAM tersedia. Tidak pernah menjalankan instalasi.
- `video_qa` — QA teknis file video lokal: metadata ffprobe (codec, resolusi, fps,
  frame count, pixel format, tag warna), stream audio, loudness EBU R128 opsional,
  cek resolusi yang diharapkan, dan contact sheet opsional ke `/tmp/opencode`.
  `path` wajib absolut. Bila `sheet: true`, file JPG baru dibuat di `/tmp/opencode`
  dan path-nya dikembalikan; file input tidak pernah ditimpa.

## Pemasangan

Setelah izin dan backup, daftarkan direktori plugin ini di array `plugins` OpenCode:

```jsonc
{
  "package": "~/.local/share/opencode-motion-tools",
  "options": {}
}
```

Gunakan path absolut hasil clone Anda (placeholder `~` tidak diperluas oleh
OpenCode). Jangan menyalin cache npm. Muat ulang sesi/aplikasi agar tool terbaca.

Tes tanpa dependensi:

```sh
node --test tests/plugin.test.mjs
```

## Batasan

- Bukan penilai kualitas estetika; hanya pemeriksaan teknis. Keputusan visual
  tetap butuh menonton hasil dan membaca contact sheet/frame.
- `accurate` dan `loudness` men-decode seluruh video sehingga lebih lambat dan
  memakai CPU/RAM sesuai panjang video.
- Tidak membaca konfigurasi privat atau kredensial MCP.
