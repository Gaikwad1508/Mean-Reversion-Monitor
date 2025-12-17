import pandas as pd

def align_pair(df: pd.DataFrame, sym_x: str, sym_y: str):
    """
    Input df columns: [ts, symbol, price, volume]
    Output: aligned price series with casing normalization
    """
    # Force all symbol columns and search terms to uppercase
    df["symbol"] = df["symbol"].str.upper()
    sym_x, sym_y = sym_x.upper(), sym_y.upper()

    px = df[df.symbol == sym_x].set_index("ts")["price"]
    py = df[df.symbol == sym_y].set_index("ts")["price"]

    # Align both series on the same timestamps
    pair = pd.concat([px, py], axis=1, join="inner")
    pair.columns = ["x", "y"]

    return pair.sort_index().dropna()