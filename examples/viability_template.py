"""
viability_template.py — Generic $0 signal viability check.

Copy this file, replace `fetch_signal()` and `make_signal()` with your data
source and signal logic, and run.  The split, cost, and reporting machinery
stays the same.

Dependencies: httpx, polars  (pip install httpx polars)

Usage:
    python viability_template.py

See METHODOLOGY.md for the rules that make this honest.
"""

from __future__ import annotations

import polars as pl
import httpx
from datetime import date

# ---------------------------------------------------------------------------
# CONFIG — edit these for your evaluation
# ---------------------------------------------------------------------------

ASSET = "BTCUSDT"
START = date(2019, 1, 1)
END = date(2026, 6, 1)

# Chronological split ratios (train / validation / test)
TRAIN_FRAC = 0.50
VAL_FRAC = 0.25
# test = remainder

# Per-side trading cost in basis points (6 bps ≈ Binance perps taker)
COST_BPS = 6

# Rolling lookback for z-score signal (days, past-only)
LOOKBACK = 90


# ---------------------------------------------------------------------------
# DATA FETCHING — replace these two functions for your source
# ---------------------------------------------------------------------------

def fetch_prices(asset: str, start: date, end: date) -> pl.DataFrame:
    """Fetch daily close prices from Binance spot klines (public, no key).

    Returns a DataFrame with columns [date, close].
    """
    url = "https://api.binance.com/api/v3/klines"
    all_rows: list[dict] = []
    current_ms = int(start.strftime("%s")) * 1000

    end_ms = int(end.strftime("%s")) * 1000
    while current_ms < end_ms:
        params = {
            "symbol": asset,
            "interval": "1d",
            "startTime": current_ms,
            "limit": 1000,
        }
        resp = httpx.get(url, params=params, timeout=30)
        resp.raise_for_status()
        rows = resp.json()
        if not rows:
            break
        for r in rows:
            all_rows.append({"date": date.fromtimestamp(r[0] / 1000), "close": float(r[4])})
        current_ms = rows[-1][0] + 86_400_000

    return pl.DataFrame(all_rows).unique(subset=["date"]).sort("date")


def fetch_signal(start: date, end: date) -> pl.DataFrame:
    """Fetch the raw indicator series.  REPLACE THIS for your data source.

    Must return a DataFrame with columns [date, value].

    This example fetches the Fear & Greed index from alternative.me.
    """
    url = "https://api.alternative.me/fng/?limit=0&format=json"
    resp = httpx.get(url, timeout=30)
    resp.raise_for_status()
    data = resp.json()["data"]

    rows = [
        {"date": date.fromtimestamp(int(d["timestamp"])), "value": float(d["value"])}
        for d in data
    ]
    df = pl.DataFrame(rows).unique(subset=["date"]).sort("date")
    return df.filter(pl.col("date").is_between(start, end))


# ---------------------------------------------------------------------------
# SIGNAL CONSTRUCTION — replace for your hypothesis
# ---------------------------------------------------------------------------

def make_signal(df: pl.DataFrame, lookback: int) -> pl.DataFrame:
    """Build a directional signal from the raw value column.  REPLACE THIS.

    Must add a column `signal` with values in {1, 0, -1}:
        1 = long,  0 = flat,  -1 = short.

    This example: z-score of the raw value over a rolling past-only window.
    Long when z < -1 (extreme fear), short when z > 1 (extreme greed), flat
    otherwise.  Lagged by 1 day (signal on day t uses data through t-1).
    """
    df = df.with_columns(
        pl.col("value")
        .shift(1)  # lag: use yesterday's value for today's decision
        .rolling_mean(window_size=lookback, min_samples=lookback)
        .alias("_mean"),
        pl.col("value")
        .shift(1)
        .rolling_std(window_size=lookback, min_samples=lookback)
        .alias("_std"),
    )
    df = df.with_columns(
        ((pl.col("value").shift(1) - pl.col("_mean")) / pl.col("_std")).alias("zscore")
    )
    df = df.with_columns(
        pl.when(pl.col("zscore") < -1.0)
        .then(1)
        .when(pl.col("zscore") > 1.0)
        .then(-1)
        .otherwise(0)
        .alias("signal")
    )
    return df.drop(["_mean", "_std"])


# ---------------------------------------------------------------------------
# EVALUATION ENGINE — generally leave this alone
# ---------------------------------------------------------------------------

def split_data(df: pl.DataFrame) -> dict[str, pl.DataFrame]:
    """Chronological train / validation / test split."""
    n = len(df)
    t1 = int(n * TRAIN_FRAC)
    t2 = int(n * (TRAIN_FRAC + VAL_FRAC))
    return {
        "train": df.slice(0, t1),
        "validation": df.slice(t1, t2 - t1),
        "test": df.slice(t2, n - t2),
        "full": df,
    }


