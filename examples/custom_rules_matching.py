#!/usr/bin/env python3
"""
Example: pattern matching with custom rules (no GitHub API, no token needed).

Shows how to use match_files_to_labels with rules defined in code.
"""

from gh_labeler.matcher import match_files_to_labels


def main():
    custom_rules = {
        "documentation": ["*.md", "docs/**/*"],
        "python": ["**/*.py"],
        "tests": ["test/**/*", "tests/**/*", "**/*.test.py"],
    }

    changed_files = [
        "README.md",
        "src/main.py",
        "tests/test_main.py",
    ]

    labels = match_files_to_labels(changed_files, custom_rules)

    print("Changed files:", changed_files)
    print("Labels matched:", sorted(labels))


if __name__ == "__main__":
    main()
