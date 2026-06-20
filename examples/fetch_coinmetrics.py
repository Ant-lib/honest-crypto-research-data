"""
fetch_coinmetrics.py — Fetch free on-chain metrics from Coin Metrics Community API.

Endpoint: https://community-api.coinmetrics.io/v4/timeseries/asset-metrics
No API key required.  Rate limit: ~6000 req / 20 sec.

Free metrics include: CapMVRVCur (MVRV), FlowInExNtv, FlowOutExNtv,
FlowInExUSD, FlowOutExUSD, AdrActCnt, TxCnt, CapMrktCurUSD, PriceUSD,
HashRate.

PRO-only (not free): CapRealUSD (realized cap), NVTAdj/NVTAdj90, FeeTotUSD.
SOPR does not exist in CM at all.

Caveat: exchange flow values carry status "flash" (provisional) and are revised
later.  For honest backtesting, lag flow inputs by at least 1 day.
"""

import httpx
import polars as pl
from datetime import date

BASE = "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics"


def fetch_coinmetrics(
    asset: str = "btc",
    metrics: list[str] | None = None,
    start: date = date(2019, 1, 1),
    end: date = date(2026, 6, 1),
) -> pl.DataFrame:
    """Fetch daily metrics from Coin Metrics Community (free, no key).

    Returns a DataFrame with columns [date, <metric1>, <metric2>, ...].
    """
    if metrics is None:
        metrics = ["CapMVRVCur", "FlowInExNtv", "FlowOutExNtv", "AdrActCnt"]

    all_rows: list[dict] = []
    next_page: str | None = None

    while True:
        params: dict = {
            "assets": asset,
            "metrics": ",".join(metrics),
            "start_time": start.isoformat(),
            "end_time": end.isoformat(),
            "frequency": "1d",
            "page_size": 10000,
        }
        if next_page:
            params["next_page_token"] = next_page

        resp = httpx.get(BASE, params=params, timeout=30)
        resp.raise_for_status()
        body = resp.json()

        for row in body.get("data", []):
            parsed = {"date": date.fromisoformat(row["time"][:10])}
            for m in metrics:
                val = row.get(m)
                parsed[m] = float(val) if val is not None else None
            all_rows.append(parsed)

        next_page = body.get("next_page_token")
        if not next_page:
            break

    return pl.DataFrame(all_rows).sort("date")


if __name__ == "__main__":
    df = fetch_coinmetrics("btc", ["CapMVRVCur", "FlowInExNtv", "FlowOutExNtv"])
    print(f"Fetched {len(df)} rows")
    print(df.head(5))
    print("...")
    print(df.tail(5))
