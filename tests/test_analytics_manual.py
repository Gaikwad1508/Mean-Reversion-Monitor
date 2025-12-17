"""
Manual integration test for core pair analytics.
This file is NOT part of production runtime.
Used to validate ingestion, resampling, and analytics logic end-to-end.
"""

import asyncio

from ingestion.binance_ws import BinanceFuturesIngestor
from analytics_core.resample import resample_ticks
from analytics_core.pair_utils import align_pair
from analytics_core.hedge_ratio import rolling_hedge_ratio
from analytics_core.spread import compute_spread, zscore
from analytics_core.stats import rolling_correlation, half_life


ROLLING_WINDOW = 30
INGESTION_SECONDS = 60


async def main():
    # Start live ingestion
    ingestor = BinanceFuturesIngestor(["btcusdt", "ethusdt"])
    task = asyncio.create_task(ingestor.start())

    # Allow sufficient data to accumulate
    await asyncio.sleep(INGESTION_SECONDS)

    # Fetch ticks and resample
    ticks = ingestor.get_buffer()
    bars = resample_ticks(ticks, "1min")

    # Align pair
    pair = align_pair(bars, "BTCUSDT", "ETHUSDT")

    # Defensive check: ensure enough data
    if len(pair) < ROLLING_WINDOW:
        print("Not enough data for rolling analytics yet.")
        print(f"Bars available: {len(pair)} | Required: {ROLLING_WINDOW}")
        task.cancel()
        return

    # Core analytics
    hedge = rolling_hedge_ratio(pair, window=ROLLING_WINDOW)
    spread = compute_spread(pair, hedge)
    z = zscore(spread, window=ROLLING_WINDOW)
    corr = rolling_correlation(pair, window=ROLLING_WINDOW)

    # Output latest stats
    print("Latest hedge ratio:", round(float(hedge.iloc[-1]), 6))
    print("Latest z-score:", round(float(z.iloc[-1]), 3))
    print("Latest correlation:", round(float(corr.iloc[-1]), 3))
    print("Half-life:", round(half_life(spread), 2) if half_life(spread) else None)

    # Stop ingestion
    task.cancel()


if __name__ == "__main__":
    asyncio.run(main())
