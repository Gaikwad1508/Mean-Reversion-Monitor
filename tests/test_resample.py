import asyncio
from ingestion.binance_ws import BinanceFuturesIngestor
from analytics_core.resample import resample_ticks
from storage.db import SQLiteStore


async def main():
    ingestor = BinanceFuturesIngestor(["btcusdt", "ethusdt"])
    store = SQLiteStore()

    task = asyncio.create_task(ingestor.start())
    await asyncio.sleep(10)

    ticks = ingestor.get_buffer()
    bars = resample_ticks(ticks, "1S")

    print(bars.head())

    rows = [
        (row.ts.isoformat(), row.symbol, "1S", row.price, row.volume)
        for row in bars.itertuples()
    ]
    store.insert_bars(rows)

    task.cancel()

asyncio.run(main())
