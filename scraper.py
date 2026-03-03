#!/usr/bin/env python3
"""Market Ghost v0.1"""

import json
import logging
from datetime import datetime
from pathlib import Path
import httpx

# Setup logging
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_DIR / "ghost.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("ghost")


class MarketGhost:
    def __init__(self, market_id: str = "eth-upown-5min-1772568300"):
        self.market_id = market_id
        self.prices = []
        
    def fetch_price(self):
        try:
            url = f"https://clob.polymarket.com/markets/{self.market_id}"
            logger.info(f"Fetching {url}")
            r = httpx.get(url, timeout=10.0)
            logger.info(f"Status: {r.status_code}")
            data = r.json()
            
            bids = data.get("bids", [])
            asks = data.get("asks", [])
            
            if bids and asks:
                mid = (float(bids[0]["price"]) + float(asks[0]["price"])) / 2
                return round(mid, 4)
            else:
                logger.warning("No bids/asks in response")
        except Exception as e:
            logger.error(f"Fetch failed: {e}")
        return None
    
    def signal(self):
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
        logger.info("Ghost running...")
        price = self.fetch_price()
        if price is None:
            logger.warning("No price fetched")
            return
        
        self.prices.append(price)
        if len(self.prices) > 100:
            self.prices.pop(0)
        
        sig = self.signal()
        record = {
            "ts": datetime.now().isoformat(),
            "price": price,
            "signal": sig,
            "memory": len(self.prices)
        }
        
        with open(LOG_DIR / "signals.jsonl", "a") as f:
            f.write(json.dumps(record) + "\n")
        
        logger.info(f"Price: {price} | Signal: {sig}")


if __name__ == "__main__":
    MarketGhost().run()
