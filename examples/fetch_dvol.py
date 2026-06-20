"""
fetch_dvol.py — Fetch Deribit DVOL (implied volatility index) via public API.

Endpoint: https://www.deribit.com/api/v2/public/get_volatility_index_data
No authentication required.  BTC & ETH.  Daily data from ~2021-04.

DVOL is a 30-day implied volatility index (the "crypto VIX").  The variance
risk premium (VRP = DVOL − realized vol) has academic support as a predictor
of future volatility, and some evidence for a faint directional signal.

Verdict [tested]: VRP as a perp directional signal showed the one free source
with a faint positive held-out result, but too weak and too sparse (monthly
DVOL since 2021) to clear a practical bar.
"""

import httpx
import polars as pl
from datetime import date, datetime

BASE = "https://www.deribit.com/api/v2/public/get_volatility_index_data"


def fetch_dvol(
    currency: str = "BTC",
    start: date = date(2021, 4, 1),
    end: date = date(2026, 6, 1),
) -> pl.DataFrame:
    """Fetch daily DVOL data from Deribit.

    Returns a DataFrame with columns [date, dvol_open, dvol_high, dvol_low,
    dvol_close].
    """
    start_ms = int(datetime.combine(start, datetime.min.time()).timestamp()) * 1000
    end_ms = int(datetime.combine(end, datetime.min.time()).timestamp()) * 1000

    rows: list[dict] = []
    cursor_ms = start_ms

    while cursor_ms < end_ms:
        params = {
            "currency": currency,
            "resolution": 86400,  # daily
            "start_timestamp": cursor_ms,
            "end_timestamp": min(cursor_ms + 86400 * 1000 * 500, end_ms),
        }
        resp = httpx.get(BASE, params=params, timeout=30)
        resp.raise_for_status()
        result = resp.json().get("result", {})
        data = result.get("data", [])
        if not data:
            break

        for candle in data:
            ts_ms = candle[0]
            rows.append({
                "date": datetime.utcfromtimestamp(ts_ms / 1000).date(),
                "dvol_open": float(candle[1]),
                "dvol_high": float(candle[2]),
                "dvol_low": float(candle[3]),
                "dvol_close": float(candle[4]),
            })
        cursor_ms = data[-1][0] + 86_400_000

        cont = result.get("continuation")
        if cont is None:
            break

    return pl.DataFrame(rows).unique(subset=["date"]).sort("date")


if __name__ == "__main__":
    df = fetch_dvol("BTC")
    print(f"Fetched {len(df)} rows ({df['date'].min()} to {df['date'].max()})")
    print(df.head(5))
    print("...")
    print(df.tail(5))
