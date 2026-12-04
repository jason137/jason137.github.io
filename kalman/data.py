"""Pull the 10-year and 2-year Treasury yields from FRED and sample them by period."""

import io
import urllib.request
from datetime import timedelta

import polars as pl


def fetch_series(series, cfg):
    """Download one FRED series from the public CSV endpoint (no API key).

    Args:
        series: FRED series ID.
        cfg: The `[data]` table of config.toml.

    Returns:
        DataFrame with columns `date` and `value`, sorted, nulls dropped.
    """
    url = cfg["url"].format(series=series)
    with urllib.request.urlopen(url, timeout=cfg["timeout_s"]) as resp:
        raw = resp.read()
    df = pl.read_csv(io.BytesIO(raw), null_values=[cfg["null_marker"]], try_parse_dates=True)
    df.columns = ["date", "value"]
    return df.with_columns(pl.col("value").cast(pl.Float64)).drop_nulls().sort("date")


def _closed(last_day):
    """True if `last_day` is the final weekday of its month."""
    step = 3 if last_day.weekday() == 4 else 1  # Friday rolls to Monday
    return (last_day + timedelta(days=step)).month != last_day.month


def build_dataset(config):
    """Build the modelling table at the sampling period set in config.

    Days on which both yields are published are kept, the last such day of
    each period is taken, and changes are computed between those. A final
    period that has not finished is dropped.

    Args:
        config: Parsed config.toml.

    Returns:
        DataFrame with columns `date` (period start), `long` and `short`
        (period-end yields, percent), `d_long` (change in the long yield,
        basis points) and `d_slope` (change in the long-minus-short gap,
        basis points).
    """
    cfg, bp = config["data"], config["units"]["bp_per_point"]
    diff = lambda expr: bp * (expr - expr.shift(1))
    long = fetch_series(cfg["long"], cfg).rename({"value": "long"})
    short = fetch_series(cfg["short"], cfg).rename({"value": "short"})
    daily = long.join(short, on="date", how="inner").sort("date")
    table = (daily.group_by(pl.col("date").dt.truncate(config["sample"]["every"]))
             .agg(pl.col("long").last(), pl.col("short").last()).sort("date"))
    if not _closed(daily["date"][-1]):
        table = table.head(table.height - 1)
    return table.with_columns(d_long=diff(pl.col("long")),
                              d_slope=diff(pl.col("long") - pl.col("short"))).drop_nulls()
