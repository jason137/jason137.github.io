---
title: Jason Dolatshahi
subtitle: Systematic Trading · Quantitative Research
nav:
  - name: GitHub
    url: https://github.com/jason137
  - name: LinkedIn
    url: https://www.linkedin.com/pub/jason-dolatshahi/44/322/53b
---

<!-- check subtitle comps on LNKD -->

## Systematic Macro Portfolio Backtest

| | |
|---|---|
| Window | May 2018 – Nov 2026, walk-forward, net of costs and 3M T-Bills |
| Sharpe · Calmar · Sortino | 2.21 · 2.71 · 3.40 |
| Deflated Sharpe · Sharpe 95% CI | > 0.99 · [1.71, 2.78] |
| Alpha to BTOP50 | 20.7% annualized (t 9.2) |
| Beta to BTOP50 | 0.51 (R² 0.19) |
| Max Drawdown (10% vol) | 8.1% of equity |
| Asset Classes | Equities, rates/STIRs, energy, FX, metals, agriculture |
| Styles | Relative value, carry, trend |

::: {.tablenote}
*Subset of signals trading live/systematic. Full memo available on request: [jason.dolatshahi@gmail.com](mailto:jason.dolatshahi@gmail.com){data-umami-event="click email"}.*
:::

* * *

<!-- masked:begin -->
## Systematic Macro Portfolio

- Styles: trend, carry, relative value
- Venues: NYSE, CME, CBOE, Eurex, CFE
- Asset Classes: equities, rates/STIRs, energy, FX, metals, agriculture
- Signals: causal filtering, volatility modeling, regime gates

<!-- [Portfolio backtest →](portfolio.html) — unlinked until the memo is final (user 11-26) -->

* * *

<!-- masked:end -->

## Signal Sheets

<!-- sleeve-table -->

## 1. VX Futures RV {#fig1}

![](sheets/vx_basis.png){alt="VIX futures tear sheet"}

- Construction: long volatility, flattener, carry.
- Inputs: spot/futures prices, implied/realized correlation, dealer positioning.
- Note: Aug 2024 = Yen carry unwind. Sharpe excluding that week, 1.77.

## 2. WTI Crack Spread RV {#fig2}

![](sheets/wti_crack.png){alt="WTI 3:2:1 crack spread tear sheet"}

## 3. US/EU Rates RV {#fig3}

![](sheets/rates_rv.png){alt="US/EU rates RV tear sheet"}

## 4. Macro Trend {#fig4}

![](sheets/trend_core.png){alt="Trend core tear sheet"}

<!-- masked:begin -->
* * *

## Notes

- [A Kalman filter in one question: is inflation rising, or was that a blip?](kalman.html)
<!-- masked:end -->