def evaluate(df: pl.DataFrame, cost_bps: float) -> dict:
    """Compute annualized Sharpe and total return for long-flat, long-short,
    and buy-and-hold on a DataFrame with columns [date, close, signal]."""

    cost = cost_bps / 10_000
    df = df.filter(pl.col("signal").is_not_null() & pl.col("close").is_not_null())
    if len(df) < 30:
        return {"n_days": len(df), "note": "too few rows"}

    df = df.with_columns(
        (pl.col("close") / pl.col("close").shift(1) - 1).alias("ret"),
        (pl.col("signal") - pl.col("signal").shift(1)).abs().alias("turnover"),
    )
    df = df.drop_nulls(subset=["ret"])

    # Buy and hold
    bh_ret = df["ret"]
    bh_sharpe = (bh_ret.mean() / bh_ret.std()) * (365**0.5) if bh_ret.std() > 0 else 0.0
    bh_total = (1 + bh_ret).product() - 1

    # Long-flat: signal=1 → full exposure, signal=0 or -1 → flat
    lf_pos = df.with_columns(
        pl.when(pl.col("signal") == 1).then(1).otherwise(0).alias("pos")
    )
    lf_gross = (lf_pos["pos"] * lf_pos["ret"])
    lf_cost_series = lf_pos["turnover"] * cost
    lf_net = lf_gross - lf_cost_series
    lf_sharpe = (lf_net.mean() / lf_net.std()) * (365**0.5) if lf_net.std() > 0 else 0.0
    lf_total = (1 + lf_net).product() - 1

    # Long-short: signal=1 → long, signal=-1 → short, signal=0 → flat
    ls_pos = df["signal"].cast(pl.Float64)
    ls_gross = ls_pos * df["ret"]
    ls_cost_series = df["turnover"] * cost
    ls_net = ls_gross - ls_cost_series
    ls_sharpe = (ls_net.mean() / ls_net.std()) * (365**0.5) if ls_net.std() > 0 else 0.0
    ls_total = (1 + ls_net).product() - 1

    n_trades = int(df["turnover"].sum())
    pct_long = (df["signal"] == 1).mean()
    pct_short = (df["signal"] == -1).mean()

    return {
        "n_days": len(df),
        "n_trades": n_trades,
        "pct_long": round(float(pct_long), 3),
        "pct_short": round(float(pct_short), 3),
        "bh_sharpe": round(float(bh_sharpe), 3),
        "bh_total": round(float(bh_total), 3),
        "lf_sharpe": round(float(lf_sharpe), 3),
        "lf_total": round(float(lf_total), 3),
        "ls_sharpe": round(float(ls_sharpe), 3),
        "ls_total": round(float(ls_total), 3),
    }


def print_results(results: dict[str, dict]) -> None:
    header = f"{'split':<12} {'n_days':>6} {'trades':>6} {'%long':>6} {'%short':>6}  {'BH_Sh':>7} {'BH_Tot':>8}  {'LF_Sh':>7} {'LF_Tot':>8}  {'LS_Sh':>7} {'LS_Tot':>8}"
    print("\n" + header)
    print("-" * len(header))
    for name, r in results.items():
        if "note" in r:
            print(f"{name:<12} {r['n_days']:>6}  {r['note']}")
            continue
        print(
            f"{name:<12} {r['n_days']:>6} {r['n_trades']:>6} "
            f"{r['pct_long']:>6.1%} {r['pct_short']:>6.1%}  "
            f"{r['bh_sharpe']:>7.3f} {r['bh_total']:>7.1%}  "
            f"{r['lf_sharpe']:>7.3f} {r['lf_total']:>7.1%}  "
            f"{r['ls_sharpe']:>7.3f} {r['ls_total']:>7.1%}"
        )
    print()


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------

def main():
    print(f"Fetching prices for {ASSET} ...")
    prices = fetch_prices(ASSET, START, END)
    print(f"  {len(prices)} daily bars")

    print("Fetching signal data ...")
    signal = fetch_signal(START, END)
    print(f"  {len(signal)} signal rows")

    df = prices.join(signal, on="date", how="inner").sort("date")
    print(f"  {len(df)} joined rows ({df['date'].min()} to {df['date'].max()})")

    df = make_signal(df, LOOKBACK)

    splits = split_data(df)
    results = {name: evaluate(split, COST_BPS) for name, split in splits.items()}
    print_results(results)

    print("Interpretation guide:")
    print("  BH = buy-and-hold (benchmark).  LF = long-flat.  LS = long-short (beta-stripped).")
    print("  Sharpe = annualized (mean/std × √365).  Tot = total net return.")
    print("  A useful signal: LF beats BH, LS > 0, and the pattern holds out-of-sample.")
    print("  The 'coincident tell': great full-sample Sharpe + negative test Sharpe = no edge.")


if __name__ == "__main__":
    main()
