#!/usr/bin/env python3
"""
Example: full workflow using the GitHub API to label a PR.

Requires GITHUB_TOKEN. Replace repo, pr_number and config_file with your values.
"""

import os

from gh_labeler.config import ConfigParser
from gh_labeler.github_client import GitHubClient
from gh_labeler.matcher import match_files_to_labels


def main():
    repo = "owner/repo"  # Replace with your repository
    pr_number = 123  # Replace with your PR number
    config_file = "labeler.yml"

    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        print("Error: GITHUB_TOKEN environment variable not set")
        print("Set it with: export GITHUB_TOKEN=your_token_here")
        return

    try:
        print(f"Loading configuration from {config_file}...")
        config = ConfigParser(config_file)
        rules = config.load()
        print(f"Loaded {len(rules)} labeling rules")

        print("\nConnecting to GitHub...")
        client = GitHubClient(token)

        print(f"Fetching PR #{pr_number} from {repo}...")
        pr_info = client.get_pr_info(repo, pr_number)
        print(f"PR: {pr_info['title']}")
        print(f"Author: {pr_info['author']}")
        print(f"Files changed: {pr_info['files_changed']}")

        print("\nGetting changed files...")
        files = client.get_pr_files(repo, pr_number)
        print("Changed files:")
        for f in files:
            print(f"  - {f}")

        print("\nMatching files to labels...")
        labels = match_files_to_labels(files, rules)

        if labels:
            print(f"Labels to apply: {', '.join(sorted(labels))}")
            print("\nApplying labels...")
            client.apply_labels(repo, pr_number, labels)
            print("✓ Successfully applied labels!")
        else:
            print("No labels match the changed files")

    except Exception as e:
        print(f"Error: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    main()
