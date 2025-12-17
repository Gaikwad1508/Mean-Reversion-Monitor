import pandas as pd
import numpy as np


def compute_spread(pair: pd.DataFrame, hedge_ratio: pd.Series):
    aligned = pair.loc[hedge_ratio.index]
    return aligned["y"] - hedge_ratio * aligned["x"]


def zscore(series: pd.Series, window: int = 100, min_std: float = 1e-6):
    mean = series.rolling(window).mean()
    std = series.rolling(window).std()

    std = std.replace(0, np.nan)
    z = (series - mean) / std

    return z.fillna(0.0)
