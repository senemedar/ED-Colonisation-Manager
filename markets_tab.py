from PyQt6.QtCore import Qt

from PyQt6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QListWidget,
    QListWidgetItem,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QPushButton
)

from commodity_search_dialog import CommoditySearchDialog

class NumericTableWidgetItem(QTableWidgetItem):

    def __init__(self, text, value=None):
        super().__init__(str(text))

        self.sort_value = (
            value if value is not None else -1
        )

    def __lt__(self, other):
        if isinstance(other, NumericTableWidgetItem):
            return self.sort_value < other.sort_value

        return super().__lt__(other)

class MarketsTab(QWidget):

    def __init__(
        self,
        market_db,
        parent=None
    ):
        super().__init__(parent)
        self.market_db = market_db
        self.markets = {}
        self.build_ui()
        self.load_markets()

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
        self.market_list = QListWidget()
        left_panel.addWidget(
            self.market_list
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
            "Select market"
        )

        self.title_label.setStyleSheet(
            """
            font-size: 26px;
            font-weight: bold;
            color: #ff9900;
            """
        )

        self.system_label = QLabel()
        self.type_label = QLabel()
        self.updated_label = QLabel()

        #
        # COMMODITY SEARCH BUTTON
        #

        self.search_button = QPushButton(
            "🔎 Commodity Search"
        )

        self.search_button.setObjectName(
            "commoditySearchButton"
        )

        self.search_button.clicked.connect(
            self.open_commodity_search
        )

        #
        # GOODS TABLE
        #

        self.table = QTableWidget()
        self.table = QTableWidget()

        # Read-only table
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(
            [
                "Commodity",
                "Stock",
                "Buy Price",
                "Category"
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
        # header.resizeSection(0, 420)  # Commodity
        self.table.horizontalHeader().setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.Stretch
        )   # Commodity
        header.resizeSection(1, 110)  # Stock
        header.resizeSection(2, 110)  # Buy Price
        header.resizeSection(3, 180)  # Category
        
        # Default sorting: Commodity ascending
        header.setSortIndicator(
            0,
            Qt.SortOrder.AscendingOrder
        )

        self.table.setSortingEnabled(True)
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        #
        # RIGHT PANEL LAYOUT
        #
        right_panel.addWidget(
            self.title_label
        )

        right_panel.addWidget(
            self.system_label
        )

        right_panel.addWidget(
            self.type_label
        )

        right_panel.addWidget(
            self.updated_label
        )

        #
        # SEARCH BUTTON ROW
        #
        search_layout = QHBoxLayout()
        search_layout.addStretch()
        search_layout.addWidget(
            self.search_button
        )

        right_panel.addLayout(
            search_layout
        )

        right_panel.addWidget(
            self.table
        )

        body.addLayout(
            right_panel,
            3
        )

        #
        # SIGNALS
        #
        self.market_list.currentRowChanged.connect(
            self.show_market
        )

    def load_markets(self):

        #
        # READ DATABASE
        #
        self.market_db.load()
        self.markets = self.market_db.data.get(
            "markets",
            {}
        )

        if not isinstance(self.markets, dict):
            self.markets = {}

        #
        # REMEMBER SELECTION
        #
        selected_id = None

        current_item = self.market_list.currentItem()

        if current_item is not None:

            selected_id = current_item.data(
                Qt.ItemDataRole.UserRole
            )

        #
        # CLEAR LIST
        #
        self.market_list.blockSignals(True)
        self.market_list.clear()
        selected_row = 0

        #
        # SORT MARKETS
        #
        sorted_markets = sorted(
            self.markets.items(),
            key=lambda entry: str(
                entry[1].get("name") or ""
            ).lower()
        )

        #
        # POPULATE LIST
        #
        for index, (market_id, market) in enumerate(
            sorted_markets
        ):

            name = market.get(
                "name"
            ) or "Unknown Market"

            system = market.get(
                "system"
            ) or "Unknown System"

            item = QListWidgetItem(
                f"{name}\n{system}"
            )

            item.setData(
                Qt.ItemDataRole.UserRole,
                market_id
            )

            self.market_list.addItem(
                item
            )

            if market_id == selected_id:
                selected_row = index

        self.market_list.blockSignals(False)

        #
        # RESTORE SELECTION
        #
        if self.market_list.count() > 0:

            self.market_list.setCurrentRow(
                selected_row
            )
        else:
            self.clear_market()

    def clear_market(self):

        self.title_label.setText(
            "No market selected"
        )

        self.system_label.clear()

        self.type_label.clear()

        self.updated_label.clear()

        self.table.setRowCount(0)

    def show_market(self, row):

        if row < 0:
            self.clear_market()
            return

        item = self.market_list.item(row)

        if item is None:
            self.clear_market()
            return

        market_id = item.data(
            Qt.ItemDataRole.UserRole
        )

        market = self.markets.get(
            market_id
        )

        if not market:
            self.clear_market()
            return

        #
        # PRESERVE SORTING
        #

        header = self.table.horizontalHeader()

        sort_column = header.sortIndicatorSection()
        sort_order = header.sortIndicatorOrder()

        self.table.setSortingEnabled(False)

        #
        # MARKET INFORMATION
        #

        name = market.get(
            "name"
        ) or "Unknown Market"

        system = market.get(
            "system"
        ) or "Unknown System"

        station_type = market.get(
            "station_type"
        ) or "Unknown"

        timestamp = market.get(
            "timestamp"
        ) or "Unknown"

        self.title_label.setText(
            name
        )

        self.system_label.setText(
            f"System: {system}"
        )

        self.type_label.setText(
            f"Station Type: {station_type}"
        )

        self.updated_label.setText(
            f"Last Update: {timestamp}"
        )

        #
        # GOODS
        #

        goods = market.get(
            "goods",
            {}
        )

        if not isinstance(goods, dict):
            goods = {}

        sorted_goods = sorted(
            goods.items(),
            key=lambda entry: entry[0].lower()
        )

        #
        # REBUILD TABLE
        #

        self.table.clearContents()

        self.table.setRowCount(
            len(sorted_goods)
        )

        for row_index, (commodity, data) in enumerate(
            sorted_goods
        ):

            stock = int(
                data.get("stock", 0)
            )

            buy_price = int(
                data.get("buy_price", 0)
            )

            category = str(
                data.get("category", "Unknown")
            )

            #
            # COMMODITY
            #

            self.table.setItem(
                row_index,
                0,
                QTableWidgetItem(
                    commodity
                )
            )

            #
            # STOCK
            #

            stock_text = (
                f"{stock:,}".replace(",", " ")
            )

            self.table.setItem(
                row_index,
                1,
                NumericTableWidgetItem(
                    stock_text,
                    stock
                )
            )

            #
            # BUY PRICE
            #

            price_text = (
                f"{buy_price:,}".replace(",", " ")
            )

            self.table.setItem(
                row_index,
                2,
                NumericTableWidgetItem(
                    price_text,
                    buy_price
                )
            )

            #
            # CATEGORY
            #

            self.table.setItem(
                row_index,
                3,
                QTableWidgetItem(
                    category
                )
            )

        #
        # RESTORE SORTING
        #

        self.table.setSortingEnabled(True)

        if 0 <= sort_column < self.table.columnCount():

            self.table.sortItems(
                sort_column,
                sort_order
            )
            
    def open_commodity_search(self):

        dialog = CommoditySearchDialog(
            market_db=self.market_db,
            parent=self
        )

        dialog.exec()