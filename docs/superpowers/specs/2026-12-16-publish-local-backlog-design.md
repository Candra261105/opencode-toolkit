# Desain: Publikasi backlog lokal 16 Desember 2026

## Tujuan dan izin

Pemilik memerintahkan push: `find-skills` + `/cari-skill`, `amv-gmv-editor`,
backlog lokal yang belum masuk manifest, serta item lokal yang berbeda dari
repo. Instruksi pemilik terbaru mengalahkan rekomendasi menahan item-item itu,
tetapi tidak mengesampingkan lisensi, secret, atau provenance.

## Bukti audit (16 Des 2026)

- 129 skills lokal belum masuk manifest: 52 berlisensi di folder
  (MIT 15, BSD 28, Apache-2.0 9), 77 tanpa file lisensi.
- Satu-satunya folder dengan path absolut `/home/<user>/` adalah
  `amv-gmv-editor`; tidak ada symlink.
- `claude-api` (Apache-2.0) memuat pola kredensial hanya sebagai contoh
  placeholder yang akan gagal secret-scan repo.
- 37 agents dan 12 commands belum masuk manifest; hanya `motion-director`
  yang merujuk repo eksternal (`claude-motion`) tanpa lisensi terverifikasi.
- Skills custom yang berbeda di lokal: `craft-studio` (kode + cache .pyc),
  `create-migration` (SKILL.md), `nothing-design` (references + LICENSE baru).
  `impeccable`/`playwright-*` adalah snapshot Apache terpin yang berbeda
  karena modifikasi lokal di atas upstream.

## Keputusan

- Skills berlisensi di folder disalin utuh sebagai third-party dengan
  LICENSE asli; `find-skills` memakai pin SOURCE.md yang sudah ada.
- Placeholder kredensial `claude-api` direduksi minimal dan dicatat sebagai
  modifikasi publikasi; scan tidak dilemahkan.
- `amv-gmv-editor` diterbitkan sebagai custom MIT atas deklarasi pemilik,
  path absolut digeneralisasi ke `~/amv-toolkit`, backend eksternal dinyatakan
  tidak disertakan.
- 76 skills tanpa lisensi + `motion-director` dicatat held di manifest,
  tidak disalin.
- Agents/commands backlog tanpa kredit upstream diterbitkan sebagai custom
  MIT deklarasi pemilik (preseden audit H4).
- `craft-studio` dan `nothing-design` lokal disinkronkan (tanpa .pyc);
  `create-migration` pertahankan versi terbit yang sudah diperbaiki;
  snapshot terpin Apache tidak ditimpa modifikasi lokal.
- Hardening permission yang diterbitkan (`grep` secret denials,
  `execute=ask`, `subagent:true`, default-deny reviewer) dipertahankan;
  konten lokal agent/command yang sama isinya selain frontmatter itu.
- Push non-force; `v1.0.0` tidak berubah; automation `v1.0.1` diselaraskan
  ke SHA final dengan due tetap 21 Des 2026 11.17.31,754 WIB.
