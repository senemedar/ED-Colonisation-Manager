import json
import time
import glob

from pathlib import Path
from database import ColonizationDatabase
from ship_database import ShipDatabase
from cargo_database import CargoDatabase
from system_database import SystemDatabase
from settings_manager import SettingsManager

from PyQt6.QtCore import (
    QThread,
    pyqtSignal
)

class JournalWatcher(QThread):

    colony_updated = pyqtSignal()
    ship_updated = pyqtSignal()
    cargo_updated = pyqtSignal()
    heartbeat = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.running = True

        # Journal directory
        settings = SettingsManager()
        journal_path = settings.journal_path()

        if journal_path:
            self.journal_dir = Path(journal_path)
        else:
            self.journal_dir = None

        print(
            "[JOURNAL WATCHER] Directory:",
            self.journal_dir
        )

        # Journal monitoring
        self.current_file = None
        self.position = 0
        self.db = ColonizationDatabase()
        self.last_depot_signature = None

        # Ship and cargo
        self.ship_db = ShipDatabase()
        self.cargo_db = CargoDatabase()
        
        # Galactic cartography
        self.system_db = SystemDatabase()

        if self.journal_dir is not None:
            self.cargo_file = (
                self.journal_dir /
                "Cargo.json"
            )

        else:
            self.cargo_file = None

        self.last_cargo_mtime = None

    def latest_journal(self):
        if self.journal_dir is None:
            return None

        if not self.journal_dir.is_dir():
            return None

        files = glob.glob(
            str(
                self.journal_dir /
                "Journal.*.log"
            )
        )

        files.sort()

        if not files:
            return None

        return files[-1]

    def open_latest(self):
        newest = self.latest_journal()

        if newest is None:
            self.current_file = None
            self.position = 0

            return False

        if newest != self.current_file:
            self.current_file = newest

            with open(
                newest,
                "r",
                encoding="utf-8"
            ) as f:
                f.seek(0, 2)
                self.position = f.tell()

        return True
                
    def build_depot_signature(
        self,
        event
    ):
        resources = []
        for item in event.get(
            "ResourcesRequired",
            []
        ):
            resources.append(
                (
                    item.get(
                        "Name_Localised",
                        ""
                    ),
                    item.get(
                        "ProvidedAmount",
                        0
                    )
                )
            )

        resources.sort()

        return (
            event.get(
                "ConstructionProgress",
                0
            ),
            tuple(resources)
        )
        
    def update_cargo_file(self):
        try:
            with open(
                self.cargo_file,
                "r",
                encoding="utf-8"
            ) as f:
                cargo = json.load(f)

            self.cargo_db.update_from_cargo(
                cargo
            )

            self.cargo_updated.emit()

        except Exception as e:
            print(
                "[CARGO ERROR]",
                e
            )


    def run(self):
        while self.running:
            if not self.open_latest():
                self.heartbeat.emit()
                time.sleep(1)
                continue

            with open(
                self.current_file,
                "r",
                encoding="utf-8"
            ) as f:
                f.seek(
                    self.position
                )

                while True:
                    line = (
                        f.readline()
                    )

                    if not line:
                        break

                    self.position = (
                        f.tell()
                    )

                    try:
                        event = (
                            json.loads(
                                line
                            )
                        )

                    except Exception:
                        continue

                    name = event.get(
                        "event"
                    )
                    
                    #
                    # GALACTIC CARTOGRAPHY
                    #

                    if name in ("Location", "FSDJump"):

                        try:

                            updated = self.system_db.update_system(
                                event
                            )

                            if updated:

                                system_name = event.get(
                                    "StarSystem",
                                    "Unknown"
                                )

                                print(
                                    "[SYSTEM DB] Updated:",
                                    system_name
                                )

                        except (OSError, ValueError, TypeError) as error:

                            print(
                                "[SYSTEM DB ERROR]",
                                error
                            )

                        continue

                    if name == "Loadout":
                        self.ship_db.update_from_loadout(
                            event
                        )

                        self.ship_updated.emit()
                        continue

                    if name == "Cargo":
                        self.cargo_db.update_from_cargo(
                            event
                        )

                        self.cargo_updated.emit()
                        continue

                    if (
                        name ==
                        "ColonisationConstructionDepot"
                    ):
                        signature = (
                            self.build_depot_signature(
                                event
                            )
                        )

                        if (
                            signature
                            ==
                            self.last_depot_signature
                        ):
                            continue

                        old_progress = (
                            self.last_depot_signature[0]
                            if self.last_depot_signature
                            else 0
                        )

                        new_progress = event.get(
                            "ConstructionProgress",
                            0
                        )

                        self.last_depot_signature = (
                            signature
                        )

                        self.db.update_depot(
                            event
                        )

                        progress = (
                            event.get(
                                "ConstructionProgress",
                                0
                            ) * 100
                        )

                        self.colony_updated.emit()
            
            #
            # Cargo.json watcher
            #
            if (
                self.cargo_file is not None
                and self.cargo_file.exists()
            ):
                cargo_mtime = (
                    self.cargo_file
                    .stat()
                    .st_mtime
                )
                
                if (
                    self.last_cargo_mtime
                    is None
                ):
                    self.last_cargo_mtime = (
                        cargo_mtime
                    )

                elif (
                    cargo_mtime
                    != self.last_cargo_mtime
                ):
                    self.last_cargo_mtime = (
                        cargo_mtime
                    )
                    self.update_cargo_file()    
                     
            self.heartbeat.emit()         
            time.sleep(1)
            
    def stop(self):
        self.running = False