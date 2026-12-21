from PyQt6.QtCore import Qt

from PyQt6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QComboBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QPushButton,
    QApplication
)

from commodity_search import CommoditySearch


class NumericTableWidgetItem(QTableWidgetItem):

    def __init__(self, text, value=None):

        super().__init__(str(text))

        self.sort_value = value

    def __lt__(self, other):

        if isinstance(other, NumericTableWidgetItem):

            if self.sort_value is None:
                return False

            if other.sort_value is None:
                return True

            return self.sort_value < other.sort_value

        return super().__lt__(other)


class CommoditySearchDialog(QDialog):

    def __init__(
        self,
        market_db,
        parent=None,
        commodity="",
        origin_system=""
    ):

        super().__init__(parent)

        self.search_engine = CommoditySearch(
            market_db
        )

        self.setWindowTitle(
            "Commodity Search"
        )

        self.resize(1250, 650)

        self.build_ui()

        if origin_system:
            self.origin_input.setText(
                origin_system
            )

        if commodity:
            self.search_input.setText(
                commodity
            )

    def build_ui(self):

        layout = QVBoxLayout(self)

        #
        # TITLE
        #

        title = QLabel(
            "GLOBAL COMMODITY SEARCH"
        )

        title.setStyleSheet(
            """
            font-size: 24px;
            font-weight: bold;
            color: #ff9900;
            """
        )

        layout.addWidget(title)

        #
        # SEARCH CONTROLS
        #

        search_layout = QHBoxLayout()

        self.search_input = QLineEdit()

        self.search_input.setPlaceholderText(
            "Enter commodity name..."
        )

        self.search_input.setClearButtonEnabled(
            True
        )

        search_layout.addWidget(
            QLabel("Commodity:")
        )

        search_layout.addWidget(
            self.search_input,
            1
        )

        self.sort_combo = QComboBox()

        self.sort_combo.addItem(
            "Cheapest",
            "price"
        )

        self.sort_combo.addItem(
            "Highest Stock",
            "stock"
        )

        self.sort_combo.addItem(
            "Market Name",
            "market"
        )

        self.sort_combo.addItem(
            "Nearest",
            "distance"
        )

        search_layout.addWidget(
            QLabel("Sort by:")
        )

        search_layout.addWidget(
            self.sort_combo
        )

        layout.addLayout(
            search_layout
        )

        #
        # ORIGIN SYSTEM
        #

        origin_layout = QHBoxLayout()

        origin_layout.addWidget(
            QLabel("Origin System:")
        )

        self.origin_input = QLineEdit()

        self.origin_input.setPlaceholderText(
            "Enter reference system..."
        )

        self.origin_input.setClearButtonEnabled(
            True
        )

        origin_layout.addWidget(
            self.origin_input,
            1
        )

        layout.addLayout(
            origin_layout
        )

        #
        # RESULTS TABLE
        #

        self.table = QTableWidget()

        self.table.setColumnCount(8)

        self.table.setHorizontalHeaderLabels(
            [
                "Commodity",
                "Category",
                "Market",
                "System",
                "Distance (LY)",
                "Stock",
                "Buy Price",
                "Last Update"
            ]
        )

        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        header = self.table.horizontalHeader()

        header.setSectionResizeMode(
            QHeaderView.ResizeMode.Interactive
        )

        header.setSectionsMovable(True)

        widths = [
            150,
            150,
            180,
            230,
            120,
            110,
            110,
            190
        ]

        for column, width in enumerate(widths):
            header.resizeSection(
                column,
                width
            )

        self.table.setSortingEnabled(True)

        layout.addWidget(
            self.table
        )

        #
        # RESULTS STATUS
        #

        self.results_label = QLabel(
            "Enter a commodity name to search."
        )

        layout.addWidget(
            self.results_label
        )

        #
        # CLOSE BUTTON
        #

        buttons = QHBoxLayout()

        buttons.addStretch()

        close_button = QPushButton(
            "Close"
        )

        close_button.clicked.connect(
            self.close
        )

        buttons.addWidget(
            close_button
        )

        layout.addLayout(
            buttons
        )

        #
        # SIGNALS
        #

        self.search_input.textChanged.connect(
            self.update_results
        )

        self.origin_input.textChanged.connect(
            self.update_results
        )

        self.sort_combo.currentIndexChanged.connect(
            self.update_results
        )
        
        self.table.cellDoubleClicked.connect(
            self.copy_system_name
        )

        self.search_input.setFocus()

    def update_results(self, *_):

        query = self.search_input.text().strip()

        origin_system = (
            self.origin_input.text().strip()
        )

        sort_by = self.sort_combo.currentData()

        #
        # EMPTY SEARCH
        #

        if not query:

            self.table.setSortingEnabled(False)
            self.table.clearContents()
            self.table.setRowCount(0)
            self.table.setSortingEnabled(True)

            self.results_label.setText(
                "Enter a commodity name to search."
            )

            return

        #
        # SEARCH DATABASE
        #

        results = self.search_engine.search(
            query,
            sort_by=sort_by,
            origin_system=origin_system or None
        )

        #
        # REBUILD TABLE
        #

        self.table.setSortingEnabled(False)

        self.table.clearContents()

        self.table.setRowCount(
            len(results)
        )

        for row, result in enumerate(results):

            distance = result.get(
                "distance"
            )

            if distance is None:
                distance_text = "-"
            else:
                distance_text = (
                    f"{distance:,.2f}"
                    .replace(",", " ")
                )

            stock = result["stock"]
            price = result["price"]

            values = [
                result["commodity"],
                result.get("category", "Unknown"),
                result["market"] or "Unknown",
                result["system"] or "Unknown",
                distance_text,
                f"{stock:,}".replace(",", " "),
                f"{price:,}".replace(",", " "),
                result["updated"] or "Unknown"
            ]

            for column, value in enumerate(values):

                if column == 4:

                    table_item = NumericTableWidgetItem(
                        value,
                        distance
                    )

                elif column == 5:

                    table_item = NumericTableWidgetItem(
                        value,
                        stock
                    )

                elif column == 6:

                    table_item = NumericTableWidgetItem(
                        value,
                        price
                    )

                else:

                    table_item = QTableWidgetItem(
                        str(value)
                    )

                self.table.setItem(
                    row,
                    column,
                    table_item
                )

        #
        # RESTORE SORTING
        #

        self.table.setSortingEnabled(True)

        sort_columns = {
            "price": 6,
            "stock": 5,
            "market": 2,
            "distance": 4
        }

        sort_orders = {
            "price": Qt.SortOrder.AscendingOrder,
            "stock": Qt.SortOrder.DescendingOrder,
            "market": Qt.SortOrder.AscendingOrder,
            "distance": Qt.SortOrder.AscendingOrder
        }

        sort_column = sort_columns.get(
            sort_by,
            6
        )

        sort_order = sort_orders.get(
            sort_by,
            Qt.SortOrder.AscendingOrder
        )

        self.table.sortItems(
            sort_column,
            sort_order
        )

        #
        # RESULTS STATUS
        #

        known_distances = sum(
            result.get("distance") is not None
            for result in results
        )

        self.results_label.setText(
            f"Found {len(results)} matching markets. "
            f"Distances available: "
            f"{known_distances}/{len(results)}"
        )
        
    def copy_system_name(self, row, column):

        #
        # ONLY SYSTEM COLUMN
        #
        if column != 3:
            return

        #
        # GET SYSTEM NAME
        #
        item = self.table.item(
            row,
            3
        )

        if item is None:
            return

        system_name = item.text().strip()

        if (
            not system_name
            or system_name == "Unknown"
        ):
            return

        #
        # COPY TO CLIPBOARD
        #
        clipboard = QApplication.clipboard()

        clipboard.setText(
            system_name
        )

        #
        # USER FEEDBACK
        #
        self.results_label.setText(
            f"Copied to clipboard: {system_name}"
        )

        print(
            "[COMMODITY SEARCH] Copied system:",
            system_name
        )