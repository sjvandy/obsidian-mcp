# 🧠 obsidian-mcp

A local [MCP](https://modelcontextprotocol.io/) server that gives Claude Desktop full read/write access to your Obsidian vault — no cloud, no plugins, no nonsense. It talks directly to `.md` files on disk over stdio.

```
Claude Desktop  ──stdio──►  obsidian-mcp  ──filesystem──►  your vault
```

## ✨ Features

- 📖 Read, write, create, append, move, and delete notes
- 🔍 Full-text search and tag-based search
- 🗂️ YAML frontmatter parse & update (preserves body content exactly)
- 🔒 Path traversal protection — all paths are sandboxed to the vault root
- ⚡ Zero dependencies beyond `mcp` and `PyYAML`

## 🚀 Quick Start

**Prerequisites:** Python 3.11+, [Claude Desktop](https://claude.ai/download)

```bash
git clone <repo>
cd obsidian-mcp
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

Then add this to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "obsidian": {
      "command": "/path/to/obsidian-mcp/.venv/bin/python",
      "args": ["-m", "obsidian_mcp"],
      "env": {
        "OBSIDIAN_VAULT_PATH": "/path/to/your/vault"
      }
    }
  }
}
```

Restart Claude Desktop — you'll see the Obsidian tools appear in the tool picker. 🎉

## 🛠️ Tools

| Tool | Description | Parameters |
|---|---|---|
| `read_note` | Return full Markdown content | `path` |
| `write_note` | Create or overwrite a note | `path`, `content` |
| `create_note` | Create new note (fails if exists) | `path`, `content` |
| `append_to_note` | Append text after a blank line | `path`, `content` |
| `delete_note` | Permanently delete a note | `path` |
| `move_note` | Move or rename within vault | `src`, `dst` |
| `list_notes` | List all `.md` files | `folder` (optional) |
| `search_notes` | Case-insensitive full-text search | `query`, `max_results` (default 20) |
| `search_by_tag` | Find notes by frontmatter tag | `tag` |
| `get_frontmatter` | Return parsed YAML frontmatter | `path` |
| `update_frontmatter` | Merge keys into frontmatter | `path`, `updates` |
| `get_vault_stats` | Note count, folder count, total size | — |

All paths are relative to the vault root.

## 🏗️ Architecture

```
obsidian_mcp/
├── server.py        # FastMCP instance + all 12 @mcp.tool() registrations
├── vault.py         # Vault class — path resolution & traversal checks
├── errors.py        # ObsidianError(code, message) with ErrorCode StrEnum
└── tools/
    ├── crud.py        # read, write, create, append, delete, move, stats
    ├── search.py      # list + full-text search (plain str.find, no index)
    └── frontmatter.py # YAML frontmatter parse/update via PyYAML
```

The entry point is `python -m obsidian_mcp` → `__main__.py` → `server.main()` → `mcp.run()`.

Security note: every path goes through `Vault.resolve()`, which uses `Path.resolve()` + `relative_to()` to reject traversal attacks and external symlinks before any file operation happens.

## 🧪 Development

```bash
# Install dev deps
pip install -e ".[dev]"
# or
pip install pytest pytest-cov ruff

# Run all tests
.venv/bin/pytest -v

# Run a specific test
.venv/bin/pytest tests/test_crud.py::test_path_traversal_rejected -v

# Coverage
.venv/bin/pytest --cov=obsidian_mcp --cov-report=term-missing

# Lint
.venv/bin/ruff check obsidian_mcp/ tests/
.venv/bin/ruff check --fix obsidian_mcp/ tests/
```

## 🐛 Troubleshooting

**`OBSIDIAN_VAULT_PATH environment variable is not set`**
Make sure the `env` block is present in your `claude_desktop_config.json`.

**iCloud file eviction**
If your vault lives in iCloud Drive and files have been evicted, open Obsidian to trigger a sync, or go to System Settings → Apple ID → iCloud → Optimize Mac Storage and disable it for the vault.

**Path errors**
All paths are validated to stay within the vault root. Symlinks pointing outside the vault are also rejected.
