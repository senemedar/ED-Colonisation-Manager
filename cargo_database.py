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

    def update_from_cargo(self, cargo_event):
        inventory = {}
        total_cargo = 0

        for item in cargo_event.get(
            "Inventory",
            []
        ):
            name = item.get(
                "Name_Localised",
                item.get("Name")
            )

            count = item.get(
                "Count",
                0
            )

            if not name:
                continue

            inventory[name] = (
                inventory.get(name, 0)
                + count
            )

            total_cargo += count

        self.data = {
            "timestamp":
                cargo_event.get(
                    "timestamp"
                ),
            "cargo_current":
                total_cargo,

            "inventory":
                inventory
        }

        self.save()