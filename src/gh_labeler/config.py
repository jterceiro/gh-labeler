"""Parse and validate labeler.yml configuration."""

from typing import Dict, List, Tuple

import yaml


def validate_label_name(label: str) -> None:
    """Validate a GitHub label name (length ≤50, no leading/trailing space, no control chars). Raises ValueError if invalid."""
    if not label or not label.strip():
        raise ValueError("Label name cannot be empty or contain only whitespace")

    if label != label.strip():
        raise ValueError(
            f"Label name '{label}' has leading or trailing whitespace. "
            f"GitHub label names cannot have leading or trailing spaces."
        )

    if len(label) > 50:
        raise ValueError(
            f"Label name '{label}' is too long ({len(label)} characters). "
            f"GitHub label names must be at most 50 characters."
        )

    for char in label:
        if ord(char) < 32:
            raise ValueError(
                f"Label name '{label}' contains control characters. "
                f"GitHub label names cannot contain newlines, tabs, or other control characters."
            )


class ConfigParser:
    """Parse and validate labeler configuration files."""

    def __init__(self, config_path: str):
        self.config_path = config_path
        self.rules: Dict[str, List[str]] = {}
        self.branch_rules: Dict[str, List[str]] = {}
        self.content_rules: Dict[str, List[str]] = {}

    def load(self) -> Dict[str, List[str]]:
        """Load labeler.yml; returns label -> list of glob patterns. Raises FileNotFoundError or ValueError on invalid YAML."""
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                config = yaml.safe_load(f)

            if not config:
                raise ValueError("Configuration file is empty")

            self.rules, self.branch_rules, self.content_rules = self._parse_config(config)

            for label in self.rules.keys():
                validate_label_name(label)
            for label in self.branch_rules.keys():
                if label not in self.rules:
                    validate_label_name(label)
                    self.rules[label] = []  # label only has branch rules
            for label in self.content_rules.keys():
                if label not in self.rules:
                    validate_label_name(label)
                    self.rules[label] = []  # label only has content rules

            return self.rules

        except FileNotFoundError:
            raise FileNotFoundError(f"Configuration file not found: {self.config_path}")
        except yaml.YAMLError as e:
            raise ValueError(f"Error parsing YAML configuration: {e}") from e

    def _parse_config(
        self, config: dict
    ) -> Tuple[Dict[str, List[str]], Dict[str, List[str]], Dict[str, List[str]]]:
        rules: Dict[str, List[str]] = {}
        branch_rules: Dict[str, List[str]] = {}
        content_rules: Dict[str, List[str]] = {}

        for label, patterns in config.items():
            if isinstance(patterns, str):
                rules[label] = [patterns]
            elif isinstance(patterns, list):
                normalized_patterns = []
                branch_patterns: List[str] = []
                content_patterns: List[str] = []
                for pattern in patterns:
                    if isinstance(pattern, str):
                        normalized_patterns.append(pattern)
                    elif isinstance(pattern, dict):
                        if "branch" in pattern:
                            raw = pattern["branch"]
                            if isinstance(raw, list):
                                branch_patterns.extend(
                                    str(r).strip() for r in raw if str(r).strip()
                                )
                            else:
                                branch_patterns.append(str(raw).strip())
                        if "content" in pattern:
                            raw = pattern["content"]
                            if isinstance(raw, list):
                                content_patterns.extend(
                                    str(r).strip() for r in raw if str(r).strip()
                                )
                            else:
                                content_patterns.append(str(raw).strip())
                        if "any" in pattern:
                            normalized_patterns.extend(
                                pattern["any"]
                                if isinstance(pattern["any"], list)
                                else [pattern["any"]]
                            )
                        if "all" in pattern:
                            normalized_patterns.extend(
                                pattern["all"]
                                if isinstance(pattern["all"], list)
                                else [pattern["all"]]
                            )
                rules[label] = normalized_patterns
                if branch_patterns:
                    branch_rules[label] = branch_patterns
                if content_patterns:
                    content_rules[label] = content_patterns
            elif isinstance(patterns, dict):
                normalized_patterns = []
                if "any" in patterns:
                    normalized_patterns.extend(
                        patterns["any"] if isinstance(patterns["any"], list) else [patterns["any"]]
                    )
                if "all" in patterns:
                    normalized_patterns.extend(
                        patterns["all"] if isinstance(patterns["all"], list) else [patterns["all"]]
                    )
                rules[label] = normalized_patterns
                if "branch" in patterns:
                    raw = patterns["branch"]
                    branch_rules[label] = list(raw) if isinstance(raw, list) else [str(raw)]
                if "content" in patterns:
                    raw = patterns["content"]
                    content_rules[label] = list(raw) if isinstance(raw, list) else [str(raw)]
            else:
                rules[label] = []

        return rules, branch_rules, content_rules

    def get_rules(self) -> Dict[str, List[str]]:
        return self.rules

    def get_branch_rules(self) -> Dict[str, List[str]]:
        """Label -> list of regex patterns for branch name matching."""
        return self.branch_rules

    def get_content_rules(self) -> Dict[str, List[str]]:
        """Label -> list of regex patterns for PR title/body matching (case-insensitive)."""
        return self.content_rules
