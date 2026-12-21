import json
from pathlib import Path

APP_VERSION = "1.3.0-beta"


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
            "auto_start_watchers": True,
            "table_layouts": {
                "colonies": {},
                "markets": {}
            }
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

            self.data = json.load(f)

        changed = False

        #
        # UPDATE APPLICATION VERSION
        #

        if self.data.get("version") != APP_VERSION:

            self.data["version"] = APP_VERSION
            changed = True

        #
        # ADD MISSING DEFAULT SETTINGS
        #

        for key, value in defaults.items():

            if key not in self.data:

                self.data[key] = value
                changed = True

        #
        # VALIDATE TABLE LAYOUT SETTINGS
        #

        if not isinstance(
            self.data.get("table_layouts"),
            dict
        ):

            self.data["table_layouts"] = {}
            changed = True

        for table_name in ("colonies", "markets"):

            if not isinstance(
                self.data["table_layouts"].get(table_name),
                dict
            ):

                self.data["table_layouts"][table_name] = {}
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

    #
    # TABLE LAYOUT MANAGEMENT
    #

    def get_table_layout(self, table_name):

        layouts = self.data.get(
            "table_layouts",
            {}
        )

        return layouts.get(
            table_name,
            {}
        ).copy()

    def save_table_layout(
        self,
        table_name,
        header_state
    ):

        if table_name not in ("colonies", "markets"):
            raise ValueError(
                f"Unknown table: {table_name}"
            )

        if not isinstance(header_state, str):
            raise TypeError(
                "Header state must be a Base64 string"
            )

        if "table_layouts" not in self.data:
            self.data["table_layouts"] = {}

        self.data["table_layouts"][table_name] = {
            "header_state": header_state
        }

        self.save()