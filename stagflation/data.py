"""Downloads for the stagflation folder: FRED, Yahoo and Shiller's spreadsheet."""

import io
import urllib.request
from datetime import date

import polars as pl
import yfinance as yf

MONTHS_PER_YEAR = 12  # calendar constant
MONTHS_PER_QUARTER = 3  # calendar constant
WEEKS_PER_YEAR = 52  # calendar constant
DAILY = "1d"  # Yahoo's name for daily bars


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


def fetch_prices(tickers, start, interval, keep_missing=False):
    """Download closes from Yahoo, with and without dividends reinvested.

    The current, unfinished period (this month, or today for daily bars) is dropped.

    Args:
        tickers: List of Yahoo tickers.
        start: First date wanted (ISO string).
        interval: Yahoo bar length, e.g. "1mo".
        keep_missing: Keep rows where some tickers have no price (as nulls),
            for baskets whose members were listed at different times.

    Returns:
        Tuple (close, total): DataFrames with `date` (period start) and one
        column per ticker. `close` is the traded price, `total` the
        dividend-adjusted price. Rows where any ticker is missing are dropped
        unless `keep_missing`.
    """
    raw = yf.download(tickers, start=start, interval=interval, auto_adjust=False, progress=False)
    dates = [d.date() for d in raw.index.to_pydatetime()]
    this_period = date.today() if interval == DAILY else date.today().replace(day=1)

    def frame(field):
        cols = {"date": dates} | {t: raw[field][t].to_numpy() for t in tickers}
        df = pl.DataFrame(cols).fill_nan(None).filter(pl.col("date") < this_period).sort("date")
        return df if keep_missing else df.drop_nulls()

    return frame("Close"), frame("Adj Close")


def fetch_index_weights(fund, names):
    """Today's weight of each named stock in an index fund, from Yahoo's top holdings.

    Args:
        fund: Yahoo ticker of the index fund.
        names: Stock tickers wanted.

    Returns:
        Dict of ticker to weight (fraction of the fund).

    Raises:
        KeyError: If a name is not among the holdings Yahoo publishes.
    """
    held = yf.Ticker(fund).funds_data.top_holdings["Holding Percent"]
    missing = [n for n in names if n not in held.index]
    if missing:
        raise KeyError(f"{fund} top holdings do not list {missing}")
    return {n: float(held[n]) for n in names}


def fetch_sector_weights(fund, sectors):
    """Today's weight of each named sector in an index fund, from Yahoo.

    Args:
        fund: Yahoo ticker of the index fund.
        sectors: Dict of sector fund ticker to Yahoo's name for that sector.

    Returns:
        Dict of sector fund ticker to weight (fraction of the fund).
    """
    held = yf.Ticker(fund).funds_data.sector_weightings
    return {ticker: float(held[name]) for ticker, name in sectors.items()}


def fetch_shiller(cfg, timeout_s):
    """Download Shiller's monthly real total-return index for the S&P Composite.

    Args:
        cfg: The `[stagflation.shiller]` table of config.toml.
        timeout_s: Download timeout in seconds.

    Returns:
        DataFrame with `date` (month start) and `real` (index level after
        inflation, dividends reinvested). Prices are monthly averages of
        daily closes, not month-end values.
    """
    with urllib.request.urlopen(cfg["url"], timeout=timeout_s) as resp:
        raw = resp.read()
    sheet = pl.read_excel(io.BytesIO(raw), sheet_name=cfg["sheet"], engine="calamine", has_header=False)
    frac = pl.col(sheet.columns[cfg["date_fraction_col"]]).cast(pl.Float64, strict=False)
    real = pl.col(sheet.columns[cfg["real_total_return_col"]]).cast(pl.Float64, strict=False)
    frac_in, year = pl.col("frac"), pl.col("frac").floor()
    month = ((frac_in - year) * MONTHS_PER_YEAR + cfg["month_midpoint"]).round()
    return (sheet.select(frac=frac, real=real).drop_nulls()
            .select(date=pl.date(year.cast(pl.Int32), month.cast(pl.Int8), 1), real="real").sort("date"))


def fetch_fed_contributions(cfg, timeout_s):
    """Download the Federal Reserve Board's AI-investment contributions to GDP growth.

    Source: Soto, Thieu and Allen (2026), "The AI Buildout and the Economy",
    FEDS Notes, figure 7. The file is a fixed snapshot; it does not update.

    Args:
        cfg: The `[stagflation.growth.fed]` table of config.toml.
        timeout_s: Download timeout in seconds.

    Returns:
        DataFrame with `date` (quarter start), `investment` (software, data
        centers, power facilities, computers) and `net_exports` (computers and
        parts), in percentage points of annualized quarterly GDP growth.
    """
    req = urllib.request.Request(cfg["url"], headers={"User-Agent": cfg["user_agent"]})
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        raw = resp.read()
    sheet = pl.read_excel(io.BytesIO(raw), sheet_name=cfg["sheet"], engine="calamine", has_header=False)
    col = lambda i: pl.col(sheet.columns[i]).cast(pl.Float64)
    period = pl.col(sheet.columns[0])
    year = period.str.slice(0, 4).cast(pl.Int32)
    quarter = period.str.slice(-1).cast(pl.Int8)
    return (sheet.filter(period.str.contains(cfg["period_pattern"]))
            .select(date=pl.date(year, (quarter - 1) * MONTHS_PER_QUARTER + 1, 1),
                    investment=pl.sum_horizontal([col(i) for i in cfg["investment_cols"]]),
                    net_exports=col(cfg["net_export_col"])).sort("date"))
