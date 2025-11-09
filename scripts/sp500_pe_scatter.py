"""Generate scatter plot of S&P 500 median P/E ratio vs. 6-month forward returns.

The script relies on the long-run S&P 500 price and earnings history maintained in the
`datasets/s-and-p-500` GitHub repository. The monthly price series is combined with the
reported earnings to approximate the index's median P/E ratio (price divided by
earnings) for each observation.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DATA_URL = "https://raw.githubusercontent.com/datasets/s-and-p-500/master/data/data.csv"

def fetch_sp500_history() -> pd.DataFrame:
    """Fetch monthly S&P 500 price and earnings history."""
    dataset = pd.read_csv(DATA_URL, parse_dates=["Date"])  # type: ignore[arg-type]
    if dataset.empty:
        raise RuntimeError("Failed to download S&P 500 history from GitHub")

    dataset = dataset.rename(columns={"Date": "date", "SP500": "price", "Earnings": "earnings"})
    dataset = dataset.set_index("date").sort_index()
    dataset = dataset.loc[~dataset.index.duplicated(keep="first")]
    return dataset

def compute_median_pe(dataset: pd.DataFrame) -> pd.Series:
    """Approximate the median P/E ratio using the price-to-earnings series."""
    pe = dataset["price"] / dataset["earnings"]
    pe = pe.replace([np.inf, -np.inf], np.nan).dropna()
    return pe

@dataclass
class PreparedData:
    median_pe: pd.Series
    forward_returns: pd.Series

def prepare_data() -> PreparedData:
    dataset = fetch_sp500_history()
    prices = dataset["price"].dropna()
    median_pe = compute_median_pe(dataset)

    six_month_forward = prices.shift(-6)
    forward_returns = (six_month_forward / prices - 1).dropna()

    aligned_pe = median_pe.reindex(prices.index).dropna()
    aligned_returns = forward_returns.reindex(aligned_pe.index).dropna()

    common_index = aligned_pe.index.intersection(aligned_returns.index)
    return PreparedData(median_pe=aligned_pe.loc[common_index], forward_returns=aligned_returns.loc[common_index])

def plot_scatter(data: PreparedData, output: str | None = None) -> None:
    plt.figure(figsize=(10, 6))
    plt.scatter(data.median_pe, data.forward_returns * 100, alpha=0.6, edgecolor="k", linewidth=0.5)
    plt.title("S&P 500 Median P/E vs. 6-Month Forward Returns")
    plt.xlabel("Median P/E Ratio")
    plt.ylabel("6-Month Forward Return (%)")
    plt.grid(True, linestyle="--", alpha=0.3)

    if output:
        plt.savefig(output, dpi=300, bbox_inches="tight")
    else:
        plt.show()

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", "-o", help="Path to save the generated scatter plot image")
    args = parser.parse_args()

    data = prepare_data()
    plot_scatter(data, args.output)

if __name__ == "__main__":
    main()
