import pytest

from obsidian_mcp.errors import ErrorCode, ObsidianError
from obsidian_mcp.tools import crud
from obsidian_mcp.vault import Vault


@pytest.fixture
def vault(tmp_path):
    return Vault(tmp_path)


# T-01: read_note returns correct content
def test_read_note_returns_content(vault, tmp_path):
    (tmp_path / "note.md").write_text("Hello, world!", encoding="utf-8")
    assert crud.read_note(vault, "note.md") == "Hello, world!"


# T-02: read_note raises NOTE_NOT_FOUND for missing file
def test_read_note_missing(vault):
    with pytest.raises(ObsidianError) as exc_info:
        crud.read_note(vault, "missing.md")
    assert exc_info.value.code == ErrorCode.NOTE_NOT_FOUND


# T-03: write_note creates intermediate directories automatically
def test_write_note_creates_dirs(vault, tmp_path):
    crud.write_note(vault, "a/b/c/note.md", "content")
    assert (tmp_path / "a/b/c/note.md").read_text(encoding="utf-8") == "content"


def test_write_note_overwrites(vault, tmp_path):
    (tmp_path / "note.md").write_text("old", encoding="utf-8")
    crud.write_note(vault, "note.md", "new")
    assert (tmp_path / "note.md").read_text(encoding="utf-8") == "new"


def test_write_note_empty_content_raises(vault):
    with pytest.raises(ObsidianError) as exc_info:
        crud.write_note(vault, "note.md", "")
    assert exc_info.value.code == ErrorCode.EMPTY_CONTENT


# T-04: create_note raises NOTE_EXISTS when file already present
def test_create_note_raises_if_exists(vault, tmp_path):
    (tmp_path / "note.md").write_text("existing", encoding="utf-8")
    with pytest.raises(ObsidianError) as exc_info:
        crud.create_note(vault, "note.md", "new content")
    assert exc_info.value.code == ErrorCode.NOTE_EXISTS


def test_create_note_succeeds_new_file(vault, tmp_path):
    crud.create_note(vault, "new.md", "content")
    assert (tmp_path / "new.md").exists()


def test_append_to_note(vault, tmp_path):
    (tmp_path / "note.md").write_text("Line 1", encoding="utf-8")
    crud.append_to_note(vault, "note.md", "Line 2")
    content = (tmp_path / "note.md").read_text(encoding="utf-8")
    assert "Line 1" in content
    assert "Line 2" in content
    assert "\n\n" in content


def test_append_to_note_missing_raises(vault):
    with pytest.raises(ObsidianError) as exc_info:
        crud.append_to_note(vault, "ghost.md", "content")
    assert exc_info.value.code == ErrorCode.NOTE_NOT_FOUND


def test_delete_note(vault, tmp_path):
    (tmp_path / "note.md").write_text("bye", encoding="utf-8")
    crud.delete_note(vault, "note.md")
    assert not (tmp_path / "note.md").exists()


def test_delete_note_missing_raises(vault):
    with pytest.raises(ObsidianError) as exc_info:
        crud.delete_note(vault, "ghost.md")
    assert exc_info.value.code == ErrorCode.NOTE_NOT_FOUND


# T-05: Path traversal is rejected with INVALID_PATH
def test_path_traversal_rejected(vault):
    with pytest.raises(ObsidianError) as exc_info:
        crud.read_note(vault, "../../../etc/passwd")
    assert exc_info.value.code == ErrorCode.INVALID_PATH


def test_path_traversal_in_write_rejected(vault):
    with pytest.raises(ObsidianError) as exc_info:
        crud.write_note(vault, "../../evil.md", "bad")
    assert exc_info.value.code == ErrorCode.INVALID_PATH


# T-10: move_note updates path and original file is removed
def test_move_note(vault, tmp_path):
    (tmp_path / "old.md").write_text("content", encoding="utf-8")
    crud.move_note(vault, "old.md", "sub/new.md")
    assert not (tmp_path / "old.md").exists()
    assert (tmp_path / "sub/new.md").read_text(encoding="utf-8") == "content"


def test_move_note_creates_intermediate_dirs(vault, tmp_path):
    (tmp_path / "note.md").write_text("hi", encoding="utf-8")
    crud.move_note(vault, "note.md", "a/b/c/note.md")
    assert (tmp_path / "a/b/c/note.md").exists()


def test_move_note_missing_raises(vault):
    with pytest.raises(ObsidianError) as exc_info:
        crud.move_note(vault, "ghost.md", "dest.md")
    assert exc_info.value.code == ErrorCode.NOTE_NOT_FOUND


def test_get_vault_stats(vault, tmp_path):
    (tmp_path / "a.md").write_text("aaa", encoding="utf-8")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "b.md").write_text("bb", encoding="utf-8")
    stats = crud.get_vault_stats(vault)
    assert stats["note_count"] == 2
    assert stats["folder_count"] == 2  # root + sub
    assert stats["total_size_bytes"] > 0
