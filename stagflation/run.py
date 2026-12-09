"""Is the stock market without the AI trade like the 1970s? A floor and a ceiling.

Floor on AI's effect: take the AI basket out of the index by subtraction.
Ceiling on AI's effect: also hedge the basket out of what is left, with a
hedge ratio learned from earlier months only. Both are compared, after
inflation, with the S&P Composite from the 1973 high.

Usage:
    poetry run python run.py
"""

import tomllib
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import polars as pl

from curves import basket, hedged, per_year, real_level, returns, without
from decomp import baseline_table, build_decomp, plot_baseline, plot_decomp, report_baseline, report_decomp
from growth import build_growth, plot_growth, report_growth
from score import build_equity_score, plot_equity_score, report_equity_score
from score_weekly import build_weekly_score, plot_weekly_score, report_weekly_score
from vol_response import build_vol_response, plot_vol_response, report_vol_response
from data import (MONTHS_PER_YEAR, fetch_index_weights, fetch_prices, fetch_sector_weights, fetch_series,
                  fetch_shiller)

HERE = Path(__file__).parent


def build(config):
    """Download everything and build every line.

    Args:
        config: Parsed config.toml.

    Returns:
        Dict with `index`, `ai` and `old` (lines from `real_level`), `rest` (dict of
        name to {"floor": line, "ceiling": {span: line}, "beta": {span: array},
        "r": floor and headline-span ceiling returns}), the raw `dates`, `r_index`,
        `cpi`, `cash`, `shiller`, `ai_weights` and `sector_weights` inputs (for the
        equity scores and the decomposition),
        `window` (bool mask of AI-window months), `weight` (AI basket weight
        at the window's start and end) and `last` (last month of data).
    """
    s, dcfg = config["stagflation"], config["data"]
    start, base, idx = date.fromisoformat(s["ai_start"]), s["index_base"], s["index_fund"]
    sectors = s["non_ai_sectors"]
    tickers = [idx, s["equal_weight"], *s["ai_basket"], *sectors]
    close, total = fetch_prices(tickers, s["price_start"], s["price_interval"])
    dates = total["date"].to_list()
    cpi = fetch_series(s["cpi"], dcfg).rename({"value": "cpi"})
    cash = fetch_series(s["cash"], dcfg).select("date", cash=pl.col("value") / s["percent"] / MONTHS_PER_YEAR)
    r_cash = total.select("date").join(cash, on="date", how="left")["cash"].to_numpy()
    if np.isnan(r_cash[1:]).any():
        raise ValueError("cash rate missing for some months")

    r_index = returns(total, [idx])[:, 0]
    ai_weights = fetch_index_weights(idx, s["ai_basket"])
    r_ai, w_ai = basket(close, total, ai_weights, idx)
    sector_weights = fetch_sector_weights(idx, sectors)
    r_sectors, _ = basket(close, total, sector_weights, idx)
    rest = {"S&P 500 without the Mag7": without(r_index, r_ai, w_ai),
            "Equal-weight S&P 500": returns(total, [s["equal_weight"]])[:, 0],
            "Six sectors with little AI": r_sectors}

    line = lambda r: real_level(dates, r, cpi, start, base)
    spans = [s["hedge"]["span"], *s["hedge"]["sensitivity_spans"]]
    out = {}
    for name, r in rest.items():
        fits = {span: hedged(r, r_ai, r_cash, span, s["hedge"]) for span in spans}
        out[name] = {"floor": line(r), "ceiling": {k: line(v[0]) for k, v in fits.items()},
                     "beta": {k: v[1] for k, v in fits.items()}, "r": {"floor": r, "ceiling": fits[spans[0]][0]}}
    index = line(r_index)
    shiller = fetch_shiller(s["shiller"], dcfg["timeout_s"])
    old = real_level_shiller(shiller, config)
    window = np.array([d > start for d in dates])
    return {"index": index, "ai": line(r_ai), "old": old, "rest": out, "window": window,
            "dates": dates, "r_index": r_index, "cpi": cpi, "shiller": shiller, "cash": cash, "ai_weights": ai_weights,
            "sector_weights": sector_weights,
            "weight": (w_ai[window][0], w_ai[-1]), "last": max(set(dates) & set(cpi["date"].to_list()))}


def real_level_shiller(shiller, config):
    """The 1970s line: Shiller's after-inflation total-return index, rebased.

    Args:
        shiller: Output of `fetch_shiller`.
        config: Parsed config.toml.

    Returns:
        DataFrame with `months` since the 1970s start and `level`.
    """
    s = config["stagflation"]
    start = date.fromisoformat(s["seventies_start"])
    df = shiller.filter(pl.col("date") >= start)
    if df["date"][0] != start:
        raise ValueError(f"no Shiller observation for {start}")
    return df.select(months=pl.int_range(pl.len()),
                     level=s["index_base"] * pl.col("real") / pl.col("real").first()).head(s["seventies_months"] + 1)


