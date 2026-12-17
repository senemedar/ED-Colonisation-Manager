import sys
from pathlib import Path

from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QListWidget,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QProgressBar,
    QPushButton,
    QMessageBox,
    QDialog
)

from PyQt6.QtGui import QColor
from PyQt6.QtCore import QTimer

from datetime import datetime
from database import ColonizationDatabase
from market_database import MarketDatabase
from qt_watcher import JournalWatcher
from market_watcher import MarketWatcher
from ship_database import ShipDatabase
from cargo_database import CargoDatabase
from settings_manager import (
    SettingsManager,
    APP_VERSION
)
from settings_dialog import SettingsDialog
from initial_scan_dialog import InitialScanDialog
from backup_manager import create_backup


class MainWindow(QWidget):

    def __init__(self):
        super().__init__()

        # Watcher status
        self.journal_watcher_status = False
        self.market_watcher_status = False
        self.last_journal_heartbeat = None
        self.last_market_heartbeat = None

        # Settings
        self.settings = SettingsManager()

        # Databases
        self.db = ColonizationDatabase()
        self.market_db = MarketDatabase()
        self.ship_db = ShipDatabase()
        self.cargo_db = CargoDatabase()

        # Status information
        self.last_market_name = "-"
        self.last_update_time = "-"

        # Startup state
        self.startup_completed = False

        # Window
        self.setWindowTitle(
            "Senemedar's Colonization Manager"
        )

        self.resize(1300, 800)
        # Build GUI first

        self.build_ui()
        self.load_colonies()
        self.refresh_stats()

        # Start initialization after GUI is shown

        QTimer.singleShot(
            150,
            self.first_start_check
        )
        
    def build_ui(self):

        root = QVBoxLayout()

        body = QHBoxLayout()

        #
        # LEWA STRONA
        #

        left_panel = QVBoxLayout()

        self.colony_list = QListWidget()

        left_panel.addWidget(
            self.colony_list
        )

        #
        # SHIP PANEL
        #

        ship_widget = QWidget()

        ship_widget.setObjectName(
            "shipWidget"
        )

        ship_panel = QVBoxLayout()
        ship_panel.setSpacing(0)
        ship_panel.setContentsMargins(
            0,
            0,
            0,
            0
        )

        self.ship_info_label = QLabel(
            "No ship data"
        )

        self.ship_info_label.setObjectName(
            "shipInfo"
        )

        self.cargo_label = QLabel()

        self.cargo_label.setObjectName(
            "cargoInfo"
        )

        self.cargo_bar = QProgressBar()

        self.cargo_bar.setObjectName(
            "cargoBar"
        )

        self.cargo_bar.setRange(
            0,
            10000
        )

        self.cargo_bar.setTextVisible(
            False
        )

        ship_panel.addWidget(
            self.ship_info_label
        )

        ship_panel.addWidget(
            self.cargo_label
        )

        ship_panel.addWidget(
            self.cargo_bar
        )

        ship_widget.setLayout(
            ship_panel
        )

        left_panel.addWidget(
            ship_widget
        )

        body.addLayout(
            left_panel,
            1
        )
        #
        # PRAWA STRONA
        #

        right_panel = QVBoxLayout()

        self.title_label = QLabel(
            "Select colony"
        )

        self.title_label.setStyleSheet(
            """
            font-size: 26px;
            font-weight: bold;
            color: #ff9900;
            """
        )

        self.system_label = QLabel()
        
        self.progress_bar = QProgressBar()

        self.progress_bar.setRange(
            0,
            10000
        )

        self.progress_bar.setTextVisible(
            False
        )

        self.progress_label = QLabel()
        
        self.ship_label = QLabel()

        self.table = QTableWidget()

        self.table.setColumnCount(5)

        self.table.setHorizontalHeaderLabels(
            [
                "Commodity",
                "Required",
                "Remaining",
                "In Cargo",
                "Trips"
            ]
        )

        self.table.horizontalHeader().setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.Stretch
        )

        self.table.horizontalHeader().setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.ResizeToContents
        )

        self.table.horizontalHeader().setSectionResizeMode(
            2,
            QHeaderView.ResizeMode.ResizeToContents
        )

        self.table.horizontalHeader().setSectionResizeMode(
            3,
            QHeaderView.ResizeMode.ResizeToContents
        )

        right_panel.addWidget(
            self.title_label
        )

        right_panel.addWidget(
            self.system_label
        )

        right_panel.addWidget(
            self.progress_label
        )

        right_panel.addWidget(
            self.table
        )

        right_panel.addWidget(
            self.progress_bar
        )
        
        body.addLayout(
            right_panel,
            3
        )

        #
        # STATUS BAR
        #
        status_layout = QHBoxLayout()
        status_layout.setSpacing(8)
        
        root.addLayout(body)

        self.status_label = QLabel()
        self.status_label.setObjectName(
            "statusBar"
        )
        
        self.status_indicator = QLabel(
            "🟢"
        )

        self.status_indicator.setObjectName(
            "statusIndicator"
        )
        
        self.status_indicator.setToolTip(
            """
            """
        )

        self.settings_button = QPushButton(
            "⚙Settings"
        )
        
        self.settings_button.setObjectName(
            "settingsButton"
        )
        
        self.settings_button.clicked.connect(
            self.open_settings
        )

        self.exit_button = QPushButton(
            "⏻ Exit"
        )
        self.exit_button.setObjectName(
            "exitButton"
        )

        self.exit_button.clicked.connect(
            self.close_application
        )
        
        status_layout.addWidget(
            self.status_label
        )

        status_layout.addStretch()
        
        status_layout.addWidget(
            self.status_indicator
        )

        status_layout.addWidget(
            self.settings_button
        )

        status_layout.addWidget(
            self.exit_button
        )

        root.addLayout(
            status_layout
        )

        self.setLayout(root)

        self.colony_list.currentRowChanged.connect(
            self.show_colony
        )

    def first_start_check(self):
        # Prevent duplicate initialization
        if self.startup_completed:
            return

        # Reload settings
        self.settings.load()

        journal_path_value = self.settings.journal_path()
        journals = []

        if journal_path_value:
            journal_path = Path(
                journal_path_value
            )
            if journal_path.is_dir():

                journals = list(
                    journal_path.glob(
                        "Journal.*.log"
                    )
                )

        # Missing or invalid Journal folder
        if not journals:
            QMessageBox.information(
                self,
                "Journal Configuration",
                "Elite Dangerous journals were not found.\n\n"
                "Please select your Journal folder "
                "in Settings."
            )

            dialog = SettingsDialog()
            dialog.exec()

            self.settings.load()

            journal_path_value = (
                self.settings.journal_path()
            )

            if not journal_path_value:
                QMessageBox.warning(
                    self,
                    "Journal Folder Missing",
                    "Journal folder is not configured."
                )
                return

            journal_path = Path(
                journal_path_value
            )

            if not journal_path.is_dir():
                QMessageBox.warning(
                    self,
                    "Invalid Journal Folder",
                    "The selected Journal folder "
                    "does not exist."
                )
                return

            journals = list(
                journal_path.glob(
                    "Journal.*.log"
                )
            )

            if not journals:
                QMessageBox.warning(
                    self,
                    "No Journals Found",
                    "No Elite Dangerous Journal files "
                    "were found in the selected folder."
                )
                return

        # Check database files
        required_files = [
            "colonies.json",
            "markets.json"
        ]

        rebuild_needed = any(
            not Path(filename).is_file()
            for filename in required_files
        )

        # Initial Scan
        if rebuild_needed:

            # Check whether existing databases
            # need protection before scanning
            existing_databases = [
                filename
                for filename in required_files
                if Path(filename).is_file()
            ]

            if existing_databases:
                print(
                    "[INITIAL SCAN] Creating safety backup..."
                )

                backup_path = create_backup()
                if backup_path is None:
                    QMessageBox.warning(
                        self,
                        "Backup Failed",
                        "Could not create a safety backup.\n\n"
                        "Initial scan has been cancelled "
                        "to protect your existing data."
                    )
                    return

                print(
                    "[INITIAL SCAN] Safety backup:",
                    backup_path
                )

            # Start Initial Scan Dialog
            scan_dialog = InitialScanDialog(
                self
            )

            result = scan_dialog.exec()

            if (
                result != QDialog.DialogCode.Accepted
                or not scan_dialog.scan_successful
            ):

                QMessageBox.warning(
                    self,
                    "Initial Scan",
                    "Initial Journal scan was not completed.\n\n"
                    "Monitoring has not been started."
                )

                return

        # Reload databases

        self.db.load()
        self.market_db.load()
        self.ship_db.load()
        self.cargo_db.load()

        # Refresh GUI

        self.load_colonies()
        self.refresh_stats()

        # Start watchers
        self.start_watchers()
        self.startup_completed = True

    def update_status_tooltip(self):
        journal_status = (
            "✅ Alive"
            if self.last_journal_heartbeat
            else "❌ No heartbeat"
        )

        market_status = (
            "✅ Alive"
            if self.last_market_heartbeat
            else "❌ No heartbeat"
        )
        
        journal_time = (
            self.last_journal_heartbeat
            .strftime("%H:%M:%S")
            if self.last_journal_heartbeat
            else "Never"
        )
        
        market_time = (
            self.last_market_heartbeat
            .strftime("%H:%M:%S")
            if self.last_market_heartbeat
            else "Never"
        )

        self.status_indicator.setToolTip(
            f"""
            <div style="margin:20px;">
                <b>System Status</b><br>

                Journal Watcher:<br>
                {journal_status}<br>
                Last hearbit:<br>
                {journal_time}<br><br>

                Market Watcher:<br>
                {market_status}<br>
                Last hearbit:<br>
                {market_time}<br><br>

                Known Markets:
                {len(self.market_db.data['markets'])}<br>

                Active Colonies:
                {len(self.db.get_real_active_colonies())}
            </div>
            """
        )
        
    def open_settings(self):
        dialog = SettingsDialog()
        dialog.exec()

    def closeEvent(self, event):

        watchers = [
            ("journal_watcher", "Journal Watcher"),
            ("market_watcher", "Market Watcher")
        ]

        active_watchers = []

        # Request both watchers to stop

        for attribute, name in watchers:

            watcher = getattr(
                self,
                attribute,
                None
            )

            if watcher is None:
                continue

            if watcher.isRunning():

                watcher.stop()

                active_watchers.append(
                    (watcher, name)
                )

        # Wait for threads to finish

        for watcher, name in active_watchers:

            if not watcher.wait(5000):

                print(
                    f"[SHUTDOWN] Timeout: {name}"
                )

                event.ignore()
                return

        # Update watcher statuses

        self.journal_watcher_status = False
        self.market_watcher_status = False

        self.update_status_tooltip()

        # Automatic database backup

        print(
            "[SHUTDOWN] Creating backup..."
        )

        backup_path = create_backup()

        if backup_path is None:

            answer = QMessageBox.warning(
                self,
                "Backup Failed",
                "Automatic database backup could not be created.\n\n"
                "Do you want to close the application anyway?",
                QMessageBox.StandardButton.Yes
                | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )

            if answer == QMessageBox.StandardButton.No:

                event.ignore()
                return

        else:

            print(
                "[SHUTDOWN] Backup completed:",
                backup_path
            )

        print(
            "[SHUTDOWN] Application closing."
        )

        event.accept()

    def close_application(self):
            self.close()


    def load_colonies(self):

        self.db.load()

        self.colonies = list(
            self.db.get_real_active_colonies()
        )

        self.colonies.sort(
            key=lambda c: c.get(
                "progress",
                0
            ),
            reverse=True
        )

        current_text = None

        if self.colony_list.currentItem():

            current_text = (
                self.colony_list
                .currentItem()
                .text()
            )

        self.colony_list.clear()

        selected_row = 0

        for idx, colony in enumerate(
            self.colonies
        ):

            progress = (
                colony["progress"]
                * 100
            )

            name = colony.get(
                "name",
                colony["market_id"]
            )

            item_text = (
                f"{name} "
                f"({progress:.1f}%)"
            )

            self.colony_list.addItem(
                item_text
            )

            if (
                current_text
                and
                current_text
                == item_text
            ):

                selected_row = idx

        if self.colonies:

            self.colony_list.setCurrentRow(
                selected_row
            )

    def refresh_stats(self):

        self.market_db.load()

        active_count = len(
            self.db.get_real_active_colonies()
        )

        market_count = len(
            self.market_db
            .data["markets"]
        )

        self.status_label.setText(
            f"v{APP_VERSION}    |    "
            f"Active Colonies: {active_count}    |    "
            f"Known Markets: {market_count}    |    "
            f"Last Colony Update: {self.last_update_time}    |    "
            f"Last Market Update: {self.last_market_name}"
        )

    def show_colony(self, index):

        if index < 0:
            return

        colony = self.colonies[index]
        
        self.cargo_db.load()

        cargo_inventory = (
            self.cargo_db.data.get(
                "inventory",
                {}
            )
        )
        
        needed_commodities = set()

        self.title_label.setText(
            colony.get(
                "name",
                "Unknown"
            )
        )

        self.system_label.setText(
            f"System: {colony.get('system', 'Unknown')}"
        )
        
        self.ship_db.load()

        ship_name = self.ship_db.data.get(
            "ship_name",
            "Unknown"
        )

        cargo_capacity = self.ship_db.data.get(
            "cargo_capacity",
            0
        )

        ship_type = self.ship_db.data.get(
            "ship_type",
            "Unknown"
        )

        ship_name = self.ship_db.data.get(
            "ship_name",
            "Unknown"
        )

        ship_ident = self.ship_db.data.get(
            "ship_ident",
            "-"
        )

        cargo_capacity = self.ship_db.data.get(
            "cargo_capacity",
            0
        )

        fuel_capacity = self.ship_db.data.get(
            "fuel_capacity",
            0
        )

        self.cargo_db.load()

        current_cargo = (
            self.cargo_db.data.get(
                "cargo_current",
                0
            )
        )
        
        cargo_percent = 0

        if cargo_capacity > 0:

            cargo_percent = (
                current_cargo
                / cargo_capacity
            ) * 100

        self.cargo_bar.setValue(
            int(
                cargo_percent
                * 100
            )
        )

        self.ship_info_label.setText(
            f"""
        CURRENT SHIP

        {ship_name}
        {ship_ident}

        Type:
        {ship_type}

        Fuel Capacity:
        {fuel_capacity} t
        """
        )
        
        self.cargo_label.setText(
            f"""
        Cargo:
        {current_cargo:,} / {cargo_capacity:,} t

        Load:
        {cargo_percent:.1f} %
        """
        )

        progress = (
            colony["progress"]
            * 100
        )

        self.progress_label.setText(
            f"Progress: {progress:.2f}%"
        )

        self.progress_bar.setValue(
            int(
                colony["progress"]
                * 10000
            )
        )

        resources = []

        for (
            commodity,
            data
        ) in colony[
            "resources"
        ].items():

            needed_commodities.add(
                commodity.lower()
            )

            cargo_amount = 0

            for (
                cargo_name,
                cargo_count
            ) in cargo_inventory.items():

                if (
                    cargo_name.lower()
                    ==
                    commodity.lower()
                ):

                    cargo_amount = (
                        cargo_count
                    )

                    break
            
            if data is None:
                remaining = 0
            else:
                remaining = (
                    data["required"]
                    - data["provided"]
                )

            if remaining <= 0:
                continue

            if cargo_capacity > 0:
                trips = (
                    remaining
                    + cargo_capacity
                    - 1
                ) // cargo_capacity

            else:
                trips = "-"

            resources.append(
                (
                    remaining,
                    commodity,
                    data,
                    cargo_amount,
                    trips
                )
            )

        #
        # Unused cargo
        #
        for (
            cargo_name,
            cargo_amount
        ) in cargo_inventory.items():

            if cargo_amount <= 0:
                continue

            if (
                cargo_name.lower()
                in needed_commodities
            ):
                continue

            resources.append(
                (
                    -1,
                    f"⚠ {cargo_name}",
                    None,
                    cargo_amount,
                    "-"
                )
            )

        resources.sort(
            reverse=True
        )

        self.table.setRowCount(
            len(resources)
        )

        for row, (
            remaining,
            commodity,
            data,
            cargo_amount,
            trips
        ) in enumerate(resources):

            self.table.setItem(
                row,
                0,
                QTableWidgetItem(
                    commodity
                )
            )

            if data is None:

                required_text = "-"

                remaining_text = "-"

            else:

                required_text = (
                    f"{data['required']:,}"
                    .replace(",", " ")
                )

                remaining_text = (
                    f"{remaining:,}"
                    .replace(",", " ")
                )

            self.table.setItem(
                row,
                1,
                QTableWidgetItem(
                    required_text
                )
            )

            self.table.setItem(
                row,
                2,
                QTableWidgetItem(
                    remaining_text
                )
            )            

            self.table.setItem(
                row,
                3,
                QTableWidgetItem(
                    f"{cargo_amount:,}".replace(
                        ",",
                        " "
                    )
                )
            )

            self.table.setItem(
                row,
                4,
                QTableWidgetItem(
                    f"{trips}"
                )
            )
            
            if data is None:

                base_color = QColor(
                    "#3a0000"
                )

            elif cargo_amount > 0:

                base_color = QColor(
                    "#402800"
                )

            elif row % 2 == 0:

                base_color = QColor(
                    "#1d1d1d"
                )

            else:

                base_color = QColor(
                    "#151515"
                )
    
            for col in range(5):

                item = self.table.item(
                    row,
                    col
                )

                if item:

                    item.setBackground(
                        base_color
                    )

    def start_watchers(self):

        self.journal_watcher = (
            JournalWatcher()
        )

        self.journal_watcher.colony_updated.connect(
            self.on_colony_updated
        )
        
        self.journal_watcher.ship_updated.connect(
            self.on_ship_updated
        )
        
        self.journal_watcher.cargo_updated.connect(
            self.on_cargo_updated
        )

        self.journal_watcher.start()
        self.journal_watcher.heartbeat.connect(
            self.on_journal_heartbeat
        )

        self.market_watcher = (
            MarketWatcher()
        )

        self.market_watcher.market_updated.connect(
            self.on_market_updated
        )

        self.market_watcher.start()
        self.market_watcher.heartbeat.connect(
            self.on_market_heartbeat
        )
        
        self.update_status_tooltip()

    def on_cargo_updated(self):

        self.cargo_db.load()

        current_row = (
            self.colony_list.currentRow()
        )

        if current_row >= 0:

            self.show_colony(
                current_row
            )
    
    def on_colony_updated(self):

        self.last_update_time = (
            datetime.now()
            .strftime(
                "%H:%M:%S"
            )
        )

        current_row = (
            self.colony_list.currentRow()
        )

        self.load_colonies()

        if (
            current_row >= 0
            and
            current_row < len(
                self.colonies
            )
        ):
            self.colony_list.setCurrentRow(
                current_row
            )

        self.refresh_stats()

    def on_market_updated(
        self,
        station
    ):

        self.last_market_name = station

        self.market_db.load()

        self.refresh_stats()

    def on_ship_updated(self):

        self.ship_db.load()

        self.ship_db.load()

        current_row = (
            self.colony_list.currentRow()
        )

        if current_row >= 0:

            self.show_colony(
                current_row
            )

        self.refresh_stats()
        
    def on_journal_heartbeat(self):

        self.last_journal_heartbeat = (
            datetime.now()
        )

        self.update_status_tooltip()

    def on_market_heartbeat(self):

        self.last_market_heartbeat = (
            datetime.now()
        )

        self.update_status_tooltip()


