# Workflow kualitas: Toolbox, Bug Hunter, dan Secure Build

Paket ini berisi instruksi OpenCode untuk memakai tiga workflow kualitas yang
sudah ada di mesin pemilik. Isinya dokumen statis: skill, agent, dan command.
Backend yang dipanggil instruksi tersebut **tidak disertakan** dalam paket ini.

| Bundle | Skill | Agent | Command | Prasyarat runtime |
|---|---|---|---|---|
| Toolbox | `toolbox-first` | `tool-operator` | `/alat`, `/olah-batch`, `/hemat-token` | Toolbox MCP namespace `toolbox` pada instalasi lokal Anda |
| Bug Hunter | `bug-hunter` | `bug-hunter`, `bug-fixer` | `/buru-bug`, `/perbaiki-bug`, `/verifikasi-bug` | Bug Hunter MCP/CLI lokal |
| Secure Build | `secure-build` | `secure-build-review` | `/cek-keamanan`, `/cek-rilis` | AppSec MCP/CLI lokal |

## Prasyarat yang tidak disertakan

- **Toolbox MCP** dan CLI lokalnya. Skill `toolbox-first` hanya mengajarkan
  discovery serta pemanggilan namespace `toolbox`; memasang skill tidak
  memasang server, operasi, atau backend-nya.
- **Bug Hunter MCP/CLI lokal**, termasuk scanner statis yang dirujuk skill dan
  command terkait. Tools seperti `bughunter_scan`, `bughunter_check_files`,
  dan `bughunter_status` harus tersedia dari instalasi terpisah.
- **AppSec MCP/CLI lokal**, termasuk guard Semgrep/Gitleaks/OSV offline yang
  dirujuk skill. Tools seperti `appsec_check`, `appsec_quick_check`,
  `appsec_release_check`, dan `appsec_status` harus tersedia dari instalasi
  terpisah.
- **Superpowers skills** yang dirujuk instruksi yang diterbitkan, terutama
  `systematic-debugging`, `test-driven-development`,
  `verification-before-completion`, dan `reviewing-security`. Skill tersebut
  tidak disalin ke repo ini; pasang dari sumber Superpowers Anda bila perlu.

Memasang file instruksi juga tidak otomatis mengubah konfigurasi MCP, plugin,
provider, atau permission OpenCode Anda. Ikuti kontrak pemasangan di
[`INSTALL.md`](../INSTALL.md) dan
[`AGENTS.md`](../AGENTS.md) per kategori.

## Cara memakai dengan aman

1. Pasang bundle secara bersamaan: skill, agent yang relevan, dan command-nya.
   Jangan mengaktifkan command sebelum prasyarat runtime dan permission agent
   diperiksa di konfigurasi lokal Anda.
2. Baca frontmatter permission agent dan sesuaikan dengan versi OpenCode serta
   kebijakan persetujuan mesin Anda. Permission yang diterbitkan adalah
   deklarasi konfigurasi; test repo mengevaluasi teks aturan tersebut, tetapi
   **bukan bukti** penegakan runtime, isolasi sandbox, atau kepatuhan model.
   Khusus `tool-operator`, `execute` pada frontmatter yang diterbitkan
   tidak dapat dibatasi per namespace dan dipasang sebagai `ask`; hanya
   aktifkan agent ini untuk parent/input tepercaya, atau set `execute`
   menjadi `deny` bila Toolbox terpasang langsung sebagai tool tanpa
   Code Mode.
3. Sebelum menjalankan workflow, periksa status backend bila alat tersedia,
   misalnya `toolbox_status`, `bughunter_bughunter_status`, atau
   `appsec_appsec_status`. Bila backend hilang, gagal, atau cakupannya tidak
   mencukupi, berhenti pada workflow itu dan **jangan melanjutkan** dengan
   mengarang hasil, memasang alat tanpa izin terpisah, atau memintas izin
   lewat shell/MCP lain.
4. Command baca-saja tetap baca-saja. `/perbaiki-bug` hanya untuk perbaikan
   lokal kecil dengan tes regresi; deploy, perubahan produksi/database nyata,
   instalasi dependensi, migrasi, refactor besar, dan push tetap memerlukan
   persetujuan terpisah.
5. Temuan statis adalah petunjuk, bukan vonis. Untuk bug, buktikan expected vs
   actual dengan reproduksi/tes. Untuk keamanan, telusuri jalur
   input→sink→dampak dan bukti hak akses per objek. Status scan hanya berlaku
   untuk cek dan cakupan yang disebut alat.
6. Jangan mencetak, meng-commit, atau mengirim secret, log mentah, payload
   pelanggan, atau nilai kredensial. Persetujuan membaca direktori eksternal
   dan menjalankan shell tetap keputusan terpisah di sesi Anda.

## Batas hasil

- Toolbox: status `ROUTE`, `UNAVAILABLE`, `ERROR`, atau `INCOMPLETE` bukan
  sukses. Hasil harus berupa artefak baru dan validasi yang disebut alat.
- Bug Hunter: `CLEAR` hanya berarti tidak ada temuan pada cek statis yang
  disebut; `FINDINGS` adalah petunjuk; `INCOMPLETE` berarti ada gap. Urutan
  RED→GREEN dan suite proyek tetap bukti perbaikannya.
- Secure Build/AppSec: `PASS` hanya untuk cek otomatis yang disebut; `BLOCK`
  dan `INCOMPLETE` tidak boleh dilunakkan. Bahasa atau lockfile tanpa aturan/
  basis advisori tetap belum diperiksa.
- Repo ini tidak menyertakan skrip runtime untuk tiga skill workflow ini.
  Contoh CLI di dalam skill adalah instruksi operator, bukan sesuatu yang
  dijalankan installer toolkit.

## Lisensi

Dokumen instruksi bundle ini adalah konten lokal pemilik di bawah MIT repo.
Backend Toolbox, Bug Hunter, AppSec, dan Superpowers yang dirujuk tetap
mengikuti syarat proyeknya masing-masing dan tidak ikut dilisensikan ulang di
sini. Lihat [`attribution.md`](attribution.md).
