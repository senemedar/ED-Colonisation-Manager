import json
from pathlib import Path


class ShipDatabase:

    def __init__(self):

        self.file = Path(
            "ship.json"
        )

        self.data = {}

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

        except Exception:

            self.data = {}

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

    def update_from_loadout(
        self,
        loadout
    ):

        self.data = {

            "timestamp":
                loadout.get(
                    "timestamp"
                ),

            "ship_type":
                loadout.get(
                    "Ship_Localised",
                    loadout.get(
                        "Ship"
                    )
                ),

            "ship_name":
                loadout.get(
                    "ShipName"
                ),

            "ship_ident":
                loadout.get(
                    "ShipIdent"
                ),

            "cargo_capacity":
                loadout.get(
                    "CargoCapacity",
                    0
                ),

            "fuel_capacity":
                loadout.get(
                    "FuelCapacity",
                    {}
                ).get(
                    "Main",
                    0
                )
        }
        
        self.save()
        
    def cargo_capacity(self):

        return self.data.get(
            "cargo_capacity",
            0
        )

    def ship_name(self):

        return self.data.get(
            "ship_name",
            "Unknown"
        )