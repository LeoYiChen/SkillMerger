#!/usr/bin/env python3
"""
Diff Visualization Tool for Skill Merger.

This script generates visual diffs between original skills and merged skill,
showing added, removed, and modified functions.

Usage:
    python visualize_diff.py --skill-a <path> --skill-b <path> --skill-ab <path> --output <path>
"""

import json
import difflib
from pathlib import Path
from typing import Dict, List, Any, Tuple
from dataclasses import dataclass
from enum import Enum


class DiffType(Enum):
    """Type of diff."""
    ADDED = "added"
    REMOVED = "removed"
    MODIFIED = "modified"
    CONFLICT = "conflict"


@dataclass
class DiffEntry:
    """A single diff entry."""
    diff_type: DiffType
    function_id: str
    description: str
    old_value: Any = None
    new_value: Any = None
    line_diff: List[str] = None


class SkillDiffVisualizer:
    """Generate and visualize diffs between skills."""
    
    def __init__(self, skill_a_path: Path, skill_b_path: Path, skill_ab_path: Path):
        self.skill_a_path = skill_a_path
        self.skill_b_path = skill_b_path
        self.skill_ab_path = skill_ab_path
        
        self.skill_a = self._load_skill(skill_a_path)
        self.skill_b = self._load_skill(skill_b_path)
        self.skill_ab = self._load_skill(skill_ab_path)
        
        self.diff_entries: List[DiffEntry] = []
    
    def _load_skill(self, path: Path) -> Dict[str, Any]:
        """Load skill from JSON or SKILL.md."""
        if path.suffix == '.json':
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            # Parse from SKILL.md (simplified)
            return {'name': path.name, 'steps': []}
    
    def generate_diff(self) -> List[DiffEntry]:
        """
        Generate diff between original skills and merged skill.
        
        Returns:
            List of DiffEntry objects
        """
        print("\n[Diff Visualization] Generating diff...")
        print("=" * 60)
        
        # Collect all function IDs
        functions_a = self._extract_functions(self.skill_a)
        functions_b = self._extract_functions(self.skill_b)
        functions_ab = self._extract_functions(self.skill_ab)
        
        # Find added functions (in AB but not in A or B)
        for func_id, func_data in functions_ab.items():
            in_a = func_id in functions_a
            in_b = func_id in functions_b
            
            if not in_a and not in_b:
                # This is a new function in AB
                # Check if it was merged from A or B
                source = self._detect_source(func_data)
                
                self.diff_entries.append(DiffEntry(
                    diff_type=DiffType.ADDED,
                    function_id=func_id,
                    description=f"Added from Skill {source}: {func_data.get('description', '')}"
                ))
        
        # Find removed functions (in A or B but not in AB)
        for func_id, func_data in functions_a.items():
            if func_id not in functions_ab:
                self.diff_entries.append(DiffEntry(
                    diff_type=DiffType.REMOVED,
                    function_id=func_id,
                    description=f"Removed from Skill A: {func_data.get('description', '')}"
                ))
        
        for func_id, func_data in functions_b.items():
            if func_id not in functions_ab:
                self.diff_entries.append(DiffEntry(
                    diff_type=DiffType.REMOVED,
                    function_id=func_id,
                    description=f"Removed from Skill B: {func_data.get('description', '')}"
                ))
        
        # Find modified functions
        for func_id, func_data_ab in functions_ab.items():
            func_data_a = functions_a.get(func_id)
            func_data_b = functions_b.get(func_id)
            
            if func_data_a and func_data_a != func_data_ab:
                # Modified from A
                self.diff_entries.append(DiffEntry(
                    diff_type=DiffType.MODIFIED,
                    function_id=func_id,
                    description=f"Modified from Skill A: {func_id}",
                    old_value=func_data_a,
                    new_value=func_data_ab,
                    line_diff=self._generate_line_diff(func_data_a, func_data_ab)
                ))
            
            if func_data_b and func_data_b != func_data_ab:
                # Modified from B
                self.diff_entries.append(DiffEntry(
                    diff_type=DiffType.MODIFIED,
                    function_id=func_id,
                    description=f"Modified from Skill B: {func_id}",
                    old_value=func_data_b,
                    new_value=func_data_ab,
                    line_diff=self._generate_line_diff(func_data_b, func_data_ab)
                ))
        
        print(f"  [✓] Generated {len(self.diff_entries)} diff entries")
        print("=" * 60)
        
        return self.diff_entries
    
    def _extract_functions(self, skill: Dict[str, Any]) -> Dict[str, Any]:
        """Extract functions from skill dictionary."""
        functions = {}
        
        for step in skill.get('steps', []):
            for func in step.get('functions', []):
                func_id = func.get('f_number', '')
                if func_id:
                    functions[func_id] = func
        
        return functions
    
    def _detect_source(self, func_data: Dict[str, Any]) -> str:
        """Detect source skill from function description."""
        description = func_data.get('description', '')
        
        if 'Skill A' in description or '*A' in description:
            return 'A'
        elif 'Skill B' in description or '*B' in description:
            return 'B'
        else:
            return 'A+B'
    
    def _generate_line_diff(self, old_data: Dict, new_data: Dict) -> List[str]:
        """Generate line-by-line diff between two function definitions."""
        old_lines = json.dumps(old_data, indent=2).splitlines()
        new_lines = json.dumps(new_data, indent=2).splitlines()
        
        diff = list(difflib.unified_diff(
            old_lines,
            new_lines,
            fromfile='Original',
            tofile='Merged',
            lineterm=''
        ))
        
        return diff
    
    def render_diff_text(self) -> str:
        """Render diff as text format."""
        output = []
        output.append("=" * 80)
        output.append("DIFF VISUALIZATION: Skill A + Skill B → Skill AB")
        output.append("=" * 80)
        output.append("")
        
        # Summary
        added = [e for e in self.diff_entries if e.diff_type == DiffType.ADDED]
        removed = [e for e in self.diff_entries if e.diff_type == DiffType.REMOVED]
        modified = [e for e in self.diff_entries if e.diff_type == DiffType.MODIFIED]
        
        output.append("SUMMARY:")
        output.append(f"  Added:   {len(added)} function(s)")
        output.append(f"  Removed: {len(removed)} function(s)")
        output.append(f"  Modified: {len(modified)} function(s)")
        output.append("")
        
        # Added functions
        if added:
            output.append("-" * 80)
            output.append("ADDED FUNCTIONS:")
            output.append("-" * 80)
            for entry in added:
                output.append(f"  + {entry.function_id}: {entry.description}")
            output.append("")
        
        # Removed functions
        if removed:
            output.append("-" * 80)
            output.append("REMOVED FUNCTIONS:")
            output.append("-" * 80)
            for entry in removed:
                output.append(f"  - {entry.function_id}: {entry.description}")
            output.append("")
        
        # Modified functions
        if modified:
            output.append("-" * 80)
            output.append("MODIFIED FUNCTIONS:")
            output.append("-" * 80)
            for entry in modified:
                output.append(f"  ~ {entry.function_id}: {entry.description}")
                output.append("")
                output.append("  Line Diff:")
                if entry.line_diff:
                    for line in entry.line_diff[:20]:  # Limit output
                        output.append(f"    {line}")
                    if len(entry.line_diff) > 20:
                        output.append(f"    ... ({len(entry.line_diff) - 20} more lines)")
                output.append("")
        
        output.append("=" * 80)
        
        return '\n'.join(output)
    
    def render_diff_html(self) -> str:
        """Render diff as HTML format with syntax highlighting."""
        html = """
<!DOCTYPE html>
<html>
<head>
    <title>Skill Diff Visualization</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 20px;
            background: #f5f5f5;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            border-bottom: 2px solid #4CAF50;
            padding-bottom: 10px;
        }
        .summary {
            background: #e3f2fd;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
        }
        .diff-section {
            margin: 20px 0;
        }
        .diff-section h2 {
            color: #555;
        }
        .diff-entry {
            margin: 10px 0;
            padding: 10px;
            border-left: 4px solid #ccc;
            background: #fafafa;
        }
        .diff-entry.added {
            border-left-color: #4CAF50;
            background: #e8f5e9;
        }
        .diff-entry.removed {
            border-left-color: #f44336;
            background: #ffebee;
        }
        .diff-entry.modified {
            border-left-color: #ff9800;
            background: #fff3e0;
        }
        .function-id {
            font-weight: bold;
            font-family: 'Courier New', monospace;
        }
        .line-diff {
            background: #263238;
            color: #eeffff;
            padding: 10px;
            border-radius: 3px;
            overflow-x: auto;
            font-family: 'Courier New', monospace;
            font-size: 12px;
        }
        .line-diff .added {
            color: #a5d6a7;
        }
        .line-diff .removed {
            color: #ef9a9a;
        }
        .line-diff .context {
            color: #b0bec5;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔄 Skill Diff Visualization</h1>
        <p><strong>Skill A:</strong> {skill_a_name}</p>
        <p><strong>Skill B:</strong> {skill_b_name}</p>
        <p><strong>Skill AB:</strong> {skill_ab_name}</p>
        
        <div class="summary">
            <h2>Summary</h2>
            <p><strong>Added:</strong> {added_count} function(s)</p>
            <p><strong>Removed:</strong> {removed_count} function(s)</p>
            <p><strong>Modified:</strong> {modified_count} function(s)</p>
        </div>
""".format(
            skill_a_name=self.skill_a.get('name', 'Unknown'),
            skill_b_name=self.skill_b.get('name', 'Unknown'),
            skill_ab_name=self.skill_ab.get('name', 'Unknown'),
            added_count=len([e for e in self.diff_entries if e.diff_type == DiffType.ADDED]),
            removed_count=len([e for e in self.diff_entries if e.diff_type == DiffType.REMOVED]),
            modified_count=len([e for e in self.diff_entries if e.diff_type == DiffType.MODIFIED])
        )
        
        # Added functions
        added = [e for e in self.diff_entries if e.diff_type == DiffType.ADDED]
        if added:
            html += """
        <div class="diff-section">
            <h2>✅ Added Functions</h2>
"""
            for entry in added:
                html += f"""
            <div class="diff-entry added">
                <span class="function-id">+ {entry.function_id}</span>
                <p>{entry.description}</p>
            </div>
"""
            html += "        </div>\n"
        
        # Removed functions
        removed = [e for e in self.diff_entries if e.diff_type == DiffType.REMOVED]
        if removed:
            html += """
        <div class="diff-section">
            <h2>❌ Removed Functions</h2>
"""
            for entry in removed:
                html += f"""
            <div class="diff-entry removed">
                <span class="function-id">- {entry.function_id}</span>
                <p>{entry.description}</p>
            </div>
"""
            html += "        </div>\n"
        
        # Modified functions
        modified = [e for e in self.diff_entries if e.diff_type == DiffType.MODIFIED]
        if modified:
            html += """
        <div class="diff-section">
            <h2>⚠️ Modified Functions</h2>
"""
            for entry in modified:
                html += f"""
            <div class="diff-entry modified">
                <span class="function-id">~ {entry.function_id}</span>
                <p>{entry.description}</p>
"""
                if entry.line_diff:
                    html += """
                <div class="line-diff">
"""
                    for line in entry.line_diff[:30]:
                        if line.startswith('+'):
                            html += f'<div class="added">{line}</div>\n'
                        elif line.startswith('-'):
                            html += f'<div class="removed">{line}</div>\n'
                        else:
                            html += f'<div class="context">{line}</div>\n'
                    html += """
                </div>
"""
                html += """
            </div>
"""
            html += "        </div>\n"
        
        html += """
    </div>
</body>
</html>
"""
        
        return html
    
    def save_diff(self, output_path: Path, format: str = 'text'):
        """
        Save diff to file.
        
        Args:
            output_path: Output file path
            format: 'text' or 'html'
        """
        if format == 'html':
            content = self.render_diff_html()
            if not output_path.suffix:
                output_path = output_path.with_suffix('.html')
        else:
            content = self.render_diff_text()
            if not output_path.suffix:
                output_path = output_path.with_suffix('.txt')
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"\n  [✓] Saved diff to {output_path}")
    
    def print_diff(self):
        """Print diff to console."""
        print(self.render_diff_text())


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Visualize diff between skills.')
    parser.add_argument('--skill-a', required=True, help='Path to Skill A JSON')
    parser.add_argument('--skill-b', required=True, help='Path to Skill B JSON')
    parser.add_argument('--skill-ab', required=True, help='Path to Skill AB JSON')
    parser.add_argument('--output', default='diff_output', help='Output file path')
    parser.add_argument('--format', choices=['text', 'html'], default='text', help='Output format')
    
    args = parser.parse_args()
    
    # Generate diff
    visualizer = SkillDiffVisualizer(
        Path(args.skill_a),
        Path(args.skill_b),
        Path(args.skill_ab)
    )
    
    visualizer.generate_diff()
    
    # Print to console
    visualizer.print_diff()
    
    # Save to file
    visualizer.save_diff(Path(args.output), format=args.format)
    
    print("\n[Complete] Diff visualization generated!")


if __name__ == '__main__':
    main()
