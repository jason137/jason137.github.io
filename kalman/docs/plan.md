Plan: would the US be in stagflation without the AI bet?
========================================================

Summary
-------

| Item | Detail |
|---|---|
| Hypothesis | Strip out AI and the US meets a stagflation definition: weak real growth and above-target trend inflation |
| Approach | Bounded accounting: subtract AI's contribution to growth, adjust trend inflation, compare with thresholds fixed in advance |
| Output | A low-to-high range for ex-AI growth and inflation, not a point estimate |
| Reuses | The filter code in this folder; the trend-inflation model itself was removed and must be rebuilt for the inflation leg |
| Status | Phase 0 example built; stock-price bounds built in `../../stagflation/` (own plan there): weak form survives; Phases 1 to 4 open |

Limits of the method
--------------------

- This is attribution plus stated assumptions, not an observed counterfactual.
  Without AI, capital, rates and policy would all have differed.
- Removing AI lowers demand, so it makes weak growth more likely and high
  inflation less likely. The hypothesis therefore needs inflation to be
  supply-driven (tariffs), and that needs its own evidence (S3.3).
- Thresholds and the AI start date are research choices. They are set in
  `config.toml` before any result is looked at, and not tuned afterwards.
- Every filter estimate for month t uses information available before the
  month-t release only.

Phase 0: Kalman example (do first)
----------------------------------

The example is the 10-year minus 2-year Treasury yield gap regressed on the
same month's change in the 10-year yield (see `../README.md`), chosen because
its coefficient changes sign and size across rate regimes.

| ID | Description | Status |
|---|---|---|
| K0.1 | Example built: monthly change in the 10y-2y gap on same-month change in the 10-year yield | ✅ |
| K0.2 | Kalman, RLS, rolling OLS and fixed coefficient; settings chosen on 1976 to 1994, scored from 1995; filter chosen by likelihood | ✅ |
| K0.3 | No-lookahead check on the full pipeline (cut the sample, earlier output unchanged) | ✅ |
| K0.4 | Rewrite `../kalman.md` around these results (owner: Jason) | Open |

Known weaknesses: on monthly data the filter does not beat RLS (0.15 to 0.17
against 0.18); a tracked noise level was tried and dropped; daily data
separated the methods more but gave a jagged coefficient.

Screened and rejected: inflation on gasoline, oil or growth; growth on oil or
inflation; stocks on yields or oil; oil volatility on oil price; own-lag
regressions for six assets; lagged versions of the yield-curve regressions.

Phase 1: define the test
------------------------

| ID | Description | Status |
|---|---|---|
| S1.1 | Stagnation criterion in config (ex-AI real GDP growth below a set rate, or unemployment rising) | Open |
| S1.2 | Inflation criterion in config (trend inflation above target by a set margin) | Open |
| S1.3 | AI window start date in config (default candidate: November 2022) | Open |

Phase 2: growth leg
-------------------

| ID | Description | Status |
|---|---|---|
| S2.1 | Direct capex: contribution to real GDP growth from information-processing equipment, software and data-centre structures | Open |
| S2.2 | Net out imports of computers and chips; the gross figure overstates the contribution | Open |
| S2.3 | Wealth effect: AI-driven equity gains times a range for spending per dollar of wealth | Open |
| S2.4 | Low bound (S2.1 net of S2.2) and high bound (gross, plus S2.3, plus a multiplier); policy offset as a range | Open |

Data sources for S2.1 to S2.3 are not yet identified. Table IDs and endpoints
will be confirmed, not guessed.

Phase 3: inflation leg
----------------------

| ID | Description | Status |
|---|---|---|
| S3.1 | Rebuild a trend-inflation filter (the earlier CPI example was replaced by the oil example) | Open |
| S3.2 | Ex-AI adjustment: lower demand (from the Phase 2 growth gap) and lower electricity prices, each as a range | Open |
| S3.3 | Evidence that the remaining inflation is supply-driven (tariff pass-through) | Open |

Phase 4: verdict
----------------

| ID | Description | Status |
|---|---|---|
| S4.1 | One figure: ex-AI growth range against ex-AI inflation range, with the Phase 1 thresholds drawn as a box | Open |
| S4.2 | Short write-up stating whether the range sits inside, outside or across the box | Open |

Escalation triggers
-------------------

| Trigger | Escalation |
|---|---|
| Ex-AI growth range straddles the S1.1 threshold | Synthetic control: fit other countries' GDP to the US before the AI window, project forward |
| The import netting in S2.2 moves the answer by more than the low-to-high band | Use input-output tables for the import share instead of trade categories |
| S3.3 is inconclusive | Add import prices as a third filter state with a drifting beta |
