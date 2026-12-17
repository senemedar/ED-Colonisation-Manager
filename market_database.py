import json
from pathlib import Path


class MarketDatabase:

    def __init__(self):
        self.file = Path(
            "markets.json"
        )

        self.data = {
            "markets": {}
        }

        # Load existing database
        self.load()

        # Create file if missing
        if not self.file.exists():
            print(
                "[MARKET DB] Creating new database..."
            )

            self.save()

    def load(self):

        if not self.file.exists():
            return

        try:

            with open(
                self.file,
                "r",
                encoding="utf-8"
            ) as f:

                self.data = json.load(f)

        except Exception:

            self.data = {
                "markets": {}
            }

    def save(self):

        with open(
            self.file,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                self.data,
                f,
                indent=4,
                ensure_ascii=False
            )

    def update_market(
        self,
        market_json
    ):

        market_id = str(
            market_json["MarketID"]
        )

        goods = {}

        for item in market_json["Items"]:

            stock = item.get(
                "Stock",
                0
            )

            if stock <= 0:
                continue

            name = item.get(
                "Name_Localised",
                item.get("Name")
            )

            goods[name] = {

                "stock": stock,

                "buy_price":
                item.get(
                    "BuyPrice",
                    0
                ),

                "producer":
                item.get(
                    "Producer",
                    False
                ),

                "consumer":
                item.get(
                    "Consumer",
                    False
                ),

                "category":
                item.get(
                    "Category_Localised",
                    "Unknown"
                )
            }

        self.data[
            "markets"
        ][
            market_id
        ] = {

            "market_id":
            market_id,

            "name":
            market_json.get(
                "StationName"
            ),

            "station_type":
            market_json.get(
                "StationType"
            ),

            "system":
            market_json.get(
                "StarSystem"
            ),

            "timestamp":
            market_json.get(
                "timestamp"
            ),

            "goods":
            goods
        }

        self.save()