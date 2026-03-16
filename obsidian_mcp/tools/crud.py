import shutil

from ..errors import ErrorCode, ObsidianError
from ..vault import Vault


def read_note(vault: Vault, path: str) -> str:
    return vault.read(path)


def write_note(vault: Vault, path: str, content: str) -> str:
    if not content:
        raise ObsidianError(ErrorCode.EMPTY_CONTENT, "Content must not be empty")
    vault.write(path, content)
    return f"Note written: {path}"


def create_note(vault: Vault, path: str, content: str) -> str:
    if not content:
        raise ObsidianError(ErrorCode.EMPTY_CONTENT, "Content must not be empty")
    if vault.exists(path):
        raise ObsidianError(ErrorCode.NOTE_EXISTS, f"Note already exists: {path}")
    vault.write(path, content)
    return f"Note created: {path}"


def append_to_note(vault: Vault, path: str, content: str) -> str:
    existing = vault.read(path)
    vault.write(path, existing.rstrip("\n") + "\n\n" + content)
    return f"Content appended to: {path}"


def delete_note(vault: Vault, path: str) -> str:
    file_path = vault.resolve(path)
    if not file_path.exists():
        raise ObsidianError(ErrorCode.NOTE_NOT_FOUND, f"Note not found: {path}")
    try:
        file_path.unlink()
    except OSError as e:
        raise ObsidianError(ErrorCode.IO_ERROR, f"File I/O error: {e}") from e
    return f"Note deleted: {path}"


def move_note(vault: Vault, src: str, dst: str) -> str:
    src_path = vault.resolve(src)
    dst_path = vault.resolve(dst)
    if not src_path.exists():
        raise ObsidianError(ErrorCode.NOTE_NOT_FOUND, f"Note not found: {src}")
    try:
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src_path), str(dst_path))
    except OSError as e:
        raise ObsidianError(ErrorCode.IO_ERROR, f"File I/O error: {e}") from e
    return f"Note moved: {src} → {dst}"


def get_vault_stats(vault: Vault) -> dict[str, int]:
    notes = list(vault.root.rglob("*.md"))
    folders = {p.parent for p in notes}
    total_size = sum(p.stat().st_size for p in notes if p.exists())
    return {
        "note_count": len(notes),
        "folder_count": len(folders),
        "total_size_bytes": total_size,
    }
