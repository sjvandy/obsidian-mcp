import pytest

from obsidian_mcp.tools import search
from obsidian_mcp.vault import Vault


@pytest.fixture
def vault(tmp_path):
    return Vault(tmp_path)


def test_list_notes_all(vault, tmp_path):
    (tmp_path / "a.md").write_text("a")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "b.md").write_text("b")
    notes = search.list_notes(vault)
    assert "a.md" in notes
    assert "sub/b.md" in notes


def test_list_notes_folder_filter(vault, tmp_path):
    (tmp_path / "root.md").write_text("r")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "sub.md").write_text("s")
    notes = search.list_notes(vault, folder="sub")
    assert all("sub" in n for n in notes)
    assert "root.md" not in notes


def test_list_notes_empty_folder(vault):
    notes = search.list_notes(vault, folder="nonexistent")
    assert notes == []


# T-06: search_notes returns results with context snippets
def test_search_notes_returns_match_with_snippet(vault, tmp_path):
    (tmp_path / "note.md").write_text("This note mentions malloc in detail.")
    results = search.search_notes(vault, "malloc")
    assert len(results) == 1
    assert results[0]["path"] == "note.md"
    assert "malloc" in results[0]["snippet"]


def test_search_notes_case_insensitive(vault, tmp_path):
    (tmp_path / "note.md").write_text("This has MALLOC in uppercase.")
    results = search.search_notes(vault, "malloc")
    assert len(results) == 1


def test_search_notes_no_match(vault, tmp_path):
    (tmp_path / "note.md").write_text("nothing relevant here")
    results = search.search_notes(vault, "xyzzy")
    assert results == []


def test_search_notes_respects_max_results(vault, tmp_path):
    for i in range(10):
        (tmp_path / f"note{i}.md").write_text("target keyword")
    results = search.search_notes(vault, "target", max_results=3)
    assert len(results) <= 3


# T-07: search_by_tag handles list and scalar YAML tag formats
def test_search_by_tag_list_format(vault, tmp_path):
    (tmp_path / "note.md").write_text("---\ntags:\n  - reference\n  - python\n---\nBody.")
    results = search.search_by_tag(vault, "reference")
    assert "note.md" in results


def test_search_by_tag_scalar_format(vault, tmp_path):
    (tmp_path / "note.md").write_text("---\ntags: reference\n---\nBody.")
    results = search.search_by_tag(vault, "reference")
    assert "note.md" in results


def test_search_by_tag_no_match(vault, tmp_path):
    (tmp_path / "note.md").write_text("---\ntags:\n  - python\n---\nBody.")
    results = search.search_by_tag(vault, "reference")
    assert results == []


def test_search_by_tag_no_frontmatter(vault, tmp_path):
    (tmp_path / "note.md").write_text("Just a plain note.")
    results = search.search_by_tag(vault, "reference")
    assert results == []
