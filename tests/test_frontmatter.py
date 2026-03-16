import pytest

from obsidian_mcp.errors import ErrorCode, ObsidianError
from obsidian_mcp.tools import frontmatter as fm_tools
from obsidian_mcp.vault import Vault


@pytest.fixture
def vault(tmp_path):
    return Vault(tmp_path)


def test_get_frontmatter_returns_dict(vault, tmp_path):
    (tmp_path / "note.md").write_text("---\ntitle: Test\nauthor: Steve\n---\nBody text.")
    fm = fm_tools.get_frontmatter(vault, "note.md")
    assert fm["title"] == "Test"
    assert fm["author"] == "Steve"


def test_get_frontmatter_no_frontmatter(vault, tmp_path):
    (tmp_path / "note.md").write_text("Just body content.")
    fm = fm_tools.get_frontmatter(vault, "note.md")
    assert fm == {}


# T-08: update_frontmatter preserves body content unchanged
def test_update_frontmatter_preserves_body(vault, tmp_path):
    (tmp_path / "note.md").write_text("---\ntitle: Old\n---\nThis is the body.")
    fm_tools.update_frontmatter(vault, "note.md", {"title": "New", "tag": "test"})
    content = (tmp_path / "note.md").read_text(encoding="utf-8")
    assert "This is the body." in content
    assert "New" in content
    assert "test" in content


def test_update_frontmatter_merges_keys(vault, tmp_path):
    (tmp_path / "note.md").write_text("---\ntitle: Keep\nauthor: Steve\n---\nBody.")
    fm_tools.update_frontmatter(vault, "note.md", {"author": "Updated"})
    fm = fm_tools.get_frontmatter(vault, "note.md")
    assert fm["title"] == "Keep"
    assert fm["author"] == "Updated"


# T-09: update_frontmatter creates frontmatter block when none exists
def test_update_frontmatter_creates_block(vault, tmp_path):
    (tmp_path / "note.md").write_text("Just a plain note.")
    fm_tools.update_frontmatter(vault, "note.md", {"tags": ["new"]})
    content = (tmp_path / "note.md").read_text(encoding="utf-8")
    assert content.startswith("---")
    assert "tags" in content
    assert "Just a plain note." in content


def test_get_frontmatter_raises_on_bad_yaml(vault, tmp_path):
    (tmp_path / "note.md").write_text("---\n: invalid: yaml: [\n---\nBody.")
    with pytest.raises(ObsidianError) as exc_info:
        fm_tools.get_frontmatter(vault, "note.md")
    assert exc_info.value.code == ErrorCode.YAML_ERROR
