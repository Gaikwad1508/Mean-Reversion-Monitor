import pandas as pd

_FREQ_MAP = {
    "1s": "1S",
    "1m": "1T",
    "5m": "5T",
}

def resample_ticks(ticks, timeframe: str):
    if not ticks:
        return pd.DataFrame()

    freq = _FREQ_MAP[timeframe]
    df = pd.DataFrame(ticks)
    df["ts"] = pd.to_datetime(df["ts"])
    df = df.set_index("ts")

    # Group by symbol and resample to the requested frequency
    bars = (
        df.groupby("symbol")
        .resample(freq)
        .agg(
            price=("price", "last"),
            volume=("size", "sum"),
        )
    )

    # Use forward fill to handle seconds with no trades for one symbol
    # This prevents 'inner join' from dropping rows later
    bars["price"] = bars.groupby(level=0)["price"].ffill()
    bars["volume"] = bars["volume"].fillna(0)

    return bars.reset_index()