# Roadmap 7 hari — publikasi bertahap (12–18 Des 2026)

Satu batch per hari via automation. Setiap batch wajib lulus
`scripts/check-secrets.sh` + `scripts/validate.sh` sebelum push;
bila gagal, batch berhenti dan dilaporkan.

- [x] **H1 (12 Des)** Scaffold repo, `manifest.yaml`, kontrak installer
  (`AGENTS.md`), scripts validasi, audit origin, draf profil.
- [ ] **H2 (13 Des)** `skills/custom/` — 10 skills karya pemilik.
- [ ] **H3 (14 Des)** `skills/third-party/` batch A (9) + dokumentasi
  link-only Vercel (6) di attribution.
- [ ] **H4 (15 Des)** `skills/third-party/` batch B (9) + `agents/` (12)
  + `commands/` (6).
- [ ] **H5 (16 Des)** `mcp/opencode.mcp.example.json` (18 MCP disanitasi)
  + `plugins/README.md` (7 plugin).
- [x] **H6 Profil final — dipercepat ke 12 Des** (atas permintaan
  pemilik; dapat diperbarui berkelanjutan, lihat
  `docs/profile-maintenance.md`): repo `Candra261105/Candra261105`
  terbit, deskripsi + topics 7 repo lama terpasang. Tersisa manual:
  bio (butuh scope `user` pada token `gh`: `gh auth refresh -h
  github.com -s user`, lalu bio diterapkan) dan pinned (GraphQL publik
  tidak menyediakan mutasi pin — lewat UI web profil).
- [ ] **H7 (18 Des)** Validasi akhir, showcase README, tag `v1.0.0`.

## Jadwal automation (dibuat 12 Des 2026, 09:00 Asia/Jakarta)

- H2 13 Des — `aut_26913eb2f001etqP4RoMklS2If`
- H3 14 Des — `aut_26913eb3f001NxzoAYXCNX6N9U`
- H4 15 Des — `aut_26913eb47001tr2mY2pXh2ijB8`
- H5 16 Des — `aut_26913eb4e001AWV8VC2Llab8xy`
- H6 17 Des — `aut_26913eb56001q4f2lNGSo37k3v` **dibatalkan 12 Des**
  karena profil final dipercepat selesai hari ini (sisa bio/pinned
  manual mengikuti `docs/profile-maintenance.md`).
- H7 18 Des — `aut_26913eb5d001Uaki1OpSWRvF9l`

## Audit origin (12 Des 2026, bukti hash SHA-256 vs clone upstream lokal)

- `custom` (10, dideklarasikan pemilik): clean-code, craft-studio,
  create-migration, impeccable, media-toolkit, nothing-design,
  playwright-cli, playwright-trace, threejs-3d, web-search.
- `third-party` copy (18): 17 exact-match ke osmontero/opencode-skills
  (MIT) + humanize-writing exact-match ke jpeggdev/humanize-writing (MIT).
- `link-only` (6): exact-match ke vercel-labs/agent-skills yang tanpa
  LICENSE — hanya tautan + metadata, isi skill tidak disalin.
- `held` (1): frontend-design — file LICENSE lokal hanya berisi
  `404: Not Found`, sumber upstream tidak terkonfirmasi; dikecualikan
  sampai bukti valid ada.
- Agents (12) & commands (6): diklaim pemilik sebagai karya sendiri
  (custom) per keputusan 12 Des 2026.

## Rulings

- R1: `frontend-design` ditahan — LICENSE lokal rusak (“404: Not Found”)
  dan tanpa sumber terkonfirmasi. Biaya bila salah: satu skill populer
  absen dari repo sampai verifikasi berikut.
- R2: Link-only Vercel diperluas ke 6 skill (termasuk
  web-design-guidelines & writing-guidelines) — upstream sama, sama-sama
  tanpa lisensi. Biaya bila salah: dua skill kurang yang ikut disalin.
- R3: Task H2–H7 tidak dikerjakan sekaligus hari ini; dijadwalkan
  automation harian sesuai permintaan ritme 7 hari. Biaya bila salah:
  selesai lebih lambat, sesuai desain yang disetujui.
