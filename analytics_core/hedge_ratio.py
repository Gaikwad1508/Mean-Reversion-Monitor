import numpy as np
import pandas as pd


def rolling_hedge_ratio(pair: pd.DataFrame, window: int = 100):
    """
    Computes rolling OLS hedge ratio of y ~ beta * x
    """
    betas = []

    for i in range(window, len(pair)):
        x = pair["x"].iloc[i - window:i].values
        y = pair["y"].iloc[i - window:i].values

        beta = np.polyfit(x, y, 1)[0]
        betas.append(beta)

    index = pair.index[window:]
    return pd.Series(betas, index=index, name="hedge_ratio")
