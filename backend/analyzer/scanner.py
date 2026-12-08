import os
from pathlib import Path
class RepositoryScanner:
    IGNORED_DIRS = {
        ".git",
        "venv",
        ".venv",
        "__pycache__",
        "node_modules",
        ".pytest_cache"
    }

    def __init__(self, repository_path: str):
        self.repository_path = Path(repository_path).resolve()

    def scan(self) -> list[Path]:

        if not self.repository_path.is_dir():
            raise ValueError("Invalid repository directory")

        python_files = []

        for root, dirs, files in os.walk(self.repository_path):

            dirs[:] = [
                directory for directory in dirs
                if directory not in self.IGNORED_DIRS
                and not (Path(root) / directory).is_symlink()
            ]

            for file in files:
                file_path = Path(root) / file

                if file.endswith(".py") and not file_path.is_symlink():
                    python_files.append(file_path)

        return sorted(python_files)