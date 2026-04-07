#!/usr/bin/env python3
"""
Validate a skill for Nanobot compatibility.

Usage:
    python validate_nanobot.py <skill_path>
"""

import argparse
import re
import sys
from pathlib import Path
from typing import List, Tuple


# OpenClaw-specific patterns that may cause issues
OPENCLAW_PATTERNS = [
    (r'\bopenclaw\b', 'OpenClaw name reference'),
    (r'~/.openclaw/', 'OpenClaw config path'),
    (r'\{bundled_skill_dir\}', 'OpenClaw bundled skill path'),
    (r'\{openclaw_', 'OpenClaw path variable'),
    (r'\b(browser|canvas|nodes|tts)\b', 'OpenClaw-specific tool'),
    (r'openclaw gateway', 'OpenClaw command'),
    (r'sessions_spawn', 'OpenClaw subagent'),
    (r'sessions_send', 'OpenClaw messaging'),
]

# Nanobot-incompatible features
INCOMPATIBLE_FEATURES = [
    (r'browser\s*\(', 'Browser tool - needs MCP Playwright'),
    (r'canvas\s*\(', 'Canvas tool - no Nanobot equivalent'),
    (r'nodes\s*\(', 'Nodes tool - no Nanobot equivalent'),
    (r'message\s*\(', 'Message tool - use channel-specific config'),
]

# Nanobot memory patterns
NANOBOT_MEMORY = [
    (r'SOUL\.md', 'SOUL.md is Dream-managed'),
    (r'USER\.md', 'USER.md is Dream-managed'),
    (r'memory/MEMORY\.md', 'MEMORY.md is Dream-managed'),
    (r'memory/history\.jsonl', 'history.jsonl - use grep to search'),
]


def validate(skill_path: Path) -> Tuple[bool, List[str], List[str], List[str]]:
    """
    Validate a skill for Nanobot compatibility.
    
    Returns: (is_compatible, warnings, errors, suggestions)
    """
    skill_path = Path(skill_path).resolve()
    
    if not skill_path.exists():
        raise FileNotFoundError(f"Skill not found: {skill_path}")
    
    skill_md = skill_path / "SKILL.md"
    if not skill_md.exists():
        raise FileNotFoundError(f"SKILL.md not found in {skill_path}")
    
    content = skill_md.read_text(encoding='utf-8')
    
    warnings = []
    errors = []
    suggestions = []
    
    # Check for OpenClaw-specific patterns
    for pattern, desc in OPENCLAW_PATTERNS:
        matches = re.findall(pattern, content, re.IGNORECASE)
        if matches:
            warnings.append(f"Found {desc} ({len(matches)} occurrence(s))")
    
    # Check for incompatible features
    for pattern, desc in INCOMPATIBLE_FEATURES:
        if re.search(pattern, content):
            errors.append(f"Incompatible: {desc}")
    
    # Check for Dream-managed files
    for pattern, desc in NANOBOT_MEMORY:
        if re.search(pattern, content):
            if 'Dream' not in content and 'dream' not in content:
                warnings.append(f"{desc} - add note about Dream management")
    
    # Check frontmatter
    if not content.startswith('---'):
        errors.append("Missing YAML frontmatter")
    else:
        parts = content.split('---', 2)
        if len(parts) >= 2:
            fm = parts[1]
            if 'name:' not in fm:
                errors.append("Missing 'name' in frontmatter")
            if 'description:' not in fm:
                errors.append("Missing 'description' in frontmatter")
    
    # Generate suggestions
    if any('Browser' in e for e in errors):
        suggestions.append("Add MCP Playwright server for browser automation")
    if any('Canvas' in e for e in errors):
        suggestions.append("Canvas has no Nanobot equivalent - consider removing or using external tool")
    if any('Nodes' in e for e in errors):
        suggestions.append("Nodes has no Nanobot equivalent - device integration varies")
    if any('Message' in e for e in errors):
        suggestions.append("Use channel-specific config (Telegram, Discord, etc.) instead of message tool")
    
    # Check for scripts directory
    scripts_dir = skill_path / "scripts"
    if scripts_dir.exists():
        for script in scripts_dir.glob("*.py"):
            script_content = script.read_text(encoding='utf-8', errors='ignore')
            # Check for OpenClaw-specific imports/paths
            if 'openclaw' in script_content.lower():
                warnings.append(f"Script {script.name} may have OpenClaw-specific code")
    
    is_compatible = len(errors) == 0
    
    return is_compatible, warnings, errors, suggestions


def main():
    parser = argparse.ArgumentParser(description='Validate skill for Nanobot compatibility')
    parser.add_argument('skill_path', help='Path to skill directory')
    parser.add_argument('--json', action='store_true', help='Output as JSON')
    
    args = parser.parse_args()
    
    try:
        is_compatible, warnings, errors, suggestions = validate(Path(args.skill_path))
        
        if args.json:
            import json
            result = {
                'compatible': is_compatible,
                'warnings': warnings,
                'errors': errors,
                'suggestions': suggestions
            }
            print(json.dumps(result, indent=2))
        else:
            status = "COMPATIBLE" if is_compatible else "INCOMPATIBLE"
            print(f"\nStatus: {status}")
            
            if warnings:
                print(f"\nWarnings ({len(warnings)}):")
                for w in warnings:
                    print(f"  ! {w}")
            
            if errors:
                print(f"\nErrors ({len(errors)}):")
                for e in errors:
                    print(f"  X {e}")
            
            if suggestions:
                print(f"\nSuggestions:")
                for s in suggestions:
                    print(f"  > {s}")
            
            if is_compatible and not warnings:
                print("\nSkill is fully compatible with Nanobot!")
        
        sys.exit(0 if is_compatible else 1)
    
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(2)


if __name__ == '__main__':
    main()
