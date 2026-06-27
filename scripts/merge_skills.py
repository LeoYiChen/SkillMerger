#!/usr/bin/env python3
"""
Skill Merger Tool - Merge two skills into one following the drag-and-drop workflow.

This script implements Part I and Part II of the skill merger workflow:
- Part I: Merge main steps using drag-and-drop approach
- Part II: Merge sub-steps and perform code-level review/merge

Usage:
    python merge_skills.py --skill-a <path> --skill-b <path> --output <path> [--dry-run]
"""

import json
import re
import argparse
from pathlib import Path
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass, field


@dataclass
class Function:
    """Represents a function in a skill."""
    f_number: str
    name: str
    description: str
    code: str = ""
    sub_functions: List['Function'] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'f_number': self.f_number,
            'name': self.name,
            'description': self.description,
            'code': self.code,
            'sub_functions': [f.to_dict() for f in self.sub_functions]
        }


@dataclass
class Step:
    """Represents a step in a skill."""
    step_number: str
    functions: List[Function] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'step_number': self.step_number,
            'functions': [f.to_dict() for f in self.functions]
        }


@dataclass
class Skill:
    """Represents a complete skill."""
    name: str
    version: str
    steps: List[Step] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'version': self.version,
            'steps': [s.to_dict() for s in self.steps]
        }


