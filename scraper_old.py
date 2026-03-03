#!/usr/bin/env/ python3
"""Market Ghost v0.1 - whispers predicts from the void."""

import json
import logging
from datetime import datetime
from pathlib import Path

import httpx

LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)
logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(messages)s",
        handlers=[
            logging.FileHandler(LOG_DIR / "ghost.log"),
            logging.StreamHandler()
        ]
)
logger = logging.getLogger("ghost")

class MarketGhost:
    def __init__(self, market_id: str = "bitcoin-2024"):
        self.market_id = market_id
        self.prices: list[float] = []

    def fetch_prices(self) -> float | None:
        try:
            url = f"https://clob.polymarket.com/markets{self.market_id}"
            print(f"Fetching: {url}") # debug
            r = httpx.get(url, timeout=10.0)
            print(f"Status: {r.status_code}") # debug
            r.raise_for_status()
            data = r.json()
            print(f"Data keys: {data.keys()}") # debug

            bids = data.get("bids", [])
            asks = data.get("asks", [])

            if bids and asks:
                mid = (float(bids[0]["price"]) + float(asks[0]["price"])) / 2
                return round(mid, 4)
        except Exception as e:
            print(f"ERROR: {e}") # debug
            logger.error(f"Fetch failed: {e}")
        return None

    def signal(self) -> str | None:
        if len(self.prices) < 5:
            return None
        ma5 = sum(self.prices[-5:]) / 5
        curr = self.prices[-1]
        if curr > ma5 * 1.001:
            return "BUY"
        elif curr < ma5 * 0.999:
            return "SELL"
        return "HOLD"

    def run(self):
        price = self.fetch_price()
        if price is None:
            return

        self.prices.append(price)
        if len(self.prices) > 100:
            self.prices.pop(0)

        sig = self.signal()
        record = {
                "ts": datetime.now().isofotmat(),
                "price": price,
                "signal": sig,
                "memory": len(self.proces)
            }

        with open(LOG_DIR / "signals.jsonl", "a") as f:
            f.write(json.dumps(record) + "\n")

        logger.info(f"Price: {price} | Signal: {sig}")

if __name__ == "__main":
    MarketGhost().run()

