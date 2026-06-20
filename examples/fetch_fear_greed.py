"""
fetch_fear_greed.py — Fetch Crypto Fear & Greed Index from alternative.me.

Endpoint: https://api.alternative.me/fng/?limit=0&format=json
No API key required.  Daily values since 2018-02.  BTC-centric.

The index is 0–100 (0 = extreme fear, 100 = extreme greed).  It is built from
price volatility, momentum, volume, social media, and surveys — most of which
are derived from or coincident with price.

Verdict [tested]: coincident oscillator, no held-out directional edge.  The
"extreme greed marks tops → short" story fails because euphoria persists
through trends; "de-risk in greed" underperforms buy-and-hold.
"""

import httpx
import polars as pl
from datetime import date


def fetch_fear_greed() -> pl.DataFrame:
    """Fetch the full history of the Crypto Fear & Greed Index.

    Returns a DataFrame with columns [date, fear_greed].
    """
    url = "https://api.alternative.me/fng/?limit=0&format=json"
    resp = httpx.get(url, timeout=30)
    resp.raise_for_status()
    data = resp.json()["data"]

    rows = [
        {
            "date": date.fromtimestamp(int(d["timestamp"])),
            "fear_greed": int(d["value"]),
        }
        for d in data
    ]
    return pl.DataFrame(rows).unique(subset=["date"]).sort("date")


if __name__ == "__main__":
    df = fetch_fear_greed()
    print(f"Fetched {len(df)} rows ({df['date'].min()} to {df['date'].max()})")
    print(df.head(5))
    print("...")
    print(df.tail(5))
