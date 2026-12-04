Stock market without the AI trade
=================================

Is the stock market without the AI trade like the 1970s? A floor and a ceiling from free data. Plan: [docs/plan.md](docs/plan.md). Draft post: `../stagflation.md`.

Run
---

    poetry install
    poetry run python run.py

Method
------

| Step | What | Assumes |
|---|---|---|
| Subtraction | Index return minus the AI basket's prior-month weight times its return, rescaled | AI lifted nothing outside the basket (floor on AI's effect) |
| Hedge | From that, remove hedge ratio times the basket's return above Treasury bills | All shared movement is AI, and the basket would otherwise earn the bill rate (ceiling on AI's effect) |

- Hedge ratio: exponentially weighted recursive least squares with a constant. The ratio used in month t is learned from months before t.
- Three versions of "the rest": S&P 500 without the basket, equal-weight S&P 500, six sectors with little AI.
- Everything is deflated by consumer prices and compared with the S&P Composite from Jan 1973.
- Growth: real GDP growth minus the Fed Board's published contribution of AI-related investment, net of computer imports.

Outputs
-------

| Output | Shows |
|---|---|
| `figures/stag1_real_equity.png` | S&P 500, the rest of the market under both assumptions (shaded range), and the 1970s |
| `figures/stag2_gdp.png` | Real GDP growth with and without AI-related investment (net of imports), by quarter, with consumer-price inflation |
| Printed | Levels and yearly growth for every line, the basket's index share, hedge ratios, the hedge at two other spans, and the growth table by year |

Data
----

| Source | Series | Used for |
|---|---|---|
| Yahoo (yfinance) | Monthly prices; `SPY` top holdings and sector weights | Returns and today's index weights |
| FRED public CSV | `CPIAUCSL`, `TB3MS` | Inflation adjustment, cash rate |
| Federal Reserve Board figure data (FEDS Note, 17 Jul 2026) | AI-investment contributions to GDP growth, 2022 Q1 to 2026 Q1 | Growth without AI investment |
| FRED public CSV | `A191RL1Q225SBEA` | Real GDP growth |
| Shiller spreadsheet | Real total-return price | 1970s line only (Yahoo's monthly S&P history starts in 1985 and has no dividends) |

Files
-----

| File | Contents |
|---|---|
| `config.toml` | Every parameter, ticker and series ID |
| `data.py` | Downloads |
| `curves.py` | Basket return, subtraction, hedge, deflation |
| `growth.py` | GDP growth minus the AI-investment contribution; second figure |
| `rls.py` | Recursive least squares; identical copy of `../kalman/rls.py`, kept so this folder runs on its own |
| `run.py` | Builds every line, saves the figure, prints results |

Caveats
-------

- The two lines bound the answer; price data does not say where the truth sits between them.
- The growth figure removes AI investment's direct contribution only, and inflation is not adjusted for AI.
- The Fed file is a fixed snapshot ending 2026 Q1, on mid-2026 GDP data; growth here is the latest revision.
- Today's index weights are walked back by relative price, which ignores buybacks. Checked once against the ex-Mag7 fund XMAG: same 25-month return, under 1 basis point a month apart (check not in this code).
- The hedge span (60 months) was fixed after seeing 24, 60 and 120; all three are printed.
- October 2025 consumer prices were never published; that month is skipped.
