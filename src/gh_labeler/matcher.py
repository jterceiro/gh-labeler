"""Glob pattern matching via pathspec (gitwildmatch)."""

from typing import List, Set

import pathspec


class PatternMatcher:
    """Match file paths against glob patterns."""

    def __init__(self, patterns: List[str]):
        self.patterns = patterns
        self.spec = pathspec.PathSpec.from_lines("gitwildmatch", patterns)

    def matches(self, filepath: str) -> bool:
        return self.spec.match_file(filepath)

    def filter_files(self, filepaths: List[str]) -> Set[str]:
        return {str(path) for path in self.spec.match_files(filepaths)}


def match_files_to_labels(files: List[str], rules: dict) -> Set[str]:
    """Return labels whose glob patterns match any of the given files."""
    labels_to_apply = set()

    for label, patterns in rules.items():
        if not patterns:
            continue

        matcher = PatternMatcher(patterns)
        if matcher.filter_files(files):
            labels_to_apply.add(label)

    return labels_to_apply
