#!/usr/bin/env python3
"""
Git Integration for Skill Merger Workflow

Provides version control capabilities for skill merging:
- Commit snapshots
- View history
- Generate diffs
- Rollback to previous versions
- Export merge reports

Usage:
    python git_integration.py --action <action> [options]

Actions:
    commit     - Save current state
    log        - View commit history
    diff       - Show changes between commits
    checkout   - Rollback to previous commit
    export     - Export merge report
"""

import argparse
import json
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict, field
import hashlib


@dataclass
class GitCommit:
    """Represents a single commit in the skill merge history."""
    id: int
    message: str
    timestamp: str
    steps: List[Dict[str, Any]] = field(default_factory=list)
    conflicts: List[Dict[str, Any]] = field(default_factory=list)
    parent_id: Optional[int] = None
    checksum: str = ""

    def compute_checksum(self) -> str:
        """Compute SHA-1 checksum of commit contents."""
        content = f"{self.id}|{self.message}|{self.timestamp}|{json.dumps(self.steps)}|{json.dumps(self.conflicts)}"
        return hashlib.sha1(content.encode()).hexdigest()[:8]


@dataclass
class GitRepository:
    """Represents the skill merge Git repository."""
    commits: List[GitCommit] = field(default_factory=list)
    current_commit: int = 0
    skill_a_path: str = ""
    skill_b_path: str = ""
    merged_path: str = ""

    def save(self, path: str):
        """Save repository to JSON file."""
        data = {
            'commits': [
                {
                    **asdict(commit),
                    'steps': commit.steps,
                    'conflicts': commit.conflicts
                }
                for commit in self.commits
            ],
            'current_commit': self.current_commit,
            'skill_a_path': self.skill_a_path,
            'skill_b_path': self.skill_b_path,
            'merged_path': self.merged_path
        }

        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    @classmethod
    def load(cls, path: str) -> 'GitRepository':
        """Load repository from JSON file."""
        if not os.path.exists(path):
            return cls()

        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        repo = cls()
        repo.commits = [
            GitCommit(
                id=c['id'],
                message=c['message'],
                timestamp=c['timestamp'],
                steps=c.get('steps', []),
                conflicts=c.get('conflicts', []),
                parent_id=c.get('parent_id'),
                checksum=c.get('checksum', '')
            )
            for c in data.get('commits', [])
        ]
        repo.current_commit = data.get('current_commit', 0)
        repo.skill_a_path = data.get('skill_a_path', '')
        repo.skill_b_path = data.get('skill_b_path', '')
        repo.merged_path = data.get('merged_path', '')

        return repo


