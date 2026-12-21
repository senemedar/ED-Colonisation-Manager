from PyQt6.QtCore import Qt

from PyQt6.QtWidgets import (
    QTabWidget,
    QDialog,
    QVBoxLayout,
    QPushButton
)


class PopOutWindow(QDialog):

    def __init__(
        self,
        page,
        title,
        return_callback,
        parent=None
    ):

        super().__init__(parent)

        self.page = page
        self.return_callback = return_callback

        self.setWindowTitle(
            f"SCM - {title}"
        )

        self.resize(1100, 700)

        layout = QVBoxLayout(self)

        layout.addWidget(
            self.page
        )

    def closeEvent(self, event):

        if self.page is not None:

            page = self.page

            self.page = None

            self.return_callback(
                page
            )

        event.accept()


class DetachableTabs(QTabWidget):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.detached_windows = {}

        self.pop_out_button = QPushButton(
            "↗ Pop Out"
        )

        self.pop_out_button.clicked.connect(
            self.pop_out_current
        )

        self.setCornerWidget(
            self.pop_out_button,
            Qt.Corner.TopRightCorner
        )

    def pop_out_current(self):

        index = self.currentIndex()

        if index < 0:
            return

        page = self.widget(index)

        title = self.tabText(index)

        self.removeTab(index)

        window = PopOutWindow(
            page,
            title,
            self.return_tab,
            self.window()
        )

        self.detached_windows[page] = {
            "window": window,
            "title": title,
            "index": index
        }

        window.show()

        # Make the detached page visible
        page.show()

    def return_tab(self, page):

        info = self.detached_windows.pop(
            page,
            None
        )

        if info is None:
            return

        index = min(
            info["index"],
            self.count()
        )

        self.insertTab(
            index,
            page,
            info["title"]
        )

        self.setCurrentWidget(
            page
        )

    def close_detached_windows(self):

        for info in list(
            self.detached_windows.values()
        ):

            info["window"].close()