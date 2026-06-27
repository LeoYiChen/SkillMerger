#!/usr/bin/env python3
"""
ML-Assisted Conflict Resolution for Skill Merger

This module provides intelligent conflict resolution using a rule-based
learning system that:
1. Detects patterns in conflicts
2. Suggests resolutions based on learned rules
3. Learns from user decisions to improve future suggestions
4. Provides confidence scores for each suggestion

The system uses a combination of:
- Pattern matching rules
- Similarity analysis
- Decision history learning
- Confidence scoring

Usage:
    python ml_conflict_resolver.py --conflict <type> [options]

Conflict Types:
    DuplicateSource    - Multiple steps from same source
    SimilarFNumber     - Similar F-numbers across sources
    OrderDependency    - Steps depend on execution order
    FunctionOverlap    - Similar functionality in different steps
    NamingConflict     - Similar step names with different purposes
"""

import argparse
import json
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field, asdict
from collections import Counter, defaultdict
import re


@dataclass
class ConflictPattern:
    """Represents a detected conflict pattern."""
    id: str
    type: str
    description: str
    severity: str  # 'critical', 'warning', 'info'
    affected_steps: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ResolutionSuggestion:
    """Represents an ML-generated resolution suggestion."""
    conflict_id: str
    suggestion_type: str
    description: str
    confidence: float
    risk_level: str  # 'low', 'medium', 'high'
    confidence_breakdown: Dict[str, float] = field(default_factory=dict)
    confidence_factors: List[str] = field(default_factory=list)
    steps_to_take: List[Dict[str, str]] = field(default_factory=list)
    learned_from: Optional[str] = None


@dataclass
class LearningRecord:
    """Records a user decision for future learning."""
    conflict_type: str
    resolution_type: str
    user_decision: str
    outcome: str  # 'accepted', 'rejected', 'modified'
    timestamp: str = ""
    frequency: int = 1