class SkillMergerGit:
    """Git integration for skill merging."""

    def __init__(self, repo_path: str = '.skill_merge_git'):
        self.repo_path = Path(repo_path)
        self.repo_path.mkdir(exist_ok=True)
        self.db_path = self.repo_path / 'repository.json'
        self.repo = GitRepository.load(str(self.db_path))

    def commit(self, message: str, steps: List[Dict], conflicts: List[Dict] = None) -> GitCommit:
        """
        Create a new commit with current state.

        Args:
            message: Commit message
            steps: Current merged steps
            conflicts: Current unresolved conflicts

        Returns:
            GitCommit object
        """
        conflicts = conflicts or []

        # Create new commit
        commit = GitCommit(
            id=self.repo.current_commit + 1,
            message=message,
            timestamp=datetime.now().isoformat(),
            steps=steps,
            conflicts=conflicts,
            parent_id=self.repo.current_commit if self.repo.commits else None
        )

        # Compute checksum
        commit.checksum = commit.compute_checksum()

        # Add to repository
        self.repo.commits.append(commit)
        self.repo.current_commit = commit.id

        # Save
        self.repo.save(str(self.db_path))

        print(f"[COMMIT] Created commit #{commit.id}")
        print(f"  Message: {commit.message}")
        print(f"  Checksum: {commit.checksum}")
        print(f"  Steps: {len(commit.steps)}")
        print(f"  Conflicts: {len(commit.conflicts)}")

        return commit

    def log(self, limit: int = 10) -> List[GitCommit]:
        """
        View commit history.

        Args:
            limit: Maximum number of commits to show

        Returns:
            List of GitCommit objects
        """
        commits = self.repo.commits[-limit:][::-1]  # Reverse for chronological order

        if not commits:
            print("[LOG] No commits yet")
            return []

        print("=" * 80)
        print("SKILL MERGE GIT HISTORY")
        print("=" * 80)
        print()

        for i, commit in enumerate(commits):
            print(f"Commit #{commit.id}")
            print(f"  Message: {commit.message}")
            print(f"  Date: {commit.timestamp}")
            print(f"  Checksum: {commit.checksum}")
            print(f"  Steps: {len(commit.steps)}")
            print(f"  Conflicts: {len(commit.conflicts)}")

            if i < len(commits) - 1:
                print()

        print("=" * 80)
        print(f"Total commits: {len(self.repo.commits)}")
        print(f"Current commit: #{self.repo.current_commit}")

        return commits

    def diff(self, commit_a: int = None, commit_b: int = None) -> Dict[str, Any]:
        """
        Generate diff between two commits.

        Args:
            commit_a: First commit ID (older)
            commit_b: Second commit ID (newer, defaults to HEAD)

        Returns:
            Dict with added, removed, and modified steps
        """
        commits = {c.id: c for c in self.repo.commits}

        # Default to previous commit if not specified
        if commit_a is None:
            if self.repo.current_commit > 0:
                commit_a = self.repo.current_commit - 1
            else:
                print("[DIFF] No commits to compare")
                return {}

        if commit_b is None:
            commit_b = self.repo.current_commit

        if commit_a not in commits or commit_b not in commits:
            print(f"[ERROR] Commit not found: {commit_a} or {commit_b}")
            return {}

        c_a = commits[commit_a]
        c_b = commits[commit_b]

        # Generate diff
        steps_a = {s['id']: s for s in c_a.steps}
        steps_b = {s['id']: s for s in c_b.steps}

        added = [steps_b[k] for k in steps_b if k not in steps_a]
        removed = [steps_a[k] for k in steps_a if k not in steps_b]
        modified = [
            {'old': steps_a[k], 'new': steps_b[k]}
            for k in steps_a if k in steps_b and steps_a[k] != steps_b[k]
        ]

        result = {
            'from': {
                'id': c_a.id,
                'message': c_a.message,
                'timestamp': c_a.timestamp
            },
            'to': {
                'id': c_b.id,
                'message': c_b.message,
                'timestamp': c_b.timestamp
            },
            'added': added,
            'removed': removed,
            'modified': modified,
            'summary': {
                'added_count': len(added),
                'removed_count': len(removed),
                'modified_count': len(modified),
                'total_from': len(c_a.steps),
                'total_to': len(c_b.steps)
            }
        }

        # Print diff
        print("=" * 80)
        print(f"DIFF: Commit #{c_a.id} → Commit #{c_b.id}")
        print("=" * 80)
        print()

        if added:
            print(f"\033[92m+ Added ({len(added)}):\033[0m")
            for step in added:
                print(f"  + {step['id']}: {step['name']} (from {step.get('source', 'unknown')})")

        if removed:
            print(f"\033[91m- Removed ({len(removed)}):\033[0m")
            for step in removed:
                print(f"  - {step['id']}: {step['name']} (from {step.get('source', 'unknown')})")

        if modified:
            print(f"\033[93m~ Modified ({len(modified)}):\033[0m")
            for m in modified:
                print(f"  ~ {m['old']['id']}: {m['old']['name']}")
                print(f"    → {m['new']['id']}: {m['new']['name']}")

        if not added and not removed and not modified:
            print("No structural changes")

        print()
        print("-" * 80)
        print(f"Summary: +{len(added)} -{len(removed)} ~{len(modified)}")
        print(f"Total: {len(c_a.steps)} steps → {len(c_b.steps)} steps")

        return result

    def checkout(self, commit_id: int) -> Optional[GitCommit]:
        """
        Checkout a previous commit.

        Args:
            commit_id: Commit ID to checkout

        Returns:
            GitCommit object or None if not found
        """
        commits = {c.id: c for c in self.repo.commits}

        if commit_id not in commits:
            print(f"[ERROR] Commit #{commit_id} not found")
            return None

        commit = commits[commit_id]
        self.repo.current_commit = commit_id
        self.repo.save(str(self.db_path))

        print(f"[CHECKOUT] Checked out commit #{commit.id}")
        print(f"  Message: {commit.message}")
        print(f"  Timestamp: {commit.timestamp}")
        print(f"  Steps: {len(commit.steps)}")

        return commit

    def export_report(self, output_path: str = None) -> str:
        """
        Export comprehensive merge report.

        Args:
            output_path: Output file path (defaults to merge_report.json)

        Returns:
            Report content as string
        """
        if output_path is None:
            output_path = str(self.repo_path / 'merge_report.json')

        # Generate report
        report = {
            'title': 'Skill Merge Report',
            'generated_at': datetime.now().isoformat(),
            'repository': {
                'path': str(self.repo_path),
                'total_commits': len(self.repo.commits),
                'current_commit': self.repo.current_commit
            },
            'commits': [
                {
                    'id': c.id,
                    'message': c.message,
                    'timestamp': c.timestamp,
                    'checksum': c.checksum,
                    'steps_count': len(c.steps),
                    'conflicts_count': len(c.conflicts),
                    'parent_id': c.parent_id
                }
                for c in self.repo.commits
            ],
            'statistics': {
                'total_merges': len([c for c in self.repo.commits if 'Merge' in c.message]),
                'total_adds': sum(1 for c in self.repo.commits if 'Add' in c.message or 'Added' in c.message),
                'total_removes': sum(1 for c in self.repo.commits if 'Remove' in c.message or 'Removed' in c.message),
                'conflict_resolutions': len([c for c in self.repo.commits if 'Resolve' in c.message])
            },
            'final_state': self.repo.commits[-1].__dict__ if self.repo.commits else None
        }

        # Save report
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

        print(f"[EXPORT] Report saved to: {output_path}")
        print()
        print("=" * 80)
        print("MERGE REPORT SUMMARY")
        print("=" * 80)
        print(f"Repository: {self.repo_path}")
        print(f"Total Commits: {report['repository']['total_commits']}")
        print(f"Statistics:")
        print(f"  - Total merges: {report['statistics']['total_merges']}")
        print(f"  - Total additions: {report['statistics']['total_adds']}")
        print(f"  - Total removals: {report['statistics']['total_removes']}")
        print(f"  - Conflict resolutions: {report['statistics']['conflict_resolutions']}")
        print()

        return json.dumps(report, indent=2, ensure_ascii=False)

    def get_current_state(self) -> Dict[str, Any]:
        """Get current commit state."""
        commits = {c.id: c for c in self.repo.commits}

        if self.repo.current_commit not in commits:
            return {'steps': [], 'conflicts': []}

        commit = commits[self.repo.current_commit]
        return {
            'id': commit.id,
            'message': commit.message,
            'timestamp': commit.timestamp,
            'steps': commit.steps,
            'conflicts': commit.conflicts
        }


