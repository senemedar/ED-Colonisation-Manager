import json
import math

from pathlib import Path


class SystemDatabase:

    def __init__(self):

        self.file = Path("systems.json")

        self.data = {
            "systems": {}
        }

        self.load()

        if not self.file.exists():
            self.save()

    def load(self):

        if not self.file.exists():
            return

        with open(
            self.file,
            "r",
            encoding="utf-8"
        ) as f:

            data = json.load(f)

        if not isinstance(data, dict):
            raise ValueError(
                "Invalid systems database format."
            )

        systems = data.get("systems")

        if not isinstance(systems, dict):
            raise ValueError(
                "Invalid systems collection."
            )

        self.data = data

    def save(self):

        temporary_file = self.file.with_suffix(
            ".json.tmp"
        )

        with open(
            temporary_file,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                self.data,
                f,
                indent=4,
                ensure_ascii=False
            )

        temporary_file.replace(self.file)

    def update_system(self, event, save=True):

        if not isinstance(event, dict):
            return False

        if event.get("event") not in (
            "Location",
            "FSDJump"
        ):
            return False

        name = event.get("StarSystem")
        coordinates = event.get("StarPos")

        if not isinstance(name, str):
            return False

        name = name.strip()

        if not name:
            return False

        if not isinstance(coordinates, (list, tuple)):
            return False

        if len(coordinates) != 3:
            return False

        if not all(
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
            for value in coordinates
        ):
            return False

        systems = self.data["systems"]

        existing = systems.get(name, {})

        timestamp = event.get("timestamp")

        if not isinstance(timestamp, str):
            timestamp = None

        previous_timestamp = existing.get(
            "last_visited"
        )

        if (
            timestamp
            and previous_timestamp
            and timestamp < previous_timestamp
        ):
            return False

        system_address = event.get(
            "SystemAddress"
        )

        if system_address is None:
            system_address = existing.get(
                "system_address"
            )

        new_data = {
            **existing,
            "coordinates": list(coordinates),
            "system_address": system_address,
            "last_visited": (
                timestamp or previous_timestamp
            )
        }

        if existing == new_data:
            return False

        systems[name] = new_data

        if save:
            self.save()

        return True

    def get_system(self, name):

        return self.data["systems"].get(name)

    def get_coordinates(self, name):

        system = self.get_system(name)

        if system is None:
            return None

        return system.get("coordinates")

    def distance(self, system_a, system_b):

        a = self.get_coordinates(system_a)
        b = self.get_coordinates(system_b)

        if a is None or b is None:
            return None

        return math.dist(a, b)

    def system_count(self):

        return len(
            self.data["systems"]
        )