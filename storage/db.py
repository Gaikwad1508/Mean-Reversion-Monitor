import sqlite3
from pathlib import Path


class SQLiteStore:
    def __init__(self, db_path="data/market_data.db"):
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self._create_tables()

    def _create_tables(self):
        cur = self.conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS bars (
                ts TEXT,
                symbol TEXT,
                timeframe TEXT,
                price REAL,
                volume REAL,
                PRIMARY KEY (ts, symbol, timeframe)
            )
        """)
        self.conn.commit()

    def insert_bars(self, rows):
        cur = self.conn.cursor()
        cur.executemany("""
            INSERT OR REPLACE INTO bars
            (ts, symbol, timeframe, price, volume)
            VALUES (?, ?, ?, ?, ?)
        """, rows)
        self.conn.commit()
