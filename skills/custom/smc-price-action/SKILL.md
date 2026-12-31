---
name: smc-price-action
description: "Causal Smart Money Concepts / price-action analysis for forex and other OHLC markets: market structure BOS/CHoCH, order blocks, fair value gaps, EQH/EQL liquidity, premium/discount, and prior-day levels. Use when the task mentions SMC, smart money, price action, market structure, BOS, CHoCH, order block, FVG, fair value gap, liquidity, premium discount, or forex setup analysis."
---

# SMC Price Action (Causal)

Conceptual reference for Smart Money Concepts with strict no-lookahead rules.
Definitions are operational choices, not universal laws. SMC labels are context,
not a mechanical edge.

Attribution: concepts and terminology refer to the LuxAlgo Library (written
content under the LuxAlgo Library License v1.0, free with attribution).
Canonical credit line when reproducing concepts:
`Source: LuxAlgo Library — https://www.luxalgo.com/library/indicator/smart-money-concepts-smc/`
No LuxAlgo Pine Script code is copied or redistributed here. LuxAlgo's own SMC
page notes there is no supporting data that these teachings identify
"institutional" or "bank-level" liquidity. Treat every setup as a testable
hypothesis, never a guarantee.

## Core concepts (operational definitions)

- **Swing high/low:** pivot high at bar `p` = high[p] greater than the `N` bars
  before and `N` bars after. It is only **confirmed at bar p+N**, not at p.
  Record both pivot time and confirmation time.
- **Internal vs swing structure:** same break logic on two pivot lengths
  (short = internal, long = swing). Reports must say which one is used.
- **BOS (Break of Structure):** close beyond the latest confirmed swing level
  in the direction of the prevailing trend (continuation).
- **CHoCH (Change of Character):** close beyond the latest confirmed opposite
  swing level, flipping the prevailing trend (potential reversal).
- **Order block (reference):** last opposite-color candle before a structural
  break/displacement; zone = that candle's high/low. Fresh until price returns;
  mitigated on first touch; invalidated when price closes/trades through it.
- **FVG / imbalance:** three-candle gap where bar `i` low > bar `i-2` high
  (bullish) or bar `i` high < bar `i-2` low (bearish). Confirmed at bar `i`
  close; track fill fraction until fully filled.
- **EQH / EQL (liquidity pools):** two consecutive confirmed swing highs/lows
  within tolerance (e.g. `0.15 * ATR`). Equal levels may attract price, but
  "liquidity grab" is a narrative, not a proven mechanism.
- **Premium / discount:** using the last confirmed swing range, equilibrium is
  the 50% midpoint; above = premium, below = discount. Ranges move when new
  swings confirm, so old labels can shift in hindsight.
- **Previous day levels:** high/low/close of the last completed day. Forex day
  boundary depends on broker timezone; pass `--day-tz` to match, do not mix.

## Causality rules (mandatory)

1. Evaluate signals on **closed bars only**; actionable entry is the next bar's
   open (or later). Never fill at the close of the signal bar.
2. A swing label may be *drawn* at the pivot on a historical chart, but it was
   only knowable `N` bars later. Backtests must use confirmation bar, never the
   pivot bar, and must not place entries at the pivot price.
3. No `request.security()` on a forming higher-timeframe bar; use confirmed HTF
   data with lookahead off. MTF zones repaint when HTF bars are incomplete.
4. Alerts evaluated intrabar can fire and disappear; backtests must use bar
   close. If a live alert uses intrabar conditions, model that separately.
5. Run the prefix-equality test for any feature script: adding future bars must
   not change any earlier output. `scripts/smc_features.py` is built for this.
6. Replay check when reviewing a chart: step bar by bar and compare what was
   visible at the time with the final chart.

## Tool: causal feature engine

`scripts/smc_features.py` (Python 3, standard library only) computes JSON-free
CSV features on closed bars: ATR, confirmed swings and pivot indices, trend,
BOS/CHoCH events, order blocks with state, FVG with fill fraction, EQH/EQL,
premium/discount, and previous-day high/low/close.

```bash
python3 ~/.config/opencode/skills/smc-price-action/scripts/smc_features.py \
  data_eurusd_h1.csv --out features.csv --events events.json \
  --pivot 5 --atr 14 --eq-atr 0.15 --ob-lookback 10 --day-tz UTC
python3 ~/.config/opencode/skills/smc-price-action/scripts/test_smc_features.py
```

Input CSV needs `open,high,low,close` (case-insensitive); optional
`time`/`timestamp`/`datetime`. Output columns are point-in-time values for each
bar; events carry both pivot bar and confirmation bar. Definitions are reference
choices, not claims of profitability.

## Workflow for a forex SMC question

1. Clarify pair(s), timeframe(s), broker/server timezone, spread assumption, and
   whether the user wants education, analysis, or a validated strategy.
2. Compute features with the tool; never hand-wave levels from memory or a
   screenshot-only guess. If using chart data, record source and freshness.
3. State a single hypothesis: regime, setup (e.g. London session sweep of EQH
   then bearish CHoCH), entry at next bar open, stop, target, invalidation.
4. Add realistic costs: spread + commission + slippage; for multi-day trades
   include swap. Test spread x2.
5. Validate with `quant-backtest`: pre-declared IS/OOS split, OOS pass/fail,
   walk-forward >=2 folds, trial count, per-pair and per-regime breakdown, >=100
   trades before confidence.
6. Report with table: sample N, win rate, expectancy in R, PF, max DD, OOS
   outcome, sensitivity, and limitations. Verdict PASS/FRAGILE/REJECT.
7. If no edge after costs, say so plainly: SMC remains a chart-annotation and
   context framework, not a proven standalone system.

## Forex specifics

- No central exchange volume: order-block "institutional" claims cannot be
  verified from spot FX tick volume; prefer price displacement/range measures.
- Sessions matter (Asia range, London open, New York overlap). Session windows
  must use the same timezone as the data; DST changes in London/NY.
- Weekend gaps, rollover spreads, swaps, and news spikes are part of the test.
- Correlated pairs share USD exposure; test portfolio risk, not just one pair.
- Published independent tests after costs have been weak: a 74-variant test of
  LuxAlgo YouTube methods on 12 markets averaged -0.115R after costs with 0/74
  passing (trackedsignals.com/tested/youtube-luxalgo), and an H1 FX order-block
  sweep found 0 configurations profitable across all out-of-sample segments
  (fxterminal.app/blog). These are limited third-party tests, not definitive,
  but they set the burden of proof: measure your own version honestly.

## Checklist before using a setup

- [ ] Bar-close confirmation and next-bar fill?
- [ ] Swing labels use confirmation bar, not pivot bar?
- [ ] Costs, spread x2, slippage, swap included?
- [ ] OOS untouched and reported pass/fail?
- [ ] >=100 trades or small-sample caveat?
- [ ] Stable across pairs/regimes, or labeled regime-specific?
- [ ] Prefix-equality / replay check passed?
- [ ] Output states "not financial advice" when user decides a trade.
