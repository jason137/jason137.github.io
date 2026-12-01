# Public signal sheets

Edit, then run `./build/build.sh`: it redraws the four PNGs in the live repo and rebuilds the page.
One `## <sheet>` section per sheet, YAML inside; `## defaults` applies to every sheet unless a sheet sets the same key.
Numbers are always computed; you pick which ones show and how they are labelled.

- `tiles`: up to 4, in order. `rows`: any order; delete a line to hide it. Keep labels in double quotes; `\n` inside one is a line break.
- Label placeholders: `{year}` (last year), `{since}` (first year), `{ctx}` (the correlation factors' names).
- Figure keys: `ytd` · `held_sharpe` · `max_dd` · `calmar` · `vol` · `peak_gross` · `sharpe_vol_calmar` · `days_in_market` ·
  `episodes` · `trades` · `gross` · `correlation` · `breakeven` · `note` (text-only row).
- Optional per sheet: `level_label` replaces panel (a)'s y-axis label; `correlations` lists the correlation row's factors in order (the sleeve's own, plus `60/40`).
- Fixed in code, not here: no gate shading or timing, no lots, no thresholds, no $ cost (the masking).

## defaults

```yaml
footnote: ""   # empty = no footnote line on the sheet
tiles:
  - ytd: "P&L {year} YTD"
  - held_sharpe: "Sharpe (held)"
  - max_dd: "Max drawdown"
  - calmar: "Calmar (all days)"
rows:
  - vol: "Realized vol"
  - days_in_market: "Days in market, since {since}"
  - episodes: "Held episodes · hit rate"
  - gross: "Gross / equity, held days: median · p90"
  - correlation: "Corr: {ctx}"
```

## vx_combined_regime

```yaml
title: VX Futures RV
correlations: [SPX, BTOP50, "60/40"]
level: VIX futures term structure, M1 − M2
rows:
  - vol: "Realized vol"
  - trades: "Trades · hit rate · win rate"
  - days_in_market: "Days in market, since {since}"
  - gross: "Gross / equity, held days: median · p90"
  - correlation: "Corr: {ctx}"
```

## crack_regime

```yaml
title: WTI Crack Spread RV
correlations: [SPX, crude, BTOP50, "60/40"]
level: 3:2:1 crack spread
```

## rates_rv_regime_5y

```yaml
title: US/EU Rates RV
correlations: [SPX, BTOP50, "60/40"]
level: US − EU yield spread, bp
```

## core_trend_regime

```yaml
title: Macro Trend
correlations: [SPX, BTOP50, "60/40"]   # US 20y+ bonds left off: four factors overflow the row
level: Diversified Basket
level_label: index, start 100
rows:
  - vol: "Realized vol"
  - days_in_market: "Days in market, since {since}"
  - episodes: "Leg episodes · hit rate"
  - gross: "Gross / equity, held days: median · p90"
  - correlation: "Corr: {ctx}"
```
