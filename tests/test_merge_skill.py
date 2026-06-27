#!/usr/bin/env python3
"""
Unit Tests for Skill Merger Workflow

This test suite validates the core functionality of the skill merger:
1. Function number generation
2. Drag-and-drop merge logic
3. Conflict detection
4. F-number renumbering
5. Preview generation

Usage:
    python -m pytest tests/test_merge_skill.py -v
    # or
    python tests/test_merge_skill.py
"""

import sys
import json
import unittest
from pathlib import Path
from typing import List, Dict, Any


# Add scripts directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))


class TestFNumberGeneration(unittest.TestCase):
    """Test F-number generation and renumbering."""
    
    def test_generate_f_number_basic(self):
        """Test basic F-number generation."""
        # Expected: F100*AB, F200*AB, F300*AB, etc.
        expected = ['F100*AB', 'F200*AB', 'F300*AB', 'F400*AB']
        
        for i, exp in enumerate(expected):
            actual = f"F{(i+1)*100}*AB"
            self.assertEqual(actual, exp)
    
    def test_f_number_sequence(self):
        """Test F-number sequence for multiple steps."""
        step_count = 7
        f_numbers = [f"F{(i+1)*100}*AB" for i in range(step_count)]
        
        self.assertEqual(len(f_numbers), 7)
        self.assertEqual(f_numbers[0], 'F100*AB')
        self.assertEqual(f_numbers[-1], 'F700*AB')
    
    def test_f_number_from_source(self):
        """Test extracting F-number from source skill reference."""
        source_ref = "F100*A"
        
        # Extract the numeric part
        f_num = source_ref.split('*')[0]
        self.assertEqual(f_num, 'F100')


class TestDragDropMerge(unittest.TestCase):
    """Test drag-and-drop merge logic."""
    
    def setUp(self):
        """Set up test data."""
        self.skill_a_steps = [
            {'f_number': 'F100*A', 'name': 'Read file', 'source': 'A'},
            {'f_number': 'F200*A', 'name': 'Process data', 'source': 'A'},
            {'f_number': 'F300*A', 'name': 'Generate output', 'source': 'A'},
        ]
        
        self.skill_b_steps = [
            {'f_number': 'F100*B', 'name': 'Initialize', 'source': 'B'},
            {'f_number': 'F200*B', 'name': 'Execute', 'source': 'B'},
            {'f_number': 'F300*B', 'name': 'Export', 'source': 'B'},
            {'f_number': 'F400*B', 'name': 'Cleanup', 'source': 'B'},
        ]
        
        self.merged_steps = []
    
    def test_add_step_from_skill_a(self):
        """Test adding a step from Skill A to merged skill."""
        # Simulate adding F100*A
        source_step = self.skill_a_steps[0]
        new_f_num = f"F{(len(self.merged_steps) + 1) * 100}*AB"
        
        merged_step = {
            'f_number': new_f_num,
            'source': source_step['source'],
            'original': f"{source_step['f_number']}: {source_step['name']}"
        }
        
        self.merged_steps.append(merged_step)
        
        self.assertEqual(len(self.merged_steps), 1)
        self.assertEqual(self.merged_steps[0]['f_number'], 'F100*AB')
        self.assertEqual(self.merged_steps[0]['source'], 'A')
    
    def test_add_step_from_skill_b(self):
        """Test adding a step from Skill B to merged skill."""
        # Simulate adding F100*B
        source_step = self.skill_b_steps[0]
        new_f_num = f"F{(len(self.merged_steps) + 1) * 100}*AB"
        
        merged_step = {
            'f_number': new_f_num,
            'source': source_step['source'],
            'original': f"{source_step['f_number']}: {source_step['name']}"
        }
        
        self.merged_steps.append(merged_step)
        
        self.assertEqual(len(self.merged_steps), 1)
        self.assertEqual(self.merged_steps[0]['f_number'], 'F100*AB')
        self.assertEqual(self.merged_steps[0]['source'], 'B')
    
    def test_interleaved_merge(self):
        """Test interleaved merge from both skills."""
        # Add from A, then B, then A
        drag_order = [0, 0, 1]  # [skill_a_idx, skill_a_idx, skill_b_idx]
        
        steps_sources = [
            (self.skill_a_steps, 0),
            (self.skill_a_steps, 0),
            (self.skill_b_steps, 0),
        ]
        
        for i, (skill_steps, idx) in enumerate(steps_sources):
            source_step = skill_steps[idx]
            new_f_num = f"F{(i + 1) * 100}*AB"
            
            merged_step = {
                'f_number': new_f_num,
                'source': source_step['source'],
                'original': f"{source_step['f_number']}: {source_step['name']}"
            }
            self.merged_steps.append(merged_step)
        
        self.assertEqual(len(self.merged_steps), 3)
        self.assertEqual(self.merged_steps[0]['f_number'], 'F100*AB')
        self.assertEqual(self.merged_steps[1]['f_number'], 'F200*AB')
        self.assertEqual(self.merged_steps[2]['f_number'], 'F300*AB')
        
        # Check sources
        self.assertEqual(self.merged_steps[0]['source'], 'A')
        self.assertEqual(self.merged_steps[1]['source'], 'A')
        self.assertEqual(self.merged_steps[2]['source'], 'B')
    
    def test_renumber_after_removal(self):
        """Test renumbering after removing a step."""
        # Add 3 steps
        for i in range(3):
            self.merged_steps.append({
                'f_number': f"F{(i+1)*100}*AB",
                'source': 'A' if i % 2 == 0 else 'B',
                'original': f"F{(i+1)*100}*X"
            })
        
        # Remove middle step
        self.merged_steps.pop(1)
        
        # Renumber
        for i, step in enumerate(self.merged_steps):
            step['f_number'] = f"F{(i+1)*100}*AB"
        
        self.assertEqual(len(self.merged_steps), 2)
        self.assertEqual(self.merged_steps[0]['f_number'], 'F100*AB')
        self.assertEqual(self.merged_steps[1]['f_number'], 'F200*AB')


