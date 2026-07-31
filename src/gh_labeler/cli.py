"""CLI for gh-labeler."""

import argparse
import os
import re
import sys
from typing import Dict, List, Optional, Set

from gh_labeler import __version__

from .config import ConfigParser
from .github_client import GitHubClient
from .matcher import match_files_to_labels
from .suggest import suggest_labeler_yml


def labels_from_branch_patterns(branch_name: str, branch_rules: Dict[str, List[str]]) -> Set[str]:
    """Return labels whose branch regex patterns match the given branch name."""
    if not branch_name or not branch_rules:
        return set()
    branch_name = branch_name.strip()
    labels = set()
    for label, patterns in branch_rules.items():
        for pattern in patterns:
            try:
                if re.search(pattern, branch_name):
                    labels.add(label)
                    break
            except re.error:
                continue  # skip invalid regex
    return labels


def labels_from_content_patterns(
    title: str, body: str, content_rules: Dict[str, List[str]]
) -> Set[str]:
    """Return labels whose content regex patterns match the PR title or body (case-insensitive)."""
    if not content_rules:
        return set()
    text = f"{title or ''}\n{body or ''}"
    labels = set()
    for label, patterns in content_rules.items():
        for pattern in patterns:
            try:
                if re.search(pattern, text, re.IGNORECASE):
                    labels.add(label)
                    break
            except re.error:
                continue  # skip invalid regex
    return labels


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gh-labeler",
        description="A universal Python CLI tool for automated GitHub PR labeling",
        epilog="Example: gh-labeler --token ghp_xxx --repo owner/repo --pr 123 --config labeler.yml",
    )

    parser.add_argument(
        "--token",
        type=str,
        required=False,
        help="GitHub personal access token (can also be set via GITHUB_TOKEN env var)",
    )

    parser.add_argument(
        "--repo",
        type=str,
        required=False,
        help="Repository name in format owner/repo (e.g., octocat/hello-world)",
    )

    parser.add_argument("--pr", type=int, required=False, help="Pull request number")

    parser.add_argument(
        "--config",
        type=str,
        default="labeler.yml",
        help="Path to labeler.yml configuration file (default: labeler.yml)",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show which labels would be applied without actually applying them",
    )

    parser.add_argument(
        "--create-missing-labels",
        action="store_true",
        help="Create labels in the repository if they don't exist (default color: light gray)",
    )

    parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose output")

    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    subparsers = parser.add_subparsers(dest="command", help="Commands")
    suggest_parser = subparsers.add_parser(
        "suggest",
        help="Suggest a labeler.yml from the repository structure (any language/repo)",
    )
    suggest_parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Repository root to analyze (default: current directory)",
    )
    suggest_parser.add_argument(
        "--output",
        "-o",
        metavar="FILE",
        help="Write suggested config to FILE instead of stdout",
    )

    return parser


def get_github_token(args: argparse.Namespace) -> str:
    """Token from --token or GITHUB_TOKEN env. Raises ValueError if missing."""
    token = args.token or os.environ.get("GITHUB_TOKEN")

    if not token:
        raise ValueError(
            "GitHub token is required. Provide it via --token argument or GITHUB_TOKEN environment variable"
        )

    return token


def validate_repo_format(repo: str) -> bool:
    """Validate owner/repo format. Raises ValueError if invalid."""
    if "/" not in repo:
        raise ValueError(f"Invalid repository format: {repo}. Expected format: owner/repo")

    parts = repo.split("/")
    if len(parts) != 2 or not parts[0] or not parts[1]:
        raise ValueError(f"Invalid repository format: {repo}. Expected format: owner/repo")

    return True


