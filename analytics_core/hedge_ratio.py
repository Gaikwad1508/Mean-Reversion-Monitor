import numpy as np
import pandas as pd

def rolling_hedge_ratio(pair: pd.DataFrame, window: int = 100):
    """
    Computes rolling OLS hedge ratio of y ~ beta * x
    """
    betas = []

    # Calculate rolling beta starting once we have enough window data
    for i in range(window, len(pair) + 1):
        window_df = pair.iloc[i - window:i]
        x = window_df["x"].values
        y = window_df["y"].values

        # Stability check: Ensure x has variance to avoid division by zero
        if np.std(x) < 1e-9:
            beta = betas[-1] if betas else 1.0
        else:
            beta = np.polyfit(x, y, 1)[0]
            
        betas.append(beta)

    index = pair.index[window - 1:]
    return pd.Series(betas, index=index, name="hedge_ratio")