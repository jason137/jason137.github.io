Plan: what was the trend-following industry holding in 2026, and what broke?
============================================================================

The BTOP50 managed-futures index rose 12% to Oct 12, 2026, then lost 6% in four weeks. A blog post that says what it held and which positions broke, from public index data and futures prices.

At a glance (Dec 7, 2026)
-------------------------

| | |
|---|---|
| Now | Analysis built and reproducible (`../btop.py`, data to Nov 30). Post drafted in `../../trend.md` (Dec 8), preview in `../../trend.html` |
| Next | Jason reviews the draft (two plots, one table) |
| Then | Wire the post into the site build and publish |
| Blocked on | Draft and figure review (Jason) |

Open work
---------

| # | Item | Owner | Status |
|---|---|---|---|
| 1 | Review the draft and its two plots (risk by sector, drawdown by day) | Jason | Open; blocks publishing |
| 2 | Figure 1 shows both trend speeds, matching figure 3 | Claude | ✅ |
| 3 | Charts derived from the BTOP50 daily file may be republished (Jason, Dec 8) | Jason | ✅ |
| 4 | Draft the post to the spec below: 223 words of body, 146 of method and code | Claude | ✅ `../../trend.md` |
| 5 | Old draft (`stagflation.md`, `stagflation.html`) and the eleven figures not used by the post removed (Jason, Dec 9) | Jason | ✅ once the command is run |
| 6 | Wire `trend.md` into `build/build.sh` and `index.md`; nothing here is committed | Jason | Open; blocks publishing |
| 7 | Six unused figures removed (Jason, Dec 9) | Jason | ✅ |
| 9 | Post file renamed to `trend.md` (Jason, Dec 8). The code folder is still `stagflation/` and the post links to it | Jason | Open: rename the folder or not |
| 10 | Sub-period energy loadings now printed by `../btop.py` (`fixed_fit`, `[btop.fixed_windows]`). Still not printed by it: the two crude falls, the S&P and VIX moves, and the dealer gamma figures (live repo) | Claude | Open: accept, or cut those sentences |
| 8 | Live repo: `scratch/vx_stress_sheet.py`, `scratch/market_shocks_sheet.py` and the BTOP50 file top-ups are uncommitted | Jason | Open |

Post spec
---------

| Piece | Spec |
|---|---|
| Title | What were trend-followers exposed to at the 2026 peak? |
| File | `../../trend.md`, same front matter as `kalman.md` |
| Readers | CIO: what an allocation to trend-followers was exposed to. Head of QR: the method section |
| Length | About 230 words of body and 130 of method; a couple of mobile screens |
| Style | Simple idea, simple presentation: two plots and one table; facts, not copy |
| Numbers | What `../btop.py` prints, from the by-sector table (smoothed, both speeds); exceptions listed in item 10 |
| Not in the post | A limits section, the book and its P&L, carry, the VIX gate, forecasts, the gamma statistic, "gamma squeeze" as a cause |

| # | Section | Words | Says | Plot or table |
|---|---|---|---|---|
| 1 | Opening | 80 | Up 12.3% on Oct 12, then -6.3% in four weeks. Defines smoothed and predicted once | none |
| 2 | Exposure at the peak | 70 | Short bonds and long energy carried about three-quarters of the modelled risk (47% and 26%), up from about 1% a year each in January; the predicted loadings said the same (52% and 18%) | Plot 1: risk carried by sector through 2026 |
| 3 | The drawdown | 75 | Both positions broke within three weeks: a bonds leg, then an energy leg; a quarter of the loss is outside the model | Table: run-up, drawdown, two legs. Plot 2: the drawdown day by day |
| 4 | Method | 145 | Target, trend rule, factors, risk measure, fit; one line on code and data | none |

Centred on exposure at the peak (Jason, Dec 8): data to Nov 30, about 370 words, two plots and one table, for a couple of mobile screens. No limits section, no volatility or gamma material, no fixed-loading numbers.

