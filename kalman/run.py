"""Run the toy: how the 10y-2y yield gap responds to the 10-year yield, by four methods.

Usage:
    poetry run python run.py
"""

import tomllib
from datetime import date
from pathlib import Path
from typing import NamedTuple

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import statsmodels.api as sm

from data import build_dataset
from kalman import run_filter
from rls import rls
from rolling import rolling_ols

HERE = Path(__file__).parent


class Sample(NamedTuple):
    """The regression data and the two periods it is split into.

    Attributes:
        dates: (T,) observation dates.
        long: (T,) long yield in percent, for plotting only.
        short: (T,) short yield in percent, for plotting only.
        y: (T,) change in the long-minus-short gap, basis points.
        X: (T, 2) a constant and the same period's change in the long yield, basis points.
        early: (T,) True before `score_start`; used to set scales and the fixed fit.
        fit_rows: (T,) `early` minus the burn-in; settings are chosen here.
        score_rows: (T,) True from `score_start`; results are reported here.
    """

    dates: np.ndarray
    long: np.ndarray
    short: np.ndarray
    y: np.ndarray
    X: np.ndarray
    early: np.ndarray
    fit_rows: np.ndarray
    score_rows: np.ndarray


class Fit(NamedTuple):
    """One method at one setting.

    Attributes:
        method: Method name.
        setting: Short description of the setting tried.
        caption: Plain-language label for figures.
        forecast: (T,) predicted period-t change in the gap: the period-t change
            in the long yield times the coefficient learned from periods before t.
        forecast_var: (T,) variance the method attaches to that prediction;
            NaN where the method gives none.
        beta: (T,) the coefficient on the long yield after seeing day t.
        beta_var: (T,) variance of `beta`; NaN where the method gives none.
    """

    method: str
    setting: str
    caption: str
    forecast: np.ndarray
    forecast_var: np.ndarray
    beta: np.ndarray
    beta_var: np.ndarray


def build_sample(table, config):
    """Turn the table into regression arrays and the fit / score split.

    Args:
        table: Output of `build_dataset`.
        config: Parsed config.toml.

    Returns:
        Sample.
    """
    s = config["sample"]
    dates = table["date"].to_numpy()
    y = table["d_slope"].to_numpy()
    X = np.column_stack([np.ones(len(y)), table["d_long"].to_numpy()])
    early = dates < np.datetime64(date.fromisoformat(s["score_start"]))
    fit_rows = early.copy()
    fit_rows[: s["burn_in_periods"]] = False
    return Sample(dates, table["long"].to_numpy(), table["short"].to_numpy(), y, X,
                  early, fit_rows, ~early)


def _r2(y, forecast, rows):
    """Share of the variance in y explained by forecasts made before y was seen."""
    actual = y[rows]
    return 1 - np.sum((actual - forecast[rows]) ** 2) / np.sum((actual - actual.mean()) ** 2)


def _loglik(y, fit, rows):
    """Gaussian log-likelihood of y given each day's forecast and forecast variance."""
    err, var = y[rows] - fit.forecast[rows], fit.forecast_var[rows]
    return -0.5 * np.sum(np.log(2 * np.pi * var) + err ** 2 / var)


def candidates(s, config):
    """Run every method at every candidate setting.

    Scales (noise variance, variance of the regressor) and the fixed
    coefficients come from the early period only.

    Args:
        s: Sample.
        config: Parsed config.toml.

    Returns:
        Dict mapping method name to a list of Fit, one per setting.
    """
    f, r, o = config["filter"], config["rls"], config["rolling_ols"]
    unit = config["sample"]["period_name"] + "s"
    none = np.full(len(s.y), np.nan)
    ols = sm.OLS(s.y[s.early], s.X[s.early]).fit()
    noise, x_var = ols.scale, s.X[s.early, 1].var()
    start = np.zeros(2)
    p0 = f["p0_ratio"] * np.array([1.0, 1.0 / x_var])  # in units of the noise variance

    fixed = [Fit("Fixed coefficient", "set on the early period",
                 "Fixed relationship\n(set once, on the early years)", s.X @ ols.params,
                 none, np.full(len(s.y), ols.params[1]), none)]
    rolling = []
    for w in o["windows"]:
        res = rolling_ols(s.y, s.X, w, o["min_obs"])
        rolling.append(Fit("Rolling OLS", f"last {w} {unit}", f"Rolling regression\n(last {w} {unit})",
                           res.forecast, none, res.params[:, 1], none))
    recursive = []
    for span in r["spans"]:
        res = rls(s.y, s.X, span, start, p0)
        recursive.append(Fit("RLS", f"span {span} {unit}",
                             f"Recursive least squares\n(span {span} {unit})",
                             res.forecast, none, res.params[:, 1], none))
    kalman = []
    for ratio in f["drift_ratios"]:
        q = noise * np.array([f["alpha_drift_ratio"], ratio / x_var])
        res = run_filter(s.y, s.X, q, noise, start, noise * p0)
        kalman.append(Fit("Kalman filter", f"drift {ratio:g}", "Kalman filter", res.forecast,
                          res.forecast_var, res.state[:, 1], res.state_var[:, 1]))
    return {"Fixed coefficient": fixed, "Rolling OLS": rolling, "RLS": recursive,
            "Kalman filter": kalman}