class SkillParser:
    """Parse SKILL.md file and extract skill structure."""
    
    def __init__(self, skill_path: Path):
        self.skill_path = skill_path
        self.skill = None
    
    def parse(self) -> Skill:
        """Parse SKILL.md and return Skill object."""
        skill_md_path = self.skill_path / 'SKILL.md'
        
        if not skill_md_path.exists():
            raise FileNotFoundError(f"SKILL.md not found in {self.skill_path}")
        
        with open(skill_md_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Extract version from frontmatter
        version_match = re.search(r'version:\s*(.+)', content)
        version = version_match.group(1).strip() if version_match else 'unknown'
        
        # Extract function catalog
        functions = self._extract_functions(content)
        
        # Extract steps
        steps = self._extract_steps(content, functions)
        
        self.skill = Skill(
            name=self.skill_path.name,
            version=version,
            steps=steps
        )
        
        return self.skill
    
    def _extract_functions(self, content: str) -> Dict[str, Function]:
        """Extract functions from Function Number Catalog section."""
        functions = {}
        
        # Find Function Number Catalog table
        catalog_match = re.search(
            r'## Function Number Catalog.*?\n\|.*?\n\|[-|]+\n(.*?)(?=\n\n|\n##)',
            content,
            re.DOTALL
        )
        
        if not catalog_match:
            return functions
        
        catalog_text = catalog_match.group(1)
        
        # Parse table rows
        for line in catalog_text.strip().split('\n'):
            if not line.strip() or line.startswith('|---'):
                continue
            
            parts = [p.strip() for p in line.split('|')]
            if len(parts) >= 4:
                f_number = parts[1]
                step = parts[2]
                description = parts[3]
                
                functions[f_number] = Function(
                    f_number=f_number,
                    name=f_number,
                    description=description
                )
        
        return functions
    
    def _extract_steps(self, content: str, functions: Dict[str, Function]) -> List[Step]:
        """Extract steps from Complete Workflow section."""
        steps = []
        
        # Find workflow section
        workflow_match = re.search(
            r'## Complete Workflow.*?\n```\n(.*?)\n```',
            content,
            re.DOTALL
        )
        
        if not workflow_match:
            return steps
        
        workflow_text = workflow_match.group(1)
        
        # Parse steps
        current_step = None
        
        for line in workflow_text.strip().split('\n'):
            step_match = re.search(r'\[Step (\d+(?:\.\d+)?)\]', line)
            
            if step_match:
                step_num = step_match.group(1)
                
                if current_step:
                    steps.append(current_step)
                
                current_step = Step(step_number=step_num)
            
            # Extract function numbers from line
            if current_step:
                f_numbers = re.findall(r'F\d{4}', line)
                for f_num in f_numbers:
                    if f_num in functions:
                        current_step.functions.append(functions[f_num])
        
        if current_step:
            steps.append(current_step)
        
        return steps


class SkillMerger:
    """Merge two skills following the drag-and-drop workflow."""
    
    def __init__(self, skill_a: Skill, skill_b: Skill):
        self.skill_a = skill_a
        self.skill_b = skill_b
        self.skill_ab = Skill(
            name=f"{skill_a.name}_merged_{skill_b.name}",
            version="1.0.0.0"
        )
    
    def merge_main_steps(self, drag_drop_order: List[Tuple[str, str]]) -> Skill:
        """
        Merge main steps using drag-and-drop order.
        
        Args:
            drag_drop_order: List of (source_skill, step_id) tuples
                           e.g., [('A', 'F100*A'), ('B', 'F100*B'), ...]
        
        Returns:
            Merged Skill AB
        """
        print("\n[Part I] Merging main steps...")
        print("=" * 60)
        
        for i, (source, f_number) in enumerate(drag_drop_order):
            # Generate new F-number
            new_f_number = f"F{(i+1)*100}*AB"
            
            # Get original function
            original_func = self._get_function_by_number(source, f_number)
            
            if not original_func:
                print(f"  [Warning] Function {f_number} not found in Skill {source}")
                continue
            
            # Create merged function
            merged_func = Function(
                f_number=new_f_number,
                name=original_func.name,
                description=f"From Skill {source} {f_number}: {original_func.description}"
            )
            
            # Add to merged skill
            step_num = f"Step {i+1}"
            existing_step = self._get_step_by_number(self.skill_ab, step_num)
            
            if not existing_step:
                existing_step = Step(step_number=step_num)
                self.skill_ab.steps.append(existing_step)
            
            existing_step.functions.append(merged_func)
            
            print(f"  [F{f'{i+1}00'}*AB] {f_number} ({source}) → {new_f_number}")
        
        print(f"\n  [✓] Merged {len(drag_drop_order)} main steps")
        print("=" * 60)
        
        return self.skill_ab
    
    def merge_sub_steps(
        self,
        step_ab_id: str,
        sub_step_order: List[Tuple[str, str, str]]
    ) -> Step:
        """
        Merge sub-steps for a specific step in Skill AB.
        
        Args:
            step_ab_id: Step ID in Skill AB (e.g., 'F300*AB')
            sub_step_order: List of (source_skill, parent_f_number, sub_f_number)
        
        Returns:
            Updated step with merged sub-steps
        """
        print(f"\n[Part II] Merging sub-steps for {step_ab_id}...")
        print("=" * 60)
        
        target_step = self._get_step_containing_function(self.skill_ab, step_ab_id)
        
        if not target_step:
            raise ValueError(f"Step containing {step_ab_id} not found in Skill AB")
        
        target_func = self._get_function_by_number_in_skill(self.skill_ab, step_ab_id)
        
        for i, (source, parent_f_num, sub_f_num) in enumerate(sub_step_order):
            # Generate new F-number for sub-step
            new_f_number = f"F{(int(step_ab_id[1:4]) + i + 1)*10}*AB"
            
            # Get original sub-function
            original_sub_func = self._get_sub_function(source, parent_f_num, sub_f_num)
            
            if not original_sub_func:
                print(f"  [Warning] Sub-function {sub_f_num} not found")
                continue
            
            # Create merged sub-function
            merged_sub_func = Function(
                f_number=new_f_number,
                name=original_sub_func.name,
                description=f"From Skill {source} {sub_f_num}: {original_sub_func.description}"
            )
            
            target_func.sub_functions.append(merged_sub_func)
            
            print(f"  [{new_f_number}] {sub_f_num} ({source}) → {new_f_number}")
        
        print(f"\n  [✓] Merged {len(sub_step_order)} sub-steps")
        print("=" * 60)
        
        return target_step
    
    def code_level_merge(self, func_ab_id: str) -> str:
        """
        Perform code-level merge for a specific function.
        
        Args:
            func_ab_id: Function ID in Skill AB
        
        Returns:
            Merged code
        """
        print(f"\n[Code-Level Merge] Merging code for {func_ab_id}...")
        print("=" * 60)
        
        # Get the function in Skill AB
        func_ab = self._get_function_by_number_in_skill(self.skill_ab, func_ab_id)
        
        if not func_ab:
            raise ValueError(f"Function {func_ab_id} not found in Skill AB")
        
        # Get source functions (parse from description)
        sources = self._parse_sources_from_description(func_ab.description)
        
        merged_code = ""
        
        for source_skill, source_f_num in sources:
            source_func = self._get_function_by_number(source_skill, source_f_num)
            
            if source_func and source_func.code:
                # Merge code (simple concatenation for now)
                merged_code += f"\n# From {source_skill} {source_f_num}\n"
                merged_code += source_func.code
                merged_code += "\n"
        
        # Update function code
        func_ab.code = merged_code
        
        print(f"  [✓] Merged code from {len(sources)} source(s)")
        print("=" * 60)
        
        return merged_code
    
    def _get_function_by_number(self, source: str, f_number: str) -> Function:
        """Get function by F-number from source skill."""
        skill = self.skill_a if source == 'A' else self.skill_b
        
        for step in skill.steps:
            for func in step.functions:
                if func.f_number == f_number:
                    return func
        
        return None
    
    def _get_function_by_number_in_skill(self, skill: Skill, f_number: str) -> Function:
        """Get function by F-number from a skill."""
        for step in skill.steps:
            for func in step.functions:
                if func.f_number == f_number:
                    return func
        
        return None
    
    def _get_step_by_number(self, skill: Skill, step_num: str) -> Step:
        """Get step by step number."""
        for step in skill.steps:
            if step.step_number == step_num:
                return step
        
        return None
    
    def _get_step_containing_function(self, skill: Skill, f_number: str) -> Step:
        """Get step containing a specific function."""
        for step in skill.steps:
            for func in step.functions:
                if func.f_number == f_number:
                    return step
        
        return None
    
    def _get_sub_function(
        self,
        source: str,
        parent_f_num: str,
        sub_f_num: str
    ) -> Function:
        """Get sub-function by number."""
        parent_func = self._get_function_by_number(source, parent_f_num)
        
        if not parent_func:
            return None
        
        for sub_func in parent_func.sub_functions:
            if sub_func.f_number == sub_f_num:
                return sub_func
        
        return None
    
    def _parse_sources_from_description(self, description: str) -> List[Tuple[str, str]]:
        """Parse source skill and function numbers from description."""
        sources = []
        
        # Pattern: "From Skill A F100*A: ..."
        matches = re.findall(r'From Skill ([AB]) (F\d{4}\*[AB]):', description)
        
        for match in matches:
            sources.append((match[0], match[1]))
        
        return sources
    
    def generate_merged_skill(self, output_path: Path):
        """Generate SKILL.md for merged skill."""
        output_path.mkdir(parents=True, exist_ok=True)
        
        skill_md_path = output_path / 'SKILL.md'
        
        with open(skill_md_path, 'w', encoding='utf-8') as f:
            f.write(f"---\n")
            f.write(f"version: {self.skill_ab.version}\n")
            f.write(f"---\n\n")
            f.write(f"# {self.skill_ab.name}\n\n")
            f.write(f"Merged skill from {self.skill_a.name} and {self.skill_b.name}\n\n")
            f.write(f"## Function Number Catalog\n\n")
            f.write(f"| F编号 | 所属步骤 | 功能描述 |\n")
            f.write(f"|--------|----------|----------|\n")
            
            for step in self.skill_ab.steps:
                for func in step.functions:
                    f.write(f"| {func.f_number} | {step.step_number} | {func.description} |\n")
            
            f.write(f"\n## Complete Workflow\n\n")
            f.write(f"```\n")
            
            for step in self.skill_ab.steps:
                f.write(f"[Step {step.step_number}] ")
                for func in step.functions:
                    f.write(f"{func.f_number} ")
                f.write(f"\n")
            
            f.write(f"```\n")
        
        print(f"\n  [✓] Generated {skill_md_path}")


def main():
    parser = argparse.ArgumentParser(description='Merge two skills into one.')
    parser.add_argument('--skill-a', required=True, help='Path to Skill A')
    parser.add_argument('--skill-b', required=True, help='Path to Skill B')
    parser.add_argument('--output', required=True, help='Output path for merged skill')
    parser.add_argument('--dry-run', action='store_true', help='Preview only, do not write')
    
    args = parser.parse_args()
    
    # Parse skills
    print("Loading Skill A...")
    parser_a = SkillParser(Path(args.skill_a))
    skill_a = parser_a.parse()
    
    print("Loading Skill B...")
    parser_b = SkillParser(Path(args.skill_b))
    skill_b = parser_b.parse()
    
    # Create merger
    merger = SkillMerger(skill_a, skill_b)
    
    # Part I: Drag-and-drop order for main steps
    # Example order (customize as needed)
    drag_drop_order = [
        ('A', 'F1001'),  # Step 1: Read file (from A)
        ('A', 'F1002'),  # Step 1.5: Fix encoding (from A)
        ('B', 'F1001'),  # Step 2: Process (from B)
        ('B', 'F2001'),  # Step 3: Generate (from B)
        ('A', 'F3001'),  # Step 4: Output (from A)
        ('B', 'F3001'),  # Step 5: Finalize (from B)
    ]
    
    print("\nDrag-and-drop order:")
    for i, (source, f_num) in enumerate(drag_drop_order):
        print(f"  {i+1}. Skill {source}: {f_num}")
    
    if args.dry_run:
        print("\n[Dry Run] Would merge steps as shown above. No files written.")
        return
    
    # Merge main steps
    merger.merge_main_steps(drag_drop_order)
    
    # Part II: Merge sub-steps (example)
    # Uncomment and customize as needed
    # sub_step_order = [
    #     ('A', 'F1001', 'F1100*A'),
    #     ('B', 'F1001', 'F1100*B'),
    # ]
    # merger.merge_sub_steps('F300*AB', sub_step_order)
    
    # Generate merged skill
    merger.generate_merged_skill(Path(args.output))
    
    print("\n[Complete] Skill AB generated successfully!")


if __name__ == '__main__':
    main()
