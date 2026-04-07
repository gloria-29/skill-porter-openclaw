# Conversion Patterns

## Tool Conversions

### File Operations
```
OpenClaw:                    Nanobot:
read(path)              ->   read_file(path)
write(path, content)    ->   write_file(path, content)
edit(path, old, new)    ->   edit_file(path, old, new)
```

### Execution
```
OpenClaw:                    Nanobot:
exec(command)           ->   exec(command)  # Same
```

### Web
```
OpenClaw:                    Nanobot:
web_search(query)       ->   web_search(query)  # Same
web_fetch(url)          ->   web_fetch(url)     # Same
```

### Memory
```
OpenClaw:                    Nanobot:
memory_search(query)    ->   grep(query, path="memory/history.jsonl")
memory_get(path)        ->   read_file(path)
```

### Browser (Needs MCP)
```
OpenClaw:                    Nanobot:
browser(action, ...)    ->   MCP: Playwright

# Add to config.json:
{
  "tools": {
    "mcpServers": {
      "playwright": {
        "command": "npx",
        "args": ["-y", "@executeautomation/playwright-mcp-server"]
      }
    }
  }
}
```

### Messaging (Channel-specific)
```
OpenClaw:                    Nanobot:
message(action, ...)    ->   Use channel config

# Telegram:
{
  "channels": {
    "telegram": {
      "enabled": true,
      "token": "...",
      "allowFrom": ["..."]
    }
  }
}
```

## Path Conversions

```
OpenClaw:                              Nanobot:
~/.openclaw/                      ->   ~/.nanobot/
~/.openclaw/openclaw.json         ->   ~/.nanobot/config.json
{workspace_root_dir}              ->   {workspace}
{bundled_skill_dir}               ->   nanobot/skills/
MEMORY.md                         ->   memory/MEMORY.md
memory/YYYY-MM-DD.md              ->   memory/history.jsonl
```

## Command Conversions

```
OpenClaw:                              Nanobot:
openclaw gateway start            ->   nanobot gateway
openclaw gateway stop             ->   Ctrl+C / systemd
openclaw gateway restart          ->   nanobot gateway
/status                           ->   /status  # Same
/model <name>                     ->   Set in config.json
```

## Skill Structure

Both use the same structure:
```
skill-name/
├── SKILL.md          # Required
├── scripts/          # Optional
├── references/       # Optional
└── assets/           # Optional
```

## Frontmatter

Both use YAML frontmatter:
```yaml
---
name: skill-name
description: When to use this skill
---
```

## Common Conversion Issues

### Issue: Tool has no equivalent
**Solution**: Use MCP server or remove functionality

### Issue: Path references OpenClaw config
**Solution**: Replace with Nanobot config path

### Issue: Edits Dream-managed files
**Solution**: Remove edit instructions, add note about Dream

### Issue: Uses OpenClaw plugins
**Solution**: Convert to MCP server config

### Issue: Uses message tool
**Solution**: Document channel-specific config needed
