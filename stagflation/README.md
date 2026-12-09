What was the trend-following industry holding in 2026?
======================================================

| Item | Detail |
|---|---|
| Current work | The BTOP50 managed-futures index on seven sector trend factors built from 41 futures, read two ways: predicted (RLS, earlier days only) and smoothed (both sides of each day). `btop.py` |
| Plan | [docs/plan.md](docs/plan.md): model, results, open issues, what was tested |
| Post | Draft in `../trend.md` (preview `../trend.html`) |
| Also here | Two earlier studies that the post will not use: three sell-offs (`run_selloffs.py`) and the stock market without the AI trade (`run.py`) |

Run
---

    # Current work. Needs the private live repo: its Python, futures store, BTOP50 loader, VX curve and RLS step.
    cd ~/Desktop/live && PYTHONPATH=.:scratch:scratch/tmp .direnv/python-3.14/bin/python ~/gits/jason137.github.io/stagflation/btop.py

    # Earlier studies. Free data only.
    poetry install
    poetry run python run_selloffs.py
    poetry run python run.py

Current work: `btop.py`
-----------------------

`btop.py` holds the regressions and the report; `btop_factors.py` builds the trend and carry factors and the VIX gate; `btop_plots.py` draws the figures; `btop_names.py` holds the shared names.

| Piece | Definition |
|---|---|
| Target | BTOP50 daily return above Treasury bills |
| Factors | Seven sectors (equities, rates, currencies, energy, metals, CME ag, ICE softs); each is the equal-risk average of a trend strategy on its futures |
| Trend rule | Position = sign of the trailing 250-day return, sized to 10% volatility; both known the day before |
| Predicted | RLS with a 60-day half-life, same day and one lag; loadings for day t use days before t |
| Smoothed | Least squares around each day, weights halving every 60 days on both sides |
| Check | The one-sided version of smoothed equals RLS after its daily update |
| Faster trend (second stage) | One factor: all 41 markets on the average of the 60 and 120-day rules. It is first hedged against the seven slow factors, then the first stage's error is regressed on it (partialling out, Frisch-Waugh-Lovell), so the slow loadings and contributions do not change. Printed, not in the figures. Groups are set in `[btop.fast.groups]` |
| By sector, both speeds | Each sector's slow contribution plus its markets' share of the hedged faster factor. Does not depend on which stage goes first (to within 0.1, smoothed); the script checks it adds back to the two stages |
| Carry (comparison only) | Two extra factors, commodity and financial: long a market whose front contract settles above the second, short when below; sized like the trend rule. Printed beside the main model, not in the figures |
| Parameters | `config.toml`, tables `[btop]`, `[btop.sectors]`, `[btop.windows]`, `[btop.fixed_windows]`, `[btop.fast]`, `[btop.carry]` |

| Output | Shows |
|---|---|
| `figures/btop4_risk.png` | In the post: risk carried by each sector's trend positions through 2026, predicted and smoothed |
| `figures/btop3_drawdown.png` | In the post: the drawdown day by day from the Oct 12 peak, by sector |
| `figures/btop1_index.png` | The index in 2026 against the part the trend factors (slow and faster) account for, under both readings |
| `figures/btop2_loadings.png` | Energy loading predicted against smoothed; all seven sectors smoothed |
| Printed | Fit, risk by sector, fixed-loading regressions by period, attribution by period for both readings, with the faster-trend stage and with carry, loadings on key dates, the trend and carry rules' positions |

The earlier studies' figures are not kept in `figures/`; their scripts redraw them. A volatility-spread panel is drawn in the live repo (`scratch/vx_stress_sheet.py`) and is not copied here.

Earlier study: three sell-offs (`run_selloffs.py`)
--------------------------------------------------

What each asset did in 2022, 2025 and 2026 against what its sensitivity to stocks implied; and RLS against rolling OLS.

| File | Contents |
|---|---|
| `panel.py` | Daily panel: S&P 500 return and nine asset moves from Yahoo and FRED |
| `sensitivity.py`, `rolling.py` | RLS and rolling OLS behind one function, checked against direct least squares |
| `fingerprint.py` | Expected against actual moves per sell-off, early-read test; `figures/sell1_paths.png`, `figures/sell3_dial.png` |
| `compare.py` | Three measures of RLS against rolling OLS at four spans; `figures/sell2_estimators.png` |

Earlier study: the stock market without the AI trade (`run.py`)
---------------------------------------------------------------

| File | Contents | Figure |
|---|---|---|
| `curves.py` | The S&P 500 without the Mag7: subtraction (floor) and RLS hedge (ceiling), after inflation | `stag1_real_equity.png` |
| `growth.py` | GDP growth minus the Fed's published AI-investment contribution | `stag2_gdp.png` |
| `score.py`, `score_weekly.py` | Equity score against its own history, monthly and weekly | `stag3_equity_score.png`, `stag4_equity_score_weekly.png` |
| `vol_response.py` | VIX response to falls in stocks since 1994 | `stag5_vol_response.png` |
| `decomp.py` | Weekly factor decomposition of the S&P 500, with a placebo on earlier years | `stag6_decomposition.png`, `stag7_baseline.png` |

Shared: `config.toml` (every parameter, ticker and series ID), `data.py` (downloads), `rls.py` (identical copy of `../kalman/rls.py`).

Data
----

| Source | Used for |
|---|---|
| Live repo (private): stitched futures, BTOP50 daily and monthly sheets (BarclayHedge), Cboe index closes, VX settlements | `btop.py` and the three copied figures |
| Yahoo Finance | Prices for the two earlier studies; index and sector weights |
| FRED public CSV | Consumer prices, bill rate, Treasury yields, breakevens, real GDP growth |
| Federal Reserve Board figure data (FEDS Note, 17 Jul 2026) | AI-investment contributions to GDP growth |
| Robert Shiller's spreadsheet | Real total-return index to Oct 2023 |

Caveats
-------

- `btop.py` cannot run without the live repo. A 250-day rule on 41 futures stands in for fifty managers; loadings are estimates, not positions.
- The smoothed reading uses later days and each day's own return; its fit is not comparable with the real-time one, and it dates changes too early.
- The daily BTOP50 is an estimate and is revised; month-end figures are the record. ICE softs and Eurex rates start in Dec 2018.
- Earlier studies: the floor and ceiling bound the answer without locating it; index weights are walked back by relative price; October 2025 consumer prices were never published.