Key decisions
-------------

- Two readings, named predicted (RLS; each day uses earlier days only) and smoothed (each day uses both sides) everywhere: code, figures, docs and post (Jason, Dec 8). Smoothed carries the attribution; predicted is the fair test of the model.
- Memory is a fixed 60 days in both readings (Jason, Dec 7). It also wins leave-one-out against 120 and 252 days since 2019.
- Faster trend is one factor added in a second stage, hedged against the seven slow factors first (Frisch-Waugh-Lovell). One factor beat seven.
- Attribution is quoted by sector with both speeds together, because the split between slow and faster trend depends on which stage goes first.
- Carry and the VIX-gated memory stay in the script as comparison rows only.
- The unexplained Jan to Jun gain is stated as a limit, not chased further.

Model
-----

| Piece | Definition |
|---|---|
| Target | BTOP50 daily return above Treasury bills |
| Markets | 41 futures, front month, in seven sectors (list in `../config.toml`) |
| Trend rule | Position = sign of the trailing return, sized to 10% volatility; both known the day before |
| Slow factors (stage 1) | Seven, one per sector: equal-risk average of the 250-day rule over its markets |
| Faster factor (stage 2) | One: all 41 markets on the average of the 60 and 120-day rules, hedged against stage 1 |
| Regression | Each stage: intercept, factors the same day and one lag |
| Predicted | RLS, 60-day half-life; loadings for day t use days before t |
| Smoothed | Least squares around each day, weights halving every 60 days on both sides |

- A market closed on an index day counts as a zero return, not as missing.
- A factor with no data yet is held at its starting uncertainty until its first value.
- Two checks run on every build: one-sided smoothed equals RLS after its update; by-sector figures add back to the two stages.
- Run command, file list and data sources: `../README.md`.

Escalation triggers (proposed)
------------------------------

| Failure | Response |
|---|---|
| By-sector attribution differs by more than 0.5 across stage orders, smoothed | Report the joint fit and give the range |
| Leave-one-out R² at 60 days falls below 120 days since 2019 | Lengthen the memory to 120 days |
| Daily file and monthly record differ by more than 0.5 in a month the post quotes | Quote the monthly record for that month and say so |
| Republishing BTOP50-derived charts is not allowed | Plot the model's lines only and give index figures in the text |
| A reader needs the unexplained Jan to Jun gain explained | Add a non-trend factor only if a public daily series for it exists |

Findings (to Nov 30, 2026)
--------------------------

| Fit (R²) | Since 2019 | 2026 |
|---|---|---|
| Predicted, seven slow | 53.0% | 60.2% |
| Predicted, plus faster trend | 58.6% | 68.3% |
| Smoothed, plus faster trend, in-sample | 73.2% | 79.6% |

| Smoothed, by sector, percent | Index | Equities | Rates | Currencies | Energy | Metals | CME ag | ICE softs | Other |
|---|---|---|---|---|---|---|---|---|---|
| Run-up, Jan 1 to Oct 12 (peak) | +12.3 | +2.5 | +1.4 | +0.1 | +5.0 | +0.8 | +0.7 | +0.1 | +1.8 |
| Drawdown, Oct 12 to Nov 9 (low) | -6.3 | -0.9 | -1.8 | -0.5 | -0.9 | -0.5 | +0.2 | -0.2 | -1.7 |
| First leg, Oct 13 to 30 | -2.7 | -0.5 | -1.5 | -0.5 | +0.6 | -0.2 | 0.0 | -0.1 | -0.5 |
| Second leg, Nov 2 to 5 | -3.0 | -0.2 | -0.5 | -0.1 | -1.0 | -0.3 | +0.1 | 0.0 | -1.0 |
| To the low, Nov 6 to 9 | -0.6 | -0.2 | +0.2 | +0.1 | -0.4 | +0.1 | 0.0 | 0.0 | -0.2 |
| 2026 to Nov 30 | +6.6 | +1.5 | -0.6 | +0.6 | +3.6 | 0.0 | +1.1 | 0.0 | +0.4 |
| Jan 1 to Jun 3 | +10.0 | +2.1 | -1.4 | 0.0 | +3.4 | +1.6 | +0.2 | +0.3 | +3.9 |
| July | -0.9 | -0.7 | +1.1 | -0.6 | +1.1 | +0.1 | -0.1 | -0.1 | -1.8 |

