# Merawat profil GitHub berkelanjutan

Profil final pertama kali diterbitkan 12 Desember 2026 (lebih awal dari
roadmap H6). Halaman ini adalah panduan agar profil terus diperbarui
tanpa mengulang pekerjaan awal.

## Sumber kebenaran

- **Tampilan profil** hidup di repo khusus
  [`Candra261105/Candra261105`](https://github.com/Candra261105/Candra261105)
  (`README.md` repo itu). Draf terpelihara ada di
  `profile/README.profile.md` repo toolkit ini — ubah di sana, lalu salin
  ke repo profil, atau ubah langsung di repo profil dan salin balik.
  Dua salinan tidak boleh divergen.
- **Bio** adalah satu bidang di profil akun (bukan di README).
- **Katalog proyek & toolkit** ada di repo `opencode-toolkit`
  (`manifest.yaml`, `docs/roadmap-7-days.md`).

## Memperbarui README profil

1. Edit `profile/README.profile.md` di toolkit (atau langsung `README.md`
   di repo `Candra261105/Candra261105`).
2. Tambahkan proyek baru ke tabel “Proyek unggulan” hanya bila repo-nya
   sudah publik dan relevan; jaga tabel tetap ≤6 baris.
3. Push ke repo profil:

   ```bash
   gh repo clone Candra261105/Candra261105 /tmp/opencode/gh-profile
   cp profile/README.profile.md /tmp/opencode/gh-profile/README.md
   cd /tmp/opencode/gh-profile && git add README.md
   git commit -m "docs: update profile" && git push
   ```

## Memperbarui bio

Membutuhkan token dengan scope `user` (login `gh` awal hanya membawa
scope `repo, workflow, gist, read:org`):

```bash
gh auth refresh -h github.com -s user   # sekali saja, lewat browser
gh api -X PATCH user -f bio='TEKS BIO BARU (maks 160 karakter)'
gh api user --jq .bio
```

Tanpa refresh, alternatifnya mengubah bio manual di
<https://github.com/settings/profile>.

Bio tidak boleh memuat data pribadi yang belum disetujui pemilik
(nama asli, kota, email, website pribadi tidak diubah tanpa keputusan
pemilik).

## Deskripsi & topics repo

Deskripsi dibuat akurat dari README/kode repo itu sendiri — jangan
mengarang fitur. Pola perintah:

```bash
gh api -X PATCH repos/Candra261105/<repo> -f description='Satu baris akurat'
printf '%s' '{"names":["topic-1","topic-2"]}' \
  | gh api repos/Candra261105/<repo>/topics \
      -H "Accept: application/vnd.github+json" -X PUT --input -
```

## Pinned repositories (maksimal 6)

Aturan tetap: hanya repo milik `Candra261105`, yang terkuat dan terbit.
Repo orang lain tidak pernah di-pin. Pin hanya yang sudah publik.

GraphQL publik GitHub **tidak** menyediakan mutation pin/unpin
(terverifikasi via introspection schema 12 Des 2026 — hanya ada
`pinIssue`/`unpinIssue` untuk Issues). Pin hanya berubah lewat web UI:

1. Buka <https://github.com/Candra261105>, klik **Customize your pins**.
2. Pilih maks. 6 repo milik sendiri yang diinginkan; kosongkan repo
   yang tidak diinginkan.
3. Verifikasi dengan query GraphQL `pinnedItems` pada user:

   ```bash
   gh api graphql -f query='{user(login:"Candra261105"){pinnedItems(first:10){nodes{... on Repository{nameWithOwner}}}}}'
   ```

Pin saat ini: opencode-toolkit, KopiVision_ID, EcoFeedPlanner,
RacikQuest, cortex-pst, mbkm-proyek.

## Kapan memperbarui

- Proyek baru selesai → deskripsi/topics repo → kandidat pinned →
  baris baru di tabel profil.
- Toolkit menambah batch (H2–H5, rilis) → sesuaikan paragraf toolkit
  di profil (jumlah skills/agents/MCP).
- Setiap perubahan profil dicatat satu commit kecil yang jelas
  (`docs: update profile — <alasan>`), bukan edit massal tanpa jejak.
