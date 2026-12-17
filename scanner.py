import json
import glob

from pathlib import Path
from database import ColonizationDatabase
from market_database import MarketDatabase
from settings_manager import SettingsManager
from ship_database import ShipDatabase
from cargo_database import CargoDatabase

settings = SettingsManager()

JOURNAL_DIR = Path(
    settings.journal_path()
)

SCAN_LAST_FILES = 20


def get_recent_journals():

    # Always read current settings
    settings = SettingsManager()
    journal_path = settings.journal_path()

    if not journal_path:
        return []

    journal_dir = Path(journal_path)

    # Validate directory
    if not journal_dir.is_dir():
        print(
            f"Journal directory not found: {journal_dir}"
        )
        return []

    # Find journal files
    files = glob.glob(
        str(
            journal_dir / "Journal.*.log"
        )
    )

    files.sort()

    return files[-SCAN_LAST_FILES:]


def load_market_data():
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
            f"Could not read Market.json: {e}"
        )

        return None

def scan(progress_callback=None):

    # Databases
    db = ColonizationDatabase()
    ship_db = ShipDatabase()
    cargo_db = CargoDatabase()

    # Check missing databases
    restore_ship = not Path(
        "ship.json"
    ).exists()

    restore_cargo = not Path(
        "cargo.json"
    ).exists()

    # Temporary data
    station_map = {}

    last_loadout = None
    last_cargo = None

    # Journals
    journals = get_recent_journals()

    total = len(journals)

    print()
    print(
        f"Scanning {total} journals..."
    )
    print()

    # Process journals
    for index, journal in enumerate(
        journals,
        start=1
    ):
        journal_name = Path(
            journal
        ).name

        print(
            f"> {journal_name}"
        )

        with open(
            journal,
            "r",
            encoding="utf-8"
        ) as f:
            for line in f:
                try:
                    entry = json.loads(line)

                except Exception:
                    continue

                if not isinstance(entry, dict):
                    continue
                event = entry.get(
                    "event"
                )

                #
                # DOCKED
                #
                if (
                    event == "Docked"
                    and entry.get("MarketID")
                ):
                    market_id = str(
                        entry["MarketID"]
                    )

                    station_map[market_id] = {
                        "name":
                            entry.get(
                                "StationName"
                            ),
                        "system":
                            entry.get(
                                "StarSystem"
                            ),
                        "station_type":
                            entry.get(
                                "StationType"
                            )
                    }

                #
                # CONSTRUCTION DEPOT
                #
                if (
                    event
                    == "ColonisationConstructionDepot"
                ):
                    market_id = str(
                        entry["MarketID"]
                    )
                    station = station_map.get(
                        market_id,
                        {}
                    )
                    db.update_depot(
                        entry,
                        station.get(
                            "name"
                        ),
                        station.get(
                            "system"
                        )
                    )

                #
                # SHIP LOADOUT
                #
                if (
                    restore_ship
                    and event == "Loadout"
                ):
                    last_loadout = entry

                #
                # CARGO
                #
                if (
                    restore_cargo
                    and event == "Cargo"
                    and entry.get("Vessel") == "Ship"
                    and isinstance(
                        entry.get("Inventory"),
                        list
                    )
                ):
                    last_cargo = entry

        #
        # Report progress
        #
        if progress_callback:
            progress_callback(
                index,
                total,
                journal_name
            )

    #
    # RESTORE SHIP
    #
    if restore_ship:
        if last_loadout:
            ship_db.update_from_loadout(
                last_loadout
            )

            print(
                "[SCAN] Ship info restored:",
                ship_db.data.get(
                    "ship_name",
                    "Unknown"
                )
            )

        else:
            print(
                "[SCAN] No Loadout found."
            )

    #
    # RESTORE CARGO
    #
    if restore_cargo:
        cargo_to_restore = None

        # Prefer current Cargo.json
        # from Elite Dangerous directory
        if journals:
            journal_dir = Path(
                journals[-1]
            ).parent

            game_cargo_file = (
                journal_dir / "Cargo.json"
            )

            if game_cargo_file.is_file():
                try:
                    with open(
                        game_cargo_file,
                        "r",
                        encoding="utf-8"
                    ) as f:
                        game_cargo = json.load(f)

                    if (
                        isinstance(
                            game_cargo,
                            dict
                        )
                        and game_cargo.get(
                            "Vessel"
                        ) == "Ship"
                        and isinstance(
                            game_cargo.get(
                                "Inventory"
                            ),
                            list
                        )
                    ):

                        cargo_to_restore = (
                            game_cargo
                        )

                except Exception as e:
                    print(
                        "[SCAN] Cargo.json error:",
                        e
                    )

        # Fallback to last complete
        # Cargo event from journals
        if cargo_to_restore is None:
            cargo_to_restore = last_cargo

        if cargo_to_restore is not None:
            cargo_db.update_from_cargo(
                cargo_to_restore
            )

            print(
                "[SCAN] Cargo info restored:",
                cargo_db.data.get(
                    "cargo_current",
                    0
                ),
                "t"
            )

        else:
            print(
                "[SCAN] No cargo data found."
            )

    print()
    print(
        "Journal scan completed."
    )

    return total


if __name__ == "__main__":
    scan()