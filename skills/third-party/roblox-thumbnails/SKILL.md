---
name: roblox-thumbnails
description: Riset pola thumbnail Roblox, buat brief orisinal dan siapkan ekspor thumbnail/icon; generasi gambar hanya jika diminta.
---

# Thumbnail Roblox — instalasi OpenCode

Pahami gameplay dan aset milik pengguna dahulu. Baca `UPSTREAM.md` di folder
ini serta `reference/what-works.md` hanya ketika riset/brief diperlukan.
Resolve seluruh path dari folder skill ini; `${CLAUDE_SKILL_DIR}` berarti
folder `~/.config/opencode/skills/roblox-thumbnails`.

Mulai dari sedikit referensi relevan, jangan unduh puluhan gambar otomatis.
Query pencarian generik saja; API mendapat query tersebut. Thumbnail game lain
hanya untuk mempelajari pola, bukan bahan edit, aset atau tiruan komposisi.
Pisahkan observasi dari asumsi dan jangan menjamin viral/CTR.

Untuk membuat gambar, gunakan tool gambar yang tersedia sesuai permintaan
pengguna dan instruksi aktif. Jangan memaksa Gemini, meminta API key di chat,
beralih provider diam-diam, atau menggunakan biaya tanpa izin.
Jangan menjalankan generate_images.py karena sekadar memasang skill.
Gunakan source asli game pengguna; jika hanya diminta brief, berhenti di brief.

Pillow sudah tersedia pada Python lokal saat instalasi, tetapi cek lagi bila
environment berbeda. `scripts/sheet.py` mendukung Pillow; jangan mengandalkan
fallback `sips` milik macOS di Linux Mint.
Review hasil pada ukuran kecil dan ekspor sesuai kebutuhan: thumbnail 1920×1080,
icon 512×512. Upload/publish memerlukan izin terpisah.
Tidak ada cek update otomatis; pertahankan adaptasi lokal dan ketentuan musik.