def main():
    parser = argparse.ArgumentParser(
        description='Git Integration for Skill Merger Workflow',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s commit "Added F100*AB step"
  %(prog)s log
  %(prog)s diff 1 2
  %(prog)s checkout 1
  %(prog)s export
        """
    )

    parser.add_argument(
        '--action', '-a',
        choices=['commit', 'log', 'diff', 'checkout', 'export', 'status'],
        default='status',
        help='Action to perform'
    )

    parser.add_argument(
        '--message', '-m',
        help='Commit message (for commit action)'
    )

    parser.add_argument(
        '--steps',
        help='Path to current steps JSON file'
    )

    parser.add_argument(
        '--conflicts',
        help='Path to current conflicts JSON file'
    )

    parser.add_argument(
        '--commit-a',
        type=int,
        help='First commit ID for diff'
    )

    parser.add_argument(
        '--commit-b',
        type=int,
        help='Second commit ID for diff'
    )

    parser.add_argument(
        '--checkout-id',
        type=int,
        help='Commit ID to checkout'
    )

    parser.add_argument(
        '--output', '-o',
        help='Output path for export'
    )

    parser.add_argument(
        '--repo-path',
        default='.skill_merge_git',
        help='Path to git repository'
    )

    args = parser.parse_args()

    # Initialize Git
    git = SkillMergerGit(args.repo_path)

    # Execute action
    if args.action == 'commit':
        # Load steps and conflicts from files if provided
        steps = []
        conflicts = []

        if args.steps and os.path.exists(args.steps):
            with open(args.steps, 'r', encoding='utf-8') as f:
                steps = json.load(f)

        if args.conflicts and os.path.exists(args.conflicts):
            with open(args.conflicts, 'r', encoding='utf-8') as f:
                conflicts = json.load(f)

        message = args.message or f"Commit #{git.repo.current_commit + 1}"

        git.commit(message, steps, conflicts)

    elif args.action == 'log':
        git.log()

    elif args.action == 'diff':
        git.diff(args.commit_a, args.commit_b)

    elif args.action == 'checkout':
        if args.checkout_id is None:
            print("[ERROR] --checkout-id required")
            return 1

        commit = git.checkout(args.checkout_id)
        if commit:
            print()
            print(json.dumps({
                'id': commit.id,
                'steps': commit.steps,
                'conflicts': commit.conflicts
            }, indent=2))

    elif args.action == 'export':
        report = git.export_report(args.output)
        print()
        print(report)

    elif args.action == 'status':
        state = git.get_current_state()
        print("=" * 80)
        print("SKILL MERGE GIT STATUS")
        print("=" * 80)
        print(f"Repository: {git.repo_path}")
        print(f"Total commits: {len(git.repo.commits)}")
        print(f"Current commit: #{state.get('id', 0)}")

        if state.get('id'):
            print(f"Message: {state['message']}")
            print(f"Timestamp: {state['timestamp']}")
            print(f"Steps: {len(state['steps'])}")
            print(f"Conflicts: {len(state['conflicts'])}")
        else:
            print("No commits yet")

        return 0

    return 0


if __name__ == '__main__':
    exit(main())
