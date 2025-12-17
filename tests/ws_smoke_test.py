import asyncio
import json
import websockets

async def test():
    url = "wss://fstream.binance.com/ws/btcusdt@trade"
    async with websockets.connect(url) as ws:
        msg = await ws.recv()
        print("RECEIVED:", json.loads(msg))

asyncio.run(test())
