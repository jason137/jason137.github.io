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

<!-- DRAFT: not linked from index.md and not in build/build.sh yet. Numbers are from stagflation/run.py, data to Oct 2026. -->

## Without the AI trade, is this the 1970s?

A common claim: take away the AI trade and US stocks would have gone nowhere
after inflation, as they did in the 1970s.

Stock prices cannot settle this, but they can bound it. Without the seven
largest AI-linked stocks (the "Magnificent 7"), the rest of the S&P 500 earned
somewhere between **−1% and +10% a year after inflation** since November 2022.
Which end is right depends on an assumption the data cannot test.

* * *

### The range

![](stagflation/figures/stag1_real_equity.png){alt="The S&P 500, the rest of the market under two assumptions, and the 1970s"}

All lines are after inflation with dividends reinvested, and start at 100.

| Line | After 47 months | Per year |
|---|---|---|
| S&P 500, from Nov 2022 | 173 | +15.0% |
| Magnificent 7 | 266 | +28.4% |
| Rest of the S&P 500, if AI lifted nothing else | 148 | +10.5% |
| Rest of the S&P 500, if all shared movement was AI | 97 | −0.7% |
| S&P Composite, from Jan 1973 | 75 | −7.0% |

The Magnificent 7 grew from 21% of the index to 33% over the period.

### Two ways to remove AI

| | Subtraction | Hedge |
|---|---|---|
| What it does | Takes the seven stocks out of the index and reweights the rest | Also removes, from the rest, whatever moved in step with the seven |
| Assumes | AI lifted nothing outside those seven | All shared movement was caused by AI, and without AI the seven would have earned the Treasury bill rate |
| So AI's effect is | Understated (a floor) | Overstated (a ceiling) |
| Kind of calculation | Arithmetic on index weights; no model | Recursive least squares; each month's hedge ratio uses earlier months only |

The hedge ratio averaged 0.39: for each 1% the seven earned above Treasury
bills, 0.39% is taken off the rest of the market.

Neither assumption is right. AI spending and AI wealth do reach other
companies, so subtraction removes too little. But stocks moved together long
before AI, so the hedge removes too much.

### Other definitions of "the rest"

| Rest of the market | If AI lifted nothing else | If all shared movement was AI |
|---|---|---|
| S&P 500 without the Magnificent 7 | +10.5% | −0.7% (0.0% to −1.0%) |
| Equal-weight S&P 500 | +8.7% | −3.6% (−2.7% to −4.0%) |
| Six sectors with little AI | +7.4% | −1.2% (+0.1% to −2.0%) |

Per year, after inflation. Brackets show the hedge with a shorter and a longer
memory (24 and 120 months; the headline uses 60). The six sectors are
financials, health care, consumer staples, energy, materials and real estate.

* * *

### The economy: growth without AI investment

Stagflation is weak growth with high inflation, so stock prices are only half
the picture. The Federal Reserve Board publishes how much AI-related
investment (software, data centres, power facilities, computers) added to GDP
growth each quarter, after taking off the imported equipment. Subtracting
that from GDP growth gives growth without AI investment.

![](stagflation/figures/stag2_gdp.png){alt="GDP growth with and without AI-related investment, and inflation"}

| Average, percent a year | GDP growth | AI investment added | Growth without it | Inflation |
|---|---|---|---|---|
| 2023 | 3.4 | 0.3 | 3.2 | 4.2 |
| 2024 | 2.7 | 0.2 | 2.5 | 3.0 |
| 2025 | 2.1 | 0.5 | 1.5 | 2.7 |
| 2026 Q1 | 2.5 | 0.7 | 1.8 | 2.7 |
| 2023 Q1 to 2026 Q1 | 2.7 | 0.4 | 2.3 | 3.2 |

- AI investment's share of growth is rising: under a tenth in 2023 and 2024, a quarter in 2025.
- Without it, growth slowed to 1.5% in 2025 and one quarter (2025 Q1) turns negative. That is slow, not a contraction.
- Imports matter: before netting them, AI investment looks half as large again (0.5 points a year against 0.4, and 0.8 against 0.5 in 2025).
- This is the same kind of calculation as the subtraction line for stocks. It removes the direct effect only, so it understates AI's role; spending out of AI wealth and orders to suppliers are not counted.
- Inflation is as published. It is not adjusted for AI.

* * *

### What this does and does not show

| Shows | Does not show |
|---|---|
| Market leadership is narrow: the seven earned 28% a year, the rest at most 10% | Where in the range the truth lies |
| A flat market without AI is possible, at the far end of the range | That the economy would be in stagflation: growth without AI investment is slower (1.5% in 2025) but positive, with inflation near 2.7% |
| Even the far end is milder than the 1970s (−1% to −4% a year against −7%) | What happens next |

- The claim survives in a weak form: a market that went nowhere after inflation cannot be ruled out. A 1970s-style loss is outside the range.
- Narrowing the range needs information from outside stock prices, such as whether profits outside the AI names grew after inflation.
- January 1973 was the market high, so it is the harshest starting point for the 1970s line.
- Index weights are today's, walked back by relative price. This ignores share buybacks, a small error. Against a fund that excludes the seven (XMAG), the subtraction line matched to within 1 basis point a month over 25 months.
- GDP contributions are the Federal Reserve Board's (Soto, Thieu and Allen, July 2026) and end in 2026 Q1. They were computed on GDP data as of mid-2026; the growth figures here are the latest revision, so the two differ slightly in vintage.
- The 1970s line uses monthly-average prices (Shiller); the recent lines use month-end prices. October 2025 consumer prices were never published, so that month is skipped.

Sources: Yahoo Finance (prices, index weights), FRED (CPIAUCSL, TB3MS, A191RL1Q225SBEA), Robert Shiller's online data, Federal Reserve Board FEDS Notes (17 July 2026).
