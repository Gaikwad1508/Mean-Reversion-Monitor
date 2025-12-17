import asyncio
import threading


class IngestionRunner:
    def __init__(self, ingestor):
        self.ingestor = ingestor
        self.thread = None

    def _run(self):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(self.ingestor.start())

    def start(self):
        if self.thread is None or not self.thread.is_alive():
            self.thread = threading.Thread(target=self._run, daemon=True)
            self.thread.start()

    def stop(self):
        if self.ingestor:
            self.ingestor.stop()
