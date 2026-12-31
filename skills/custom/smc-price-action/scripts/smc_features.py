#!/usr/bin/env python3
"""Causal Smart Money Concepts feature engine for OHLC CSV bars.

Standard library only. Every output value for bar i uses only bars 0..i
(point-in-time). Swings are emitted on their confirmation bar (pivot + N),
never on the pivot bar. See SKILL.md for operational definitions.

Usage:
  python3 smc_features.py input.csv --out features.csv --events events.json
"""
from __future__ import annotations

import argparse
import bisect
import csv
import json
import math
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

TIME_ALIASES = ("time", "timestamp", "datetime", "date")
OUT_COLUMNS = [
    "time", "open", "high", "low", "close", "atr", "trend", "structure_event",
    "swing_high_confirmed", "swing_high_level", "swing_high_pivot_idx",
    "swing_low_confirmed", "swing_low_level", "swing_low_pivot_idx",
    "last_swing_high", "last_swing_low",
    "ob_bull_top", "ob_bull_bottom", "ob_bull_state",
    "ob_bear_top", "ob_bear_bottom", "ob_bear_state",
    "fvg_bull_top", "fvg_bull_bottom", "fvg_bull_fill",
    "fvg_bear_top", "fvg_bear_bottom", "fvg_bear_fill",
    "eqh_level", "eql_level",
    "range_high", "range_low", "equilibrium", "zone", "pd_position",
    "prev_day_high", "prev_day_low", "prev_day_close",
]


@dataclass(frozen=True)
class Params:
    pivot: int = 5
    atr: int = 14
    eq_atr: float = 0.15
    ob_lookback: int = 10
    day_tz: str = "UTC"


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("input", help="OHLC CSV file")
    p.add_argument("--out", help="write feature CSV here (default: stdout)")
    p.add_argument("--events", help="optional JSON path for event list")
    p.add_argument("--pivot", type=int, default=5, help="swing left/right bars (default 5)")
    p.add_argument("--atr", type=int, default=14, help="ATR period (default 14)")
    p.add_argument("--eq-atr", type=float, default=0.15,
                   help="EQH/EQL tolerance as fraction of ATR (default 0.15)")
    p.add_argument("--ob-lookback", type=int, default=10,
                   help="bars scanned for the order-block candle (default 10)")
    p.add_argument("--day-tz", default="UTC",
                   help="timezone for previous-day boundary (default UTC)")
    a = p.parse_args(argv)
    if a.pivot < 1 or a.atr < 1 or a.ob_lookback < 1 or a.eq_atr < 0:
        p.error("pivot, atr, ob-lookback must be >= 1 and eq-atr >= 0")
    try:
        ZoneInfo(a.day_tz)
    except (ZoneInfoNotFoundError, ValueError):
        p.error(f"unknown timezone: {a.day_tz}")
    return a


def read_rows(path: str) -> tuple[list[dict[str, Any]], bool]:
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise ValueError("CSV has no header")
        names = {n.strip().lower(): n for n in reader.fieldnames if n}
        missing = [k for k in ("open", "high", "low", "close") if k not in names]
        if missing:
            raise ValueError(f"CSV missing columns: {', '.join(missing)}")
        tkey = next((k for k in TIME_ALIASES if k in names), None)
        rows: list[dict[str, Any]] = []
        for line, raw in enumerate(reader, start=2):
            if not any((v or "").strip() for v in raw.values()):
                continue
            try:
                o = float(raw[names["open"]])
                h = float(raw[names["high"]])
                lo = float(raw[names["low"]])
                c = float(raw[names["close"]])
            except (TypeError, ValueError) as exc:
                raise ValueError(f"line {line}: invalid OHLC number") from exc
            if not all(math.isfinite(x) for x in (o, h, lo, c)):
                raise ValueError(f"line {line}: non-finite OHLC value")
            if h < lo or h < max(o, c) or lo > min(o, c):
                raise ValueError(f"line {line}: inconsistent OHLC (high/low vs open/close)")
            time_text = (raw[names[tkey]] or "").strip() if tkey else ""
            if tkey and not time_text:
                raise ValueError(f"line {line}: empty timestamp")
            rows.append({"time": time_text, "open": o, "high": h, "low": lo, "close": c})
    if not rows:
        raise ValueError("CSV has no data rows")
    return rows, tkey is not None


