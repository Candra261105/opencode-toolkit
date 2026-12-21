# Demand loader

Plugin OpenCode V2 tanpa dependensi tambahan. MCP tambahan mulai nonaktif;
perintah yang membutuhkan fitur membukanya melalui profil kecil atau katalog
komponen yang sudah terpasang. Tidak ada model/layanan baru dan tidak ada
pemasangan paket oleh plugin.
Command MCP existing seperti `npx`/`uvx` tetap dapat mengunduh dependensi
sesuai konfigurasi Anda; pin versi/cache jika membutuhkan operasi offline.

## Cara kerja

- Prompt tugas memilih profil sederhana: coding, debug, web, browser, data,
  dokumen, PDF, audio, riset, keuangan, trading (backtest/forex/SMC tanpa MCP),
  motion (Cinetic/OpenMotion/web video tanpa MCP default), dan lainnya.
- Bila klasifikasi tidak cocok, AI dapat mencari metadata melalui `demand`
  dengan `action: "catalog", query: "GSAP"` lalu memilih `skill/gsap-core`.
  Hasil dibatasi 20 item, tanpa isi skill atau konfigurasi privat.
- ID individual: `skill/<id>`, `agent/<id>`, `mcp/<nama>`. Hanya komponen
  yang sudah terdaftar dapat dipilih; tidak menerima command, URL atau path baru.
- Skill tetap terdaftar, tetapi deskripsi yang tidak dipilih tidak diiklankan.
  Agent tambahan disembunyikan sampai dibutuhkan. Ini bukan izin keamanan.
- Pilihan sesi digabung per lokasi. Melepas satu sesi tidak memutus sesi lain.
  Sesi busy/retry tidak kedaluwarsa. Sesi idle dilepas setelah 120 detik
  ditambah paling lama 30 detik interval pemeriksaan.
- Child yang mulai tanpa prompt normal mewarisi pilihan aktif secara konservatif.
  Riwayat percakapan tidak dihapus atau ditulis ulang.
- Tool lokal untuk pemulihan dan izin inti tetap tersedia; bukan semua tool
  bawaan dimatikan. Tool opsional dibatasi pada request saat ini.

## Kontrol manual

```text
/hemat status
/hemat aktif coding
/hemat aktif skill/gsap-core
/hemat aktif agent/code-reviewer
/hemat aktif mcp/sculta
/hemat tahan exchange
/hemat lepas
/hemat semua
```

`semua` berarti semua **profil standar**, bukan mengubah konfigurasi plugin.
`tahan` menjaga stream/job server yang masih hidup setelah giliran AI selesai;
lepaskan secara manual ketika job selesai. Pengatur tidak dapat mendeteksi
setiap jenis job internal MCP secara otomatis.

Command ini tidak memanggil model. Status ditaruh pada entri konteks
`demand-status`, bukan dibuat sebagai balasan AI baru. Untuk balasan chat,
tanyakan “status fitur” agar AI membaca hasil alat `demand`.
Pelepasan saat sesi sedang bekerja ditunda sampai idle.
Pilihan manual tetap berlaku pada perintah lanjutan yang tidak cocok dengan
classifier, sampai dilepas atau kedaluwarsa saat idle.

## Konfigurasi

Ikuti kontrak izin per kategori dan backup di `../../AGENTS.md`.
Jangan mengganti seluruh config, kredensial, model atau aturan izin.
Contoh minimal berikut mengelola **MCP yang sudah Anda konfigurasi**:

```jsonc
{
  "plugins": [
    {
      "package": "./plugins/demand-loader",
      "options": {
        "managedMcp": ["context7"],
        "idleMs": 120000
      }
    }
  ],
  "mcp": {
    "servers": {
      "context7": {
        "type": "remote",
        "url": "https://mcp.context7.com/mcp",
        "disabled": true
      }
    }
  }
}
```

Pertahankan semua field server existing saat mengatur `disabled: true`.
Server di luar `managedMcp` tidak dikelola plugin. Server yang sudah ditarik/
rusak (`tradingview`, `video-analyzer`) tidak dibuka oleh pengatur ini.
`openmotion` adalah MCP remote yang sengaja dibiarkan `disabled: true` sampai
pengguna menyetujui login/OAuth; profil `motion` tidak membukanya otomatis.
Bob adalah skill; pengatur tidak memasang atau menyediakan engine Bob.

