import pandas as pd


def align_pair(df: pd.DataFrame, sym_x: str, sym_y: str):
    """
    Input df columns: [ts, symbol, price, volume]
    Output: aligned price series
    """
    px = df[df.symbol == sym_x].set_index("ts")["price"]
    py = df[df.symbol == sym_y].set_index("ts")["price"]

    pair = pd.concat([px, py], axis=1, join="inner")
    pair.columns = ["x", "y"]

    return pair.dropna()
