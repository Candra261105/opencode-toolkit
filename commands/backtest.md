---
description: Run honest backtest with costs, OOS holdout, walk-forward, and verdict.
---

Per `quant-backtest` + `trading-risk` (activate via `demand` profile `trading` or
`skill/quant-backtest`, `skill/trading-risk` if not visible yet):

1. Identify sim/data script from scope; freeze one hypothesis, IS/OOS split, costs.
2. Count every trial/variant; no tuning on OOS; OOS is pass/fail only.
3. Check causality: closed-bar signals, next-bar open fills, no repaint/lookahead;
   run prefix-equality if features exist.
4. Run baseline with spread + commission + slippage (plus swap for multi-day FX).
5. Walk-forward >=2 folds; degradation >30% = reject. Sensitivity spread x2 and
   slippage x2; break down per pair/regime where relevant.
6. Verdict PASS / FRAGILE / REJECT with evidence; suggest next single experiment.

Scope:
$ARGUMENTS

Output metrics table (net profit, maxDD, PF, Sharpe, win rate, trades, expectancy R,
trials, OOS result, sensitivity) + verdict. No tuning beyond 2 params.