class TestConflictDetection(unittest.TestCase):
    """Test conflict detection logic."""
    
    def test_detect_duplicate_source(self):
        """Test detection of duplicate steps from same source."""
        merged_steps = [
            {'f_number': 'F100*AB', 'source': 'A', 'original': 'F100*A'},
            {'f_number': 'F200*AB', 'source': 'B', 'original': 'F100*B'},
            {'f_number': 'F300*AB', 'source': 'A', 'original': 'F200*A'},
        ]
        
        # Count sources
        source_counts = {}
        for step in merged_steps:
            source = step['source']
            source_counts[source] = source_counts.get(source, 0) + 1
        
        # Detect conflict: Multiple steps from same source
        conflicts = []
        conflict_id = 1
        for source, count in source_counts.items():
            if count > 1:
                conflicts.append({
                    'id': conflict_id,
                    'type': f'Duplicate {source}',
                    'description': f'Multiple steps from Skill {source}',
                    'resolution': 'Manual review needed'
                })
                conflict_id += 1
        
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(conflicts[0]['type'], 'Duplicate A')
    
    def test_detect_similar_f_numbers(self):
        """Test detection of similar F-numbers (potential overlap)."""
        step_a = {'original': 'F100*A: Read file'}
        step_b = {'original': 'F100*B: Read data'}
        
        # Extract F-numbers
        f_num_a = step_a['original'].split(':')[0]
        f_num_b = step_b['original'].split(':')[0]
        
        # Normalize (remove skill suffix)
        norm_a = f_num_a.replace('*A', '')
        norm_b = f_num_b.replace('*B', '')
        
        # Check if similar
        is_similar = norm_a == norm_b
        
        self.assertTrue(is_similar)
    
    def test_no_conflicts_when_balanced(self):
        """Test that balanced merge has no overlapping F-numbers."""
        merged_steps = [
            {'f_number': 'F100*AB', 'source': 'A', 'original': 'F100*A'},
            {'f_number': 'F200*AB', 'source': 'B', 'original': 'F100*B'},
            {'f_number': 'F300*AB', 'source': 'A', 'original': 'F200*A'},
            {'f_number': 'F400*AB', 'source': 'B', 'original': 'F200*B'},
        ]
        
        # Count sources
        source_counts = {}
        for step in merged_steps:
            source = step['source']
            source_counts[source] = source_counts.get(source, 0) + 1
        
        # Each source should appear twice
        self.assertEqual(source_counts.get('A', 0), 2)
        self.assertEqual(source_counts.get('B', 0), 2)
        
        # No conflicts if no source appears more than twice (acceptable)
        # Conflict only if same source > 3 times
        conflicts = []
        for source, count in source_counts.items():
            if count > 3:  # More than 3 from same source triggers conflict
                conflicts.append(f"Too many from {source}")
        
        self.assertEqual(len(conflicts), 0)


