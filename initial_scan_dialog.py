from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton
)

from initial_scan_worker import InitialScanWorker


class InitialScanDialog(QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.setWindowTitle(
            "Initial Journal Scan"
        )

        self.setFixedSize(520, 240)

        self.worker = InitialScanWorker(self)

        self.scan_started = False
        self.scan_finished = False
        self.scan_successful = False
        self.scan_result = None

        # Main layout

        layout = QVBoxLayout(self)

        layout.setSpacing(14)

        # Title

        self.title_label = QLabel(
            "Scanning Elite Dangerous Journals"
        )

        self.title_label.setStyleSheet(
            """
            font-size: 17px;
            font-weight: bold;
            color: #ff9900;
            """
        )

        layout.addWidget(
            self.title_label
        )

        # Status

        self.status_label = QLabel(
            "Preparing initial scan..."
        )

        layout.addWidget(
            self.status_label
        )

        # Progress bar

        self.progress_bar = QProgressBar()

        self.progress_bar.setRange(
            0,
            100
        )

        self.progress_bar.setValue(0)

        self.progress_bar.setStyleSheet(
            """
            QProgressBar {
                border: 1px solid #555555;
                background-color: #222222;
                color: white;
                text-align: center;
                height: 22px;
            }

            QProgressBar::chunk {
                background-color: #ff9900;
            }
            """
        )

        layout.addWidget(
            self.progress_bar
        )

        # File counter

        self.counter_label = QLabel(
            "Files processed: 0 / 0"
        )

        layout.addWidget(
            self.counter_label
        )

        # Current file

        self.file_label = QLabel(
            "Waiting..."
        )

        layout.addWidget(
            self.file_label
        )

        # Continue button

        self.continue_button = QPushButton(
            "Continue"
        )

        self.continue_button.setEnabled(
            False
        )

        self.continue_button.clicked.connect(
            self.accept
        )

        layout.addWidget(
            self.continue_button
        )

        # Connect signals

        self.worker.progress.connect(
            self.update_progress
        )

        self.worker.scan_completed.connect(
            self.scan_complete
        )

        self.worker.scan_error.connect(
            self.scan_failed
        )

        self.worker.finished.connect(
            self.worker_finished
        )

    def showEvent(self, event):

        super().showEvent(event)

        if not self.scan_started:

            self.scan_started = True

            QTimer.singleShot(
                100,
                self.start_scan
            )

    def start_scan(self):

        self.status_label.setText(
            "Scanning journals..."
        )

        self.worker.start()

    def update_progress(
        self,
        current,
        total,
        filename
    ):

        if total > 0:

            percentage = int(
                current / total * 100
            )

            self.progress_bar.setValue(
                percentage
            )

        self.counter_label.setText(
            f"Files processed: {current} / {total}"
        )

        self.file_label.setText(
            filename
        )

    def scan_complete(self, total):

        self.scan_successful = True
        self.scan_result = total

        self.progress_bar.setValue(100)

        self.status_label.setText(
            "Scan completed successfully!"
        )

        self.counter_label.setText(
            f"Files processed: {total} / {total}"
        )

    def scan_failed(self, message):

        self.scan_successful = False
        self.scan_result = None

        self.status_label.setText(
            "Initial scan failed."
        )

        self.file_label.setText(
            message
        )

    def worker_finished(self):

        self.scan_finished = True

        if self.scan_successful:

            self.continue_button.setEnabled(
                True
            )

        else:

            self.continue_button.setText(
                "Close"
            )

            self.continue_button.setEnabled(
                True
            )

    def reject(self):

        if not self.scan_finished:
            return

        super().reject()

    def accept(self):

        if not self.scan_finished:
            return

        if self.scan_successful:
            super().accept()
        else:
            super().reject()

    def closeEvent(self, event):

        if not self.scan_finished:

            event.ignore()
            return

        event.accept()