def plot(res, config):
    """Save the figure: the S&P 500, the floor and ceiling for the rest of the market, and the 1970s.

    Args:
        res: Output of `build`.
        config: Parsed config.toml.

    Returns:
        Path of the saved figure.
    """
    s = config["stagflation"]
    ai, old_start = date.fromisoformat(s["ai_start"]), date.fromisoformat(s["seventies_start"])
    name, span = next(iter(res["rest"])), s["hedge"]["span"]
    floor, ceiling = res["rest"][name]["floor"], res["rest"][name]["ceiling"][span]
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.plot(res["old"]["months"], res["old"]["level"], color="0.45", lw=1.3, label=f"S&P Composite from {old_start:%b %Y}")
    ax.plot(res["index"]["months"], res["index"]["level"], color="C0", lw=1.8, label=f"S&P 500 from {ai:%b %Y}")
    ax.fill_between(floor["months"], ceiling["level"], floor["level"], color="C1", alpha=0.18, lw=0)
    ax.plot(floor["months"], floor["level"], color="C1", lw=1.8,
            label="Without the Mag7, if AI lifted nothing else (subtraction)")
    ax.plot(ceiling["months"], ceiling["level"], color="C3", lw=1.8,
            label="Without the Mag7, if all shared movement was AI (hedge)")
    ax.axhline(s["index_base"], color="k", lw=0.8)
    ax.set_xlabel("Months since start")
    ax.set_ylabel(f"Value after inflation, dividends reinvested (start = {s['index_base']:.0f})")
    ax.set_title(f"The stock market without the AI trade: a range, against the 1970s (to {res['last']:%b %Y})")
    ax.legend(frameon=False, loc="upper right")
    fig.tight_layout()
    path = HERE / config["plot"]["out_dir"] / "stag1_real_equity.png"
    fig.savefig(path, dpi=config["plot"]["dpi"])
    plt.close(fig)
    return path


def main():
    """Build every figure and print the numbers behind them."""
    with open(HERE / "config.toml", "rb") as f:
        config = tomllib.load(f)
    s = config["stagflation"]
    base, pct, span, others = s["index_base"], s["percent"], s["hedge"]["span"], s["hedge"]["sensitivity_spans"]
    res = build(config)
    n = res["index"]["months"][-1]
    print(f"After inflation, dividends reinvested, {n} months to {res['last']:%b %Y} (start = {base:.0f}); percent a year in brackets")
    for name, line in (("S&P 500", res["index"]), ("Mag7 basket", res["ai"])):
        print(f"  {name:<28}{line['level'][-1]:7.1f} ({pct * per_year(line, base):+.1f})")
    old_n = res["old"].filter(pl.col("months") <= n)
    print(f"  {'1970s, same month count':<28}{old_n['level'][-1]:7.1f} ({pct * per_year(old_n, base):+.1f})   "
          f"low {res['old']['level'].min():.1f} at month {res['old']['level'].arg_min()}, "
          f"{res['old']['level'][-1]:.1f} at month {res['old']['months'][-1]}")
    print(f"Mag7 share of the index: {pct * res['weight'][0]:.1f}% at the start, {pct * res['weight'][1]:.1f}% now")
    print(f"Rest of the market: floor = subtraction; ceiling = hedged, span {span} months (spans {others} alongside)")
    for name, r in res["rest"].items():
        beta = r["beta"][span][res["window"]]
        alt = ", ".join(f"{pct * per_year(r['ceiling'][k], base):+.1f}" for k in others)
        print(f"  {name:<28}floor {r['floor']['level'][-1]:6.1f} ({pct * per_year(r['floor'], base):+.1f})   "
              f"ceiling {r['ceiling'][span]['level'][-1]:6.1f} ({pct * per_year(r['ceiling'][span], base):+.1f}; {alt})   "
              f"hedge ratio {beta.min():.2f} to {beta.max():.2f}, mean {beta.mean():.2f}")
    growth = build_growth(config)
    report_growth(growth)
    score, info = build_equity_score(res, config)
    report_equity_score(score, info, config)
    weekly = build_weekly_score(res, score, config)
    report_weekly_score(weekly, score, config)
    decomp = build_decomp(res, config)
    report_decomp(decomp, config)
    baseline = baseline_table(decomp, config)
    report_baseline(baseline, config)
    daily, falls = build_vol_response(config)
    report_vol_response(daily, falls, config)
    for path in (plot(res, config), plot_growth(growth, config), plot_equity_score(score, config),
                 plot_weekly_score(weekly, score, config), plot_vol_response(daily, falls, config),
                 plot_decomp(decomp, config), plot_baseline(baseline, config)):
        print(f"wrote {path.relative_to(HERE)}")


if __name__ == "__main__":
    main()
