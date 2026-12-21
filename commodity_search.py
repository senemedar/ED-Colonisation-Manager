from system_database import SystemDatabase


class CommoditySearch:

    def __init__(self, market_db):

        self.market_db = market_db

        self.system_db = SystemDatabase()

    def search(
        self,
        commodity_name,
        sort_by="price",
        origin_system=None
    ):

        results = []

        if not commodity_name:
            return results

        query = commodity_name.strip().casefold()

        if not query:
            return results

        #
        # LOAD DATABASES
        #

        self.market_db.load()
        self.system_db.load()

        markets = self.market_db.data.get(
            "markets",
            {}
        )

        if not isinstance(markets, dict):
            return results

        #
        # SEARCH MARKETS
        #

        for market_id, market in markets.items():

            goods = market.get(
                "goods",
                {}
            )

            if not isinstance(goods, dict):
                continue

            market_system = market.get(
                "system"
            )

            #
            # CALCULATE DISTANCE
            #

            distance = None

            if origin_system and market_system:

                distance = self.system_db.distance(
                    origin_system,
                    market_system
                )

            #
            # SEARCH COMMODITIES
            #

            for commodity, data in goods.items():

                if query not in commodity.casefold():
                    continue

                stock = int(
                    data.get("stock", 0)
                )

                if stock <= 0:
                    continue

                results.append(
                    {
                        "commodity": commodity,

                        "category": data.get(
                            "category",
                            "Unknown"
                        ),

                        "market_id": market_id,

                        "market": market.get(
                            "name",
                            "Unknown"
                        ),

                        "system": market_system,

                        "stock": stock,

                        "price": int(
                            data.get(
                                "buy_price",
                                0
                            )
                        ),

                        "updated": market.get(
                            "timestamp",
                            "Unknown"
                        ),

                        "distance": distance
                    }
                )

        #
        # SORT RESULTS
        #

        if sort_by == "price":

            results.sort(
                key=lambda item: item["price"]
            )

        elif sort_by == "stock":

            results.sort(
                key=lambda item: item["stock"],
                reverse=True
            )

        elif sort_by == "market":

            results.sort(
                key=lambda item: (
                    item["market"] or ""
                ).casefold()
            )

        elif sort_by == "distance":

            results.sort(
                key=lambda item: (
                    item["distance"] is None,
                    item["distance"]
                    if item["distance"] is not None
                    else float("inf")
                )
            )

        return results