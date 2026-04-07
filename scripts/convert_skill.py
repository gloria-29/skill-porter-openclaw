#!/usr/bin/env python3
"""
Skill Porter - Convert skills to Nanobot format.

Usage:
    python convert_skill.py <source_path> [--output <output_path>] [--source-type <type>] [--dry-run] [--verbose]
"""

import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Tool name mappings: OpenClaw -> Nanobot
TOOL_MAPPINGS = {
    'read': 'read_file',
    'write': 'write_file',
    'edit': 'edit_file',
    'browser': None,  # Needs MCP
    'canvas': None,   # No equivalent
    'nodes': None,    # No equivalent
    'message': None,  # Channel-specific
    'tts': None,      # No equivalent
    'gateway': None,  # Command, not tool
    'cron': 'cron',   # Same concept
    'exec': 'exec',   # Same
    'web_search': 'web_search',  # Same
    'web_fetch': 'web_fetch',    # Same
    'memory_search': 'grep',     # Use grep on history.jsonl
    'memory_get': 'read_file',   # Read specific memory file
}

# Path mappings: OpenClaw -> Nanobot
PATH_MAPPINGS = {
    '~/.openclaw/': '~/.nanobot/',
    '~/.openclaw/openclaw.json': '~/.nanobot/config.json',
    '{workspace_root_dir}': '{workspace}',
    '{bundled_skill_dir}': 'nanobot/skills/',
    '{openclaw_builtin_skill_dir}': 'nanobot/skills/',
    '{openclaw_skill_dir}': '~/.nanobot/workspace/skills/',
    '{managed_skill_dir}': '~/.nanobot/skills/',
    'MEMORY.md': 'memory/MEMORY.md',
}

# Command mappings: OpenClaw -> Nanobot
COMMAND_MAPPINGS = {
    'openclaw gateway start': 'nanobot gateway',
    'openclaw gateway stop': '# Stop with Ctrl+C or systemd',
    'openclaw gateway restart': 'nanobot gateway',
    'openclaw gateway status': 'nanobot --version',
    '/status': '/status',
    '/model': '# Set model in ~/.nanobot/config.json',
}

# MCP requirements for missing tools
MCP_REQUIREMENTS = {
    'browser': {
        'name': 'playwright',
        'command': 'npx',
        'args': ['-y', '@executeautomation/playwright-mcp-server'],
        'description': 'Browser automation via Playwright MCP'
    },
    'canvas': {
        'name': 'canvas-mcp',
        'note': 'No direct equivalent - may need custom MCP server'
    },
    'nodes': {
        'name': 'device-mcp',
        'note': 'No direct equivalent - device integration varies'
    },
    'message': {
        'note': 'Use channel-specific config (Telegram, Discord, etc.)'
    },
}


