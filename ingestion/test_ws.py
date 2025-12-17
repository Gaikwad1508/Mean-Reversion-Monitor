import asyncio
from binance_ws import BinanceFuturesIngestor

async def main():
    ingestor = BinanceFuturesIngestor(["btcusdt", "ethusdt"])

    task = asyncio.create_task(ingestor.start())

    # Let it run for 5 seconds
    await asyncio.sleep(5)

    print(f"Ticks received: {len(ingestor.get_buffer())}")

    # Print first 5 ticks as sample
    for tick in ingestor.get_buffer()[:5]:
        print(tick)

    task.cancel()

asyncio.run(main())
