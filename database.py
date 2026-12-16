import json
from pathlib import Path


class ColonizationDatabase:

    def __init__(self):
        self.file = Path("colonies.json")

        self.data = {
            "colonies": {}
        }

        self.load()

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

        except Exception as e:

            print(
                f"Could not load database: {e}"
            )

            self.data = {
                "colonies": {}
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

    def update_depot(
        self,
        depot,
        station_name=None,
        system_name=None
    ):

        market_id = str(
            depot["MarketID"]
        )

        colony = self.data[
            "colonies"
        ].get(
            market_id,
            {}
        )

        colony["market_id"] = market_id

        if station_name:
            colony["name"] = station_name

        if system_name:
            colony["system"] = system_name

        colony["last_update"] = depot[
            "timestamp"
        ]

        colony["progress"] = depot[
            "ConstructionProgress"
        ]

        colony["complete"] = depot[
            "ConstructionComplete"
        ]

        colony["failed"] = depot[
            "ConstructionFailed"
        ]

        colony["resources"] = {}

        for resource in depot[
            "ResourcesRequired"
        ]:

            name = resource[
                "Name_Localised"
            ]

            colony["resources"][
                name
            ] = {
                "required": resource[
                    "RequiredAmount"
                ],
                "provided": resource[
                    "ProvidedAmount"
                ],
                "payment": resource[
                    "Payment"
                ]
            }

        self.data[
            "colonies"
        ][market_id] = colony

        self.save()

    def get_active_colonies(self):

        result = []

        for colony in (
            self.data["colonies"]
            .values()
        ):

            if not colony.get(
                "complete",
                False
            ):
                result.append(colony)

        return result
        
    def get_real_active_colonies(self):

        result = []

        for colony in (
            self.data["colonies"]
            .values()
        ):

            if colony.get(
                "complete",
                False
            ):
                continue

            remaining_total = 0

            for resource in (
                colony["resources"]
                .values()
            ):

                remaining = (
                    resource["required"]
                    - resource["provided"]
                )

                if remaining > 0:
                    remaining_total += remaining

            #
            # Odrzucamy praktycznie ukończone
            # konstrukcje typu:
            #
            # Hoyle Terminal
            # 99.866%
            # 9 ton remaining
            #
            if remaining_total < 100:
                continue

            result.append(colony)

        result.sort(
            key=lambda c: c.get(
                "progress",
                0
            )
        )

        return result

    def get_completed_colonies(self):

        result = []

        for colony in (
            self.data["colonies"]
            .values()
        ):

            if colony.get(
                "complete",
                False
            ):
                result.append(colony)

        return result

    def colony_count(self):

        return len(
            self.data["colonies"]
        )