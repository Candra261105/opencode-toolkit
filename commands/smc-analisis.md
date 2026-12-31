---
description: Analisis SMC/price action secara causal + rencana validasi backtest forex
---

Gunakan skill `smc-price-action` + `quant-backtest` + `trading-risk`. Jika skill
belum terlihat di katalog (mode hemat), aktifkan dulu lewat tool `demand`:
`action: "activate"`, `profiles: ["trading"]` atau
`["skill/smc-price-action", "skill/quant-backtest", "skill/trading-risk"]`.

Target analisis:
$ARGUMENTS

Aturan wajib:
1. Tanyakan/nyatakan pair, timeframe, sumber data, timezone sesi, dan asumsi spread
   bila belum disebut. Jangan mengarang data.
2. Untuk data OHLC CSV, jalankan
   `python3 ~/.config/opencode/skills/smc-price-action/scripts/smc_features.py`
   (`--out features.csv --events events.json`, `--day-tz` sesuai broker) lalu
   baca fitur/event-nya. Jangan menandai swing/OB/FVG dari ingatan.
3. Sajikan: struktur pasar (trend, BOS/CHoCH terakhir + bar konfirmasi), order
   block aktif, FVG aktif + fill, EQH/EQL, premium/discount, prior-day levels.
4. Rumuskan maksimal satu hipotesis setup: entry next-bar open, SL, TP,
   invalidasi, sesi/waktu. Ingatkan bahwa label historis bisa menipu (swing baru
   terkonfirmasi N bar kemudian; tidak ada bukti "institutional liquidity").
5. Sebelum menyebut layak, minta/rencanakan validasi `quant-backtest`: split
   IS/OOS, biaya spread+komisi+slippage+swap, spread x2, walk-forward, >=100 trade
   atau catatan sampel kecil, uji beberapa pair. Tanpa itu = belum terbukti.
6. Akhiri ringkasan tabel + langkah berikutnya. Bukan nasihat keuangan.
