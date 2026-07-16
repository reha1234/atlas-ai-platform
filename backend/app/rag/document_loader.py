from pathlib import Path


class DocumentLoader:
    """Load Markdown files from a directory.

    Returns a list of (filename, content) tuples.
    Only .md files are processed — other files are skipped.
    """

    @staticmethod
    def load_directory(directory: str | Path) -> list[tuple[str, str]]:
        dir_path = Path(directory)
        if not dir_path.exists():
            raise FileNotFoundError(f"Directory not found: {dir_path}")

        documents: list[tuple[str, str]] = []
        for file_path in sorted(dir_path.glob("*.md")):
            content = file_path.read_text(encoding="utf-8")
            documents.append((file_path.name, content))

        return documents

    @staticmethod
    def load_file(file_path: str | Path) -> tuple[str, str]:
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")
        if path.suffix != ".md":
            raise ValueError(f"Only .md files are supported, got: {path.suffix}")

        content = path.read_text(encoding="utf-8")
        return (path.name, content)