def run_labeler(
    token: str,
    repo: str,
    pr_number: int,
    config_path: str,
    dry_run: bool = False,
    verbose: bool = False,
    create_missing_labels: bool = False,
) -> int:
    """Fetch PR, match files/branch to config, apply labels. Returns 0 on success, 1 on error."""
    try:
        # Validate repository format
        validate_repo_format(repo)

        # Load configuration
        if verbose:
            print(f"Loading configuration from {config_path}...")

        config_parser = ConfigParser(config_path)
        rules = config_parser.load()

        if verbose:
            print(f"Loaded {len(rules)} labeling rules")
            for label, patterns in rules.items():
                print(f"  - {label}: {len(patterns)} pattern(s)")

        # Initialize GitHub client
        if verbose:
            print("\nConnecting to GitHub API...")

        github_client = GitHubClient(token)

        # Get PR information
        if verbose:
            print(f"Fetching PR #{pr_number} from {repo}...")

        pr_info = github_client.get_pr_info(repo, pr_number)

        if verbose:
            head_ref_display = pr_info.get("head_ref") or ""
            print("\nPR Information:")
            print(f"  Title: {pr_info['title']}")
            print(f"  Author: {pr_info['author']}")
            print(f"  State: {pr_info['state']}")
            print(f"  Branch: {head_ref_display or '(empty)'}")
            print(f"  Files changed: {pr_info['files_changed']}")

        # Get files changed in the PR
        files = github_client.get_pr_files(repo, pr_number)

        if verbose:
            print("\nFiles changed in PR:")
            for file in files:
                print(f"  - {file}")

        # Match files to labels
        if verbose:
            print("\nMatching files against patterns...")

        labels_to_apply = match_files_to_labels(files, rules)

        # Add labels from branch name (regex patterns per label)
        branch_rules = config_parser.get_branch_rules()
        if branch_rules:
            head_ref = pr_info.get("head_ref") or ""
            head_ref = str(head_ref).strip()
            if head_ref.startswith("refs/heads/"):
                head_ref = head_ref[len("refs/heads/") :]
            branch_labels = labels_from_branch_patterns(head_ref, branch_rules)
            if branch_labels:
                if verbose:
                    print(
                        f"\nLabels from branch '{head_ref}': " f"{', '.join(sorted(branch_labels))}"
                    )
                labels_to_apply = labels_to_apply.union(branch_labels)

        # Add labels from PR title/body content (regex patterns per label, case-insensitive)
        content_rules = config_parser.get_content_rules()
        if content_rules:
            content_labels = labels_from_content_patterns(
                pr_info.get("title", ""), pr_info.get("body", ""), content_rules
            )
            if content_labels:
                if verbose:
                    print(
                        f"\nLabels from PR title/body content: "
                        f"{', '.join(sorted(content_labels))}"
                    )
                labels_to_apply = labels_to_apply.union(content_labels)

        if not labels_to_apply:
            print("\nNo labels match the changed files, branch name, or PR content.")
            return 0

        print(f"\nLabels to apply: {', '.join(sorted(labels_to_apply))}")

        # Apply labels
        if dry_run:
            print("\n[DRY RUN] Labels would be applied, but --dry-run flag is set")
            return 0

        if verbose:
            print("\nApplying labels...")

        github_client.apply_labels(repo, pr_number, labels_to_apply, create_missing_labels)

        print(f"\n✓ Successfully applied {len(labels_to_apply)} label(s) to PR #{pr_number}")

        return 0

    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        if verbose:
            import traceback

            traceback.print_exc()
        return 1


def run_suggest(path: str, output_path: Optional[str] = None) -> int:
    """Print or write suggested labeler.yml from repo structure. Returns 0 on success."""
    try:
        content = suggest_labeler_yml(path, output_path=output_path)
        if not output_path:
            print(content.rstrip())
        else:
            print(f"Suggested config written to {output_path}", file=sys.stderr)
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def main() -> int:
    parser = create_parser()
    args = parser.parse_args()

    if getattr(args, "command", None) == "suggest":
        return run_suggest(
            path=args.path,
            output_path=getattr(args, "output", None),
        )

    if not args.repo or args.pr is None:
        parser.error("--repo and --pr are required (or use 'gh-labeler suggest' to suggest config)")

    try:
        token = get_github_token(args)
        return run_labeler(
            token=token,
            repo=args.repo,
            pr_number=args.pr,
            config_path=args.config,
            dry_run=args.dry_run,
            verbose=args.verbose,
            create_missing_labels=args.create_missing_labels,
        )
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
