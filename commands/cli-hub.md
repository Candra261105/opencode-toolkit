---
description: Pilih dan gunakan CLI katalog CLI-Anything dengan pemeriksaan backend
---

Permintaan: $ARGUMENTS

Baca `~/.local/share/cli-anything/LOCAL.md`.
Mulai dari `cli-anything-doctor --json`, lalu cari hanya kemampuan yang relevan
dengan `cli-hub search "<kata kunci>" --json` dan `cli-hub info <nama>`.
Periksa asal paket, perintah install, lisensi serta prasyarat backend.
Instal hanya paket yang dibutuhkan dan telah diizinkan, dalam environment
user-local terisolasi. Periksa kode installer sebelum memakai install dari
registry dinamis. Jangan menjalankan perintah remote secara membabi buta.
Gunakan help subcommand dan output JSON terbatas; hindari katalog penuh.
Tidak ada sudo, OAuth/login, upload privat, layanan berbayar, publish atau
deploy tanpa persetujuan. Jangan mengganti MCP yang masih dibutuhkan.

Check that the required local guides and tools exist first. If missing, report prerequisites and stop. Do not install or upload anything without permission.
