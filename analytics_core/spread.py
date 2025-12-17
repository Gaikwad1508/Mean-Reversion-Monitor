import pandas as pd  # Added this import to fix the NameError
import numpy as np

def compute_spread(pair: pd.DataFrame, hedge_ratio: pd.Series):
    """Calculates the spread: y - (beta * x)"""
    # Ensure indices align perfectly before subtraction
    common_idx = pair.index.intersection(hedge_ratio.index)
    aligned_pair = pair.loc[common_idx]
    aligned_hedge = hedge_ratio.loc[common_idx]
    
    return aligned_pair["y"] - (aligned_hedge * aligned_pair["x"])

def zscore(series: pd.Series, window: int = 100):
    """Standardizes the spread into a Z-Score"""
    mean = series.rolling(window=window).mean()
    std = series.rolling(window=window).std()
    
    # Use a small epsilon (1e-8) to avoid division by zero
    z = (series - mean) / (std + 1e-8)
    return z.replace([np.inf, -np.inf], np.nan).fillna(0.0)