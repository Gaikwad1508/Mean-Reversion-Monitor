import asyncio
import json
from datetime import datetime
import websockets


class BinanceFuturesIngestor:
    def __init__(self, symbols):
        self.symbols = [s.lower() for s in symbols]
        self.ws_urls = [
            f"wss://fstream.binance.com/ws/{sym}@trade"
            for sym in self.symbols
        ]
        self.buffer = []

    @staticmethod
    def _normalize_trade(msg):
        return {
            "ts": datetime.utcfromtimestamp(msg["T"] / 1000),
            "symbol": msg["s"],
            "price": float(msg["p"]),
            "size": float(msg["q"]),
        }

    async def start(self):
        async def consume(url):
            async with websockets.connect(url) as ws:
                async for msg in ws:
                    j = json.loads(msg)
                    if j.get("e") == "trade":
                        self.buffer.append(self._normalize_trade(j))

        await asyncio.gather(*[consume(u) for u in self.ws_urls])

    def get_buffer(self):
        return self.buffer
