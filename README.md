# Skill Porter (OpenClaw Version)

Convert skills from ClawHub, Claude, Gemini, Codex formats to Nanobot-native format.

This is the **OpenClaw version** - designed to run in OpenClaw environment.

## Supported Sources

| Source | Priority | Status |
|--------|----------|--------|
| **ClawHub** | Primary | Full support |
| Claude Skills | Secondary | Full support |
| Gemini Skills | Secondary | Full support |
| Codex Skills | Secondary | Full support |

## Installation

1. Download or clone this repository
2. Copy the contents to your OpenClaw skills directory:
   ```bash
   cp -r skill-porter-openclaw/* ~/.openclaw/workspace/skills/skill-porter/
   ```
3. Restart OpenClaw

## Usage

### Convert a single skill
```
Convert the weather-advisor skill to Nanobot format.
```

### Batch convert
```
Convert all skills in ~/my-skills/ to Nanobot format.
```

### Check compatibility
```
Check if the email-skill is compatible with Nanobot.
```

### Command line
```bash
# Convert single skill
python scripts/convert_skill.py <source_path> [--output <output_path>]

# Batch convert
python scripts/batch_convert.py <input_dir> --output <output_dir>

# Validate compatibility
python scripts/validate_nanobot.py <skill_path>
```

## Structure

```
skill-porter-openclaw/
├── SKILL.md                              # Main skill file
├── scripts/
│   ├── convert_skill.py                  # Single skill conversion
│   ├── batch_convert.py                  # Batch conversion
│   └── validate_nanobot.py               # Compatibility validation
└── references/
    ├── nanobot_architecture.md           # Nanobot architecture reference
    └── conversion_patterns.md            # Conversion patterns reference
```

## What Gets Converted

- **Tool names**: `read` → `read_file`, `write` → `write_file`, etc.
- **Paths**: `~/.openclaw/` → `~/.nanobot/`, etc.
- **Commands**: `openclaw gateway` → `nanobot gateway`, etc.
- **Memory files**: Daily memory files → `history.jsonl`

## Limitations

These features have no Nanobot equivalent and require MCP:
- `browser` tool → Use MCP Playwright
- `canvas` tool → No equivalent
- `nodes` tool → No equivalent

## Related

- [skill-porter (Nanobot version)](https://github.com/gloria-29/skill-porter) - Native Nanobot version

## License

MIT
