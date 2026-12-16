import json
import glob

from pathlib import Path
from database import ColonizationDatabase
from market_database import MarketDatabase
from settings_manager import SettingsManager

settings = SettingsManager()

JOURNAL_DIR = Path(
    settings.journal_path()
)

SCAN_LAST_FILES = 20


def get_recent_journals():

    files = glob.glob(
        str(JOURNAL_DIR / "Journal.*.log")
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

def scan():

    db = ColonizationDatabase()

    station_map = {}

    journals = get_recent_journals()

    print()
    print(
        f"Scanning {len(journals)} journals..."
    )
    print()

    for journal in journals:

        print(
            f"> {Path(journal).name}"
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

                event = entry.get("event")

                #
                # Zwykłe stacje
                #

                if (
                    event == "Docked"
                    and entry.get("MarketID")
                ):

                    market_id = str(
                        entry["MarketID"]
                    )

                    station_map[
                        market_id
                    ] = {

                        "name": entry.get(
                            "StationName"
                        ),

                        "system": entry.get(
                            "StarSystem"
                        ),

                        "station_type": entry.get(
                            "StationType"
                        )
                    }

                #
                # Construction Depot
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
    # Market.json override
    #

    market = load_market_data()

    if market:

        market_db = MarketDatabase()

        market_db.update_market(
            market
        )

        print()

        print(
            "Market database updated."
        )
    
    
        market_id = str(
            market["MarketID"]
        )

        colonies = db.data[
            "colonies"
        ]

        if market_id in colonies:

            colonies[
                market_id
            ][
                "name"
            ] = market.get(
                "StationName"
            )

            colonies[
                market_id
            ][
                "market_detected"
            ] = True

            colonies[
                market_id
            ][
                "station_type"
            ] = market.get(
                "StationType"
            )

            #
            # Jeżeli to NIE jest
            # plac budowy,
            # uznajemy za ukończone.
            #

            if market.get(
                "StationType"
            ) != (
                "SpaceConstructionDepot"
            ):

                colonies[
                    market_id
                ][
                    "complete"
                ] = True

            db.save()

            print()
            print(
                "Market.json matched:"
            )

            print(
                colonies[
                    market_id
                ].get(
                    "name"
                )
            )

    print()

    print(
        f"Known colonies: "
        f"{db.colony_count()}"
    )


if __name__ == "__main__":
    scan()