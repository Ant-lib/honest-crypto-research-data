# Free Crypto Research Data Sources — Detailed Directory

Last verified: **June 2026** (all endpoints confirmed live).

Each entry documents: what the source provides, free vs. paid, backfill depth,
authentication requirements, an access snippet, and an honest signal verdict.

Verdicts are marked **[tested]** (independently evaluated with the $0 viability
method from [METHODOLOGY.md](METHODOLOGY.md)) or **[documented]** (from
published academic/source literature, not independently re-verified here).

---

## Price / Market Structure

### Binance Public Data Dumps

| Field         | Detail                                                    |
|---------------|-----------------------------------------------------------|
| **URL**       | `https://data.binance.vision`                             |
| **What**      | Spot & USDⓈ-M perpetual klines (OHLCV), funding rates   |
| **Free?**     | Yes, fully free                                           |
| **API key?**  | No                                                        |
| **Backfill**  | Full history (since each symbol's listing)                |
| **Format**    | Daily ZIP archives containing CSV                         |

The bedrock OHLCV + funding source for crypto backtesting. Complete, free,
reliable, and maintained by the exchange itself.

**Access:**
```
# Browse the directory:
https://data.binance.vision/?prefix=data/futures/um/daily/klines/BTCUSDT/1d/

# Download a specific day:
https://data.binance.vision/data/futures/um/daily/klines/BTCUSDT/1d/BTCUSDT-1d-2024-01-01.zip
```

**Signal verdict:** N/A — this is the price data itself, not an indicator.

---

### Binance Futures Metrics (OI + Long/Short Ratios)

| Field         | Detail                                                    |
|---------------|-----------------------------------------------------------|
| **URL**       | `https://data.binance.vision/?prefix=data/futures/um/daily/metrics/` |
| **What**      | Open interest + top-trader long/short ratios, 5-min snapshots |
| **Free?**     | Yes, fully free                                           |
| **API key?**  | No                                                        |
| **Backfill**  | Full history via daily dumps (REST API is ~30-day only)   |
| **Caveat**    | Long/short ratios are sparse/blank before 2021 and through much of 2022 |

Important distinction: the Binance REST API (`/futures/data/openInterestHist`)
only retains ~30 days. The **data dumps** at `data.binance.vision` have full
history. Always use the dumps for backtesting.

**Access:**
```
# Browse available symbols:
https://data.binance.vision/?prefix=data/futures/um/daily/metrics/

# Download:
https://data.binance.vision/data/futures/um/daily/metrics/BTCUSDT/BTCUSDT-metrics-2024-01-01.zip
```

**Signal verdict [tested]:** Open interest as a standalone directional signal
shows no out-of-sample edge. Academic literature (BIS, 2023) also rejects OI
as directional information for crypto perps. Long/short ratios are even weaker
due to data sparsity.

---

## On-Chain — Coin Metrics Community (best free on-chain source)

| Field         | Detail                                                    |
|---------------|-----------------------------------------------------------|
| **Base URL**  | `https://community-api.coinmetrics.io/v4/timeseries/asset-metrics` |
| **What**      | On-chain metrics for BTC, ETH, and other assets (daily)   |
| **Free?**     | Yes — Community tier                                      |
| **API key?**  | **No** (no registration required)                         |
| **Rate limit**| ~6,000 requests per 20 seconds                            |
| **Backfill**  | To 2011+ depending on metric and asset                    |

### Free metrics

| Metric ID        | Name                  | BTC from  | Notes                     |
|------------------|-----------------------|-----------|---------------------------|
| `CapMVRVCur`     | MVRV ratio            | 2012      |                           |
| `FlowInExNtv`    | Exchange inflow (native) | 2011   | Status: `flash` (revised) |
| `FlowOutExNtv`   | Exchange outflow (native)| 2011   | Status: `flash` (revised) |
| `FlowInExUSD`    | Exchange inflow (USD) | 2011      | Status: `flash` (revised) |
| `FlowOutExUSD`   | Exchange outflow (USD)| 2011      | Status: `flash` (revised) |
| `AdrActCnt`      | Active addresses      | 2009      |                           |
| `TxCnt`          | Transaction count     | 2009      |                           |
| `CapMrktCurUSD`  | Market cap (USD)      | 2010      |                           |
| `PriceUSD`       | Price (USD)           | 2010      |                           |
| `HashRate`        | Hash rate             | 2009      |                           |

### PRO-only (NOT free)

| Metric ID        | Name                  | Notes                         |
|------------------|-----------------------|-------------------------------|
| `CapRealUSD`     | Realized cap          | Needed for realized-cap ratios|
| `NVTAdj`/`NVTAdj90` | NVT ratio         | The most-cited on-chain ratio |
| `FeeTotUSD`      | Total fees (USD)      |                               |

**SOPR does not exist in the Coin Metrics catalog at all** — not free, not
paid. Repos that list SOPR via CM are wrong.

### Look-ahead caveat

Exchange flow values carry a `status: flash` field, meaning the initially
published value is provisional and revised later. If you backtest on today's
stored values for a past date, you are using information that wasn't available
at decision time. **Lag flow inputs by at least 1 day.**

**Access:**
```python
import httpx

url = "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics"
params = {
    "assets": "btc",
    "metrics": "CapMVRVCur,FlowInExNtv,FlowOutExNtv",
    "start_time": "2024-01-01",
    "end_time": "2024-01-31",
    "frequency": "1d",
}
data = httpx.get(url, params=params).json()["data"]
```

**Signal verdict [tested]:** Every free on-chain signal — exchange net-flow,
MVRV, active-address momentum — is test-negative or pure beta on BTC and ETH
(2019–2026). MVRV is a coincident oscillator: great full-sample correlation
with price, negative out-of-sample Sharpe. Exchange flows have academic support
(Ahn & Kim, 2024) for predicting **volatility, not direction** — and BTC's
own flow doesn't predict BTC price. Active-address momentum is pure beta
(matches buy-and-hold, no excess return).

---

## On-Chain — Free Supplements

### blockchain.com Charts (BTC only)

| Field         | Detail                                                    |
|---------------|-----------------------------------------------------------|
| **Base URL**  | `https://api.blockchain.info/charts/<slug>?timespan=all&format=json` |
| **What**      | BTC network stats (hash rate, miners revenue, tx count, etc.) |
| **Free?**     | Yes                                                       |
| **API key?**  | No                                                        |
| **Backfill**  | To 2009                                                   |

Available slugs: `hash-rate`, `miners-revenue`, `n-transactions`,
`transaction-fees-usd`, `n-unique-addresses`, `market-cap`, `difficulty`,
`mempool-size`.

**Not available:** `nvt` and `mvrv` slugs do not exist on blockchain.com.

Useful for filling gaps that Coin Metrics PRO covers but Community doesn't.

**Access:**
```python
import httpx

url = "https://api.blockchain.info/charts/hash-rate?timespan=all&format=json"
data = httpx.get(url).json()["values"]  # [{"x": unix_ts, "y": value}, ...]
```

**Signal verdict [documented]:** Hash rate, mining revenue, and transaction
count track network growth but are coincident with price at best. No published
evidence of directional predictive power.

---

### DefiLlama (Stablecoin Supply, TVL)

| Field         | Detail                                                    |
|---------------|-----------------------------------------------------------|
| **URL**       | `https://stablecoins.llama.fi/stablecoincharts/all` (stablecoins) |
|               | `https://api.llama.fi/v2/historicalChainTvl/<chain>` (TVL)       |
| **What**      | Aggregate stablecoin supply (USD-pegged); chain TVL       |
| **Free?**     | Yes                                                       |
| **API key?**  | No                                                        |
| **Backfill**  | ~2017 (stablecoins), varies by chain (TVL)                |

The `totalCirculatingUSD.peggedUSD` field gives aggregate USD-pegged stablecoin
supply. Useful for building a Stablecoin Supply Ratio (SSR = crypto market cap
÷ stablecoin supply) as a "dry powder" or "money on the sidelines" indicator.

**Access:**
```python
import httpx

data = httpx.get("https://stablecoins.llama.fi/stablecoincharts/all").json()
# Each entry: {"date": unix_ts, "totalCirculatingUSD": {"peggedUSD": float}}
```

**Signal verdict [tested]:** Stablecoin supply growth rate as a directional
signal for BTC/ETH is test-negative. The narrative ("stablecoins flowing in =
buying pressure") doesn't survive out-of-sample evaluation.

---

## Volatility / Options

### Deribit DVOL (Crypto Implied Volatility Index)

| Field         | Detail                                                    |
|---------------|-----------------------------------------------------------|
| **Endpoint**  | `https://www.deribit.com/api/v2/public/get_volatility_index_data` |
| **What**      | 30-day implied volatility index (BTC & ETH), daily OHLC   |
| **Free?**     | Yes                                                       |
| **API key?**  | No (public endpoint)                                      |
| **Backfill**  | From ~2021-04                                             |

DVOL is the crypto equivalent of the VIX — a 30-day at-the-money implied
volatility index derived from Deribit options.

**Access:**
```python
import httpx

url = "https://www.deribit.com/api/v2/public/get_volatility_index_data"
params = {
    "currency": "BTC",
    "resolution": 86400,  # daily
    "start_timestamp": 1704067200000,  # 2024-01-01
    "end_timestamp": 1706745600000,    # 2024-02-01
}
data = httpx.get(url, params=params).json()["result"]["data"]
# Each candle: [timestamp_ms, open, high, low, close]
```

**Signal verdict [tested]:** The variance risk premium (VRP = DVOL − realized
vol) as a perp directional signal was the one free source with a faint positive
held-out result. However, the signal is too weak and too sparse (monthly
granularity, only since 2021) to clear a practical trading bar. Interesting
for research, not for production.

---

### Deribit Options Chains (Forward-Only)

| Field         | Detail                                                    |
|---------------|-----------------------------------------------------------|
| **Endpoint**  | Deribit public API (multiple endpoints for instruments, order book) |
| **What**      | Full options chains: IV, Greeks, OI for all strikes/expiries |
| **Free?**     | Yes                                                       |
| **API key?**  | No (public endpoints)                                     |
| **Backfill**  | **None** — current snapshot only (no deep history)        |

Good for building a forward-accruing options data logger. You can capture
daily snapshots and build your own historical database over time.

**Signal verdict [tested]:** The documented options variance premium (selling
vol, buying realized) is **net-negative after costs** when delta-hedged on
crypto. ATM straddle delta-hedged returns approximately −$431/month (Sharpe
−0.67); OTM 25Δ puts are similarly negative. The "naked straddle edge" in
some publications is a terminal-displacement artifact.

---

### Tardis.dev (Historical Options Data)

| Field         | Detail                                                    |
|---------------|-----------------------------------------------------------|
| **URL**       | `https://tardis.dev`                                      |
| **What**      | Historical Deribit options chains (IV, Greeks, OI)        |
| **Free?**     | **First-of-month** snapshots: free, no key, 2019→        |
|               | Dense daily history: ~$200 one-time (Starter tier)        |
| **Backfill**  | 2019 to present                                           |

The $0 path to a monthly options backtest. Free first-of-month chains give
you ~84 monthly snapshots (2019–2026) — enough for a viability check, not
enough for a robust backtest.

**Signal verdict:** See Deribit DVOL and options chains above. The variance
premium finding (net-negative after costs) was confirmed using Tardis data.

---

## Sentiment / Macro

### alternative.me Fear & Greed Index

| Field         | Detail                                                    |
|---------------|-----------------------------------------------------------|
| **URL**       | `https://api.alternative.me/fng/?limit=0&format=json`    |
| **What**      | Daily composite sentiment score 0–100, BTC-centric       |
| **Free?**     | Yes                                                       |
| **API key?**  | No                                                        |
| **Backfill**  | Since 2018-02                                             |

Components: price volatility, momentum, volume, social media mentions,
dominance, and (historically) surveys.

**Access:**
```python
import httpx

data = httpx.get("https://api.alternative.me/fng/?limit=0&format=json").json()["data"]
# Each entry: {"value": "23", "value_classification": "Extreme Fear",
#              "timestamp": "1718496000"}
```

**Signal verdict [tested]:** A coincident oscillator, not a predictor. The
index is built from components that track or derive from price, so it
correlates beautifully in-sample and fails out-of-sample. Specific findings:
- "Extreme greed marks tops → short" fails because euphoria persists through
  trends; short signals during bull runs are disastrous.
- "De-risk in greed" underperforms buy-and-hold.
- "Buy extreme fear" has marginal long-flat support but is pure beta — it just
  re-enters the market after drawdowns and rides the recovery.

---

### yfinance (Macro Cross-Asset)

| Field         | Detail                                                    |
|---------------|-----------------------------------------------------------|
| **What**      | DXY, 10Y yield, credit spreads, S&P 500, VIX            |
| **Free?**     | Yes (Yahoo Finance, via `yfinance` Python package)        |
| **API key?**  | No                                                        |
| **Backfill**  | Decades (depends on ticker)                               |
| **Tickers**   | `DX-Y.NYB` (DXY), `^TNX` (10Y), `HYG` (credit), `^GSPC` (S&P), `^VIX` |

Not crypto-native, but useful for building macro risk-on/risk-off composites.

**Access:**
```python
import yfinance as yf

dxy = yf.download("DX-Y.NYB", start="2019-01-01")
```

**Signal verdict [tested]:** A macro risk-on/off composite (e.g., "USD weak +
yields falling + credit tight = risk-on") is a real, orthogonal signal to
crypto-native indicators. However, it is too weak to matter alone — a
composite of DXY + TNX + HYG reached a validation Sharpe of ~0.56 on BTC,
which is statistically and practically insufficient for standalone use.
Potentially useful as one input in a multi-signal ensemble, but not as a
primary driver.

---

## Paid / Rejected Sources

These are documented so you don't waste time discovering they're inaccessible.

| Source            | Status           | Notes                                 |
|-------------------|------------------|---------------------------------------|
| **Glassnode**     | Paid only        | No free API. Studio has limited free charts, no export. |
| **CryptoQuant**   | Paid only        | No free API tier.                     |
| **Nansen**        | Paid only        | Wallet/label data; enterprise pricing.|
| **Santiment**     | Free tier capped | Hard limit of ~1 year backfill on free tier — useless for backtesting. |
| **Amberdata**     | Enterprise/quote | No public pricing; requires sales call.|
| **Kaiko**         | Enterprise/quote | Same as Amberdata — opaque pricing.   |

---

## Summary Table

| Source               | Free? | Key? | Backfill   | Directional edge? |
|----------------------|-------|------|------------|--------------------|
| Binance klines       | Yes   | No   | Full       | N/A (price data)   |
| Binance OI/L-S       | Yes   | No   | Full       | No [tested]        |
| Coin Metrics (MVRV)  | Yes   | No   | 2012       | No [tested]        |
| Coin Metrics (flows) | Yes   | No   | 2011       | No [tested]        |
| blockchain.com       | Yes   | No   | 2009       | No [documented]    |
| DefiLlama            | Yes   | No   | 2017       | No [tested]        |
| Deribit DVOL         | Yes   | No   | 2021       | Faint [tested]     |
| Deribit chains       | Yes   | No   | Forward    | Net-neg [tested]   |
| Tardis (monthly)     | Yes   | No   | 2019       | See DVOL           |
| Fear & Greed         | Yes   | No   | 2018       | No [tested]        |
| yfinance macro       | Yes   | No   | Decades    | Too weak [tested]  |
| Glassnode            | No    | —    | —          | —                  |
| CryptoQuant          | No    | —    | —          | —                  |
| Santiment (free)     | ~1yr  | Yes  | ~1yr       | Unusable           |
