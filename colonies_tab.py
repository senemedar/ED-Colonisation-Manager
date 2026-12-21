from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QListWidget,
    QLabel,
    QProgressBar,
    QTableWidget,
    QHeaderView
)
from PyQt6.QtCore import Qt

class ColoniesTab(QWidget):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.build_ui()

    def build_ui(self):
        body = QHBoxLayout(self)
        body.setContentsMargins(
            0, 0, 0, 0
        )
        body.setSpacing(8)

        #
        # LEFT PANEL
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
            0, 0, 0, 0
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
        # RIGHT PANEL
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
        self.progress_label = QLabel()
        self.table = QTableWidget()
        self.table = QTableWidget()
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        ) # Read-only table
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

        header = self.table.horizontalHeader()

        # Allow manual column resizing
        header.setSectionResizeMode(
            QHeaderView.ResizeMode.Interactive
        )

        # Allow column reordering
        header.setSectionsMovable(True)

        # Set sensible initial widths
        self.table.horizontalHeader().setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.Stretch
        )   # Commodity
        
        for column in range (1, 5):
            header.resizeSection(column, 80)
            # Enable table sorting
            header.setSortIndicator(
                2,
                Qt.SortOrder.DescendingOrder
            )

        self.table.setSortingEnabled(True)
        self.progress_bar = QProgressBar()

        self.progress_bar.setRange(
            0,
            10000
        )

        self.progress_bar.setTextVisible(
            False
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