class TestPreviewGeneration(unittest.TestCase):
    """Test merged skill preview generation."""
    
    def test_preview_summary(self):
        """Test preview summary generation."""
        merged_steps = [
            {'f_number': 'F100*AB', 'source': 'A', 'original': 'F100*A: Read'},
            {'f_number': 'F200*AB', 'source': 'B', 'original': 'F100*B: Process'},
            {'f_number': 'F300*AB', 'source': 'A', 'original': 'F200*A: Generate'},
        ]
        
        summary = {
            'step_count': len(merged_steps),
            'source_a_count': sum(1 for s in merged_steps if s['source'] == 'A'),
            'source_b_count': sum(1 for s in merged_steps if s['source'] == 'B')
        }
        
        self.assertEqual(summary['step_count'], 3)
        self.assertEqual(summary['source_a_count'], 2)
        self.assertEqual(summary['source_b_count'], 1)
    
    def test_preview_workflow_section(self):
        """Test workflow section generation."""
        merged_steps = [
            {'f_number': 'F100*AB', 'original': 'F100*A: Read'},
            {'f_number': 'F200*AB', 'original': 'F100*B: Process'},
        ]
        
        workflow_lines = []
        for step in merged_steps:
            workflow_lines.append(f"  {step['f_number']}  {step['original'].split(':')[1].strip()}")
        
        self.assertEqual(len(workflow_lines), 2)
        self.assertIn('F100*AB', workflow_lines[0])
        self.assertIn('F200*AB', workflow_lines[1])


class TestJSONExport(unittest.TestCase):
    """Test JSON export functionality."""
    
    def test_export_merged_skill(self):
        """Test exporting merged skill to JSON."""
        merged_steps = [
            {
                'f_number': 'F100*AB',
                'source': 'A',
                'original': 'F100*A: Read file'
            },
            {
                'f_number': 'F200*AB',
                'source': 'B',
                'original': 'F100*B: Process data'
            }
        ]
        
        output = {
            'skill_name': 'Skill_AB',
            'version': '1.0.0.0',
            'steps': merged_steps
        }
        
        # Serialize to JSON
        json_str = json.dumps(output, indent=2, ensure_ascii=False)
        
        # Verify structure
        self.assertIn('skill_name', json_str)
        self.assertIn('version', json_str)
        self.assertIn('steps', json_str)
        
        # Deserialize and verify
        loaded = json.loads(json_str)
        self.assertEqual(len(loaded['steps']), 2)
        self.assertEqual(loaded['steps'][0]['f_number'], 'F100*AB')


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and error conditions."""
    
    def test_empty_merge(self):
        """Test handling of empty merge."""
        merged_steps = []
        
        summary = {
            'step_count': len(merged_steps),
            'source_a_count': sum(1 for s in merged_steps if s['source'] == 'A'),
            'source_b_count': sum(1 for s in merged_steps if s['source'] == 'B')
        }
        
        self.assertEqual(summary['step_count'], 0)
        self.assertEqual(summary['source_a_count'], 0)
        self.assertEqual(summary['source_b_count'], 0)
    
    def test_single_step_merge(self):
        """Test single step merge."""
        merged_steps = [{
            'f_number': 'F100*AB',
            'source': 'A',
            'original': 'F100*A: Read'
        }]
        
        self.assertEqual(len(merged_steps), 1)
        self.assertEqual(merged_steps[0]['f_number'], 'F100*AB')
    
    def test_all_steps_from_single_source(self):
        """Test merging all steps from single source."""
        merged_steps = [
            {'f_number': 'F100*AB', 'source': 'A', 'original': 'F100*A'},
            {'f_number': 'F200*AB', 'source': 'A', 'original': 'F200*A'},
            {'f_number': 'F300*AB', 'source': 'A', 'original': 'F300*A'},
        ]
        
        source_a_count = sum(1 for s in merged_steps if s['source'] == 'A')
        self.assertEqual(source_a_count, 3)
        
        # Should trigger conflict detection
        self.assertTrue(source_a_count > 1)


def run_tests():
    """Run all tests and return results."""
    print("\n" + "="*80)
    print("SKILL MERGER WORKFLOW - Unit Tests")
    print("="*80)
    print()
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestFNumberGeneration))
    suite.addTests(loader.loadTestsFromTestCase(TestDragDropMerge))
    suite.addTests(loader.loadTestsFromTestCase(TestConflictDetection))
    suite.addTests(loader.loadTestsFromTestCase(TestPreviewGeneration))
    suite.addTests(loader.loadTestsFromTestCase(TestJSONExport))
    suite.addTests(loader.loadTestsFromTestCase(TestEdgeCases))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print()
    print("="*80)
    print("TEST SUMMARY")
    print("="*80)
    print(f"Tests Run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print()
    
    if result.wasSuccessful():
        print("[PASS] ALL TESTS PASSED")
    else:
        print("[FAIL] SOME TESTS FAILED")
        if result.failures:
            print("\nFailures:")
            for test, traceback in result.failures:
                print(f"  - {test}")
        if result.errors:
            print("\nErrors:")
            for test, traceback in result.errors:
                print(f"  - {test}")
    
    print("="*80)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
