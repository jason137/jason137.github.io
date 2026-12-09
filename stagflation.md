---
title: Jason Dolatshahi
subtitle: Systematic Trading · Quantitative Research
article: true
nav:
  - name: Home
    url: index.html
  - name: Code
    url: https://github.com/jason137/jason137.github.io/tree/master/stagflation
---

<!-- DRAFT: not linked from index.md and not in build/build.sh yet. Numbers are from stagflation/run_selloffs.py, data to 3 Dec 2026. -->

## Three sell-offs, three shocks

US stocks fell 25% in 2022, 19% in the tariff shock of 2025 and 12% in
October to November 2026. Each time a different hedge failed.

* * *

### What happened

![](stagflation/figures/sell1_paths.png){alt="Stocks, Treasuries, gold and the dollar through the 2022, 2025 and 2026 sell-offs"}

| High to low | Stocks | Treasuries | Gold | Dollar | VIX |
|---|---|---|---|---|---|
| 2022 (Jan 3 to Oct 12) | −24.5% | −15.4% | −7.3% | +18.1% | 17 to 34 |
| 2025 (Feb 19 to Apr 8) | −18.8% | +2.7% | +1.6% | −3.3% | 15 to 52 |
| 2026 (Oct 6 to Nov 20) | −11.5% | +3.2% | −15.5% | +2.5% | 15 to 36 |

- **2022:** Treasuries fell with stocks. Only the dollar paid.
- **2025:** Treasuries and gold paid; the dollar fell. In the week of April 4 Treasuries lost 3.2% while stocks bounced.
- **2026:** Treasuries paid for a month (+3.5%), then stopped (−0.3% from November 5 while stocks fell another 5.9%). Gold lost 14% in those two weeks.

**So what:** Treasuries, gold and the dollar each failed in at least one of
the three. Only volatility rose in all of them.

### Why the usual hedge ratio did not help

![](stagflation/figures/sell3_dial.png){alt="Sensitivity of Treasuries and gold to stocks over time, with the three sell-offs shaded"}

Each line is a running estimate of how the asset moves on a day stocks move
1%, using earlier days only (recursive least squares, RLS).

| Treasuries | Reading at the high | What it implied | What happened |
|---|---|---|---|
| 2022 | −0.10 | A hedge | Lost 15.4% |
| 2025 | +0.07 | Not a hedge | Gained 2.7% |
| 2026 | +0.13 | Not a hedge | Gained 3.2% |

- The Treasury reading had the wrong sign going into all three sell-offs, and each sell-off reversed it.
- Gold's reading was +0.11 at the 2022 high and +0.67 at the 2026 high, higher than on 99% of days since 2008. It then fell with stocks.
- The Treasury reading is back at zero as of December 3.

**So what:** the relationship measured before a sell-off is not protection in
it. What can be done is to read the change quickly. On the first day stocks
were 5% down, and 5 and 10 trading days later, the direction of each asset's
unusual move matched the rest of the fall in 42 of 48 cases.

### Reading it live

![](stagflation/figures/vx_stress_compact.png){alt="Four volatility term-structure spreads, October to December 2026"}

- Above zero, near-term protection costs more than longer-term. That happens only under stress.
- All four spreads rose above zero in two waves: around November 5, when Treasuries stopped paying, and November 19 to 20, the low in stocks.
- All four were back below zero by December 3.

**So what:** the price of protection dated both legs of 2026 as they
happened. These spreads are what the
[VX Futures RV sleeve](index.html#fig1) trades.

* * *

## Method: RLS against a rolling regression

The estimate above has to adapt quickly without jumping around. A rolling
regression weights the last N days equally and drops each day overnight when
it ages out. RLS weights all past days, fading with age.

![](stagflation/figures/sell2_estimators.png){alt="RLS and rolling regression estimates of two sensitivities since 2020"}

Nine assets, daily from 2008, the two methods at the same average data age.
The three measures and four spans were fixed before the first run.

| Measure | 60 days | 125 | 250 | 500 |
|---|---|---|---|---|
| Prediction error, RLS ÷ rolling | 0.983 | 0.982 | 0.981 | 0.984 |
| Assets where RLS has the lower error | 9 of 9 | 9 of 9 | 9 of 9 | 9 of 9 |
| Jump when a crisis day leaves the window, RLS / rolling | 0.4 / 4.6 | 0.5 / 8.5 | 1.0 / 13.2 | 4.1 / 18.9 |

- **Error:** RLS is lower in all 36 cases, by about 2%.
- **Jumps:** when one of the ten largest stock moves ages out, the rolling estimate moves 5 to 19 times its typical daily change (dotted lines in the chart). RLS does not.
- **Speed:** after each high, where both estimates changed sign (45 of 108 cases), RLS was first in 33 and rolling in 4; median lead 5 days.

Limits:

- Three sell-offs is a small sample; seven of the ten jump events are from March and April 2020.
- The early-read test compares each reading with the rest of the fall. A first version compared it with the whole fall (63 of 66), which overlaps the reading; it was replaced after that number was seen.
- In 2026 stocks were not 5% down until November 5, so that early reading came as the first leg ended.
- The chart shows Treasuries, the asset the argument rests on, and gold, whose jumps are the largest.

Data: funds SPY, IEF, GLD, UUP and the VIX from Yahoo Finance; the comparison also uses USO, HYG and three Treasury yield series from FRED. Volatility spreads use Cboe index closes and VIX futures settlement prices. Span 250 trading days.