def _criterion(s, fit):
    """Score used to choose a setting on the early period.

    Likelihood where the method gives a forecast variance (the filters),
    R-squared otherwise.
    """
    if np.isnan(fit.forecast_var[s.fit_rows]).any():
        return _r2(s.y, fit.forecast, s.fit_rows)
    return _loglik(s.y, fit, s.fit_rows)


def choose(fits, s):
    """Pick, per method, the setting that scores best before the score period."""
    return {m: max(group, key=lambda fit: _criterion(s, fit)) for m, group in fits.items()}


def _spells(mask):
    """Start and end row of each unbroken run of True in `mask`."""
    edges = np.diff(np.concatenate([[False], mask, [False]]).astype(int))
    return list(zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1) - 1))


MAIN = "Kalman filter"


def plot_coefficient(s, chosen, config, path):
    """Figure 1: the coefficient over time, by the filter and by rolling regression."""
    p = config["plot"]
    unit = config["sample"]["period_name"] + "s"
    show = slice(config["sample"]["burn_in_periods"], None)
    dates = s.dates[show]
    kal, roll = chosen[MAIN], chosen["Rolling OLS"]
    beta = kal.beta[show]
    split = np.datetime64(date.fromisoformat(config["sample"]["score_start"]))
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(dates, roll.beta[show], color="0.25", lw=1.1, label=roll.caption.replace("\n", " "))
    ax.plot(dates, beta, color="C1", lw=1.6, label="Kalman filter")
    ax.axhline(0, color="k", lw=0.8)
    for a, b in _spells(beta < 0):
        if b - a + 1 >= p["min_spell_periods"]:
            ax.axvspan(dates[a], dates[b], color="C3", alpha=0.12, lw=0)
    ax.axvline(split, color="k", lw=0.8, ls=":")
    ax.text(split, ax.get_ylim()[0], " results are scored from here on", va="bottom", fontsize=8)
    ax.set_ylabel("Change in the gap, in points")
    ax.set_title("When the 10-year yield rises 1 point, its gap over the 2-year yield moves by this much\n"
                 f"Above zero the gap widens. Shaded: spells of {p['min_spell_periods']} {unit} or more when it narrowed instead.",
                 fontsize=11)
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=p["dpi"])
    plt.close(fig)


COMPARED = ("Rolling OLS", "RLS", "Kalman filter")


def plot_predicted(s, chosen, config, path):
    """Figure 2: predicted against actual for each fit, with a least-squares line and R-squared."""
    rows = s.score_rows
    actual = s.y[rows]
    lim = 1.05 * np.abs(actual).max()
    scored = s.dates[rows].astype("datetime64[Y]")
    fig, axes = plt.subplots(1, len(COMPARED), figsize=(11, 4.6), sharex=True, sharey=True,
                             layout="constrained")
    for ax, method in zip(axes, COMPARED):
        fit = chosen[method]
        predicted = fit.forecast[rows]
        line = sm.OLS(actual, sm.add_constant(predicted)).fit().params
        ax.plot(predicted, actual, ".", color="C0", ms=4, alpha=0.6)
        ax.plot([-lim, lim], [-lim, lim], color="k", lw=0.6, ls=":", label="Perfect prediction")
        ax.plot([-lim, lim], [line[0] - line[1] * lim, line[0] + line[1] * lim], color="C1",
                lw=1.4, label="Least-squares line")
        ax.set_title(f"{fit.caption}\nR\u00b2 = {_r2(s.y, fit.forecast, rows):.2f}", fontsize=10)
        ax.set_xlabel("Predicted change in the gap")
        ax.set_xlim(-lim, lim)
        ax.set_ylim(-lim, lim)
        ax.set_aspect("equal")
    axes[0].set_ylabel("Actual change in the gap, basis points")
    axes[0].legend(loc="upper left", frameon=False, fontsize=8)
    fig.suptitle(f"Predicted vs. actual {config['sample']['period_name']}ly change in the 10y\u20132y gap, "
                 f"{scored[0]} to {scored[-1]}. Each dot is one {config['sample']['period_name']}.")
    fig.savefig(path, dpi=config["plot"]["dpi"])
    plt.close(fig)


