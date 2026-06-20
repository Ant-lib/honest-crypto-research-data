"""
fetch_defillama.py — Fetch stablecoin supply from DefiLlama.

Endpoint: https://stablecoins.llama.fi/stablecoincharts/all
No API key required.  Data from ~2017.

The totalCirculatingUSD.peggedUSD field gives aggregate USD-pegged stablecoin
supply.  Useful for building a stablecoin supply ratio (SSR = crypto market cap
÷ stablecoin supply) as a "dry powder" indicator.

Verdict [tested]: stablecoin-supply growth as a directional signal is
test-negative — no held-out edge.
"""

import httpx
import polars as pl
from datetime import date, datetime


def fetch_stablecoin_supply() -> pl.DataFrame:
    """Fetch daily total USD stablecoin supply from DefiLlama.

    Returns a DataFrame with columns [date, stablecoin_supply_usd].
    """
    url = "https://stablecoins.llama.fi/stablecoincharts/all"
    resp = httpx.get(url, timeout=60)
    resp.raise_for_status()
    data = resp.json()

    rows = []
    for entry in data:
        ts = entry.get("date")
        supply = entry.get("totalCirculatingUSD", {}).get("peggedUSD")
        if ts is not None and supply is not None:
            rows.append({
                "date": datetime.utcfromtimestamp(int(ts)).date(),
                "stablecoin_supply_usd": float(supply),
            })

    return pl.DataFrame(rows).unique(subset=["date"]).sort("date")


if __name__ == "__main__":
    df = fetch_stablecoin_supply()
    print(f"Fetched {len(df)} rows ({df['date'].min()} to {df['date'].max()})")
    print(df.head(5))
    print("...")
    print(df.tail(5))
