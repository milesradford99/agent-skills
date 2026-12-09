#!/usr/bin/env python3
"""Implied volatility snapshot and base rates from Cboe's public index histories.

Standard library only. It downloads Cboe's daily CSVs (or reads them from
--data-dir), then reports:

  snapshot  latest level and percentile of each volatility index, the VIX term
            structure (9-day, 30-day, 3-month) and S&P 500 realized volatility
            against VIX
  study     S&P 500 forward returns and drawdowns by VIX level, after a VIX
            term-structure inversion, and after VIX first closes at 40 or
            above; plus how often VIX was above the realized volatility that
            followed

Episodes count separate stretches: a qualifying day starts a new episode when
the previous qualifying day is more than 21 sessions back. Day counts overlap,
so read the episode count as the sample size. SPX is a price index without
dividends.

Usage:
    python3 vol_study.py [snapshot|study|all] [--data-dir DIR] [--save-dir DIR] [--json FILE]
"""

from __future__ import annotations

import argparse
import bisect
import csv
import datetime as dt
import io
import json
import math
import statistics
import sys
import urllib.request
from pathlib import Path

CBOE_URL = "https://cdn.cboe.com/api/global/us_indices/daily_prices/{symbol}_History.csv"

# Volatility indices worth tracking, with what each one measures.
VOL_INDICES = {
    "VIX": "标普500 30天隐含波动率",
    "VIX9D": "标普500 9天隐含波动率",
    "VIX3M": "标普500 3个月隐含波动率",
    "VXN": "纳斯达克100 30天隐含波动率",
    "VXFXI": "美股上市中国大盘股ETF（FXI）隐含波动率",
    "VXEEM": "新兴市场ETF（EEM）隐含波动率",
    "OVX": "原油ETF（USO）隐含波动率",
    "GVZ": "黄金ETF（GLD）隐含波动率",
}
PRICE_INDEX = "SPX"

HORIZONS = {"1M": 21, "3M": 63, "6M": 126, "12M": 252}
VIX_BUCKETS = [(0, 15), (15, 20), (20, 25), (25, 30), (30, 40), (40, None)]
EPISODE_GAP = 21
DRAWDOWN_WINDOW = 63
REALIZED_WINDOW = 21
INVERSION_RATIO = 1.05
EXTREME_VIX = 40.0


# ---------------------------------------------------------------- loading

def parse_cboe_csv(text: str) -> dict[dt.date, float]:
    """Parse a Cboe history CSV into {date: close}. The close is the last column."""
    rows = csv.reader(io.StringIO(text))
    header = next(rows, None)
    if not header:
        return {}
    out: dict[dt.date, float] = {}
    for row in rows:
        if len(row) < 2:
            continue
        try:
            day = dt.datetime.strptime(row[0].strip(), "%m/%d/%Y").date()
            out[day] = float(row[-1])
        except ValueError:
            continue
    return out


