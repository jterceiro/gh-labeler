"""
Unit tests for ConfigParser and label name validation
"""

import tempfile
from pathlib import Path

import pytest
import yaml

from gh_labeler.config import ConfigParser, validate_label_name


class TestConfigParser:
    """Test cases for ConfigParser"""

    def test_load_valid_yaml_simple_format(self):
        """Test loading valid YAML with simple format"""
        config_content = """
documentation:
  - "**/*.md"
  - "docs/**"

python:
  - "**/*.py"
  - "src/**/*.py"
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            f.write(config_content)
            config_path = f.name

        try:
            parser = ConfigParser(config_path)
            rules = parser.load()

            assert "documentation" in rules
            assert "python" in rules
            assert len(rules["documentation"]) == 2
            assert "**/*.md" in rules["documentation"]
            assert "docs/**" in rules["documentation"]
            assert len(rules["python"]) == 2
        finally:
            Path(config_path).unlink()

    def test_load_valid_yaml_dict_format_any(self):
        """Test loading valid YAML with dict format using 'any' key"""
        config_content = """
frontend:
  any:
    - "**/*.tsx"
    - "**/*.jsx"
    - "**/*.css"
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            f.write(config_content)
            config_path = f.name

        try:
            parser = ConfigParser(config_path)
            rules = parser.load()

            assert "frontend" in rules
            assert len(rules["frontend"]) == 3
            assert "**/*.tsx" in rules["frontend"]
        finally:
            Path(config_path).unlink()

    def test_load_valid_yaml_dict_format_all(self):
        """Test loading valid YAML with dict format using 'all' key"""
        config_content = """
backend:
  all:
    - "src/api/**"
    - "**/*.py"
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            f.write(config_content)
            config_path = f.name

        try:
            parser = ConfigParser(config_path)
            rules = parser.load()

            assert "backend" in rules
            assert len(rules["backend"]) == 2
            assert "src/api/**" in rules["backend"]
        finally:
            Path(config_path).unlink()

    def test_load_valid_yaml_mixed_format(self):
        """Test loading valid YAML with mixed formats"""
        config_content = """
docs: "**/*.md"

tests:
  - "**/*test*.py"
  - "tests/**"

ci:
  any:
    - ".github/**"
    - "*.yml"
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            f.write(config_content)
            config_path = f.name

        try:
            parser = ConfigParser(config_path)
            rules = parser.load()

            assert "docs" in rules
            assert len(rules["docs"]) == 1
            assert "**/*.md" in rules["docs"]

            assert "tests" in rules
            assert len(rules["tests"]) == 2

            assert "ci" in rules
            assert len(rules["ci"]) == 2
        finally:
            Path(config_path).unlink()

    def test_load_invalid_yaml_syntax(self):
        """Test loading YAML with invalid syntax"""
        config_content = """
invalid: [unclosed bracket
another: value
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            f.write(config_content)
            config_path = f.name

        try:
            parser = ConfigParser(config_path)
            with pytest.raises(ValueError, match="Error parsing YAML"):
                parser.load()
        finally:
            Path(config_path).unlink()

    def test_load_empty_yaml_file(self):
        """Test loading empty YAML file"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            f.write("")
            config_path = f.name

        try:
            parser = ConfigParser(config_path)
            with pytest.raises(ValueError, match="Configuration file is empty"):
                parser.load()
        finally:
            Path(config_path).unlink()

    def test_load_nonexistent_file(self):
        """Test loading non-existent file"""
        parser = ConfigParser("/nonexistent/path/to/config.yml")
        with pytest.raises(FileNotFoundError, match="Configuration file not found"):
            parser.load()

    def test_get_rules_before_load(self):
        """Test getting rules before loading configuration"""
        config_content = """
test: "*.py"
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            f.write(config_content)
            config_path = f.name

        try:
            parser = ConfigParser(config_path)
            # Should return empty dict before load
            assert parser.get_rules() == {}

            # After load should return rules
            parser.load()
            assert len(parser.get_rules()) == 1
        finally:
            Path(config_path).unlink()

    def test_load_yaml_with_complex_nested_format(self):
        """Test loading YAML with complex nested format (list of dicts)"""
        config_content = """
label1:
  - any:
      - "src/**"
      - "lib/**"
  - all:
      - "**/*.ts"

