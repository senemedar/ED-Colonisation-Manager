from PyQt6.QtCore import (
    QThread,
    pyqtSignal
)

from scanner import scan


class InitialScanWorker(QThread):

    # Progress:
    # current, total, filename
    progress = pyqtSignal(
        int,
        int,
        str
    )

    # Scan completed successfully
    scan_completed = pyqtSignal(
        int
    )

    # Scan failed
    scan_error = pyqtSignal(
        str
    )

    def __init__(self, parent=None):
        super().__init__(parent)

    def report_progress(
        self,
        current,
        total,
        filename
    ):
        self.progress.emit(
            current,
            total,
            filename
        )

    def run(self):
        try:
            print(
                "[INITIAL SCAN] Starting..."
            )

            total = scan(
                progress_callback=self.report_progress
            )

            if total == 0:
                self.scan_error.emit(
                    "No Journal files found."
                )

                return

            print(
                "[INITIAL SCAN] Completed."
            )

            self.scan_completed.emit(
                total
            )

        except Exception as e:

            print(
                "[INITIAL SCAN ERROR]",
                e
            )

            self.scan_error.emit(
                str(e)
            )