def plot_errors(s, chosen, config, path):
    """Figure 3: running total of squared error each fit has saved, one line per fit.

    The baseline predicts the average change every period. Each line adds
    up (baseline squared error - fit squared error) and is divided by the
    baseline's total, so it ends at that fit's out-of-sample R-squared.
    """
    rows = s.score_rows
    dates, actual = s.dates[rows], s.y[rows]
    baseline = (actual - actual.mean()) ** 2
    colours = {"Rolling OLS": "0.25", "RLS": "C2", "Kalman filter": "C1"}
    fig, ax = plt.subplots(figsize=(10, 5))
    for method in COMPARED:
        fit = chosen[method]
        saved = np.cumsum(baseline - (actual - fit.forecast[rows]) ** 2) / baseline.sum()
        ax.plot(dates, saved, color=colours[method], lw=1.6,
                label=f"{fit.caption.replace(chr(10), ' ')}: ends at R\u00b2 = {saved[-1]:.2f}")
    ax.axhline(0, color="k", lw=0.8)
    ax.set_ylabel("Share of all variation explained so far")
    ax.set_title("Running total of squared error saved by each fit, against predicting no relationship\n"
                 "A rising line is a fit that is helping; a falling line is one that is hurting",
                 fontsize=11)
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=config["plot"]["dpi"])
    plt.close(fig)


def report(s, fits, chosen, config):
    """Print every setting's scores, the chosen ones, and the flipped spells."""
    unit = config["sample"]["period_name"] + "s"
    print(f"{len(s.y)} {unit}, {s.dates[0]} to {s.dates[-1]}. Settings chosen on "
          f"{s.fit_rows.sum()} {unit} before {config['sample']['score_start']}, "
          f"scored on {s.score_rows.sum()} {unit} from it.")
    print("Filters are chosen by likelihood before the score date, the others by R2.")
    print(f"{'Method':<24}{'Setting':<30}{'R2 before':>10}{'loglik before':>15}{'R2 scored':>11}")
    for method, group in fits.items():
        for fit in group:
            ll = "" if np.isnan(fit.forecast_var[s.fit_rows]).any() else f"{_loglik(s.y, fit, s.fit_rows):.0f}"
            mark = "  <- used" if fit is chosen[method] else ""
            print(f"{method:<24}{fit.setting:<30}{_r2(s.y, fit.forecast, s.fit_rows):>10.3f}"
                  f"{ll:>15}{_r2(s.y, fit.forecast, s.score_rows):>11.3f}{mark}")
    kal = chosen[MAIN]
    flipped = kal.beta < 0
    print(f"Kalman coefficient, latest: {kal.beta[-1]:+.2f} (sd {np.sqrt(kal.beta_var[-1]):.2f}); "
          f"below zero on {flipped[s.score_rows].mean():.0%} of scored {unit}.")
    print("Flipped spells (coefficient below zero):")
    for a, b in _spells(flipped):
        if b - a + 1 >= config["plot"]["min_spell_periods"] and a >= config["sample"]["burn_in_periods"]:
            print(f"  {s.dates[a]} to {s.dates[b]} ({b - a + 1} {unit})")


def main():
    """Pull data, run every method, save figures, print results."""
    config = tomllib.loads((HERE / "config.toml").read_text())
    out = HERE / config["plot"]["out_dir"]
    out.mkdir(exist_ok=True)
    s = build_sample(build_dataset(config), config)
    fits = candidates(s, config)
    chosen = choose(fits, s)
    plot_coefficient(s, chosen, config, out / "fig1_coefficient.png")
    plot_predicted(s, chosen, config, out / "fig2_predicted_vs_actual.png")
    plot_errors(s, chosen, config, out / "fig3_errors.png")
    report(s, fits, chosen, config)
    print(f"Wrote fig1_coefficient.png, fig2_predicted_vs_actual.png and fig3_errors.png to {out}")


if __name__ == "__main__":
    main()
