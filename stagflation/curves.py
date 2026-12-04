"""Build the rest-of-market return series: by subtraction (floor) and by hedge (ceiling)."""

import numpy as np
import polars as pl

from data import MONTHS_PER_YEAR
from rls import rls


def returns(total, tickers):
    """Period returns with dividends reinvested.

    Args:
        total: DataFrame of dividend-adjusted prices, one column per ticker.
        tickers: Columns wanted.

    Returns:
        (T, n) array; the first row is NaN.
    """
    p = total.select(tickers).to_numpy()
    out = np.full_like(p, np.nan)
    out[1:] = p[1:] / p[:-1] - 1.0
    return out


def basket(close, total, weights_now, index):
    """Return of a basket of index members, and its weight in the index.

    Today's index weights are walked back in time by each member's price
    relative to the index. This ignores changes in share count (buybacks),
    a few percent of each weight over several years. The return in period t
    uses weights from the end of period t-1.

    Args:
        close: DataFrame of traded prices.
        total: DataFrame of dividend-adjusted prices, same rows.
        weights_now: Dict of member ticker to its index weight today.
        index: Ticker of the index fund.

    Returns:
        Tuple (r, w): (T,) basket return and (T,) basket weight in the index
        at the end of the prior period. First row NaN.
    """
    names = list(weights_now)
    rel = close.select(names).to_numpy() / close[index].to_numpy()[:, None]
    w = rel / rel[-1] * np.array([weights_now[n] for n in names])
    w_prior = np.vstack([np.full(len(names), np.nan), w[:-1]])
    total_w = w_prior.sum(axis=1)
    return (w_prior * returns(total, names)).sum(axis=1) / total_w, total_w


def without(r_index, r_basket, w_basket):
    """Index return with a basket removed, by subtraction (an identity, not a model).

    Args:
        r_index: (T,) index return.
        r_basket: (T,) basket return.
        w_basket: (T,) basket weight in the index at the end of the prior period.

    Returns:
        (T,) return of everything in the index except the basket.
    """
    return (r_index - w_basket * r_basket) / (1.0 - w_basket)


def hedged(r_rest, r_ai, r_cash, span, cfg):
    """Remove the AI basket's return above cash from the rest of the market.

    The hedge ratio for period t comes from exponentially weighted recursive
    least squares (with a constant) on periods before t. Only the hedge ratio
    times the basket's return above cash is removed; the constant stays in.

    Args:
        r_rest: (T,) rest-of-market return.
        r_ai: (T,) AI basket return.
        r_cash: (T,) cash return.
        span: RLS span in periods.
        cfg: The `[stagflation.hedge]` table of config.toml.

    Returns:
        Tuple (r, beta): (T,) hedged return and (T,) the hedge ratio used.
    """
    x = r_ai - r_cash
    X = np.column_stack([np.ones_like(x), np.nan_to_num(x)])  # a NaN row is skipped via y
    y = np.where(np.isnan(x), np.nan, r_rest - r_cash)
    fit = rls(y, X, span, np.full(2, cfg["theta0"]), np.full(2, cfg["p0"]))
    beta = np.concatenate([[cfg["theta0"]], fit.params[:-1, 1]])  # known before period t
    return r_rest - beta * x, beta


def real_level(dates, r, cpi, start, base):
    """Value after inflation of money invested at the end of `start`.

    Args:
        dates: (T,) period-start dates of the returns.
        r: (T,) returns.
        cpi: DataFrame with `date` and `cpi`.
        start: Month the line is indexed to; returns after it are compounded.
        base: Index level at `start`.

    Returns:
        DataFrame with `months` since `start` and `level`. Months with no
        published consumer prices are left out.
    """
    df = pl.DataFrame({"date": dates, "r": r}).filter(pl.col("date") >= start)
    df = df.with_columns(nominal=pl.when(pl.col("date") == start).then(1.0).otherwise(1.0 + pl.col("r")).cum_prod())
    df = df.join(cpi, on="date", how="inner").sort("date")
    if df["date"][0] != start:
        raise ValueError(f"no consumer prices for {start}")
    d, real = pl.col("date"), pl.col("nominal") / pl.col("cpi")
    months = MONTHS_PER_YEAR * (d.dt.year() - start.year) + d.dt.month() - start.month
    return df.select(months=months, level=base * real / real.first())


def per_year(line, base):
    """Compound yearly growth of a `real_level` line, as a fraction."""
    return (line["level"][-1] / base) ** (MONTHS_PER_YEAR / line["months"][-1]) - 1.0
