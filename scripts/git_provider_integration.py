#!/usr/bin/env python3
"""
GitHub/GitLab Integration for Skill Merger

Provides integration with GitHub and GitLab for:
- OAuth authentication
- Repository management
- Pull requests / Merge requests
- Webhooks for real-time updates
- Issue tracking for conflict tracking

Usage:
    python git_provider_integration.py --provider github --action <action> [options]

Supported providers: github, gitlab
"""

import argparse
import base64
import hashlib
import hmac
import json
import os
import time
import urllib.request
import urllib.parse
import urllib.error
from datetime import datetime
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from pathlib import Path


@dataclass
class GitProviderConfig:
    """Configuration for Git provider."""
    provider: str  # 'github' or 'gitlab'
    access_token: str = ""
    refresh_token: str = ""
    api_url: str = ""
    web_url: str = ""
    webhook_secret: str = ""
    user_id: str = ""
    username: str = ""

    def save(self, path: str = ".git_provider_config.json"):
        """Save configuration to file."""
        with open(path, 'w') as f:
            json.dump(asdict(self), f, indent=2)

    @classmethod
    def load(cls, path: str = ".git_provider_config.json") -> Optional['GitProviderConfig']:
        """Load configuration from file."""
        if not os.path.exists(path):
            return None

        with open(path, 'r') as f:
            return cls(**json.load(f))


def asdict(obj):
    """Convert dataclass to dict."""
    if hasattr(obj, '__dataclass_fields__'):
        return {
            k: asdict(v) if hasattr(v, '__dataclass_fields__') else v
            for k, v in obj.__dict__.items()
        }
    return obj


@dataclass
class Repository:
    """Represents a Git repository."""
    id: str
    name: str
    full_name: str
    description: str
    html_url: str
    clone_url: str
    default_branch: str
    private: bool
    owner: Dict


@dataclass
class PullRequest:
    """Represents a pull request / merge request."""
    id: int
    number: int
    title: str
    description: str
    state: str
    html_url: str
    source_branch: str
    target_branch: str
    author: Dict
    created_at: str
    updated_at: str


@dataclass
class Issue:
    """Represents an issue (for conflict tracking)."""
    id: int
    number: int
    title: str
    body: str
    state: str
    labels: List[str]
    html_url: str
    author: Dict


