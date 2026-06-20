# honest-crypto-research-data

**A skeptical, verified directory of free crypto data sources for systematic
research — with honest signal verdicts.**

## Thesis

The free crypto data is real and accessible. The **edge** the marketing
promises is mostly not.

Most "on-chain / sentiment indicators" are coincident oscillators on price —
they look great in-sample and fail out-of-sample. This repo maps the free
sources honestly and shows you the $0 method to check any of them yourself
before you build.

## The directory (June 2026)

Every endpoint below was verified live as of June 2026. Full details, access
snippets, and honest signal verdicts are in [SOURCES.md](SOURCES.md).

| Source               | Free | Key | Backfill | Directional edge?  | Details |
|----------------------|------|-----|----------|--------------------|---------|
| Binance klines/funding | Yes | No  | Full     | N/A (price data)   | [link](SOURCES.md#binance-public-data-dumps) |
| Binance OI/L-S ratios  | Yes | No  | Full     | No [tested]        | [link](SOURCES.md#binance-futures-metrics-oi--longshort-ratios) |
| Coin Metrics MVRV      | Yes | No  | 2012     | No [tested]        | [link](SOURCES.md#on-chain--coin-metrics-community-best-free-on-chain-source) |
| Coin Metrics flows     | Yes | No  | 2011     | No [tested]        | [link](SOURCES.md#on-chain--coin-metrics-community-best-free-on-chain-source) |
| blockchain.com         | Yes | No  | 2009     | No [documented]    | [link](SOURCES.md#blockchaincom-charts-btc-only) |
| DefiLlama stablecoins  | Yes | No  | 2017     | No [tested]        | [link](SOURCES.md#defillama-stablecoin-supply-tvl) |
| Deribit DVOL           | Yes | No  | 2021     | Faint [tested]     | [link](SOURCES.md#deribit-dvol-crypto-implied-volatility-index) |
| Deribit options chains | Yes | No  | Forward  | Net-negative [tested] | [link](SOURCES.md#deribit-options-chains-forward-only) |
| Tardis (monthly free)  | Yes | No  | 2019     | See DVOL           | [link](SOURCES.md#tardisdev-historical-options-data) |
| Fear & Greed Index     | Yes | No  | 2018     | No [tested]        | [link](SOURCES.md#alternativeme-fear--greed-index) |
| yfinance macro         | Yes | No  | Decades  | Too weak [tested]  | [link](SOURCES.md#yfinance-macro-cross-asset) |

**Paid / rejected:** Glassnode, CryptoQuant, Nansen (paid only); Santiment
(~1yr free cap); Amberdata, Kaiko (enterprise/opaque). See
[SOURCES.md](SOURCES.md#paid--rejected-sources).

## What makes this different

Most "awesome crypto data" lists tell you *where* the data is. They don't tell
you whether it's **useful**.

This repo includes:

1. **Honest, tested verdicts** for every free source — does this data carry
   real out-of-sample directional edge, or is it marketing? Most don't.
2. **The $0 viability-check method** — a disciplined, cheap way to evaluate any
   new data source before investing days into a pipeline. See
   [METHODOLOGY.md](METHODOLOGY.md).
3. **Working code** to fetch each source and run the evaluation. See
   [`examples/`](examples/).

## Quick start

```bash
pip install httpx polars

# Run the viability template (evaluates Fear & Greed by default):
python examples/viability_template.py

# Fetch Coin Metrics on-chain data:
python examples/fetch_coinmetrics.py

# Fetch DefiLlama stablecoin supply:
python examples/fetch_defillama.py

# Fetch Deribit DVOL:
python examples/fetch_dvol.py
```

To evaluate a new data source: copy `examples/viability_template.py`, replace
the `fetch_signal()` and `make_signal()` functions, and run. The split, cost
model, and reporting machinery stays the same.

## Repo structure

```
honest-crypto-research-data/
├── README.md              # This file — thesis + directory + quick start
├── SOURCES.md             # Full per-source detail: endpoint, access, verdict
├── METHODOLOGY.md         # The $0 viability-check discipline
├── examples/
│   ├── viability_template.py   # Core artifact: generic signal evaluator
│   ├── fetch_coinmetrics.py    # Coin Metrics Community API
│   ├── fetch_defillama.py      # DefiLlama stablecoin supply
│   ├── fetch_fear_greed.py     # alternative.me Fear & Greed
│   └── fetch_dvol.py           # Deribit DVOL
├── requirements.txt       # httpx, polars
├── LICENSE                # MIT (code); data under each source's terms
└── .gitignore
```

## Verdict methodology

Every source marked **[tested]** was evaluated using the discipline described
in [METHODOLOGY.md](METHODOLOGY.md):

- Chronological train / validation / test split (no peeking).
- No lookahead — rolling past-only windows, lagged inputs for revised data.
- Cost-adjusted (6 bps per side for perps).
- Beta-stripped — long-flat AND long-short results reported.
- The "coincident tell": great full-sample Sharpe + negative test Sharpe = an
  oscillator, not a predictor.

Sources marked **[documented]** have their verdict from published academic
literature, not independently re-verified here.

## Contributing

Found a free data source we missed? The bar for inclusion:

1. It must be **actually free** (not "free trial" or "free with 1-year cap").
2. It must have **meaningful backfill** (at least 2–3 years).
3. Include a working access snippet and an honest assessment of whether the
   data carries predictive value (or just state "not evaluated").

## Disclaimer

This repository is for **educational and research purposes only**. Nothing
here constitutes financial advice, investment recommendations, or trading
signals. The authors are not licensed financial advisors. Past performance of
any indicator or signal does not predict future results. Crypto markets are
volatile and you can lose your entire investment. Do your own research. The
data accessed through documented APIs remains the property of each respective
provider and is subject to their terms of service. This repo does not
redistribute any data.

## License

Code and documentation: [MIT](LICENSE). Data accessed through documented APIs
is subject to each provider's own terms.
