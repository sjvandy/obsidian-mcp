# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an **Obsidian MCP (Model Context Protocol) server** — a server that exposes an Obsidian vault to AI assistants via the MCP protocol. The project specification is in `obsidian-mcp-srs-v2.docx`.

## Development Commands

_(To be added once the project is initialized — expected stack is TypeScript with an MCP SDK)_

Typical commands for an MCP server project:

```bash
npm install          # Install dependencies
npm run build        # Compile TypeScript
npm run dev          # Watch mode
npm test             # Run tests
npm run lint         # Lint
```

## Architecture

_(To be filled in as the project is built)_

MCP servers expose **tools**, **resources**, and **prompts** to clients. Key architectural layers expected:

- **MCP transport layer** — stdio or HTTP/SSE transport (via `@modelcontextprotocol/sdk`)
- **Obsidian vault adapter** — reads/writes files in an Obsidian vault directory
- **Tool handlers** — implements MCP tools (search notes, read note, create note, etc.)
