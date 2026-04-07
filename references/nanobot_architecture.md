# Nanobot Architecture Reference

## Overview

Nanobot is an ultra-lightweight Python AI agent inspired by OpenClaw. Key differences:

- **Language**: Python (not Node.js)
- **Config**: `~/.nanobot/config.json`
- **Workspace**: Configurable via `agents.defaults.workspace`
- **Memory**: Dream-managed system with JSONL history

## Directory Structure

```
~/.nanobot/
├── config.json          # Main configuration
├── workspace/           # Default workspace
│   ├── SOUL.md          # Bot personality (Dream-managed)
│   ├── USER.md          # User profile (Dream-managed)
│   ├── memory/
│   │   ├── MEMORY.md    # Long-term facts (Dream-managed)
│   │   └── history.jsonl # Append-only history
│   └── skills/          # User skills
├── cron/                # Scheduled tasks
└── media/               # Runtime media
```

## Built-in Tools

### File Operations
- `read_file(path)` - Read file contents
- `write_file(path, content)` - Write file
- `edit_file(path, old_text, new_text)` - Edit file
- `list_directory(path)` - List directory contents

### Execution
- `exec(command, ...)` - Execute shell commands
- `grep(pattern, path, ...)` - Search files (use for history.jsonl)

### Web
- `web_search(query, ...)` - Search the web
- `web_fetch(url, ...)` - Fetch web content

### MCP Tools
Any MCP server tools configured in `tools.mcpServers`.

## Memory System

### Dream-Managed Files
These files are automatically managed by Nanobot's Dream system:
- `SOUL.md` - Bot personality
- `USER.md` - User profile
- `memory/MEMORY.md` - Long-term facts

**Do NOT include instructions to edit these files.**

### History Search
`memory/history.jsonl` is JSONL format with fields:
- `cursor` - Unique identifier
- `timestamp` - ISO timestamp
- `content` - Message content

Use `grep` tool to search:
```
grep(pattern="keyword", path="memory/history.jsonl", case_insensitive=true)
```

## MCP Configuration

Add MCP servers to `~/.nanobot/config.json`:

```json
{
  "tools": {
    "mcpServers": {
      "filesystem": {
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path"],
        "enabledTools": ["read_file", "write_file"]
      },
      "remote-server": {
        "url": "https://example.com/mcp/",
        "headers": {
          "Authorization": "Bearer token"
        }
      }
    }
  }
}
```

## Channel Configuration

Nanobot uses channel-specific config instead of a unified message tool:

```json
{
  "channels": {
    "telegram": {
      "enabled": true,
      "token": "BOT_TOKEN",
      "allowFrom": ["USER_ID"]
    },
    "discord": {
      "enabled": true,
      "token": "BOT_TOKEN",
      "allowFrom": ["USER_ID"]
    }
  }
}
```

## Provider Configuration

```json
{
  "providers": {
    "openrouter": {
      "apiKey": "sk-or-..."
    }
  },
  "agents": {
    "defaults": {
      "model": "anthropic/claude-sonnet-4",
      "provider": "openrouter"
    }
  }
}
```

## CLI Commands

| Command | Description |
|---------|-------------|
| `nanobot agent` | Start CLI agent |
| `nanobot gateway` | Start gateway (channels) |
| `nanobot onboard` | Initialize config |
| `nanobot --version` | Show version |

## In-Chat Commands

| Command | Description |
|---------|-------------|
| `/status` | Show status |
| `/dream-log` | View Dream activity |

## Differences from OpenClaw

| Feature | OpenClaw | Nanobot |
|---------|----------|---------|
| Language | Node.js | Python |
| Config | `~/.openclaw/openclaw.json` | `~/.nanobot/config.json` |
| Message tool | Unified `message` | Channel-specific |
| Browser tool | Built-in `browser` | MCP Playwright |
| Canvas tool | Built-in `canvas` | No equivalent |
| Nodes tool | Built-in `nodes` | No equivalent |
| Memory files | `memory/YYYY-MM-DD.md` | `memory/history.jsonl` |
| Plugin system | OpenClaw plugins | MCP servers |
