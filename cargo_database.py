import json
from pathlib import Path


class CargoDatabase:

    def __init__(self):

        self.file = Path(
            "cargo.json"
        )

        self.data = {
            "cargo_current": 0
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

        except Exception:

            self.data = {
                "cargo_current": 0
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

    def update_from_cargo(
        self,
        cargo_event
    ):

        inventory = {}

        for item in cargo_event.get(
            "Inventory",
            []
        ):

            inventory[
                item.get(
                    "Name_Localised",
                    item.get("Name")
                )
            ] = item.get(
                "Count",
                0
            )

        self.data = {

            "timestamp":
                cargo_event.get(
                    "timestamp"
                ),

            "cargo_current":
                cargo_event.get(
                    "Count",
                    0
                ),

            "inventory":
                inventory
        }

        self.save()