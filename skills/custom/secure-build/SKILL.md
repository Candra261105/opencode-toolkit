---
name: secure-build
description: Use when building or modifying web applications, APIs, services, software with database access, authentication or authorization logic, file uploads, outbound requests, background jobs, or any code handling untrusted input, even when the user does not mention security.
---

# Secure Build

## Overview

Keamanan dibangun saat menulis kode, bukan ditempel di akhir. Prinsip inti:
ikuti alur data dari sumber tak tepercaya ke operasi berisiko (sink), dan
buktikan hak akses per objek. Hasil pemindai hanya untuk aturan yang dicakup —
bahasa/cek yang belum tercakup selalu dinyatakan **belum diperiksa**, tidak
pernah dianggap lulus. Tidak ada klaim "bebas celah".

Untuk review temuan, gunakan juga skill `reviewing-security`.

## Sebelum menulis kode

1. Petakan permukaan serangan: rute/event/CLI, siapa yang mencapai (anon,
   user login, admin, internal), privilege prosesnya, dan objek data apa yang
   disentuh (baris DB milik siapa?).
2. Untuk tiap nilai input, tuliskan jalurnya sampai sink: kueri SQL, perintah
   shell, path file, URL keluar, HTML, deserialisasi, redirect, regex.
3. Putuskan kebijakan default-deny: rute/objek baru tanpa kebijakan eksplisit
   tidak boleh dapat diakses. ID dari body request tidak pernah dipercaya
   sebagai identitas/role/tenant.

## Pola aman per sink

| Sink | Pola wajib |
|---|---|
| SQL/kriteria dinamis | Parameter terikat untuk nilai; identifier (kolom/order/limit) hanya dari allowlist. Scoping tenant/user di dalam kueri (`WHERE tenant_id = ?`), bukan filter sesudah ambil. |
| Hak akses | Setiap handler ber-ID memeriksa kepemilikan objek itu; cek di lapisan data agar tak terlewati. Password hash argon2id/bcrypt/scrypt; sesi rotate saat naik privilege; logout invalidasi server-side. |
| Shell/proses | Tanpa shell interpreter: argv array, program tetap. Tidak pernah `shell=True`, `sh -c`, atau gabungan string input. |
| Path file | Join + normalisasi, tolak `..`, pastikan hasil masih di bawah root; tolak symlink yang keluar root. |
| URL keluar (SSRF) | Allowlist host; blokir range privat/metadata; periksa ulang sesudah redirect. |
| HTML/template | Autoescape aktif; hindari innerHTML/dangerouslySetInnerHTML; sanitasi HTML dengan pustaka nyata bila perlu. |
| Upload/arsip | Batasi ukuran & jumlah; whitelisting tipe; ekstrak dengan validasi path per entri (anti zip-slip), batasi total byte. |
| Deserialisasi | Skema tetap bertipe konkret, batasi ukuran/kedalaman. Jangan unpickle/unserialize input luar. |
| Redirect | Hanya path same-origin atau allowlist. |
| JWT/token | Algoritma dipin, tolak `none`/confusion, cek exp/aud/iss; bandingkan signature constant-time; random dari CSPRNG. Cookie `HttpOnly; Secure; SameSite` disengaja. |
| TLS | Verifikasi sertifikat tidak pernah dimatikan (`rejectUnauthorized:false`, `InsecureSkipVerify`, `verify=False` dilarang di kode produksi). |
| CORS/cache | Tanpa `*` + credentials; allowlist origin eksplisit. Respons ter-autentikasi tidak cacheable bersama. |
| Secret & log | Secret hanya dari environment/secret manager, tidak pernah di kode/log/error/URL/bundle klien. Error ke klien generik; log tanpa token/PII berlebih. |
| Dependensi | Lockfile dikomit dan dihormati build; periksa advisory sebelum menambah dependensi baru; waspadai typosquat & postinstall script. |
| DB privilege | Hindari GRANT ALL; role aplikasi hanya hak yang dibutuhkan; jangan `GRANT ... TO PUBLIC` untuk data sensitif. Migrasi tetap revertible. |

## Bukti hak akses (wajib untuk fitur multi-user)

Parameter SQL saja **tidak** membuktikan kepemilikan. Untuk tiap operasi atas
objek ber-ID (baca/ubah/hapus/ekspor/unduh), sediakan tes integrasi database
dummy dengan matriks minimal:

- pemilik → berhasil atas objeknya sendiri;
- akun lain → ditolak, tanpa data objek yang bocor;
- tanpa sesi → ditolak;
- role/tenant berbeda → ditolak lintas tenant.

Tes harus gagal bila predicate kepemilikan dihapus (bukti tes benar-benar
menguji kontrol itu, bukan hanya status 200).

## Bahasa dan pemindai lokal

Dari root proyek jalankan (peralatan terpasang user-local, offline):

```bash
python3 -Es ~/.local/share/opencode-appsec/guard.py quick --file <file.terubah>...
python3 -Es ~/.local/share/opencode-appsec/guard.py check
python3 -Es ~/.local/share/opencode-appsec/guard.py release
```

Aturan semantik paket ini teruji untuk: Python, JavaScript/TypeScript, Go,
Java, PHP, Ruby, C/C++, C#, Rust, SQL (GRANT ke PUBLIC). Gitleaks memeriksa
pola rahasia semua teks. OSV-Scanner offline memeriksa lockfile npm/PyPI/Go
yang basis datanya tersedia. Bahasa lain (mis. MQL5, Swift, Kotlin) **belum
diperiksa khusus** — review manual + tes native tetap wajib, dan `/cek-rilis`
akan `INCOMPLETE`. Plugin `appsec-local` memperingatkan sesudah edit; gerbang
keras adalah exit code `/cek-rilis` (0 lulus cek otomatis, 1 BLOCK,
2 INCOMPLETE).

## Laporkan dengan jujur

Format hasil akhir:

```
Status: PASS|BLOCK|INCOMPLETE|WARN (hanya untuk cek yang disebut)
Cakupan: <bahasa/file/jumlah> diperiksa; <hal> belum diperiksa
Temuan: <file:line, aturan, dampak jalur data, perbaikan> per temuan terkonfirmasi
Bukti: <perintah persis + hasil tes hak akses>
```

Jangan naikkan severity tanpa jalur input→sink→dampak. Pemindai adalah
petunjuk; konfirmasi keterjangkauan di kode nyata sebelum melapor.
