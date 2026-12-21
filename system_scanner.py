import json
import glob

from pathlib import Path

from settings_manager import SettingsManager
from system_database import SystemDatabase


def scan_systems():

    print()
    print("[SYSTEM SCANNER] Starting...")
    print()

    #
    # JOURNAL DIRECTORY
    #

    settings = SettingsManager()

    journal_path = settings.journal_path()

    if not journal_path:

        print(
            "[SYSTEM SCANNER] Journal path not configured."
        )

        return 0

    journal_dir = Path(journal_path)

    if not journal_dir.is_dir():

        print(
            "[SYSTEM SCANNER] Invalid Journal directory:",
            journal_dir
        )

        return 0

    #
    # FIND JOURNALS
    #

    journals = glob.glob(
        str(
            journal_dir / "Journal.*.log"
        )
    )

    journals.sort()

    total = len(journals)

    if total == 0:

        print(
            "[SYSTEM SCANNER] No Journals found."
        )

        return 0

    print(
        f"[SYSTEM SCANNER] Found {total} Journals."
    )

    #
    # DATABASE
    #

    db = SystemDatabase()

    initial_count = db.system_count()

    processed_events = 0

    #
    # SCAN
    #

    for index, journal in enumerate(
        journals,
        start=1
    ):

        journal_name = Path(journal).name

        print(
            f"[SYSTEM SCANNER] "
            f"{index}/{total}: {journal_name}"
        )

        try:

            with open(
                journal,
                "r",
                encoding="utf-8"
            ) as f:

                for line in f:

                    try:

                        event = json.loads(line)

                    except json.JSONDecodeError:
                        continue

                    if not isinstance(event, dict):
                        continue

                    if event.get("event") not in (
                        "Location",
                        "FSDJump"
                    ):
                        continue

                    if db.update_system(
                        event,
                        save=False
                    ):

                        processed_events += 1

        except OSError as error:

            print(
                "[SYSTEM SCANNER] Read error:",
                error
            )

        #
        # SAVE AFTER EACH JOURNAL
        #

        db.save()

    #
    # RESULTS
    #

    final_count = db.system_count()

    new_systems = (
        final_count - initial_count
    )

    print()
    print(
        "[SYSTEM SCANNER] Completed."
    )

    print(
        "[SYSTEM SCANNER] New systems:",
        new_systems
    )

    print(
        "[SYSTEM SCANNER] Updated records:",
        processed_events
    )

    print(
        "[SYSTEM SCANNER] Total known systems:",
        final_count
    )

    return final_count


if __name__ == "__main__":

    scan_systems()