import pandas as pd

def resample_ticks(ticks, timeframe: str):
    if not ticks:
        return pd.DataFrame()

    df = pd.DataFrame(ticks)
    df["ts"] = pd.to_datetime(df["ts"])
    df = df.set_index("ts")

    # Resample and take the last price in the bucket
    bars = df.groupby("symbol").resample("1S").agg({"price": "last", "size": "sum"})

    # CRITICAL: Forward fill prices for each symbol individually
    # This ensures that if ETH doesn't trade for 2 seconds, it keeps its last price
    bars["price"] = bars.groupby(level=0)["price"].ffill()
    
    return bars.reset_index()