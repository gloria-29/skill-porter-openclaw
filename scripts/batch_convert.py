#!/usr/bin/env python3
"""
Batch convert multiple skills to Nanobot format.

Usage:
    python batch_convert.py <input_dir> --output <output_dir> [--dry-run] [--verbose]
"""

import argparse
import sys
from pathlib import Path
from convert_skill import SkillConverter


def main():
    parser = argparse.ArgumentParser(description='Batch convert skills to Nanobot format')
    parser.add_argument('input_dir', help='Input directory containing skills')
    parser.add_argument('--output', '-o', required=True, help='Output directory')
    parser.add_argument('--dry-run', '-n', action='store_true', help='Show changes without writing')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    
    args = parser.parse_args()
    
    input_dir = Path(args.input_dir).resolve()
    output_dir = Path(args.output).resolve()
    
    if not input_dir.exists():
        print(f"Error: Input directory not found: {input_dir}", file=sys.stderr)
        sys.exit(1)
    
    # Find all skill directories (containing SKILL.md)
    skill_dirs = []
    for item in input_dir.iterdir():
        if item.is_dir() and (item / "SKILL.md").exists():
            skill_dirs.append(item)
    
    if not skill_dirs:
        print(f"No skills found in {input_dir}", file=sys.stderr)
        sys.exit(1)
    
    print(f"Found {len(skill_dirs)} skills to convert")
    
    converter = SkillConverter(verbose=args.verbose, dry_run=args.dry_run)
    
    results = {
        'success': [],
        'failed': []
    }
    
    for skill_dir in skill_dirs:
        skill_name = skill_dir.name
        print(f"\nConverting: {skill_name}")
        
        try:
            output_path = converter.convert(
                skill_dir,
                output_dir / skill_name
            )
            results['success'].append(skill_name)
            print(f"  -> {output_path}")
        except Exception as e:
            results['failed'].append((skill_name, str(e)))
            print(f"  Error: {e}")
    
    print(f"\n{'='*50}")
    print(f"Summary:")
    print(f"  Success: {len(results['success'])}")
    print(f"  Failed: {len(results['failed'])}")
    
    if results['failed']:
        print("\nFailed skills:")
        for name, error in results['failed']:
            print(f"  - {name}: {error}")
    
    if args.dry_run:
        print("\n(Dry run - no files written)")


if __name__ == '__main__':
    main()
