from pathlib import Path

class FolderReader:
    def __init__(self, extensions=(".xlsx", ".xls")):
        self.extensions = extensions

    def list_files(self, folder_path: str):
        folder = Path(folder_path)
        return [
            f for f in folder.iterdir()
            if f.is_file() and f.suffix.lower() in self.extensions
        ]
