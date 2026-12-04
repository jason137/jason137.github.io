Kalman filter toy: the yield curve and the 10-year yield
========================================================

A Kalman filter explained with one question: **when the 10-year Treasury yield rises, does its gap over the 2-year yield widen or narrow?**

Usually the gap widens. In sharp rate-hiking periods it flips and narrows, because the 2-year yield moves more than the 10-year.
A fixed coefficient cannot follow that. The filter tracks the coefficient month by month, and is compared here with rolling least squares and recursive least squares.

Plan for the follow-on question (stagflation without AI): [docs/plan.md](docs/plan.md).
Stock-price bounds on that question live in `../stagflation/`.

Run
---

    poetry install
    poetry run python run.py

Data comes from FRED's public CSV download; no API key is needed.

Model
-----

| Equation | Hidden states |
|---|---|
| `gap_t = alpha_t + beta_t * long_t + noise` | `alpha`, `beta` |

- `gap_t`: monthly change in the 10-year minus 2-year yield (`DGS10` minus `DGS2`, last published value of each month), basis points.
- `long_t`: the same month's change in the 10-year yield, basis points.
- Each hidden state is a random walk with its own drift variance. The noise level is one value throughout.
- Timing: the coefficient used in month t is learned from months before t. The change in the 10-year yield is from month t itself, so this is a hedge ratio set at the prior month end, not a forecast of month t.
- Settings: each method's setting is chosen on data before 1995 and then frozen. All results are reported from 1995 on.

Methods compared
----------------

| Method | Setting chosen from |
|---|---|
| Fixed coefficient | Fitted once on the early period |
| Rolling OLS (statsmodels) | Windows of 12, 24, 36, 60 months, by R-squared |
| Recursive least squares | Spans of 12, 24, 36, 60 months, by R-squared |
| Kalman filter | Eight drift rates for `beta`, by likelihood |

Outputs
-------

| Output | Shows |
|---|---|
| `figures/fig1_coefficient.png` | The coefficient over time (filter and rolling regression) with flipped spells shaded |
| `figures/fig2_predicted_vs_actual.png` | Predicted against actual from 1995 on, one panel per fit, with a least-squares line and out-of-sample R-squared |
| `figures/fig3_errors.png` | Running total of squared error saved by each fit from 1995 on; each line ends at that fit's R-squared |
| Printed | R-squared of every setting before and after 1995, the settings used, and the dates of the flipped spells |

Files
-----

| File | Contents |
|---|---|
| `config.toml` | Every parameter and series ID |
| `data.py` | Download and month-end sampling |
| `kalman.py` | The filter |
| `rls.py` | Recursive least squares (exponential forgetting) |
| `rolling.py` | Rolling least squares (statsmodels) |
| `run.py` | Runs every method, saves figures, prints results |

Caveats
-------

- Same-month relationship: it explains moves in the gap given the move in the 10-year yield, it does not predict them. Lagged versions were tested and predict nothing.
- Partly mechanical: the gap contains the 10-year yield, so the coefficient is one minus how much the 2-year moves per point of 10-year.
- On monthly data the filter does not beat recursive least squares; both beat rolling least squares and a fixed coefficient.
- The filter uses one noise level for the whole sample. A version that tracked the noise level was tried and dropped: better calibrated, no better R-squared.
- Monthly sampling leaves 383 scored months, so each regime holds few observations. The same comparison on daily data separated the methods more.
