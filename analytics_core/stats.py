import numpy as np
import pandas as pd


def rolling_correlation(pair: pd.DataFrame, window: int = 100):
    return pair["x"].rolling(window).corr(pair["y"])


def half_life(spread: pd.Series):
    spread_lag = spread.shift(1)
    delta = spread - spread_lag

    beta = np.polyfit(spread_lag.dropna(), delta.dropna(), 1)[0]
    return -np.log(2) / beta if beta < 0 else None
