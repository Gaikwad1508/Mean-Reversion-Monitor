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

    bars = (
        df.groupby("symbol")
          .resample(freq)
          .agg(
              price=("price", "last"),
              volume=("size", "sum"),
          )
          .reset_index()
    )

    # keep only rows where price exists
    bars = bars[bars["price"].notna()]

    return bars
