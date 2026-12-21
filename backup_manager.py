import shutil

from pathlib import Path
from datetime import datetime


# Configuration

BACKUP_LIMIT = 10

BACKUP_FILES = [
    "colonies.json",
    "markets.json",
    "settings.json",
    "systems.json"
]


def create_backup():

    # Application data directory
    base_dir = Path.cwd()
    backup_root = (
        base_dir / "backups"
    )

    # Find available files
    files_to_backup = [
        base_dir / filename
        for filename in BACKUP_FILES
        if (base_dir / filename).is_file()
    ]

    if not files_to_backup:
        print(
            "[BACKUP] No files to backup."
        )
        return None

    # Generate unique backup name
    timestamp = datetime.now().strftime(
        "%Y-%m-%d_%H-%M-%S_%f"
    )

    backup_name = (
        f"backup_{timestamp}"
    )

    backup_dir = (
        backup_root / backup_name
    )

    temp_dir = (
        backup_root / f".{backup_name}_tmp"
    )

    try:
        backup_root.mkdir(
            parents=True,
            exist_ok=True
        )

        temp_dir.mkdir()

        # Copy files
        for source in files_to_backup:
            destination = (
                temp_dir / source.name
            )
            shutil.copy2(
                source,
                destination
            )

        # Publish completed backup
        temp_dir.rename(
            backup_dir
        )

        print(
            "[BACKUP] Created:",
            backup_dir
        )

    except Exception as e:

        print(
            "[BACKUP ERROR]",
            e
        )

        if temp_dir.exists():
            shutil.rmtree(
                temp_dir
            )
        return None

    # Remove oldest backups

    try:
        backups = sorted(
            [
                folder
                for folder in backup_root.iterdir()
                if (
                    folder.is_dir()
                    and folder.name.startswith(
                        "backup_"
                    )
                )
            ],
            key=lambda folder: folder.name
        )

        while len(backups) > BACKUP_LIMIT:
            oldest = backups.pop(0)
            shutil.rmtree(
                oldest
            )

            print(
                "[BACKUP] Removed old backup:",
                oldest.name
            )

    except Exception as e:
        print(
            "[BACKUP CLEANUP ERROR]",
            e
        )

    return backup_dir