---
description: Run honest backtest with costs and walk-forward, then verdict.
---

Per `quant-backtest` + `trading-risk`: identify sim script from scope, freeze hypothesis, run baseline with spread+commission+slippage, walk-forward 2 folds, sensitivity spread x2.

Scope:
$ARGUMENTS

Output metrics table (profit, maxDD, PF, Sharpe, trades) + verdict PASS/FRAGILE/REJECT. No tuning beyond 2 params.