app = QApplication(sys.argv)

app.setStyleSheet(
    """
    QWidget
    {
        background-color: #131313;
        color: #ff9900;
        font-size: 12px;
    }

    QListWidget
    {
        background-color: #1b1b1b;
        border: 1px solid #444;
    }

    QTableWidget
    {
        background-color: #1b1b1b;
        border: 1px solid #444;
        gridline-color: #333;
    }

    QProgressBar
    {
        border: 1px solid #444;
        background-color: #1b1b1b;
        height: 22px;
    }

    QProgressBar::chunk
    {
        background-color: #ff9900;
    }

    QHeaderView::section
    {
        background-color: #252525;
        color: #ff9900;
        border: 1px solid #444;
        padding: 4px;
    }
    
    #shipWidget
    {
        background-color: #1b1b1b;
        border: 1px solid #444;
        padding-top: 10px;
    }


    #shipInfo
    {
        background-color: #1b1b1b;
        border-top: 1px solid #444;
        border-left: 1px solid #444;
        border-right: 1px solid #444;
        color: #ff9900;
    }

    #cargoInfo
    {
        background-color: #1b1b1b;
        color: #ff9900;
        border-left: 1px solid #444;
        border-right: 1px solid #444;
        padding-top: -15px;
    }

    #cargoBar
    {
        min-height: 12px;
        max-height: 12px;
        margin-left: 18px;
        margin-right: 18px;
        margin-bottom: 8px;
    }

    #cargoBar::chunk
    {
        background-color: #ff9900;
    }
    
    #statusBar
    {
        padding: 8px;
        color: #cccccc;
        font-size: 12px;
    }

    #settingsButton
    {
        background-color: #252525;
        border: 1px solid #444;
        color: #ff9900;
        font-size: 14px;
        min-width: 76px;
        max-width: 76px;
    }

    #settingsButton:hover
    {
        background-color: #774400;
        border: 1px solid #ff9900;
    }
    
    #exitButton
    {
        background-color: #252525;
        border: 1px solid #444;
        font-size: 14px;
        color: #ff9900;
        min-width: 76px;
        max-width: 76px;
    }

    #exitButton:hover
    {
        background-color: #770000;
        border: 1px solid #ff9900;
    }
    
    #statusIndicator
    {
        color: #66ff66;
        font-size: 16px;
        padding-right: 8px;
    }
    
    """
)

window = MainWindow()

window.show()

sys.exit(app.exec())