class SkillConverter:
    def __init__(self, verbose: bool = False, dry_run: bool = False):
        self.verbose = verbose
        self.dry_run = dry_run
        self.changes: List[str] = []
        self.mcp_needed: Dict[str, dict] = {}
        self.warnings: List[str] = []
    
    def log(self, msg: str):
        if self.verbose:
            print(f"  {msg}")
    
    def convert(self, source_path: Path, output_path: Optional[Path] = None, 
                source_type: Optional[str] = None) -> Path:
        """Convert a skill to Nanobot format."""
        source_path = Path(source_path).resolve()
        
        if not source_path.exists():
            raise FileNotFoundError(f"Source not found: {source_path}")
        
        # Determine source type
        if not source_type:
            source_type = self._detect_source_type(source_path)
        
        self.log(f"Source type: {source_type}")
        
        # Set output path
        if not output_path:
            output_path = source_path.parent / f"{source_path.name}-nanobot"
        output_path = Path(output_path).resolve()
        
        self.log(f"Output: {output_path}")
        
        # Reset state
        self.changes = []
        self.mcp_needed = {}
        self.warnings = []
        
        # Read source SKILL.md
        skill_md_path = source_path / "SKILL.md"
        if not skill_md_path.exists():
            raise FileNotFoundError(f"SKILL.md not found in {source_path}")
        
        with open(skill_md_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Parse frontmatter
        frontmatter, body = self._parse_frontmatter(content)
        
        # Convert body
        converted_body = self._convert_body(body)
        
        # Build output
        output_content = self._build_output(frontmatter, converted_body)
        
        # Create output directory
        if not self.dry_run:
            output_path.mkdir(parents=True, exist_ok=True)
            
            # Write SKILL.md
            with open(output_path / "SKILL.md", 'w', encoding='utf-8') as f:
                f.write(output_content)
            
            # Write migration notes
            self._write_migration_notes(output_path)
            
            # Write MCP requirements if any
            if self.mcp_needed:
                self._write_mcp_requirements(output_path)
            
            # Copy any scripts/references/assets
            self._copy_resources(source_path, output_path)
        
        return output_path
    
    def _detect_source_type(self, path: Path) -> str:
        """Detect source skill type."""
        # Check for ClawHub markers
        skill_md = path / "SKILL.md"
        if skill_md.exists():
            content = skill_md.read_text(encoding='utf-8').lower()
            if 'clawhub' in content or 'openclaw' in content:
                return 'clawhub'
            if 'claude' in content:
                return 'claude'
            if 'gemini' in content:
                return 'gemini'
            if 'codex' in content:
                return 'codex'
        return 'clawhub'  # Default
    
    def _parse_frontmatter(self, content: str) -> Tuple[dict, str]:
        """Parse YAML frontmatter from SKILL.md."""
        if not content.startswith('---'):
            return {}, content
        
        parts = content.split('---', 2)
        if len(parts) < 3:
            return {}, content
        
        frontmatter_text = parts[1].strip()
        body = parts[2].strip()
        
        # Simple YAML parsing (name, description)
        frontmatter = {}
        for line in frontmatter_text.split('\n'):
            if ':' in line:
                key, value = line.split(':', 1)
                frontmatter[key.strip()] = value.strip().strip('"\'')
        
        return frontmatter, body
    
    def _convert_body(self, body: str) -> str:
        """Convert skill body content."""
        result = body
        
        # Convert tool references
        for old_tool, new_tool in TOOL_MAPPINGS.items():
            if new_tool is None:
                # Tool needs MCP
                if re.search(rf'\b{old_tool}\b', result):
                    self.mcp_needed[old_tool] = MCP_REQUIREMENTS.get(old_tool, {})
                    self.warnings.append(f"Tool '{old_tool}' has no Nanobot equivalent - needs MCP")
            elif new_tool != old_tool:
                pattern = rf'\b{old_tool}\b'
                if re.search(pattern, result):
                    result = re.sub(pattern, new_tool, result)
                    self.changes.append(f"Tool: {old_tool} -> {new_tool}")
        
        # Convert path references
        for old_path, new_path in PATH_MAPPINGS.items():
            if old_path in result:
                result = result.replace(old_path, new_path)
                self.changes.append(f"Path: {old_path} -> {new_path}")
        
        # Convert command references
        for old_cmd, new_cmd in COMMAND_MAPPINGS.items():
            if old_cmd in result:
                result = result.replace(old_cmd, new_cmd)
                self.changes.append(f"Command: {old_cmd} -> {new_cmd}")
        
        # Convert memory file references
        if 'memory/YYYY-MM-DD.md' in result:
            result = result.replace('memory/YYYY-MM-DD.md', 'memory/history.jsonl')
            self.changes.append("Memory: daily files -> history.jsonl")
        
        # Add note about Dream-managed files
        dream_files = ['SOUL.md', 'USER.md', 'MEMORY.md']
        for f in dream_files:
            if f in result and 'Dream' not in result:
                self.warnings.append(f"{f} is Dream-managed in Nanobot - do not edit directly")
        
        return result
    
    def _build_output(self, frontmatter: dict, body: str) -> str:
        """Build output SKILL.md content."""
        lines = ['---']
        
        # Preserve name and description
        if 'name' in frontmatter:
            lines.append(f"name: {frontmatter['name']}")
        else:
            lines.append("name: converted-skill")
        
        if 'description' in frontmatter:
            desc = frontmatter['description']
            # Add Nanobot compatibility note
            if 'nanobot' not in desc.lower():
                desc = desc.rstrip('.') + '. Compatible with Nanobot.'
            lines.append(f"description: {desc}")
        else:
            lines.append("description: Skill converted for Nanobot.")
        
        lines.append('---')
        lines.append('')
        lines.append(body)
        
        # Add Nanobot-specific notes if needed
        if self.warnings:
            lines.append('')
            lines.append('## Nanobot Compatibility Notes')
            lines.append('')
            for warning in self.warnings:
                lines.append(f"- {warning}")
        
        return '\n'.join(lines)
    
    def _write_migration_notes(self, output_path: Path):
        """Write MIGRATION.md with migration details."""
        lines = [
            "# Migration Notes",
            "",
            "## Changes Made",
            "",
        ]
        
        if self.changes:
            for change in self.changes:
                lines.append(f"- {change}")
        else:
            lines.append("- No automatic changes needed")
        
        lines.append("")
        lines.append("## Warnings")
        lines.append("")
        
        if self.warnings:
            for warning in self.warnings:
                lines.append(f"- {warning}")
        else:
            lines.append("- None")
        
        lines.append("")
        lines.append("## Manual Setup Required")
        lines.append("")
        
        if self.mcp_needed:
            lines.append("### MCP Servers")
            lines.append("")
            lines.append("Add these to `~/.nanobot/config.json`:")
            lines.append("")
            lines.append("```json")
            lines.append("{")
            lines.append('  "tools": {')
            lines.append('    "mcpServers": {')
            
            mcp_lines = []
            for tool, req in self.mcp_needed.items():
                if 'command' in req:
                    mcp_lines.append(f'      "{req["name"]}": {{')
                    mcp_lines.append(f'        "command": "{req["command"]}",')
                    mcp_lines.append(f'        "args": {json.dumps(req["args"])}')
                    mcp_lines.append('      }')
            
            lines.extend(mcp_lines)
            lines.append('    }')
            lines.append('  }')
            lines.append('}')
            lines.append("```")
        else:
            lines.append("- None")
        
        with open(output_path / "MIGRATION.md", 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
    
    def _write_mcp_requirements(self, output_path: Path):
        """Write MCP requirements JSON."""
        mcp_config = {
            "mcpServers": {}
        }
        
        for tool, req in self.mcp_needed.items():
            if 'command' in req:
                mcp_config["mcpServers"][req['name']] = {
                    "command": req['command'],
                    "args": req['args']
                }
        
        with open(output_path / "mcp_requirements.json", 'w', encoding='utf-8') as f:
            json.dump(mcp_config, f, indent=2)
    
    def _copy_resources(self, source: Path, output: Path):
        """Copy scripts, references, assets directories."""
        for dirname in ['scripts', 'references', 'assets']:
            src_dir = source / dirname
            if src_dir.exists() and src_dir.is_dir():
                dst_dir = output / dirname
                if not dst_dir.exists():
                    shutil.copytree(src_dir, dst_dir)
                    self.changes.append(f"Copied: {dirname}/")


def main():
    parser = argparse.ArgumentParser(description='Convert skills to Nanobot format')
    parser.add_argument('source', help='Source skill directory')
    parser.add_argument('--output', '-o', help='Output directory')
    parser.add_argument('--source-type', '-t', choices=['clawhub', 'claude', 'gemini', 'codex'],
                        help='Source type (auto-detected if omitted)')
    parser.add_argument('--dry-run', '-n', action='store_true', help='Show changes without writing')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    
    args = parser.parse_args()
    
    converter = SkillConverter(verbose=args.verbose, dry_run=args.dry_run)
    
    try:
        output_path = converter.convert(
            Path(args.source),
            Path(args.output) if args.output else None,
            args.source_type
        )
        
        print(f"\nConversion complete!")
        print(f"Output: {output_path}")
        
        if converter.changes:
            print(f"\nChanges ({len(converter.changes)}):")
            for change in converter.changes:
                print(f"  - {change}")
        
        if converter.warnings:
            print(f"\nWarnings ({len(converter.warnings)}):")
            for warning in converter.warnings:
                print(f"  ! {warning}")
        
        if converter.mcp_needed:
            print(f"\nMCP servers needed: {list(converter.mcp_needed.keys())}")
        
        if args.dry_run:
            print("\n(Dry run - no files written)")
    
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
