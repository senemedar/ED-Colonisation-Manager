import json

from pathlib import Path

from market_database import MarketDatabase
from settings_manager import SettingsManager


settings = SettingsManager()

JOURNAL_DIR = Path(
    settings.journal_path()
)

def load_market():

    market_file = (
        JOURNAL_DIR
        / "Market.json"
    )

    if not market_file.exists():
        return None

    try:

        with open(
            market_file,
            "r",
            encoding="utf-8"
        ) as f:

            return json.load(f)

    except Exception as e:

        print(
            f"[MARKET ERROR] {e}"
        )

        return None


def update_market_database():

    market = load_market()

    if not market:
        return None

    db = MarketDatabase()

    db.update_market(
        market
    )

    return market


def available_goods():

    market = load_market()

    if not market:
        return []

    result = []

    for item in market["Items"]:

        stock = item.get(
            "Stock",
            0
        )

        if stock <= 0:
            continue

        result.append(
            {
                "name": item.get(
                    "Name_Localised",
                    item.get("Name")
                ),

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
        )

    result.sort(
        key=lambda x: x["stock"],
        reverse=True
    )

    return result


def print_market():

    market = load_market()

    if not market:
        return

    print()
    print("=" * 80)

    print(
        market["StationName"]
    )

    print(
        market["StationType"]
    )

    print(
        market["timestamp"]
    )

    print("=" * 80)

    for item in available_goods():

        print(
            f"{item['name']:<30}"
            f"{item['stock']:>8}  "
            f"{item['buy_price']:>8} Cr"
        )


if __name__ == "__main__":

    market = update_market_database()

    if market:

        print(
            f"[MARKET SAVED] "
            f"{market['StationName']}"
        )

    print_market()
