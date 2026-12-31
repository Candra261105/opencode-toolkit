---
description: Replica brand — nama, palet, voice, dan sapu bersih sisa brand aplikasi asli
---

Muat skill `replica-brand` (pakai tool skill), lalu jalankan tahap branding untuk: $ARGUMENTS

- Baca `replica/fixes.md`, `replica/features.csv`, `replica/design/tokens.json`; tulis `replica/brand.md` dan `replica/brand.json` (avoid/domains/colors) serta update token/teks ke palet baru.
- Jalankan `python3 ~/.config/opencode/skills/replica-brand/sweep.py . --config replica/brand.json` sampai bersih.
- Daftar cek merek/domain adalah hal yang harus dijalankan user, bukan jaminan legal. Ringkas hasil dan langkah berikutnya (`/replica-launch`).
