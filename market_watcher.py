import time
from pathlib import Path

from PyQt6.QtCore import (
    QThread,
    pyqtSignal
)

from market_scanner import update_market_database
from settings_manager import SettingsManager

settings = SettingsManager()

JOURNAL_DIR = Path(
    settings.journal_path()
)


class MarketWatcher(QThread):

    market_updated = pyqtSignal(str)
    heartbeat = pyqtSignal()

    def __init__(self):

        super().__init__()
        
        self.running = True

        self.market_file = (
            JOURNAL_DIR
            / "Market.json"
        )

        self.last_modified = None

    def run(self):

        while self.running:

            try:

                if self.market_file.exists():

                    mtime = (
                        self.market_file
                        .stat()
                        .st_mtime
                    )

                    if (
                        self.last_modified
                        is None
                    ):

                        self.last_modified = (
                            mtime
                        )

                    elif (
                        mtime
                        != self.last_modified
                    ):

                        self.last_modified = (
                            mtime
                        )

                        market = (
                            update_market_database()
                        )

                        if market:

                            station = (
                                market.get(
                                    "StationName",
                                    "Unknown"
                                )
                            )

                            print(
                                f"[MARKET UPDATE] "
                                f"{station}"
                            )

                            self.market_updated.emit(
                                station
                            )

            except Exception as e:

                print(
                    f"[MARKET WATCHER ERROR] "
                    f"{e}"
                )

            self.heartbeat.emit()
            time.sleep(1)
    
    def stop(self):
        self.running = False