import logging, random
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

def _reservoir_sample(df: pd.DataFrame, k: int, order_col: str) -> pd.DataFrame:
    """Reservoir sampling to downsample large time series while preserving order."""
    n = len(df)
    if n <= k:
        return df
    reservoir = list(range(k))
    for i in range(k):
        reservoir[i] = i
    for i in range(k, n):
        j = random.randint(0, i)
        if j < k:
            reservoir[j] = i
    return df.iloc[reservoir].sort_values(order_col)

def plot_signal(agg_df: pd.DataFrame, out_path: str, max_points: int = 2000):
    if agg_df.empty:
        return None
    df = agg_df.sort_values("t_window_start")
    if len(df) > max_points:
        df = _reservoir_sample(df, max_points, "t_window_start")

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(df["t_window_start"], df["signal_mean"], label="Composite Signal")
    ax.fill_between(df["t_window_start"], df["signal_ci_low"], df["signal_ci_high"], alpha=0.2, label="95% CI")
    ax.set_title("Aggregated Composite Signal (5‑min)")
    ax.set_xlabel("Time (UTC)")
    ax.set_ylabel("Signal")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_path, dpi=120)
    plt.close(fig)
    return out_path
