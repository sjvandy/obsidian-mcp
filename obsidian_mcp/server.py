import json
import os

from mcp.server.fastmcp import FastMCP

from .tools import crud, search
from .tools import frontmatter as fm_tools
from .vault import Vault

mcp = FastMCP("obsidian-mcp")


def _vault() -> Vault:
    vault_path = os.environ.get("OBSIDIAN_VAULT_PATH", "")
    if not vault_path:
        raise RuntimeError("OBSIDIAN_VAULT_PATH environment variable is not set")
    return Vault(vault_path)


def _json(obj: object) -> str:
    return json.dumps(obj, indent=2, ensure_ascii=False)


# --- CRUD ---

@mcp.tool()
def read_note(path: str) -> str:
    """Return the full Markdown content of a note."""
    return crud.read_note(_vault(), path)


@mcp.tool()
def write_note(path: str, content: str) -> str:
    """Create or overwrite a note with the given content."""
    return crud.write_note(_vault(), path, content)


@mcp.tool()
def create_note(path: str, content: str) -> str:
    """Create a new note, failing if it already exists."""
    return crud.create_note(_vault(), path, content)


@mcp.tool()
def append_to_note(path: str, content: str) -> str:
    """Append text after a blank line at the end of an existing note."""
    return crud.append_to_note(_vault(), path, content)


@mcp.tool()
def delete_note(path: str) -> str:
    """Permanently delete a note file."""
    return crud.delete_note(_vault(), path)


@mcp.tool()
def move_note(src: str, dst: str) -> str:
    """Move or rename a note within the vault."""
    return crud.move_note(_vault(), src, dst)


@mcp.tool()
def get_vault_stats() -> str:
    """Return note count, folder count, and total content size in bytes."""
    return _json(crud.get_vault_stats(_vault()))


# --- Search / Discovery ---

@mcp.tool()
def list_notes(folder: str = "") -> str:
    """List all .md files, optionally filtered by folder."""
    return _json(search.list_notes(_vault(), folder))


@mcp.tool()
def search_notes(query: str, max_results: int = 20) -> str:
    """Case-insensitive full-text search returning paths and context snippets."""
    return _json(search.search_notes(_vault(), query, max_results))


@mcp.tool()
def search_by_tag(tag: str) -> str:
    """Find notes whose frontmatter tags list contains the given tag."""
    return _json(search.search_by_tag(_vault(), tag))


# --- Frontmatter ---

@mcp.tool()
def get_frontmatter(path: str) -> str:
    """Parse and return the YAML frontmatter of a note."""
    return _json(fm_tools.get_frontmatter(_vault(), path))


@mcp.tool()
def update_frontmatter(path: str, updates: dict) -> str:
    """Merge key-value pairs into the note's frontmatter without touching the body."""
    return fm_tools.update_frontmatter(_vault(), path, updates)


def main() -> None:
    mcp.run()
