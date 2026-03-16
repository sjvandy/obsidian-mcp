from pathlib import Path

from .errors import ErrorCode, ObsidianError


class Vault:
    def __init__(self, root: str | Path) -> None:
        self.root = Path(root).resolve()
        if not self.root.is_dir():
            raise ValueError(f"Vault root is not a directory: {self.root}")

    def resolve(self, path: str) -> Path:
        """Resolve a relative vault path, rejecting traversal and external symlinks."""
        resolved = (self.root / path).resolve()
        try:
            resolved.relative_to(self.root)
        except ValueError:
            raise ObsidianError(ErrorCode.INVALID_PATH, f"Path is outside vault: {path}")
        return resolved

    def read(self, path: str) -> str:
        file_path = self.resolve(path)
        if not file_path.exists():
            raise ObsidianError(ErrorCode.NOTE_NOT_FOUND, f"Note not found: {path}")
        try:
            return file_path.read_text(encoding="utf-8")
        except OSError as e:
            raise ObsidianError(ErrorCode.IO_ERROR, f"File I/O error: {e}") from e

    def write(self, path: str, content: str) -> None:
        file_path = self.resolve(path)
        try:
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_text(content, encoding="utf-8")
        except OSError as e:
            raise ObsidianError(ErrorCode.IO_ERROR, f"File I/O error: {e}") from e

    def exists(self, path: str) -> bool:
        return self.resolve(path).exists()