- The data now ends on Nov 30 (Jason, Dec 8; `end` in `[btop]`). Bullets below that cite scratch runs were computed to Dec 3; the differences are a few hundredths.
- Exposure at the peak (`sector_risk`, `variance_shares`; risk = annual volatility of a sector's daily contribution over 60 days). Smoothed, Dec 31 to Oct 12: rates 1.0% to 3.6%, energy 1.0% to 2.6%, metals 4.5% to 2.2%. Share of explained variance on Oct 12: rates 47%, energy 26%, currencies 17% (predicted: 52%, 18%, 13%).
- The drawdown is two legs: bonds on Oct 13 to 30 (rates -1.5 of -2.7, energy still +0.6), then energy on Nov 2 to 5 (-1.0 of -3.0, with -1.0 unexplained). Over the whole drawdown 27% is unexplained.
- Energy made +3.6 of the year's +6.6 and +5.0 of the +12.3 to the peak.
- The same table predicted: energy +2.9 to the peak, "other" +3.2. It is less stable across stage orders.
- Stage order does not change the smoothed table: energy in 2026 was +3.56 slow first, +3.49 fast first, +3.53 jointly (run to Dec 3).
- Slow energy loading, predicted / smoothed: Dec 31 -0.02 / +0.24; Mar 31 +0.14 / +0.31; Jun 30 +0.37 / +0.41; Oct 12 +0.44 / +0.44.
- Fixed-loading regressions date the change: energy loading -0.14 in 2025, +0.03 for Jan 1 to Jun 3, +0.51 for Jun 4 to Nov 30 (s.e. 0.06 to 0.09).
- Nov 2 to 5 by day (scratch): the error is spread evenly (-0.33, -0.33, -0.12, -0.20 smoothed), not bunched on one day. Nov 2 and 4 were crude falls of 7% to 8%; Nov 5 was S&P -4.4% with VIX 16.6 to 28.2.
- Convexity test since 2019 (scratch): the error does not load on squared S&P, crude or note returns (|t| below 1.2). It does fall when VIX rises (t -3.6 smoothed, -5.2 predicted), which accounts for Nov 5's miss but only -0.2 to -0.35 of the four days' -1.0. Jason's reading is a gamma squeeze.
- Dealer gamma (live repo `results/spx_gex.csv`, S&P options, sign by assumption; live session, Dec 8): dealers went in short gamma on Nov 2, 3 and 4 (net z -1.5, -1.6, -1.1) and long on Nov 5 (+0.3), the S&P -4.4% day. Short-gamma days match the two largest errors, but the moves those days were in crude. No crude options data exists. CFTC: the only coordinated cut into Nov 3 was in energy (WTI gross positioning down 2.7 points of open interest, 2.5th percentile since 2017).
- Gamma test since Mar 2023 (scratch, 922 days, 257 short-gamma): the error is not different on short-gamma days (mean -0.004, t -0.3 smoothed) and does not scale with the S&P move then (t 0.2). Fit is the same smoothed (75.8% against 74.6%) and lower in real time (56% against 65%). A squeeze is not shown; "dealers were short S&P gamma on Nov 2 to 4" can be stated as a fact.
- After three short-gamma days in a row (scratch, 162 days since Mar 2023): the S&P's daily spread doubles (1.41 against 0.68 after three long days) and a fall of more than 2% is six times as likely (5.6% against 0.9%), so Nov 5 was not a surprise for the S&P. The BTOP50 model's error is no different on those days (t -0.4). Of 60 episodes that began with a first short-gamma day, Nov 2 was the third worst for the index over the next four days.
- Bayesian read of the same sample (scratch; Beta-binomial, Jeffreys prior). Chance of an S&P day below -2%: 5.8% after three short-gamma days (9 of 162; 95% interval 2.8% to 9.9%) against 1.0% after three long (5 of 555; 0.3% to 2.0%); ratio 6, interval 2 to 19. Below -4%: 2.1% (3 of 162; 0.5% to 4.9%) against 0 of 555. All three falls below -4% since Mar 2023 followed three short-gamma days, and Nov 5 is one of them. The days cluster: by episode, 3 of 17 short-gamma runs held a fall below -2% (19%, interval 5% to 40%).
- Unexplained Jan to Jun gain (+3.9 smoothed): a steady drift from January, t about 1.7, dates picked after the fact. Most of July (-1.8) gives it back.
- The trend rule on Oct 12: long stock indices, crude and products, grains, copper and silver; short bonds, most currencies against the dollar, natural gas and gold.
- The daily file shows November at -2.67 against -3.04 in the monthly record, the year's largest gap.

Figures (`../figures/`)
-----------------------

| File | Shows |
|---|---|
| `btop4_risk.png` | In the post. Risk carried by each sector's trend positions through 2026; rates and energy in colour, predicted dashed |
| `btop3_drawdown.png` | In the post. The drawdown day by day from the Oct 12 peak: index, rates, energy, other sectors, unexplained |
| `btop1_index.png` | Analysis only. Index in 2026 against the part the trend factors account for, both readings |
| `btop2_loadings.png` | Analysis only. Slow energy loading, predicted against smoothed; all seven sectors smoothed |

Tested and not kept
-------------------

| Test | Result |
|---|---|
| Fund basket (SPY, AGG, UUP, gold, crude); futures without a trend rule | 21% and 26% explained |
| A 20-day trend speed; second-month contracts; weekly data | No gain, or worse |
| VIX futures, crypto trend, gold held long into November | Loadings near zero |
| Carry, commodity and financial | +1.8 points of real-time fit since 2019, none in 2026; loadings change sign |
| Seven faster sector factors in place of one | 56.2% / 63.6% real time, against 58.5% / 67.5% |
| Unhedged sequential fit; 21 factors fitted jointly | Worse than the hedged second stage |
| Fast stage first, then slow | Same fit; real-time attribution unstable |
| Memory of 120, 252 days or all days equal (smoothed) | Leave-one-out since 2019: 61.1%, 57.5%, 51.1%, against 63.5% at 60 days |
| VIX-based gates on the memory | Best one adds 0.5 points; kept as a comparison row |
| Causes of the Jan to Jun gain: data error, a few days, one market, crude in May, carry, long equities | None |

Completed
---------

- ✅ 41 markets fixed and topped up to Dec 3; trend factors, RLS attribution and 2026 results (`../btop.py`).
- ✅ Smoothed reading beside the real-time one; memory fixed at 60 days; four figures.
- ✅ Faster-trend second stage, hedged (`two_stage`, `[btop.fast]`); by-sector attribution with its check (`spread`).
- ✅ Holiday averaging and first-value fixes; factor builders in `../btop_factors.py`, figures in `../btop_plots.py`, shared names in `../btop_names.py`.
- ✅ Post drafts on the way, not kept: what they held (384 words), the drawdown with monthly bars and volatility spreads (358 words).
- ✅ Carry factors as a comparison (`[btop.carry]`).
- ✅ Earlier directions dropped: stocks "without AI", three sell-offs, refining margin, VIX and real yields, post-mortem of the book. Code stays in `../run.py` and `../run_selloffs.py`.

Limits
------

- A trend rule on 41 futures stands in for fifty managers; loadings are estimates, not positions.
- About thirty model variants were tried; a one-point edge in fit is not evidence.
- The daily index is an estimate and is revised; month-end figures are the record.
- One drawdown is one event. ICE softs and Eurex rates start in Dec 2018.
