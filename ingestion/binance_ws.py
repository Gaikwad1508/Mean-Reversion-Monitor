import asyncio
import json
from datetime import datetime
import websockets

class BinanceFuturesIngestor:
    def __init__(self, symbols, max_buffer=5000):
        self.symbols = [s.lower() for s in symbols]
        self.ws_urls = [
            f"wss://fstream.binance.com/ws/{sym}@trade"
            for sym in self.symbols
        ]
        self.buffer = []
        self.max_buffer = max_buffer

    @staticmethod
    def _normalize_trade(msg):
        return {
            "ts": datetime.fromtimestamp(msg["T"] / 1000),
            "symbol": msg["s"],
            "price": float(msg["p"]),
            "size": float(msg["q"]),
        }

    async def start(self):
        async def consume(url):
            try:
                async with websockets.connect(url) as ws:
                    async for msg in ws:
                        j = json.loads(msg)
                        if j.get("e") == "trade":
                            data = self._normalize_trade(j)
                            self.buffer.append(data)
                            
                            # Keep buffer size manageable
                            if len(self.buffer) > self.max_buffer:
                                self.buffer.pop(0)
            except Exception as e:
                print(f"WS Error: {e}")
                await asyncio.sleep(5) # Retry logic

        await asyncio.gather(*[consume(u) for u in self.ws_urls])

    def get_buffer(self):
        return self.buffer.copy()