Filter katalog baru diikat sesudah sumber konfigurasi tersedia, sebelum
request/command berikutnya. Ini diperlukan karena sumber user dimuat setelah
setup plugin pada versi yang diuji. Katalog UI sebelum request pertama dapat
masih memperlihatkan definisi yang terdaftar; agent tersebut belum bekerja.

Jika mematikan Superpowers untuk menghilangkan bootstrap selalu-aktif,
skill prosesnya dapat tetap tersedia melalui `skills: ["<direktori skills
Superpowers yang sudah terpasang>"]`. Jangan mengunduh cache/source baru
otomatis. Tanpa sumber tersebut, skill proses yang hilang bukan “terpasang”.

## Batas plugin lain dan keamanan

**Tidak ada bongkar-muat otomatis plugin lain per sesi.** API yang terdokumentasi
mengatur plugin lewat konfigurasi global/lokasi, bukan lease per sesi.
Pada pemasangan pemilik, tujuh plugin opsional dinonaktifkan dengan selector
`-<id>`; autentikasi, discovery model, AppSec, Bug Hunter dan inti tetap aktif.
Pemasangan Anda perlu memilih pengecualian sendiri agar provider tidak putus.
Plugin opsional tersebut hanya pulih lewat perubahan konfigurasi, bukan
`demand` atau `/hemat semua`.

Aktivasi otomatis maupun manual memeriksa izin `demand.activate`; penggunaan alat sesudahnya
tetap diperiksa OpenCode. Profil bukan sandbox, bukan pemisahan izin antar-sesi,
dan bukan pengganti kebijakan. Katalog skill/agent dan koneksi MCP memakai
union lokasi, bukan isolasi sesi yang ketat. Klasifikasi kata kunci tidak
sempurna: pertanyaan/negasi sederhana dibiarkan ringan; gunakan katalog untuk
kasus yang lebih rumit.

Kegagalan rekonsiliasi satu event tidak menghentikan event berikutnya;
rekonsiliasi dicoba lagi pada interval berikutnya. Stream status yang putus
dicoba sambung ulang setelah satu detik. Lease dengan status busy yang tidak
pasti dipertahankan demi keselamatan; perintah `lepas` juga memeriksa timestamp
sesi, bukan menganggap sesi sudah idle hanya karena belum mulai memanggil model.

Jangan reload/mengganti kode pengatur ketika tugas MCP masih berjalan.
Reload menghapus lease in-memory; menyembunyikan katalog juga tidak menghapus
instruksi yang sudah masuk ke riwayat sesi lama.

## Tes dan pengukuran

```sh
node --test plugins/demand-loader/tests/*.test.mjs
python3 -B -m unittest discover -s plugins/demand-loader/tests -p 'test_*.py'
python3 -B plugins/demand-loader/measure.py
```

Pada Linux Mint pemilik: tiga snapshot sebelum pemasangan masing-masing
**19 proses MCP, 720,46 MiB PSS**; tiga snapshot idle sesudahnya
**0 proses MCP yang cocok, 0 MiB PSS**. Proses inti OpenCode tidak dihitung.
Ini snapshot berpasangan, bukan angka penghematan tetap untuk komputer lain.
Skrip hanya mengenali marker MCP yang tercantum beserta descendants; melaporkan
PSS yang tidak dapat dibaca. Tidak mencetak command line, token, atau PID.

Uji native dua sesi: Sculta connected → sesi kedua connected → pelepasan sesi
pertama tetap connected → pelepasan terakhir disabled; tanpa token model.
Katalog cold terverifikasi: 186 skill masih terdaftar, 0 diiklankan;
62 agent terdaftar, 4 terlihat pada lingkungan yang diuji.

Untuk rollback, bandingkan config sekarang dengan backup privat Anda lalu
pulihkan hanya field yang diubah. Jangan menimpa perubahan yang dibuat sesudah
pemasangan. File definisi skill dan agent tidak perlu dipulihkan karena tidak
diubah oleh pengatur.

MIT; lihat LICENSE di folder ini.
