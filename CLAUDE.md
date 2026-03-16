# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Setup (first time)
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
pip install pytest pytest-cov ruff   # dev deps

# Run all tests
.venv/bin/pytest -v

# Run a single test file
.venv/bin/pytest tests/test_crud.py -v

# Run a single test
.venv/bin/pytest tests/test_crud.py::test_path_traversal_rejected -v

# Coverage
.venv/bin/pytest --cov=obsidian_mcp --cov-report=term-missing

# Lint
.venv/bin/ruff check obsidian_mcp/ tests/
.venv/bin/ruff check --fix obsidian_mcp/ tests/
```

## Architecture

A local MCP server (stdio transport) that exposes an Obsidian vault as tools for Claude Desktop.

**Layers:**
- `obsidian_mcp/server.py` — FastMCP instance, all 12 tool registrations via `@mcp.tool()`. Each tool calls into `tools/`. Complex return types are JSON-serialized here before returning.
- `obsidian_mcp/vault.py` — `Vault` class wrapping a vault root directory. All path operations go through `Vault.resolve()` which rejects traversal and external symlinks via `Path.resolve()` + `relative_to()`.
- `obsidian_mcp/tools/crud.py` — CRUD ops (read, write, create, append, delete, move, stats)
- `obsidian_mcp/tools/search.py` — list/search operations; search is plain `str.find()`, no index
- `obsidian_mcp/tools/frontmatter.py` — YAML frontmatter parse/update using PyYAML; preserves body exactly
- `obsidian_mcp/errors.py` — `ObsidianError(code, message)` with `ErrorCode` StrEnum; FastMCP converts raised exceptions to MCP error responses

**Configuration:** vault path via `OBSIDIAN_VAULT_PATH` env var, set in Claude Desktop's `claude_desktop_config.json`.

**Entry point:** `python -m obsidian_mcp` → `__main__.py` → `server.main()` → `mcp.run()`
