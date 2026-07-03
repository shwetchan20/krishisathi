import json
from pathlib import Path

from app.utils.logger import log


DATA_FILE = Path("data/market_prices.json")


class MarketAgent:

    def __init__(self):

        self.market_data = {}

        self._load()

    def _load(self):

        if not DATA_FILE.exists():

            log(
                "MARKET",
                "market_prices.json not found"
            )

            self.market_data = {}

            return

        with open(
            DATA_FILE,
            "r",
            encoding="utf-8"
        ) as f:

            self.market_data = json.load(f)

    def get_price(
        self,
        crop,
        city="Delhi"
    ):

        crop_data = self.market_data.get(crop)

        if crop_data is None:

            return {

                "crop": crop,
                "city": city,
                "price": None,
                "unit": "₹/kg"

            }

        city_data = crop_data.get(city)

        if city_data is None:

            city_data = list(crop_data.values())[0]

        return {

            "crop": crop,
            "city": city,
            "price": city_data["price"],
            "unit": "₹/kg"

        }


market_agent = MarketAgent()