class GitProviderAPI:
    """Base class for Git provider API."""

    def __init__(self, config: GitProviderConfig):
        self.config = config
        self.rate_limit_remaining = float('inf')
        self.rate_limit_reset = 0

    def _make_request(
        self,
        method: str,
        endpoint: str,
        data: Dict = None,
        params: Dict = None
    ) -> Dict:
        """Make API request."""
        # Build URL
        base_url = self.config.api_url.rstrip('/')
        url = f"{base_url}/{endpoint.lstrip('/')}"

        if params:
            url += '?' + urllib.parse.urlencode(params)

        # Prepare request
        headers = {
            'Authorization': f'Token {self.config.access_token}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }

        body = json.dumps(data).encode() if data else None

        req = urllib.request.Request(
            url,
            data=body,
            headers=headers,
            method=method
        )

        # Make request
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                result = json.loads(response.read().decode())
                self._update_rate_limit(response)
                return result
        except urllib.error.HTTPError as e:
            error_body = e.read().decode() if e.fp else ''
            raise GitProviderError(
                f"HTTP {e.code}: {e.reason}",
                status_code=e.code,
                error_body=error_body
            )
        except urllib.error.URLError as e:
            raise GitProviderError(f"URL Error: {e.reason}")

    def _update_rate_limit(self, response: urllib.response.addinfourl):
        """Update rate limit info from response headers."""
        if 'X-RateLimit-Remaining' in response.headers:
            self.rate_limit_remaining = int(response.headers['X-RateLimit-Remaining'])
        if 'X-RateLimit-Reset' in response.headers:
            self.rate_limit_reset = int(response.headers['X-RateLimit-Reset'])

    def get_user(self) -> Dict:
        """Get authenticated user info."""
        raise NotImplementedError

    def list_repositories(self, page: int = 1, per_page: int = 30) -> List[Dict]:
        """List user's repositories."""
        raise NotImplementedError

    def get_repository(self, owner: str, repo: str) -> Dict:
        """Get repository info."""
        raise NotImplementedError

    def create_repository(self, name: str, description: str = "", private: bool = False) -> Dict:
        """Create a new repository."""
        raise NotImplementedError

    def create_pull_request(
        self,
        owner: str,
        repo: str,
        title: str,
        body: str,
        source_branch: str,
        target_branch: str
    ) -> Dict:
        """Create a pull request."""
        raise NotImplementedError

    def create_issue(
        self,
        owner: str,
        repo: str,
        title: str,
        body: str,
        labels: List[str] = None
    ) -> Dict:
        """Create an issue."""
        raise NotImplementedError

    def create_webhook(
        self,
        owner: str,
        repo: str,
        url: str,
        events: List[str]
    ) -> Dict:
        """Create a webhook."""
        raise NotImplementedError


class GitHubAPI(GitProviderAPI):
    """GitHub API implementation."""

    def __init__(self, config: GitProviderConfig):
        config.api_url = "https://api.github.com"
        config.web_url = "https://github.com"
        super().__init__(config)

    def get_user(self) -> Dict:
        """Get authenticated user."""
        return self._make_request('GET', '/user')

    def list_repositories(self, page: int = 1, per_page: int = 30) -> List[Dict]:
        """List user's repositories."""
        return self._make_request(
            'GET',
            '/user/repos',
            params={'page': page, 'per_page': per_page, 'sort': 'updated'}
        )

    def get_repository(self, owner: str, repo: str) -> Dict:
        """Get repository."""
        return self._make_request('GET', f'/repos/{owner}/{repo}')

    def create_repository(
        self,
        name: str,
        description: str = "",
        private: bool = False
    ) -> Dict:
        """Create a new repository."""
        return self._make_request(
            'POST',
            '/user/repos',
            data={
                'name': name,
                'description': description,
                'private': private,
                'auto_init': True
            }
        )

    def create_pull_request(
        self,
        owner: str,
        repo: str,
        title: str,
        body: str,
        source_branch: str,
        target_branch: str
    ) -> Dict:
        """Create a pull request."""
        return self._make_request(
            'POST',
            f'/repos/{owner}/{repo}/pulls',
            data={
                'title': title,
                'body': body,
                'head': source_branch,
                'base': target_branch
            }
        )

    def create_issue(
        self,
        owner: str,
        repo: str,
        title: str,
        body: str,
        labels: List[str] = None
    ) -> Dict:
        """Create an issue."""
        data = {'title': title, 'body': body}
        if labels:
            data['labels'] = labels

        return self._make_request(
            'POST',
            f'/repos/{owner}/{repo}/issues',
            data=data
        )

    def create_webhook(
        self,
        owner: str,
        repo: str,
        url: str,
        events: List[str]
    ) -> Dict:
        """Create a webhook."""
        return self._make_request(
            'POST',
            f'/repos/{owner}/{repo}/hooks',
            data={
                'name': 'web',
                'config': {
                    'url': url,
                    'content_type': 'json',
                    'secret': self.config.webhook_secret
                },
                'events': events,
                'active': True
            }
        )

    def get_pull_request(self, owner: str, repo: str, number: int) -> Dict:
        """Get pull request."""
        return self._make_request('GET', f'/repos/{owner}/{repo}/pulls/{number}')

    def list_pull_requests(
        self,
        owner: str,
        repo: str,
        state: str = "open"
    ) -> List[Dict]:
        """List pull requests."""
        return self._make_request(
            'GET',
            f'/repos/{owner}/{repo}/pulls',
            params={'state': state}
        )

    def merge_pull_request(
        self,
        owner: str,
        repo: str,
        number: int,
        commit_message: str = ""
    ) -> Dict:
        """Merge a pull request."""
        data = {}
        if commit_message:
            data['commit_message'] = commit_message

        return self._make_request(
            'PUT',
            f'/repos/{owner}/{repo}/pulls/{number}/merge',
            data=data if data else None
        )

    def create_branch(
        self,
        owner: str,
        repo: str,
        branch: str,
        from_ref: str
    ) -> Dict:
        """Create a branch."""
        return self._make_request(
            'POST',
            f'/repos/{owner}/{repo}/git/refs',
            data={
                'ref': f'refs/heads/{branch}',
                'sha': from_ref
            }
        )

    def get_file(
        self,
        owner: str,
        repo: str,
        path: str,
        branch: str = "main"
    ) -> Dict:
        """Get file content."""
        return self._make_request(
            'GET',
            f'/repos/{owner}/{repo}/contents/{path}',
            params={'ref': branch}
        )

    def create_or_update_file(
        self,
        owner: str,
        repo: str,
        path: str,
        content: str,
        message: str,
        branch: str = "main",
        sha: str = None
    ) -> Dict:
        """Create or update a file."""
        data = {
            'message': message,
            'content': base64.b64encode(content.encode()).decode(),
            'branch': branch
        }
        if sha:
            data['sha'] = sha

        return self._make_request(
            'PUT',
            f'/repos/{owner}/{repo}/contents/{path}',
            data=data
        )


class GitLabAPI(GitProviderAPI):
    """GitLab API implementation."""

    def __init__(self, config: GitProviderConfig):
        config.api_url = "https://gitlab.com/api/v4"
        config.web_url = "https://gitlab.com"
        super().__init__(config)

    def get_user(self) -> Dict:
        """Get authenticated user."""
        return self._make_request('GET', '/user')

    def list_repositories(self, page: int = 1, per_page: int = 30) -> List[Dict]:
        """List user's projects (repositories)."""
        return self._make_request(
            'GET',
            '/projects',
            params={
                'membership': True,
                'page': page,
                'per_page': per_page,
                'order_by': 'updated_at'
            }
        )

    def get_repository(self, owner: str, repo: str) -> Dict:
        """Get project."""
        project_id = urllib.parse.quote(f'{owner}/{repo}', safe='')
        return self._make_request('GET', f'/projects/{project_id}')

    def create_repository(
        self,
        name: str,
        description: str = "",
        private: bool = False
    ) -> Dict:
        """Create a new project."""
        return self._make_request(
            'POST',
            '/projects',
            data={
                'name': name,
                'description': description,
                'visibility': 'private' if private else 'public',
                'initialize_with_readme': True
            }
        )

    def create_merge_request(
        self,
        project_id: str,
        title: str,
        description: str,
        source_branch: str,
        target_branch: str
    ) -> Dict:
        """Create a merge request."""
        project_id_encoded = urllib.parse.quote(project_id, safe='')
        return self._make_request(
            'POST',
            f'/projects/{project_id_encoded}/merge_requests',
            data={
                'title': title,
                'description': description,
                'source_branch': source_branch,
                'target_branch': target_branch
            }
        )

    def create_issue(
        self,
        project_id: str,
        title: str,
        body: str,
        labels: List[str] = None
    ) -> Dict:
        """Create an issue."""
        project_id_encoded = urllib.parse.quote(project_id, safe='')
        data = {'title': title, 'description': body}
        if labels:
            data['labels'] = ','.join(labels)

        return self._make_request(
            'POST',
            f'/projects/{project_id_encoded}/issues',
            data=data
        )

    def create_webhook(
        self,
        project_id: str,
        url: str,
        events: List[str]
    ) -> Dict:
        """Create a webhook (project hook)."""
        project_id_encoded = urllib.parse.quote(project_id, safe='')

        # GitLab event mapping
        event_map = {
            'push': 'push_events',
            'pull_request': 'merge_requests_events',
            'issue': 'issues_events',
            'note': 'note_events'
        }

        hook_config = {
            'url': url,
            'secret_token': self.config.webhook_secret
        }

        for event in events:
            if event in event_map:
                hook_config[event_map[event]] = True

        return self._make_request(
            'POST',
            f'/projects/{project_id_encoded}/hooks',
            data=hook_config
        )


class GitProviderError(Exception):
    """Git provider API error."""

    def __init__(self, message: str, status_code: int = None, error_body: str = None):
        super().__init__(message)
        self.status_code = status_code
        self.error_body = error_body


class SkillMergerGitProvider:
    """Integration layer for skill merger and Git providers."""

    def __init__(self, provider: str = 'github'):
        self.provider = provider
        self.api: Optional[GitProviderAPI] = None
        self.config: Optional[GitProviderConfig] = None

    def authenticate(self, access_token: str) -> bool:
        """Authenticate with access token."""
        self.config = GitProviderConfig(
            provider=self.provider,
            access_token=access_token
        )

        if self.provider == 'github':
            self.api = GitHubAPI(self.config)
        elif self.provider == 'gitlab':
            self.api = GitLabAPI(self.config)
        else:
            raise ValueError(f"Unknown provider: {self.provider}")

        try:
            user = self.api.get_user()
            self.config.user_id = str(user.get('id', ''))
            self.config.username = user.get('login') or user.get('username', '')
            self.config.save()
            print(f"Authenticated as: {self.config.username}")
            return True
        except GitProviderError as e:
            print(f"Authentication failed: {e}")
            return False

    def load_config(self) -> bool:
        """Load saved configuration."""
        self.config = GitProviderConfig.load()
        if not self.config:
            return False

        if self.config.provider != self.provider:
            return False

        if self.provider == 'github':
            self.api = GitHubAPI(self.config)
        elif self.provider == 'gitlab':
            self.api = GitLabAPI(self.config)

        return True

    def create_skill_repository(
        self,
        skill_name: str,
        description: str = "",
        private: bool = False
    ) -> Dict:
        """Create a repository for skill."""
        if not self.api:
            raise RuntimeError("Not authenticated")

        repo = self.api.create_repository(
            name=skill_name,
            description=description,
            private=private
        )

        print(f"Created repository: {repo['full_name']}")
        return repo

    def push_skill_files(
        self,
        owner: str,
        repo: str,
        skill_path: str,
        branch: str = "main"
    ):
        """Push skill files to repository."""
        if not self.api:
            raise RuntimeError("Not authenticated")

        skill_dir = Path(skill_path)
        if not skill_dir.exists():
            raise FileNotFoundError(f"Skill path not found: {skill_path}")

        results = []

        for file_path in skill_dir.rglob('*.md'):
            relative_path = file_path.relative_to(skill_dir)
            content = file_path.read_text(encoding='utf-8')

            try:
                # Check if file exists
                try:
                    existing = self.api.get_file(owner, repo, str(relative_path), branch)
                    sha = existing.get('sha')
                except GitProviderError:
                    sha = None

                # Create or update
                result = self.api.create_or_update_file(
                    owner, repo, str(relative_path), content,
                    f"Update {relative_path}", branch, sha
                )

                results.append({
                    'path': str(relative_path),
                    'status': 'updated' if sha else 'created',
                    'sha': result.get('commit', {}).get('sha', '')
                })

            except GitProviderError as e:
                results.append({
                    'path': str(relative_path),
                    'status': 'error',
                    'error': str(e)
                })

        return results

    def create_merge_proposal(
        self,
        owner: str,
        repo: str,
        title: str,
        description: str,
        source_branch: str,
        target_branch: str = "main"
    ) -> Dict:
        """Create pull request or merge request."""
        if not self.api:
            raise RuntimeError("Not authenticated")

        if self.provider == 'github':
            return self.api.create_pull_request(
                owner, repo, title, description,
                source_branch, target_branch
            )
        else:
            return self.api.create_merge_request(
                f"{owner}/{repo}", title, description,
                source_branch, target_branch
            )

    def track_conflict_as_issue(
        self,
        owner: str,
        repo: str,
        conflict_data: Dict
    ) -> Dict:
        """Create an issue to track a conflict."""
        if not self.api:
            raise RuntimeError("Not authenticated")

        title = f"[Conflict] {conflict_data.get('type', 'Unknown')}: {conflict_data.get('id', 'N/A')}"
        body = self._format_conflict_body(conflict_data)
        labels = ['conflict', 'automated', 'skill-merger']

        return self.api.create_issue(owner, repo, title, body, labels)

    def _format_conflict_body(self, conflict_data: Dict) -> str:
        """Format conflict data as issue body."""
        lines = [
            "## Conflict Details",
            "",
            f"**Type**: {conflict_data.get('type', 'Unknown')}",
            f"**ID**: {conflict_data.get('id', 'N/A')}",
            f"**Severity**: {conflict_data.get('severity', 'info')}",
            "",
            "### Description",
            "",
            conflict_data.get('description', 'No description provided.'),
            "",
            "### Affected Steps",
            ""
        ]

        for step in conflict_data.get('affected_steps', []):
            lines.append(f"- `{step}`")

        lines.extend([
            "",
            "### Resolution",
            "",
            "- [ ] Identify root cause",
            "- [ ] Apply resolution",
            "- [ ] Verify fix",
            "",
            "---",
            f"*Generated by Skill Merger on {datetime.now().isoformat()}*"
        ])

        return "\n".join(lines)

    def setup_webhook(
        self,
        owner: str,
        repo: str,
        webhook_url: str
    ) -> Dict:
        """Setup webhook for repository."""
        if not self.api:
            raise RuntimeError("Not authenticated")

        # Generate webhook secret
        self.config.webhook_secret = hashlib.sha256(
            os.urandom(32)
        ).hexdigest()[:32]
        self.config.save()

        return self.api.create_webhook(
            owner, repo, webhook_url,
            events=['push', 'pull_request', 'issue']
        )

    @staticmethod
    def verify_webhook_signature(
        payload: bytes,
        signature: str,
        secret: str
    ) -> bool:
        """Verify webhook signature."""
        expected = hmac.new(
            secret.encode(),
            payload,
            hashlib.sha256
        ).hexdigest()

        return hmac.compare_digest(f"sha256={expected}", signature)


def main():
    parser = argparse.ArgumentParser(
        description='GitHub/GitLab Integration for Skill Merger'
    )

    parser.add_argument(
        '--provider',
        choices=['github', 'gitlab'],
        default='github',
        help='Git provider'
    )

    parser.add_argument(
        '--action',
        choices=[
            'authenticate', 'list-repos', 'create-repo',
            'push-skill', 'create-pr', 'track-conflict',
            'setup-webhook', 'verify-webhook'
        ],
        required=True,
        help='Action to perform'
    )

    parser.add_argument('--token', help='Access token')
    parser.add_argument('--owner', help='Repository owner')
    parser.add_argument('--repo', help='Repository name')
    parser.add_argument('--skill-path', help='Path to skill directory')
    parser.add_argument('--name', help='Name for new repository')
    parser.add_argument('--description', help='Repository description')
    parser.add_argument('--private', action='store_true', help='Private repository')
    parser.add_argument('--source-branch', help='Source branch for PR/MR')
    parser.add_argument('--target-branch', default='main', help='Target branch')
    parser.add_argument('--webhook-url', help='Webhook URL')
    parser.add_argument('--title', help='Title for PR/MR/issue')
    parser.add_argument('--body', help='Body/description')
    parser.add_argument('--conflict-file', help='JSON file with conflict data')

    args = parser.parse_args()

    # Initialize
    integration = SkillMergerGitProvider(args.provider)

    # Execute action
    try:
        if args.action == 'authenticate':
            if not args.token:
                print("Error: --token required")
                return 1

            if integration.authenticate(args.token):
                print("Authentication successful!")
                return 0
            return 1

        # Check authentication
        if not integration.load_config():
            print("Error: Not authenticated. Run with --action authenticate first.")
            return 1

        if args.action == 'list-repos':
            repos = integration.api.list_repositories()
            print(f"\nRepositories ({len(repos)}):")
            for repo in repos:
                print(f"  {repo['full_name']} ({'private' if repo.get('private') else 'public'})")
            return 0

        elif args.action == 'create-repo':
            if not args.name:
                print("Error: --name required")
                return 1

            repo = integration.create_skill_repository(
                args.name,
                args.description or "",
                args.private
            )
            print(f"\nCreated: {repo['html_url']}")
            return 0

        elif args.action == 'push-skill':
            if not args.owner or not args.repo or not args.skill_path:
                print("Error: --owner, --repo, and --skill-path required")
                return 1

            results = integration.push_skill_files(
                args.owner, args.repo, args.skill_path, args.target_branch
            )

            print(f"\nPushed {len(results)} files:")
            for r in results:
                status = "✓" if r['status'] != 'error' else "✗"
                print(f"  {status} {r['path']} ({r['status']})")
            return 0

        elif args.action == 'create-pr':
            if not args.owner or not args.repo or not args.title:
                print("Error: --owner, --repo, and --title required")
                return 1

            pr = integration.create_merge_proposal(
                args.owner, args.repo,
                args.title,
                args.body or "",
                args.source_branch or "skill-merge",
                args.target_branch
            )

            print(f"\nCreated PR/MR: {pr.get('html_url', pr.get('web_url'))}")
            return 0

        elif args.action == 'track-conflict':
            if not args.owner or not args.repo:
                print("Error: --owner and --repo required")
                return 1

            if args.conflict_file:
                with open(args.conflict_file, 'r') as f:
                    conflict_data = json.load(f)
            else:
                print("Error: --conflict-file required")
                return 1

            issue = integration.track_conflict_as_issue(
                args.owner, args.repo, conflict_data
            )

            print(f"\nCreated issue: {issue.get('html_url', issue.get('web_url'))}")
            return 0

        elif args.action == 'setup-webhook':
            if not args.owner or not args.repo or not args.webhook_url:
                print("Error: --owner, --repo, and --webhook-url required")
                return 1

            hook = integration.setup_webhook(
                args.owner, args.repo, args.webhook_url
            )

            print(f"\nWebhook created: {hook.get('url')}")
            print(f"Secret: {integration.config.webhook_secret}")
            return 0

    except GitProviderError as e:
        print(f"Error: {e}")
        if e.error_body:
            print(f"Details: {e.error_body}")
        return 1
    except Exception as e:
        print(f"Error: {e}")
        return 1


if __name__ == '__main__':
    exit(main())
