# Methodology: The $0 Viability Check

This document describes the cheap, disposable signal-evaluation discipline that
this repository uses to judge every free data source before investing days into
a full pipeline.

The method is simple, but it is the rare part — most "awesome crypto data"
lists never test whether the data predicts anything. This one does.

## The core idea

Before building a full backtest, write a **~30-minute throwaway script** that
pulls a representative sample of a data source and answers **one question**:

> *Does any signal derivable from this data carry held-out,
> cost-surviving, beta-stripped directional edge?*

If the cheap check is negative, you have falsified the data class for ~$0
instead of losing days building a pipeline around it.

## Rules that make the answer honest

### 1. No lookahead

- Rolling statistics use **past-only** windows. A 90-day z-score on day *t*
  uses days *t−90* through *t−1*, never day *t*.
- If the source revises values after publication (e.g., Coin Metrics exchange
  flow `flash` status), **lag the input by at least one day** to avoid using
  data that wasn't available when the decision would have been made.
- Any signal involving future information — even one day — invalidates the
  entire check.

### 2. Train / validation / test split (do not cherry-pick)

Split the data **chronologically** into three segments before looking at any
signal:

| Split       | Typical allocation | Purpose                            |
|-------------|--------------------|------------------------------------|
| Train       | ~50%               | Fit parameters, explore thresholds |
| Validation  | ~25%               | Select among candidate signals     |
| Test        | ~25%               | Final judge — look ONCE            |

The test column is a **sealed envelope**. You do **not** scan the test results
for multiple candidates and pick the best — that is the multiple-testing trap.
The procedure is:

1. Explore freely on train.
2. Pick the best variant on validation.
3. Report test for that one variant.

If you run many variants and report only the best test result, you are
curve-fitting to the test set. The result is meaningless.

### 3. Separate signal from beta

For every candidate, report **all three** of these on each split:

| Metric          | What it tells you                                    |
|-----------------|------------------------------------------------------|
| **Long-flat**   | Go long when signal says "up," flat otherwise        |
| **Long-short**  | Go long on "up," go short on "down" (beta-stripped)  |
| **Buy-and-hold**| The market return over the same period                |

A long-flat signal that returns +40% when buy-and-hold returned +45% is
**beta, not edge**. The long-short result strips out the market drift and shows
whether the signal has actual directional information.

### 4. Cost-adjust

Apply a configurable per-side cost (default: 6 bps for perps, ~12 bps
round-trip) on every position change. Many signals that look marginal before
costs are negative after — this catches them early.

### 5. The coincident-metric tell

The single most common failure mode for "promising" crypto indicators:

> **Great full-sample Sharpe + negative out-of-sample Sharpe = a coincident
> oscillator drawn on price, not a predictor.**

MVRV, NVT, Fear & Greed, and most social-sentiment metrics follow this
pattern. They correlate beautifully with price in-sample because they *are*
price (or are derived from components that track price). They have no
predictive content.

If you see this pattern, stop. The signal is coincident, and no amount of
parameter tuning will fix it.

## What counts as a pass?

There is no universal threshold — it depends on your cost structure,
risk tolerance, and intended use. But a reasonable minimum bar for a
standalone directional signal on crypto perps is:

- **Test Sharpe > 0** on the long-short variant (beta-stripped).
- **Test return > buy-and-hold** on long-flat (it must beat passive).
- The result survives **reasonable cost assumptions** (not zero-cost fantasy).
- The signal is **not sparse** (enough trades to be statistically meaningful;
  a handful of trades over 5 years tells you nothing).

Most free crypto data sources fail this bar. That is the honest finding, and
it is more valuable than a curated list of "alpha signals" that don't work.

## The viability template

The file [`examples/viability_template.py`](examples/viability_template.py)
implements this exact discipline as a copy-paste-adaptable script. It:

1. Fetches a daily signal series.
2. Joins it to a daily price series (from Binance or any source).
3. Builds a candidate signal using the no-lookahead rules above.
4. Computes annualized Sharpe (`mean / std × √365`) on daily net returns,
   with configurable per-side cost in bps on turnover.
5. Reports results for long-flat, long-short, and buy-and-hold across
   train / validation / test / full-sample.

To evaluate a new data source, copy the template, replace the fetch function,
define your signal logic, and run. The split, cost, and reporting machinery
stays the same.

## References

- López de Prado, M. (2018). *Advances in Financial Machine Learning.* Ch. 7,
  "Cross-Validation in Finance" — on why chronological splits are mandatory.
- Bailey, D. H. & López de Prado, M. (2014). "The Deflated Sharpe Ratio" —
  on adjusting for multiple testing when comparing strategies.
- Bhambhwani, S. et al. (2023). "Do Crypto Fundamentals Drive Cryptocurrency
  Prices?" *Management Science.* — academic evidence that on-chain "valuation"
  metrics are largely coincident with price.
