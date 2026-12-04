"""GDP growth with and without AI-related investment, beside inflation.

Accounting only: AI-related investment's contribution to growth (net of the
matching imports) is subtracted from real GDP growth. Like the subtraction
line for stocks, this removes the direct effect and nothing downstream.
"""

from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import polars as pl

from data import MONTHS_PER_QUARTER, fetch_fed_contributions, fetch_series

HERE = Path(__file__).parent


def quarter_label(d):
    """Format a quarter-start date as e.g. "2025 Q1"."""
    return f"{d.year} Q{(d.month - 1) // MONTHS_PER_QUARTER + 1}"


def build_growth(config):
    """Join GDP growth, the AI-investment contribution and inflation by quarter.

    Args:
        config: Parsed config.toml.

    Returns:
        DataFrame, one row per quarter from the configured start: `date`,
        `growth` (real GDP, percent at an annual rate), `ai` (net AI-investment
        contribution, points), `ai_gross` (before netting imports), `ex_ai`
        (growth minus `ai`) and `inflation` (average over the quarter's
        months of the 12-month change in consumer prices, percent; months
        with no published figure are left out).
    """
    s, dcfg = config["stagflation"], config["data"]
    g = s["growth"]
    growth = fetch_series(g["real_gdp_growth"], dcfg).rename({"value": "growth"})
    fed = fetch_fed_contributions(g["fed"], dcfg["timeout_s"])
    cpi = fetch_series(s["cpi"], dcfg)
    earlier = cpi.select(date=pl.col("date").dt.offset_by(f"{g['inflation_months']}mo"), base="value")
    infl = (cpi.join(earlier, on="date", how="inner")
            .select(date=pl.col("date").dt.truncate(f"{MONTHS_PER_QUARTER}mo"),
                    inflation=s["percent"] * (pl.col("value") / pl.col("base") - 1))
            .group_by("date").agg(pl.col("inflation").mean()))
    return (fed.join(growth, on="date", how="inner").join(infl, on="date", how="left")
            .filter(pl.col("date") >= date.fromisoformat(g["start"])).sort("date")
            .with_columns(ai=pl.col("investment") + pl.col("net_exports"), ai_gross=pl.col("investment"))
            .with_columns(ex_ai=pl.col("growth") - pl.col("ai"))
            .select("date", "growth", "ai", "ai_gross", "ex_ai", "inflation"))


def plot_growth(table, config):
    """Save the figure: quarterly growth with and without AI investment, and inflation.

    Args:
        table: Output of `build_growth`.
        config: Parsed config.toml.

    Returns:
        Path of the saved figure.
    """
    labels = [quarter_label(d) for d in table["date"]]
    x, width = np.arange(table.height), 0.4
    fig, (top, low) = plt.subplots(2, 1, figsize=(10, 6.5), sharex=True, height_ratios=[2, 1])
    top.bar(x - width / 2, table["growth"], width, color="C0", label="Real GDP growth")
    top.bar(x + width / 2, table["ex_ai"], width, color="C1", label="Without AI-related investment (net of imports)")
    for ax, mean, colour in ((top, table["growth"].mean(), "C0"), (top, table["ex_ai"].mean(), "C1")):
        ax.axhline(mean, color=colour, lw=1.0, ls=":")
    top.axhline(0, color="k", lw=0.8)
    top.set_ylabel("Percent, annual rate")
    top.set_title("GDP growth with and without AI-related investment (dotted: averages), and inflation")
    top.legend(frameon=False, loc="upper left")
    low.plot(x, table["inflation"], color="C3", lw=1.8, marker="o", ms=3,
             label=f"Consumer-price inflation over {config['stagflation']['growth']['inflation_months']} months (not adjusted for AI)")
    low.set_ylabel("Percent")
    low.set_ylim(0, None)
    low.legend(frameon=False, loc="upper right")
    low.set_xticks(x, labels, rotation=45, ha="right")
    fig.tight_layout()
    path = HERE / config["plot"]["out_dir"] / "stag2_gdp.png"
    fig.savefig(path, dpi=config["plot"]["dpi"])
    plt.close(fig)
    return path


def report_growth(table):
    """Print the numbers behind the growth figure, by year and overall."""
    print(f"GDP growth, percent at an annual rate, {quarter_label(table['date'][0])} to {quarter_label(table['date'][-1])}")
    print(f"  {'':<10}{'growth':>8}{'AI net':>8}{'AI gross':>10}{'without AI':>12}{'inflation':>11}")
    by_year = table.group_by(pl.col("date").dt.year().alias("year"), maintain_order=True).agg(
        pl.exclude("date").mean(), n=pl.len())
    rows = [(f"{r['year']} ({r['n']}q)", r) for r in by_year.iter_rows(named=True)]
    rows.append(("All", table.select(pl.exclude("date").mean()).row(0, named=True)))
    for label, r in rows:
        print(f"  {label:<10}{r['growth']:>8.2f}{r['ai']:>8.2f}{r['ai_gross']:>10.2f}{r['ex_ai']:>12.2f}{r['inflation']:>11.2f}")
    neg = table.filter(pl.col("ex_ai") < 0)
    print(f"  quarters below zero: actual {table.filter(pl.col('growth') < 0).height}, without AI {neg.height} of {table.height}")
