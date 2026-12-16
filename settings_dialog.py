from PyQt6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QFileDialog
)

from settings_manager import (
    SettingsManager
)


class SettingsDialog(QDialog):

    def __init__(self):

        super().__init__()

        self.settings = (
            SettingsManager()
        )

        self.setWindowTitle(
            "Settings"
        )

        self.resize(
            700,
            350
        )

        self.build_ui()

    def build_ui(self):

        layout = QVBoxLayout()

        #
        # Version
        #

        version_label = QLabel(
            f"Version: "
            f"{self.settings.version()}"
        )

        layout.addWidget(
            version_label
        )

        #
        # Journal path
        #

        layout.addWidget(
            QLabel(
                "Elite Dangerous Folder:"
            )
        )

        path_layout = QHBoxLayout()

        self.path_edit = QLineEdit(
            self.settings.journal_path()
        )

        browse_button = QPushButton(
            "Browse..."
        )

        browse_button.clicked.connect(
            self.browse_folder
        )

        path_layout.addWidget(
            self.path_edit
        )

        path_layout.addWidget(
            browse_button
        )

        layout.addLayout(
            path_layout
        )

        #
        # First start guide
        #

        guide = QLabel(
            """
            <br>
            <h3>First Start</h3>

            1. Start Elite Dangerous<br>
            2. Visit a Colonisation Construction Site<br>
            3. Open Commodity Market<br>
            4. Fly normally<br>
            <br>
            The application builds its database automatically.
            """
        )

        layout.addWidget(
            guide
        )

        #
        # Buttons
        #

        button_layout = QHBoxLayout()

        save_button = QPushButton(
            "Save"
        )

        close_button = QPushButton(
            "Close"
        )

        save_button.clicked.connect(
            self.save_settings
        )

        close_button.clicked.connect(
            self.close
        )

        button_layout.addStretch()

        button_layout.addWidget(
            save_button
        )

        button_layout.addWidget(
            close_button
        )

        layout.addLayout(
            button_layout
        )

        self.setLayout(
            layout
        )

    def browse_folder(self):

        folder = (
            QFileDialog
            .getExistingDirectory(
                self,
                "Select Elite Dangerous Folder"
            )
        )

        if folder:

            self.path_edit.setText(
                folder
            )

    def save_settings(self):

        self.settings.data[
            "journal_path"
        ] = self.path_edit.text()

        self.settings.save()

        self.close()