def fetch_text(symbol: str, timeout: float = 60.0) -> str:
    request = urllib.request.Request(CBOE_URL.format(symbol=symbol), headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read().decode("utf-8", "replace")


def load_series(symbols: list[str], data_dir: Path | None, save_dir: Path | None) -> tuple[dict, list[str]]:
    """Return ({symbol: {date: close}}, missing). Reads data_dir first, else downloads."""
    series: dict[str, dict[dt.date, float]] = {}
    missing: list[str] = []
    for symbol in symbols:
        text = None
        if data_dir is not None:
            path = data_dir / f"{symbol}.csv"
            if path.is_file():
                text = path.read_text(encoding="utf-8")
        if text is None and data_dir is None:
            try:
                text = fetch_text(symbol)
            except Exception as exc:  # network errors are reported, not raised
                missing.append(f"{symbol}: {exc.__class__.__name__}")
                continue
        if text is None:
            missing.append(f"{symbol}: not in {data_dir}")
            continue
        parsed = parse_cboe_csv(text)
        if not parsed:
            missing.append(f"{symbol}: no rows parsed")
            continue
        series[symbol] = parsed
        if save_dir is not None:
            save_dir.mkdir(parents=True, exist_ok=True)
            (save_dir / f"{symbol}.csv").write_text(text, encoding="utf-8")
    return series, missing


# ---------------------------------------------------------------- helpers

def percentile_rank(values: list[float], value: float) -> float:
    """Share of values strictly below value, in percent."""
    if not values:
        return float("nan")
    ordered = sorted(values)
    return bisect.bisect_left(ordered, value) / len(ordered) * 100


def realized_vol(prices: list[float], end: int, window: int) -> float | None:
    """Annualized realized volatility (percent) of the `window` daily log returns ending at index `end`.

    Zero-mean convention (the root of mean squared returns), as is usual when comparing with VIX.
    """
    start = end - window
    if start < 0 or end >= len(prices):
        return None
    returns = [math.log(prices[i + 1] / prices[i]) for i in range(start, end)]
    return math.sqrt(sum(r * r for r in returns) / window * 252) * 100


def episodes(indices: list[int], gap: int = EPISODE_GAP) -> list[int]:
    """First index of each run of qualifying days, where runs are split by gaps longer than `gap`."""
    starts: list[int] = []
    previous = None
    for i in indices:
        if previous is None or i - previous > gap:
            starts.append(i)
        previous = i
    return starts


def aligned(a: dict[dt.date, float], b: dict[dt.date, float]) -> tuple[list[dt.date], list[float], list[float]]:
    days = sorted(set(a) & set(b))
    return days, [a[d] for d in days], [b[d] for d in days]


def bucket_label(lo: float, hi: float | None) -> str:
    return f"VIX {lo:g}-{hi:g}" if hi is not None else f"VIX >= {lo:g}"


# ---------------------------------------------------------------- snapshot

def snapshot(series: dict[str, dict[dt.date, float]]) -> dict:
    out: dict = {"indices": {}, "term_structure": None, "realized_vs_implied": None}
    for symbol, label in VOL_INDICES.items():
        data = series.get(symbol)
        if not data:
            continue
        days = sorted(data)
        values = [data[d] for d in days]
        last = values[-1]
        out["indices"][symbol] = {
            "label": label,
            "date": days[-1].isoformat(),
            "close": last,
            "pct_since_start": round(percentile_rank(values, last), 1),
            "pct_1y": round(percentile_rank(values[-252:], last), 1),
            "history_start": days[0].isoformat(),
        }
    vix, v9, v3 = series.get("VIX"), series.get("VIX9D"), series.get("VIX3M")
    if vix and v3:
        day = max(set(vix) & set(v3)) if set(vix) & set(v3) else None
        if day is not None:
            ratio = vix[day] / v3[day]
            out["term_structure"] = {
                "date": day.isoformat(),
                "vix9d": v9.get(day) if v9 else None,
                "vix": vix[day],
                "vix3m": v3[day],
                "vix_over_vix3m": round(ratio, 3),
                "inverted": ratio > 1.0,
                "short_end_above_30d": bool(v9 and day in v9 and v9[day] > vix[day]),
            }
    spx = series.get(PRICE_INDEX)
    if vix and spx:
        days, vix_values, prices = aligned(vix, spx)
        rv = realized_vol(prices, len(prices) - 1, 20)
        if rv is not None:
            out["realized_vs_implied"] = {
                "date": days[-1].isoformat(),
                "vix": vix_values[-1],
                "spx_realized_20d": round(rv, 1),
                "implied_minus_realized": round(vix_values[-1] - rv, 1),
            }
    return out


# ---------------------------------------------------------------- study

def forward_stats(prices: list[float], indices: list[int], baseline: bool = False) -> dict:
    """Median forward returns, share positive and 3-month max drawdown for entries at `indices`.

    A baseline (every day) has no episodes, so its episode count is None.
    """
    n = len(prices)
    stats: dict = {"days": len(indices), "episodes": None if baseline else len(episodes(indices))}
    for name, h in HORIZONS.items():
        rets = [prices[i + h] / prices[i] - 1 for i in indices if i + h < n]
        if rets:
            stats[name] = {
                "median_pct": round(statistics.median(rets) * 100, 1),
                "positive_pct": round(sum(r > 0 for r in rets) / len(rets) * 100, 0),
                "n": len(rets),
            }
    drawdowns = sorted(min(prices[i:i + DRAWDOWN_WINDOW + 1]) / prices[i] - 1
                       for i in indices if i + DRAWDOWN_WINDOW < n)
    if drawdowns:
        stats["max_drawdown_3m"] = {
            "median_pct": round(statistics.median(drawdowns) * 100, 1),
            "p10_pct": round(drawdowns[len(drawdowns) // 10] * 100, 1),
            "worst_pct": round(drawdowns[0] * 100, 1),
        }
    return stats


def study(series: dict[str, dict[dt.date, float]]) -> dict:
    vix, spx = series.get("VIX"), series.get(PRICE_INDEX)
    if not vix or not spx:
        return {}
    days, levels, prices = aligned(vix, spx)
    n = len(days)
    out: dict = {"sample": f"{days[0]} to {days[-1]}", "all_days": forward_stats(prices, list(range(n)), baseline=True), "buckets": {}}
    for lo, hi in VIX_BUCKETS:
        idx = [i for i in range(n) if levels[i] >= lo and (hi is None or levels[i] < hi)]
        out["buckets"][bucket_label(lo, hi)] = forward_stats(prices, idx)

    v3 = series.get("VIX3M")
    if v3:
        idx = [i for i in range(n) if days[i] in v3 and levels[i] > v3[days[i]] * INVERSION_RATIO]
        base = [i for i in range(n) if days[i] in v3]
        out["term_inversion"] = forward_stats(prices, idx)
        out["term_inversion_baseline"] = forward_stats(prices, base, baseline=True)

    extreme = [i for i in range(n) if levels[i] >= EXTREME_VIX]
    out["extreme_episodes"] = []
    for i in episodes(extreme, gap=63):
        row = {"date": days[i].isoformat(), "vix": levels[i]}
        for name, h in (("3M", 63), ("12M", 252)):
            row[f"ret_{name}_pct"] = round((prices[i + h] / prices[i] - 1) * 100, 1) if i + h < n else None
        row["max_drawdown_12m_pct"] = (round((min(prices[i:i + 253]) / prices[i] - 1) * 100, 1)
                                       if i + 252 < n else None)
        out["extreme_episodes"].append(row)

    out["implied_vs_realized"] = {}
    for lo, hi in VIX_BUCKETS:
        pairs = []
        for i in range(n):
            if levels[i] >= lo and (hi is None or levels[i] < hi):
                rv = realized_vol(prices, i + REALIZED_WINDOW, REALIZED_WINDOW)
                if rv is not None:
                    pairs.append((levels[i], rv))
        if pairs:
            out["implied_vs_realized"][bucket_label(lo, hi)] = {
                "days": len(pairs),
                "implied_median": round(statistics.median(p[0] for p in pairs), 1),
                "realized_next_21d_median": round(statistics.median(p[1] for p in pairs), 1),
                "implied_above_realized_pct": round(sum(a > b for a, b in pairs) / len(pairs) * 100, 0),
                "realized_over_1_5x_implied_pct": round(sum(b > 1.5 * a for a, b in pairs) / len(pairs) * 100, 1),
            }
    return out


# ---------------------------------------------------------------- report

def format_forward(label: str, s: dict) -> str:
    count = "   —" if s["episodes"] is None else f"{s['episodes']:>4}"
    parts = [f"{label:<20} 天数{s['days']:>5} 段数{count}"]
    for name in HORIZONS:
        if name in s:
            parts.append(f"{name} 中位{s[name]['median_pct']:>6.1f}% 上涨{s[name]['positive_pct']:>3.0f}%")
    if "max_drawdown_3m" in s:
        d = s["max_drawdown_3m"]
        parts.append(f"3M内最大回撤 中位{d['median_pct']:.1f}% 10%分位{d['p10_pct']:.1f}% 最差{d['worst_pct']:.1f}%")
    return " | ".join(parts)


def report(result: dict) -> str:
    lines: list[str] = []
    snap = result.get("snapshot")
    if snap:
        lines.append("== 波动率快照（来源 Cboe，标签 [D]）")
        for symbol, s in snap["indices"].items():
            lines.append(f"{symbol:<6} {s['close']:>6.2f}  {s['date']}  历史分位 {s['pct_since_start']:>5.1f}%"
                         f"（自{s['history_start']}）  近一年分位 {s['pct_1y']:>5.1f}%  {s['label']}")
        ts = snap.get("term_structure")
        if ts:
            shape = "倒挂（短期恐慌高于长期）" if ts["inverted"] else "正常（升水）"
            front = "，9天期高于30天期，近期有事件被定价" if ts["short_end_above_30d"] else ""
            lines.append(f"期限结构 {ts['date']}：VIX9D {ts['vix9d']} / VIX {ts['vix']} / VIX3M {ts['vix3m']}，"
                         f"VIX/VIX3M = {ts['vix_over_vix3m']}，{shape}{front}")
        rv = snap.get("realized_vs_implied")
        if rv:
            lines.append(f"实现与隐含 {rv['date']}：SPX 过去20日实现波动 {rv['spx_realized_20d']}，"
                         f"VIX {rv['vix']}，差值 {rv['implied_minus_realized']}")
        lines.append("")
    st = result.get("study")
    if st:
        lines.append(f"== VIX 条件下的标普500表现（样本 {st['sample']}，价格指数不含股息，段数才是样本量）")
        lines.append(format_forward("全部交易日", st["all_days"]))
        for label, s in st["buckets"].items():
            lines.append(format_forward(label, s))
        if "term_inversion" in st:
            lines.append(format_forward("VIX高于VIX3M 5%以上", st["term_inversion"]))
            lines.append(format_forward("对照：VIX3M有数据的日子", st["term_inversion_baseline"]))
        lines.append("")
        lines.append(f"== VIX 首次收于 {EXTREME_VIX:g} 以上的各段（间隔超过63个交易日算新一段）")
        for e in st["extreme_episodes"]:
            lines.append(f"{e['date']} VIX {e['vix']:.1f}  之后3M {e['ret_3M_pct']}%  之后12M {e['ret_12M_pct']}%"
                         f"  12M内最大回撤 {e['max_drawdown_12m_pct']}%")
        lines.append("")
        lines.append("== 隐含波动率与随后21日实现波动（判断买期权贵不贵）")
        for label, s in st["implied_vs_realized"].items():
            lines.append(f"{label:<12} 天数{s['days']:>5} 隐含中位{s['implied_median']:>5.1f} 随后实现中位"
                         f"{s['realized_next_21d_median']:>5.1f} 隐含高于实现{s['implied_above_realized_pct']:>4.0f}%"
                         f" 实现超过隐含1.5倍{s['realized_over_1_5x_implied_pct']:>5.1f}%")
        lines.append("")
    if result.get("missing"):
        lines.append("Missing: " + "; ".join(result["missing"]))
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("mode", nargs="?", default="all", choices=["snapshot", "study", "all"])
    parser.add_argument("--data-dir", type=Path, help="read {SYMBOL}.csv files from here instead of downloading")
    parser.add_argument("--save-dir", type=Path, help="save downloaded CSVs here")
    parser.add_argument("--json", type=Path, help="also write the result to this file")
    args = parser.parse_args(argv)

    symbols = list(VOL_INDICES) + [PRICE_INDEX] if args.mode != "study" else ["VIX", "VIX3M", PRICE_INDEX]
    series, missing = load_series(symbols, args.data_dir, args.save_dir)
    result: dict = {"missing": missing}
    if args.mode in ("snapshot", "all"):
        result["snapshot"] = snapshot(series)
    if args.mode in ("study", "all"):
        result["study"] = study(series)
    print(report(result))
    if args.json:
        args.json.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