label2:
  - "simple/pattern.py"
  - any: "**/*.md"
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            f.write(config_content)
            config_path = f.name

        try:
            parser = ConfigParser(config_path)
            rules = parser.load()

            assert "label1" in rules
            assert "src/**" in rules["label1"]
            assert "lib/**" in rules["label1"]
            assert "**/*.ts" in rules["label1"]

            assert "label2" in rules
            assert "simple/pattern.py" in rules["label2"]
            assert "**/*.md" in rules["label2"]
        finally:
            Path(config_path).unlink()

    def test_load_yaml_with_empty_patterns(self):
        """Test loading YAML with empty patterns"""
        config_content = """
empty_label: []
another_label: "*.py"
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            f.write(config_content)
            config_path = f.name

        try:
            parser = ConfigParser(config_path)
            rules = parser.load()

            assert "empty_label" in rules
            assert rules["empty_label"] == []
            assert "another_label" in rules
        finally:
            Path(config_path).unlink()


class TestValidateLabelName:
    """Test cases for validate_label_name (GitHub label requirements)"""

    @pytest.mark.parametrize(
        "label",
        [
            "bug",
            "enhancement",
            "documentation",
            "good first issue",
            "work-in-progress",
            "needs_review",
            "py-3.12",
            "P0-critical",
            "area frontend",
            "priority: high",
            "v1.2.3",
            "label@special",
            "label#123",
            "🐛 bug",
            "A" * 50,
        ],
    )
    def test_valid_label_names(self, label):
        """Valid label names pass validation"""
        validate_label_name(label)

    @pytest.mark.parametrize(
        "label,description",
        [
            ("", "empty"),
            ("   ", "only whitespace"),
            ("A" * 51, "too long 51 chars"),
            ("A" * 100, "too long 100 chars"),
            (" leading-space", "leading whitespace"),
            ("trailing-space ", "trailing whitespace"),
            (" both-spaces ", "leading and trailing whitespace"),
            ("label\nwith\nnewline", "contains newline"),
            ("label\twith\ttab", "contains tab"),
            ("label\rwith\rcarriage", "contains carriage return"),
        ],
    )
    def test_invalid_label_names_raise(self, label, description):
        """Invalid label names raise ValueError"""
        with pytest.raises(ValueError):
            validate_label_name(label)

    @pytest.mark.parametrize(
        "label,should_pass",
        [
            ("A" * 50, True),
            ("A " * 24 + "A", True),
            ("label  with   spaces", True),
            ("12345", True),
            ("---", True),
            ("___", True),
            ("abc_123-XYZ 456", True),
            ("v1.2.3", True),
            ("priority: high", True),
            ("label@#$%", True),
            (" label", False),
            ("label ", False),
            ("label\ttab", False),
            ("label\nnewline", False),
        ],
    )
    def test_edge_cases(self, label, should_pass):
        """Edge cases for label validation"""
        if should_pass:
            validate_label_name(label)
        else:
            with pytest.raises(ValueError):
                validate_label_name(label)


class TestConfigWithInvalidLabels:
    """Test that config loading validates label names and fails on invalid ones"""

    def test_config_rejects_label_too_long(self):
        """Config with label longer than 50 chars raises ValueError"""
        config = {"A" * 51: ["*.py"]}
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            yaml.dump(config, f)
            config_path = f.name
        try:
            parser = ConfigParser(config_path)
            with pytest.raises(ValueError, match="too long"):
                parser.load()
        finally:
            Path(config_path).unlink()

    def test_config_rejects_leading_whitespace_in_label(self):
        """Config with label that has leading whitespace raises ValueError"""
        config = {" leading": ["*.js"]}
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            yaml.dump(config, f)
            config_path = f.name
        try:
            parser = ConfigParser(config_path)
            with pytest.raises(ValueError, match="leading or trailing"):
                parser.load()
        finally:
            Path(config_path).unlink()

    def test_config_rejects_trailing_whitespace_in_label(self):
        """Config with label that has trailing whitespace raises ValueError"""
        config = {"trailing ": ["*.js"]}
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            yaml.dump(config, f)
            config_path = f.name
        try:
            parser = ConfigParser(config_path)
            with pytest.raises(ValueError, match="leading or trailing"):
                parser.load()
        finally:
            Path(config_path).unlink()

    def test_config_accepts_valid_labels_with_special_chars(self):
        """Config with valid labels including special chars loads successfully"""
        config = {
            "bug": ["*.py"],
            "enhancement": ["*.js"],
            "good first issue": ["*.md"],
            "v1.2.3": ["*.txt"],
            "priority: high": ["*.css"],
        }
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            yaml.dump(config, f)
            config_path = f.name
        try:
            parser = ConfigParser(config_path)
            rules = parser.load()
            assert set(rules.keys()) == set(config.keys())
        finally:
            Path(config_path).unlink()

    def test_config_rejects_empty_label(self):
        """Config with empty label name raises ValueError"""
        config = {"": ["*.py"]}
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            yaml.dump(config, f)
            config_path = f.name
        try:
            parser = ConfigParser(config_path)
            with pytest.raises(ValueError, match="empty"):
                parser.load()
        finally:
            Path(config_path).unlink()

    def test_config_rejects_whitespace_only_label(self):
        """Config with whitespace-only label raises ValueError"""
        config = {"   ": ["*.py"]}
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            yaml.dump(config, f)
            config_path = f.name
        try:
            parser = ConfigParser(config_path)
            with pytest.raises(ValueError):
                parser.load()
        finally:
            Path(config_path).unlink()


class TestBranchRulesConfig:
    """Test branch: [regex, ...] config option"""

    def test_load_config_with_branch_rules(self):
        """Config with branch: [...] sets get_branch_rules"""
        config = {
            "bug": [{"branch": ["^fix/.*", "^bugfix/.*"]}],
            "feature": [{"branch": ["^feat/.*"]}],
        }
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            yaml.dump(config, f)
            config_path = f.name
        try:
            parser = ConfigParser(config_path)
            parser.load()
            assert parser.get_branch_rules() == {
                "bug": ["^fix/.*", "^bugfix/.*"],
                "feature": ["^feat/.*"],
            }
            assert parser.get_rules()["bug"] == []
            assert parser.get_rules()["feature"] == []
        finally:
            Path(config_path).unlink()

    def test_config_mixed_file_and_branch_patterns(self):
        """Label can have both file patterns and branch patterns"""
        config = {
            "documentation": [
                "*.md",
                "docs/**/*",
                {"branch": ["^doc/.*"]},
            ],
        }
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            yaml.dump(config, f)
            config_path = f.name
        try:
            parser = ConfigParser(config_path)
            parser.load()
            assert parser.get_rules()["documentation"] == ["*.md", "docs/**/*"]
            assert parser.get_branch_rules()["documentation"] == ["^doc/.*"]
        finally:
            Path(config_path).unlink()

    def test_config_without_branch_rules(self):
        """Config without branch rules has empty get_branch_rules"""
        config = {"python": ["**/*.py"]}
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            yaml.dump(config, f)
            config_path = f.name
        try:
            parser = ConfigParser(config_path)
            parser.load()
            assert parser.get_branch_rules() == {}
        finally:
            Path(config_path).unlink()


class TestContentRulesConfig:
    """Test content: [regex, ...] config option"""

    def test_load_config_with_content_rules(self):
        """Config with content: [...] sets get_content_rules"""
        config = {
            "finops": [{"content": ["finops"]}],
            "security": [{"content": ["security", "CVE-\\d+"]}],
        }
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            yaml.dump(config, f)
            config_path = f.name
        try:
            parser = ConfigParser(config_path)
            parser.load()
            assert parser.get_content_rules() == {
                "finops": ["finops"],
                "security": ["security", "CVE-\\d+"],
            }
            assert parser.get_rules()["finops"] == []
            assert parser.get_rules()["security"] == []
        finally:
            Path(config_path).unlink()

    def test_config_mixed_file_and_content_patterns(self):
        """Label can have both file patterns and content patterns"""
        config = {
            "security": [
                "src/auth/**/*",
                {"content": ["security"]},
            ],
        }
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            yaml.dump(config, f)
            config_path = f.name
        try:
            parser = ConfigParser(config_path)
            parser.load()
            assert parser.get_rules()["security"] == ["src/auth/**/*"]
            assert parser.get_content_rules()["security"] == ["security"]
        finally:
            Path(config_path).unlink()

    def test_config_content_rules_dict_form(self):
        """content: [...] also works in dict (non-list) label form"""
        config = {
            "finops": {"content": ["finops"], "any": ["billing/**/*"]},
        }
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            yaml.dump(config, f)
            config_path = f.name
        try:
            parser = ConfigParser(config_path)
            parser.load()
            assert parser.get_content_rules()["finops"] == ["finops"]
            assert parser.get_rules()["finops"] == ["billing/**/*"]
        finally:
            Path(config_path).unlink()

    def test_config_without_content_rules(self):
        """Config without content rules has empty get_content_rules"""
        config = {"python": ["**/*.py"]}
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            yaml.dump(config, f)
            config_path = f.name
        try:
            parser = ConfigParser(config_path)
            parser.load()
            assert parser.get_content_rules() == {}
        finally:
            Path(config_path).unlink()