def _parse_time(text: str) -> datetime:
    iso = text.strip().replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(iso)
    except ValueError as exc:
        raise ValueError(f"invalid ISO timestamp: {text!r}") from exc
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def _wilder_atr(rows: list[dict[str, Any]], period: int) -> list[float | None]:
    out: list[float | None] = [None] * len(rows)
    trs: list[float] = []
    prev_close: float | None = None
    atr: float | None = None
    for i, r in enumerate(rows):
        tr = r["high"] - r["low"] if prev_close is None else max(
            r["high"] - r["low"], abs(r["high"] - prev_close), abs(r["low"] - prev_close))
        prev_close = r["close"]
        if i < period - 1:
            trs.append(tr)
            continue
        if i == period - 1:
            trs.append(tr)
            atr = sum(trs) / period
        else:
            atr = (atr * (period - 1) + tr) / period
        out[i] = atr
    return out


def compute(rows: list[dict[str, Any]], params: Params = Params()) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Return (per-bar feature dicts, event dicts). Pure and causal."""
    n = len(rows)
    high = [r["high"] for r in rows]
    low = [r["low"] for r in rows]
    close = [r["close"] for r in rows]
    atr_values = _wilder_atr(rows, params.atr)
    N = params.pivot

    has_time = bool(rows[0]["time"])
    day_dates: list[Any] = []
    day_of_bar: list[Any] = [None] * n
    day_stats: dict[Any, dict[str, float]] = {}
    if has_time:
        tz = ZoneInfo(params.day_tz)
        prev_dt: datetime | None = None
        for i, r in enumerate(rows):
            try:
                dt = _parse_time(r["time"]).astimezone(tz)
            except ValueError as exc:
                raise ValueError(f"bar {i}: {exc}") from exc
            if prev_dt is not None and dt < prev_dt:
                raise ValueError(f"bar {i}: timestamps must be non-decreasing")
            prev_dt = dt
            d = dt.date()
            day_of_bar[i] = d
            if d not in day_stats:
                day_dates.append(d)
                day_stats[d] = {"high": high[i], "low": low[i], "close": close[i]}
            else:
                st = day_stats[d]
                st["high"] = max(st["high"], high[i])
                st["low"] = min(st["low"], low[i])
                st["close"] = close[i]
        day_dates.sort()

    out: list[dict[str, Any]] = []
    events: list[dict[str, Any]] = []

    def emit(i: int, kind: str, **fields: Any) -> None:
        ev = {"bar": i, "time": rows[i]["time"], "type": kind}
        ev.update(fields)
        events.append(ev)

    trend = 0
    last_sh: tuple[float, int] | None = None  # (level, pivot index)
    last_sl: tuple[float, int] | None = None
    prev_sh_level: float | None = None
    prev_sl_level: float | None = None
    pending_high: float | None = None
    pending_low: float | None = None
    ob_bull: dict[str, Any] | None = None
    ob_bear: dict[str, Any] | None = None
    fvg_bull: dict[str, Any] | None = None
    fvg_bear: dict[str, Any] | None = None

    for i in range(n):
        r = rows[i]
        atr = atr_values[i]
        row: dict[str, Any] = {c: None for c in OUT_COLUMNS}
        row.update({"time": r["time"], "open": r["open"], "high": high[i],
                    "low": low[i], "close": close[i], "atr": atr, "trend": trend})
        sh_conf = False
        sl_conf = False
        eqh_level = None
        eql_level = None

        # 1) Swing confirmations at bar i (pivot p = i - N, known only now).
        p = i - N
        if p - N >= 0:
            hp, lp = high[p], low[p]
            if all(hp > high[j] for j in range(p - N, p)) and all(hp > high[j] for j in range(p + 1, i + 1)):
                sh_conf = True
                if prev_sh_level is not None and atr is not None and abs(hp - prev_sh_level) <= params.eq_atr * atr:
                    eqh_level = (hp + prev_sh_level) / 2.0
                    emit(i, "EQH", level=eqh_level, pivot_idx=p, prev_swing=prev_sh_level)
                prev_sh_level = hp
                last_sh = (hp, p)
                pending_high = hp
                emit(i, "SWING_HIGH_CONFIRMED", level=hp, pivot_idx=p, pivot_time=rows[p]["time"])
            if all(lp < low[j] for j in range(p - N, p)) and all(lp < low[j] for j in range(p + 1, i + 1)):
                sl_conf = True
                if prev_sl_level is not None and atr is not None and abs(lp - prev_sl_level) <= params.eq_atr * atr:
                    eql_level = (lp + prev_sl_level) / 2.0
                    emit(i, "EQL", level=eql_level, pivot_idx=p, prev_swing=prev_sl_level)
                prev_sl_level = lp
                last_sl = (lp, p)
                pending_low = lp
                emit(i, "SWING_LOW_CONFIRMED", level=lp, pivot_idx=p, pivot_time=rows[p]["time"])

        row["swing_high_confirmed"] = sh_conf
        row["swing_high_level"] = last_sh[0] if sh_conf and last_sh else None
        row["swing_high_pivot_idx"] = last_sh[1] if sh_conf and last_sh else None
        row["swing_low_confirmed"] = sl_conf
        row["swing_low_level"] = last_sl[0] if sl_conf and last_sl else None
        row["swing_low_pivot_idx"] = last_sl[1] if sl_conf and last_sl else None
        row["eqh_level"] = eqh_level
        row["eql_level"] = eql_level

        # 2) Mitigate existing order blocks with the current bar (before new ones).
        if ob_bull is not None:
            if low[i] <= ob_bull["bottom"]:
                emit(i, "OB_INVALIDATED_BULL", top=ob_bull["top"], bottom=ob_bull["bottom"])
                ob_bull = None
            elif low[i] <= ob_bull["top"] and ob_bull["state"] == "fresh":
                ob_bull["state"] = "touched"
                emit(i, "OB_TOUCHED_BULL", top=ob_bull["top"], bottom=ob_bull["bottom"])
        if ob_bear is not None:
            if high[i] >= ob_bear["top"]:
                emit(i, "OB_INVALIDATED_BEAR", top=ob_bear["top"], bottom=ob_bear["bottom"])
                ob_bear = None
            elif high[i] >= ob_bear["bottom"] and ob_bear["state"] == "fresh":
                ob_bear["state"] = "touched"
                emit(i, "OB_TOUCHED_BEAR", top=ob_bear["top"], bottom=ob_bear["bottom"])

        # 3) Structure break on close (causal at bar close).
        structure_event = ""
        if pending_high is not None and close[i] > pending_high:
            structure_event = "CHOCH_BULL" if trend == -1 else "BOS_BULL"
            emit(i, structure_event, level=pending_high)
            trend = 1
            pending_high = None
            for j in range(i - 1, max(-1, i - 1 - params.ob_lookback), -1):
                if close[j] < rows[j]["open"]:
                    ob_bull = {"top": high[j], "bottom": low[j], "state": "fresh",
                               "source_idx": j}
                    emit(i, "OB_BULL_CREATED", top=high[j], bottom=low[j], source_idx=j)
                    break
        elif pending_low is not None and close[i] < pending_low:
            structure_event = "CHOCH_BEAR" if trend == 1 else "BOS_BEAR"
            emit(i, structure_event, level=pending_low)
            trend = -1
            pending_low = None
            for j in range(i - 1, max(-1, i - 1 - params.ob_lookback), -1):
                if close[j] > rows[j]["open"]:
                    ob_bear = {"top": high[j], "bottom": low[j], "state": "fresh",
                               "source_idx": j}
                    emit(i, "OB_BEAR_CREATED", top=high[j], bottom=low[j], source_idx=j)
                    break
        row["structure_event"] = structure_event
        row["trend"] = trend

        # 4) Existing FVG fill updates with current bar.
        if fvg_bull is not None:
            span = fvg_bull["top"] - fvg_bull["bottom"]
            filled = min(low[i], fvg_bull["top"])
            if low[i] <= fvg_bull["bottom"]:
                emit(i, "FVG_BULL_FILLED", top=fvg_bull["top"], bottom=fvg_bull["bottom"])
                fvg_bull = None
            else:
                fvg_bull["fill"] = max(fvg_bull["fill"], (fvg_bull["top"] - filled) / span)
        if fvg_bear is not None:
            span = fvg_bear["top"] - fvg_bear["bottom"]
            filled = max(high[i], fvg_bear["bottom"])
            if high[i] >= fvg_bear["top"]:
                emit(i, "FVG_BEAR_FILLED", top=fvg_bear["top"], bottom=fvg_bear["bottom"])
                fvg_bear = None
            else:
                fvg_bear["fill"] = max(fvg_bear["fill"], (filled - fvg_bear["bottom"]) / span)

        # 5) New 3-candle FVG at bar i.
        if i >= 2:
            if low[i] > high[i - 2]:
                fvg_bull = {"top": low[i], "bottom": high[i - 2], "fill": 0.0}
                emit(i, "FVG_BULL_CREATED", top=low[i], bottom=high[i - 2])
            if high[i] < low[i - 2]:
                fvg_bear = {"top": low[i - 2], "bottom": high[i], "fill": 0.0}
                emit(i, "FVG_BEAR_CREATED", top=low[i - 2], bottom=high[i])

        # 6) Output active zones.
        if ob_bull is not None:
            row.update({"ob_bull_top": ob_bull["top"], "ob_bull_bottom": ob_bull["bottom"],
                        "ob_bull_state": ob_bull["state"]})
        if ob_bear is not None:
            row.update({"ob_bear_top": ob_bear["top"], "ob_bear_bottom": ob_bear["bottom"],
                        "ob_bear_state": ob_bear["state"]})
        if fvg_bull is not None:
            row.update({"fvg_bull_top": fvg_bull["top"], "fvg_bull_bottom": fvg_bull["bottom"],
                        "fvg_bull_fill": fvg_bull["fill"]})
        if fvg_bear is not None:
            row.update({"fvg_bear_top": fvg_bear["top"], "fvg_bear_bottom": fvg_bear["bottom"],
                        "fvg_bear_fill": fvg_bear["fill"]})

        # 7) Last confirmed swings, premium/discount, prior day.
        row["last_swing_high"] = last_sh[0] if last_sh else None
        row["last_swing_low"] = last_sl[0] if last_sl else None
        if last_sh and last_sl and last_sh[0] > last_sl[0]:
            rh, rl = last_sh[0], last_sl[0]
            eq = (rh + rl) / 2.0
            pos = (close[i] - rl) / (rh - rl)
            row.update({"range_high": rh, "range_low": rl, "equilibrium": eq,
                        "pd_position": pos,
                        "zone": "premium" if close[i] > eq else "discount" if close[i] < eq else "equilibrium"})
        if has_time:
            d = day_of_bar[i]
            idx = bisect.bisect_left(day_dates, d) - 1
            if idx >= 0:
                st = day_stats[day_dates[idx]]
                row.update({"prev_day_high": st["high"], "prev_day_low": st["low"],
                            "prev_day_close": st["close"]})
        out.append(row)
    return out, events


def write_features(rows: list[dict[str, Any]], stream: Any) -> None:
    writer = csv.writer(stream)
    writer.writerow(OUT_COLUMNS)
    for row in rows:
        vals = []
        for col in OUT_COLUMNS:
            v = row[col]
            if v is None:
                vals.append("")
            elif isinstance(v, bool):
                vals.append("1" if v else "0")
            elif isinstance(v, float):
                vals.append(f"{v:.6f}")
            else:
                vals.append(v)
        writer.writerow(vals)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    try:
        rows, _ = read_rows(args.input)
        features, events = compute(rows, Params(args.pivot, args.atr, args.eq_atr,
                                                 args.ob_lookback, args.day_tz))
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.out:
        with open(args.out, "w", newline="", encoding="utf-8") as f:
            write_features(features, f)
    else:
        write_features(features, sys.stdout)
    if args.events:
        with open(args.events, "w", encoding="utf-8") as f:
            json.dump(events, f, indent=2)
            f.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
