import pandas as pd

def align_pair(df: pd.DataFrame, sym_x: str, sym_y: str):
    df["symbol"] = df["symbol"].str.upper()
    px = df[df.symbol == sym_x.upper()].set_index("ts")["price"]
    py = df[df.symbol == sym_y.upper()].set_index("ts")["price"]

    # Aligning using an outer join first, then filling, then inner join
    # guarantees the maximum number of usable data points
    combined = pd.concat([px, py], axis=1).sort_index().ffill().dropna()
    combined.columns = ["x", "y"]
    return combined