class MLConflictResolver:
    """
    ML-Assisted Conflict Resolution System

    Uses rule-based patterns combined with learning from user decisions
    to provide intelligent conflict resolution suggestions.
    """

    def __init__(self, learning_path: str = '.ml_learning'):
        self.learning_path = Path(learning_path)
        self.learning_path.mkdir(exist_ok=True)
        self.learning_file = self.learning_path / 'learning_history.json'
        self.rules_file = self.learning_path / 'rules.json'

        # Load or initialize learning data
        self.learning_history = self._load_learning_history()
        self.rules = self._initialize_rules()

        # Initialize pattern matchers
        self._setup_pattern_matchers()

    def _load_learning_history(self) -> List[LearningRecord]:
        """Load learning history from file."""
        if not self.learning_file.exists():
            return []

        try:
            with open(self.learning_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return [
                    LearningRecord(
                        conflict_type=r['conflict_type'],
                        resolution_type=r['resolution_type'],
                        user_decision=r['user_decision'],
                        outcome=r['outcome'],
                        timestamp=r.get('timestamp', ''),
                        frequency=r.get('frequency', 1)
                    )
                    for r in data
                ]
        except Exception:
            return []

    def _save_learning_history(self):
        """Save learning history to file."""
        data = [
            {
                **asdict(record),
                'timestamp': record.timestamp
            }
            for record in self.learning_history
        ]

        with open(self.learning_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def _initialize_rules(self) -> Dict[str, Any]:
        """Initialize conflict resolution rules."""
        if self.rules_file.exists():
            try:
                with open(self.rules_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass

        # Default rules
        return {
            'DuplicateSource': {
                'pattern': r'(.*)',
                'weight': 1.0,
                'suggestions': [
                    {
                        'type': 'Interleave',
                        'description': 'Interleave steps from both sources to balance workflow',
                        'confidence': 0.85,
                        'conditions': {'min_source_count': 3}
                    },
                    {
                        'type': 'Group',
                        'description': 'Group consecutive steps from same source',
                        'confidence': 0.70,
                        'conditions': {}
                    }
                ]
            },
            'SimilarFNumber': {
                'pattern': r'F(\d+)',
                'weight': 1.0,
                'suggestions': [
                    {
                        'type': 'ReviewSubsteps',
                        'description': 'Review sub-steps to determine if functionality overlaps',
                        'confidence': 0.78,
                        'conditions': {}
                    },
                    {
                        'type': 'MergeSteps',
                        'description': 'Merge into single step with combined logic',
                        'confidence': 0.65,
                        'conditions': {'similarity_score': 0.7}
                    }
                ]
            },
            'OrderDependency': {
                'pattern': r'(.*)',
                'weight': 1.0,
                'suggestions': [
                    {
                        'type': 'Reorder',
                        'description': 'Reorder steps to respect data flow dependencies',
                        'confidence': 0.92,
                        'conditions': {}
                    },
                    {
                        'type': 'InsertBarrier',
                        'description': 'Insert synchronization barrier between dependent steps',
                        'confidence': 0.75,
                        'conditions': {}
                    }
                ]
            },
            'FunctionOverlap': {
                'pattern': r'(.*)',
                'weight': 1.0,
                'suggestions': [
                    {
                        'type': 'Merge',
                        'description': 'Combine overlapping functionality into single step',
                        'confidence': 0.71,
                        'conditions': {'overlap_score': 0.5}
                    },
                    {
                        'type': 'Deduplicate',
                        'description': 'Remove duplicate functionality',
                        'confidence': 0.82,
                        'conditions': {}
                    }
                ]
            },
            'NamingConflict': {
                'pattern': r'(.*)',
                'weight': 1.0,
                'suggestions': [
                    {
                        'type': 'Rename',
                        'description': 'Rename one step to avoid confusion',
                        'confidence': 0.88,
                        'conditions': {}
                    },
                    {
                        'type': 'Disambiguate',
                        'description': 'Add source suffix to distinguish steps',
                        'confidence': 0.80,
                        'conditions': {}
                    }
                ]
            }
        }

    def _setup_pattern_matchers(self):
        """Setup pattern matching functions."""
        self.pattern_matchers = {
            'DuplicateSource': self._match_duplicate_source,
            'SimilarFNumber': self._match_similar_fnumber,
            'OrderDependency': self._match_order_dependency,
            'FunctionOverlap': self._match_function_overlap,
            'NamingConflict': self._match_naming_conflict
        }

    # =========================================================================
    # Pattern Matchers
    # =========================================================================

    def _match_duplicate_source(self, conflict: ConflictPattern) -> float:
        """Match duplicate source pattern and return similarity score."""
        source_counts = Counter(
            step.split(':')[0].split('*')[1]
            for step in conflict.affected_steps
            if '*' in step
        )

        # Check if any source appears more than twice
        max_count = max(source_counts.values()) if source_counts else 0

        if max_count >= 4:
            return 0.95  # Critical
        elif max_count >= 3:
            return 0.85  # Warning
        elif max_count >= 2:
            return 0.70  # Info
        return 0.0

    def _match_similar_fnumber(self, conflict: ConflictPattern) -> float:
        """Match similar F-number pattern."""
        # Extract numbers from F-numbers
        numbers = []
        for step in conflict.affected_steps:
            match = re.search(r'F(\d+)', step)
            if match:
                numbers.append(int(match.group(1)))

        if len(numbers) < 2:
            return 0.0

        # Check if numbers are close (within 100)
        numbers.sort()
        diff = numbers[-1] - numbers[0]

        if diff <= 100:
            return 0.90
        elif diff <= 200:
            return 0.75
        elif diff <= 300:
            return 0.60
        return 0.0

    def _match_order_dependency(self, conflict: ConflictPattern) -> float:
        """Match order dependency pattern."""
        # Heuristic: if steps have similar names, might have dependency
        names = [step.split(':')[1].strip().lower() if ':' in step else step.lower()
                 for step in conflict.affected_steps]

        # Check for common action words
        action_words = ['read', 'write', 'process', 'generate', 'export', 'validate']
        common_actions = sum(1 for name in names for action in action_words if action in name)

        if common_actions >= 2:
            return 0.85
        elif common_actions >= 1:
            return 0.65
        return 0.30

    def _match_function_overlap(self, conflict: ConflictPattern) -> float:
        """Match function overlap pattern."""
        # Simplified overlap detection based on name similarity
        names = [step.split(':')[1].strip().lower() if ':' in step else step.lower()
                 for step in conflict.affected_steps]

        if len(names) < 2:
            return 0.0

        # Check word overlap
        all_words = set()
        for name in names:
            words = set(name.replace('-', ' ').replace('_', ' ').split())
            all_words.update(words)

        # Calculate overlap ratio
        total_words = sum(len(name.replace('-', ' ').replace('_', ' ').split()) for name in names)
        overlap_ratio = len(all_words) / total_words if total_words > 0 else 0

        return 1 - overlap_ratio  # Higher overlap = higher score

    def _match_naming_conflict(self, conflict: ConflictPattern) -> float:
        """Match naming conflict pattern."""
        names = [step.split(':')[1].strip() if ':' in step else step
                 for step in conflict.affected_steps]

        if len(names) < 2:
            return 0.0

        # Check for similar names (Levenshtein distance would be better)
        name1 = names[0].lower()
        name2 = names[1].lower() if len(names) > 1 else ""

        # Simple check: same words in different order
        words1 = set(name1.replace('-', ' ').split())
        words2 = set(name2.replace('-', ' ').split())

        if words1 and words2:
            intersection = len(words1 & words2)
            union = len(words1 | words2)

            if intersection > 0:
                return intersection / union if union > 0 else 0

        return 0.0

    # =========================================================================
    # ML Analysis
    # =========================================================================

    def analyze_conflict(self, conflict: ConflictPattern) -> ResolutionSuggestion:
        """
        Analyze a conflict and generate resolution suggestion.

        Args:
            conflict: ConflictPattern object

        Returns:
            ResolutionSuggestion with ML-generated recommendation
        """
        # Match pattern
        pattern_score = 0.0
        if conflict.type in self.pattern_matchers:
            pattern_score = self.pattern_matchers[conflict.type](conflict)

        # Get base rules
        rules = self.rules.get(conflict.type, {})
        base_suggestions = rules.get('suggestions', [])

        # Check learning history for similar conflicts
        learned_suggestions = self._get_learned_suggestions(conflict.type)

        # Combine base and learned suggestions
        all_suggestions = base_suggestions + learned_suggestions

        if not all_suggestions:
            # Default suggestion
            return ResolutionSuggestion(
                conflict_id=conflict.id,
                suggestion_type='ManualReview',
                description='Manual review required - no automatic resolution available',
                confidence=0.3,
                confidence_breakdown={
                    'pattern_match': pattern_score,
                    'learning_match': 0.0,
                    'rule_match': 0.0
                },
                confidence_factors=[
                    f'Pattern match score: {pattern_score:.2f}',
                    'No learned patterns found',
                    'No matching rules found'
                ],
                steps_to_take=[
                    {'action': 'manual_review', 'description': 'Review conflict manually'}
                ],
                risk_level='high'
            )

        # Select best suggestion based on confidence and history
        best_suggestion = max(all_suggestions, key=lambda s: s.get('confidence', 0.5))

        # Calculate confidence breakdown
        confidence_breakdown = {
            'pattern_match': pattern_score,
            'learning_match': 0.0,
            'rule_match': best_suggestion.get('confidence', 0.5)
        }

        # Adjust confidence based on learning
        if learned_suggestions:
            avg_learned_confidence = sum(s.get('confidence', 0.5) for s in learned_suggestions) / len(learned_suggestions)
            confidence_breakdown['learning_match'] = avg_learned_confidence

        # Calculate overall confidence
        overall_confidence = (
            confidence_breakdown['pattern_match'] * 0.3 +
            confidence_breakdown['learning_match'] * 0.4 +
            confidence_breakdown['rule_match'] * 0.3
        )

        # Determine risk level
        if overall_confidence >= 0.8:
            risk_level = 'low'
        elif overall_confidence >= 0.5:
            risk_level = 'medium'
        else:
            risk_level = 'high'

        # Generate steps to take
        steps = self._generate_action_steps(best_suggestion, conflict)

        return ResolutionSuggestion(
            conflict_id=conflict.id,
            suggestion_type=best_suggestion.get('type', 'Unknown'),
            description=best_suggestion.get('description', ''),
            confidence=overall_confidence,
            confidence_breakdown=confidence_breakdown,
            confidence_factors=self._generate_confidence_factors(confidence_breakdown),
            steps_to_take=steps,
            risk_level=risk_level,
            learned_from=best_suggestion.get('learned_from')
        )

    def _get_learned_suggestions(self, conflict_type: str) -> List[Dict[str, Any]]:
        """Get suggestions from learning history."""
        relevant_records = [
            r for r in self.learning_history
            if r.conflict_type == conflict_type and r.outcome == 'accepted'
        ]

        if not relevant_records:
            return []

        # Aggregate by resolution type
        resolution_counts = Counter(r.resolution_type for r in relevant_records)
        total = sum(resolution_counts.values())

        suggestions = []
        for resolution_type, count in resolution_counts.most_common(3):
            confidence = count / total

            suggestions.append({
                'type': resolution_type,
                'description': f'Based on {count} similar conflict(s)',
                'confidence': confidence,
                'learned_from': 'user_history'
            })

        return suggestions

    def _generate_action_steps(self, suggestion: Dict, conflict: ConflictPattern) -> List[Dict[str, str]]:
        """Generate actionable steps from suggestion."""
        steps = []
        action_type = suggestion.get('type', '')

        if action_type == 'Interleave':
            steps = [
                {'action': 'group_by_source', 'description': 'Group steps by source (A or B)'},
                {'action': 'alternate', 'description': 'Alternate between sources when possible'},
                {'action': 'validate_order', 'description': 'Validate resulting order makes sense'}
            ]
        elif action_type == 'ReviewSubsteps':
            steps = [
                {'action': 'expand_steps', 'description': 'Expand conflicting steps to see sub-steps'},
                {'action': 'compare_logic', 'description': 'Compare logic of each sub-step'},
                {'action': 'decide_merge', 'description': 'Decide whether to merge or keep separate'}
            ]
        elif action_type == 'Reorder':
            steps = [
                {'action': 'identify_dependencies', 'description': 'Identify step dependencies'},
                {'action': 'create_order', 'description': 'Create topological order based on dependencies'},
                {'action': 'validate_flow', 'description': 'Validate data flow makes sense'}
            ]
        elif action_type == 'Merge':
            steps = [
                {'action': 'combine_logic', 'description': 'Combine logic from both steps'},
                {'action': 'unify_interface', 'description': 'Unify input/output interfaces'},
                {'action': 'test_combined', 'description': 'Test combined step works correctly'}
            ]
        elif action_type == 'Rename':
            steps = [
                {'action': 'add_suffix', 'description': 'Add source suffix to step names'},
                {'action': 'update_references', 'description': 'Update all references to renamed steps'},
                {'action': 'verify_uniqueness', 'description': 'Verify all step names are unique'}
            ]
        elif action_type == 'ManualReview':
            steps = [
                {'action': 'analyze', 'description': 'Analyze conflict manually'},
                {'action': 'decide', 'description': 'Decide on resolution approach'},
                {'action': 'apply', 'description': 'Apply resolution'}
            ]
        else:
            steps = [
                {'action': 'review', 'description': f'Review conflict: {suggestion.get("description", "")}'},
                {'action': 'decide', 'description': 'Decide on appropriate action'},
                {'action': 'apply', 'description': 'Apply resolution'}
            ]

        return steps

    def _generate_confidence_factors(self, breakdown: Dict[str, float]) -> List[str]:
        """Generate human-readable confidence factors."""
        factors = []

        if breakdown.get('pattern_match', 0) >= 0.8:
            factors.append('Strong pattern match detected')
        elif breakdown.get('pattern_match', 0) >= 0.5:
            factors.append('Moderate pattern match')
        else:
            factors.append('Weak pattern match')

        if breakdown.get('learning_match', 0) >= 0.7:
            factors.append('Strong historical support')
        elif breakdown.get('learning_match', 0) >= 0.4:
            factors.append('Some historical support')
        else:
            factors.append('No historical learning available')

        if breakdown.get('rule_match', 0) >= 0.8:
            factors.append('High-confidence rule match')
        elif breakdown.get('rule_match', 0) >= 0.5:
            factors.append('Moderate rule match')
        else:
            factors.append('Low-confidence rule match')

        return factors

    # =========================================================================
    # Learning
    # =========================================================================

    def learn(self, conflict: ConflictPattern, decision: str, outcome: str = 'accepted'):
        """
        Learn from a user decision.

        Args:
            conflict: The conflict that was resolved
            decision: The resolution decision made
            outcome: Whether the suggestion was accepted/rejected
        """
        record = LearningRecord(
            conflict_type=conflict.type,
            resolution_type=decision,
            user_decision=decision,
            outcome=outcome,
            timestamp=datetime.now().isoformat(),
            frequency=1
        )

        # Check if similar record exists
        for existing in self.learning_history:
            if (existing.conflict_type == record.conflict_type and
                existing.resolution_type == record.resolution_type):
                existing.frequency += 1
                existing.timestamp = record.timestamp
                existing.outcome = outcome
                break
        else:
            self.learning_history.append(record)

        # Save learning
        self._save_learning_history()

        print(f"[LEARN] Recorded decision: {conflict.type} → {decision} ({outcome})")

    # =========================================================================
    # Batch Processing
    # =========================================================================

    def analyze_all_conflicts(self, conflicts: List[ConflictPattern]) -> List[ResolutionSuggestion]:
        """
        Analyze multiple conflicts and return suggestions.

        Args:
            conflicts: List of ConflictPattern objects

        Returns:
            List of ResolutionSuggestion objects
        """
        suggestions = []

        for conflict in conflicts:
            suggestion = self.analyze_conflict(conflict)
            suggestions.append(suggestion)

        # Sort by confidence
        suggestions.sort(key=lambda s: s.confidence, reverse=True)

        return suggestions

    def generate_report(self, conflicts: List[ConflictPattern]) -> str:
        """
        Generate comprehensive analysis report.

        Args:
            conflicts: List of conflicts to analyze

        Returns:
            Report as formatted string
        """
        suggestions = self.analyze_all_conflicts(conflicts)

        report_lines = []
        report_lines.append("=" * 80)
        report_lines.append("ML-ASSISTED CONFLICT RESOLUTION REPORT")
        report_lines.append("=" * 80)
        report_lines.append(f"Generated: {datetime.now().isoformat()}")
        report_lines.append(f"Total Conflicts: {len(conflicts)}")
        report_lines.append("")

        # Summary
        report_lines.append("SUMMARY")
        report_lines.append("-" * 80)
        report_lines.append(f"High Confidence: {sum(1 for s in suggestions if s.confidence >= 0.8)}")
        report_lines.append(f"Medium Confidence: {sum(1 for s in suggestions if 0.5 <= s.confidence < 0.8)}")
        report_lines.append(f"Low Confidence: {sum(1 for s in suggestions if s.confidence < 0.5)}")
        report_lines.append("")

        # Individual suggestions
        for i, suggestion in enumerate(suggestions, 1):
            report_lines.append(f"CONFLICT {i}")
            report_lines.append("-" * 80)
            report_lines.append(f"Type: {suggestion.suggestion_type}")
            report_lines.append(f"Confidence: {suggestion.confidence:.2f} ({suggestion.risk_level} risk)")
            report_lines.append(f"Description: {suggestion.description}")
            report_lines.append("")
            report_lines.append("Confidence Breakdown:")

            for factor, score in suggestion.confidence_breakdown.items():
                report_lines.append(f"  - {factor}: {score:.2f}")

            report_lines.append("")
            report_lines.append("Factors:")
            for factor in suggestion.confidence_factors:
                report_lines.append(f"  - {factor}")

            report_lines.append("")
            report_lines.append("Recommended Actions:")

            for step in suggestion.steps_to_take:
                report_lines.append(f"  [{step['action']}] {step['description']}")

            if suggestion.learned_from:
                report_lines.append(f"\nLearned from: {suggestion.learned_from}")

            report_lines.append("")

        report_lines.append("=" * 80)
        report_lines.append("END OF REPORT")
        report_lines.append("=" * 80)

        return "\n".join(report_lines)


def main():
    parser = argparse.ArgumentParser(
        description='ML-Assisted Conflict Resolution for Skill Merger',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument(
        '--action',
        choices=['analyze', 'learn', 'report', 'stats'],
        default='analyze',
        help='Action to perform'
    )

    parser.add_argument(
        '--conflict-type',
        help='Type of conflict (DuplicateSource, SimilarFNumber, etc.)'
    )

    parser.add_argument(
        '--conflict-id',
        help='Conflict ID'
    )

    parser.add_argument(
        '--affected-steps',
        nargs='+',
        help='List of affected step IDs'
    )

    parser.add_argument(
        '--decision',
        help='Resolution decision made'
    )

    parser.add_argument(
        '--outcome',
        choices=['accepted', 'rejected', 'modified'],
        default='accepted',
        help='Outcome of the decision'
    )

    parser.add_argument(
        '--input-file',
        help='Input JSON file with conflicts'
    )

    parser.add_argument(
        '--output-file',
        help='Output file for report'
    )

    parser.add_argument(
        '--learning-path',
        default='.ml_learning',
        help='Path to learning data'
    )

    args = parser.parse_args()

    # Initialize resolver
    resolver = MLConflictResolver(args.learning_path)

    # Execute action
    if args.action == 'analyze':
        if args.input_file and os.path.exists(args.input_file):
            # Load from file
            with open(args.input_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            conflicts = [
                ConflictPattern(
                    id=c.get('id', str(i)),
                    type=c['type'],
                    description=c.get('description', ''),
                    severity=c.get('severity', 'info'),
                    affected_steps=c.get('affected_steps', []),
                    metadata=c.get('metadata', {})
                )
                for i, c in enumerate(data.get('conflicts', []))
            ]

            suggestions = resolver.analyze_all_conflicts(conflicts)

            # Print suggestions
            for suggestion in suggestions:
                print(f"\n{'='*80}")
                print(f"Conflict ID: {suggestion.conflict_id}")
                print(f"Type: {suggestion.suggestion_type}")
                print(f"Confidence: {suggestion.confidence:.2f} ({suggestion.risk_level} risk)")
                print(f"Description: {suggestion.description}")
                print(f"\nConfidence Breakdown:")
                for factor, score in suggestion.confidence_breakdown.items():
                    print(f"  {factor}: {score:.2f}")
                print(f"\nRecommended Actions:")
                for step in suggestion.steps_to_take:
                    print(f"  [{step['action']}] {step['description']}")

        elif args.conflict_type and args.affected_steps:
            # Analyze single conflict
            conflict = ConflictPattern(
                id=args.conflict_id or '1',
                type=args.conflict_type,
                description=f"Conflict involving: {', '.join(args.affected_steps)}",
                severity='warning',
                affected_steps=args.affected_steps
            )

            suggestion = resolver.analyze_conflict(conflict)

            print(f"\n{'='*80}")
            print(f"ML ANALYSIS RESULT")
            print(f"{'='*80}")
            print(f"Conflict Type: {conflict.type}")
            print(f"Confidence: {suggestion.confidence:.2f}")
            print(f"Risk Level: {suggestion.risk_level}")
            print(f"\nSuggestion: {suggestion.description}")
            print(f"\nConfidence Breakdown:")
            for factor, score in suggestion.confidence_breakdown.items():
                print(f"  {factor}: {score:.2f}")
            print(f"\nConfidence Factors:")
            for factor in suggestion.confidence_factors:
                print(f"  - {factor}")
            print(f"\nRecommended Actions:")
            for step in suggestion.steps_to_take:
                print(f"  [{step['action']}] {step['description']}")

        else:
            print("[ERROR] Provide --input-file or --conflict-type with --affected-steps")
            return 1

    elif args.action == 'learn':
        if args.conflict_type and args.decision:
            conflict = ConflictPattern(
                id=args.conflict_id or '1',
                type=args.conflict_type,
                description="",
                severity='info',
                affected_steps=args.affected_steps or []
            )

            resolver.learn(conflict, args.decision, args.outcome)
            print(f"[SUCCESS] Learned: {args.conflict_type} → {args.decision}")

        else:
            print("[ERROR] Provide --conflict-type and --decision")
            return 1

    elif args.action == 'report':
        if args.input_file and os.path.exists(args.input_file):
            with open(args.input_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            conflicts = [
                ConflictPattern(
                    id=c.get('id', str(i)),
                    type=c['type'],
                    description=c.get('description', ''),
                    severity=c.get('severity', 'info'),
                    affected_steps=c.get('affected_steps', [])
                )
                for i, c in enumerate(data.get('conflicts', []))
            ]

            report = resolver.generate_report(conflicts)

            if args.output_file:
                with open(args.output_file, 'w', encoding='utf-8') as f:
                    f.write(report)
                print(f"[SUCCESS] Report saved to: {args.output_file}")
            else:
                print(report)

        else:
            print("[ERROR] Provide --input-file")
            return 1

    elif args.action == 'stats':
        print(f"\n{'='*80}")
        print(f"ML LEARNING STATISTICS")
        print(f"{'='*80}")
        print(f"Learning Path: {args.learning_path}")
        print(f"Total Records: {len(resolver.learning_history)}")
        print()

        # Group by conflict type
        by_type = defaultdict(list)
        for record in resolver.learning_history:
            by_type[record.conflict_type].append(record)

        print("Records by Conflict Type:")
        for conflict_type, records in by_type.items():
            print(f"  {conflict_type}: {len(records)} records")

            # Show most common resolutions
            resolution_counts = Counter(r.resolution_type for r in records)
            print(f"    Top resolutions:")
            for resolution, count in resolution_counts.most_common(3):
                print(f"      - {resolution}: {count}")

        print()

    return 0


if __name__ == '__main__':
    exit(main())
