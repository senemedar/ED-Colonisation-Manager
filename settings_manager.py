import json
from pathlib import Path

APP_VERSION = "1.0.0-test"

class SettingsManager:

    def __init__(self):

        self.file = Path(
            "settings.json"
        )

        self.data = {}
        self.load()

    def load(self):

        default_path = str(
            Path.home()
            / "Saved Games"
            / "Frontier Developments"
            / "Elite Dangerous"
        )

        defaults = {
            "version": APP_VERSION,
            "journal_path": default_path,
            "auto_start_watchers": True
        }

        if not self.file.exists():
            self.data = defaults
            self.save()

            return

        with open(
            self.file,
            "r",
            encoding="utf-8"
        ) as f:
            self.data = json.load(
                f
            )

        changed = False

        for key, value in defaults.items():
            if key not in self.data:
                self.data[key] = value
                changed = True

        if changed:
            self.save()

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

    def version(self):

        return APP_VERSION


    def journal_path(self):

        return self.data.get(
            "journal_path",
            ""
        )