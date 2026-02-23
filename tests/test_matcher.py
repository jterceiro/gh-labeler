"""
Unit tests for matcher module
"""

from gh_labeler.matcher import PatternMatcher, match_files_to_labels


class TestPatternMatcher:
    """Test cases for PatternMatcher"""

    def test_matches_simple_pattern(self):
        """Test matching against simple pattern"""
        matcher = PatternMatcher(["*.py"])
        assert matcher.matches("test.py") is True
        assert matcher.matches("test.js") is False

    def test_matches_wildcard_pattern(self):
        """Test matching against wildcard pattern"""
        matcher = PatternMatcher(["**/*.py"])
        assert matcher.matches("test.py") is True
        assert matcher.matches("src/test.py") is True
        assert matcher.matches("src/deep/nested/test.py") is True
        assert matcher.matches("test.js") is False

    def test_matches_directory_pattern(self):
        """Test matching against directory pattern"""
        matcher = PatternMatcher(["src/**"])
        assert matcher.matches("src/file.py") is True
        assert matcher.matches("src/subdir/file.py") is True
        assert matcher.matches("lib/file.py") is False

    def test_matches_multiple_patterns(self):
        """Test matching against multiple patterns"""
        matcher = PatternMatcher(["*.py", "*.js", "docs/**"])
        assert matcher.matches("test.py") is True
        assert matcher.matches("test.js") is True
        assert matcher.matches("docs/guide.md") is True
        assert matcher.matches("test.go") is False

    def test_filter_files_empty_list(self):
        """Test filtering empty file list"""
        matcher = PatternMatcher(["*.py"])
        result = matcher.filter_files([])
        assert result == set()

    def test_filter_files_no_matches(self):
        """Test filtering when no files match"""
        matcher = PatternMatcher(["*.py"])
        result = matcher.filter_files(["test.js", "main.go", "README.md"])
        assert result == set()

    def test_filter_files_some_matches(self):
        """Test filtering when some files match"""
        matcher = PatternMatcher(["*.py"])
        result = matcher.filter_files(["test.py", "test.js", "main.py", "README.md"])
        assert result == {"test.py", "main.py"}

    def test_filter_files_all_matches(self):
        """Test filtering when all files match"""
        matcher = PatternMatcher(["**/*"])
        result = matcher.filter_files(["test.py", "src/main.py", "docs/README.md"])
        assert len(result) == 3


class TestMatchFilesToLabels:
    """Test cases for match_files_to_labels function"""

    def test_empty_files(self):
        """Test with empty file list"""
        rules = {"python": ["*.py"], "docs": ["*.md"]}
        labels = match_files_to_labels([], rules)
        assert labels == set()

    def test_empty_rules(self):
        """Test with empty rules"""
        labels = match_files_to_labels(["test.py"], {})
        assert labels == set()

    def test_no_matches(self):
        """Test when no files match any rules"""
        rules = {"python": ["*.py"], "docs": ["*.md"]}
        labels = match_files_to_labels(["test.go", "main.rs"], rules)
        assert labels == set()

    def test_single_label_match(self):
        """Test matching single label"""
        rules = {"python": ["*.py"], "docs": ["*.md"]}
        labels = match_files_to_labels(["test.py"], rules)
        assert labels == {"python"}

    def test_multiple_labels_match(self):
        """Test matching multiple labels"""
        rules = {
            "python": ["*.py"],
            "docs": ["*.md"],
            "tests": ["*test*.py"],
        }
        labels = match_files_to_labels(["test_main.py"], rules)
        assert labels == {"python", "tests"}

    def test_multiple_files_single_label(self):
        """Test multiple files matching same label"""
        rules = {"python": ["*.py"]}
        labels = match_files_to_labels(["main.py", "test.py", "util.py"], rules)
        assert labels == {"python"}

    def test_multiple_files_multiple_labels(self):
        """Test multiple files matching different labels"""
        rules = {
            "python": ["*.py"],
            "docs": ["*.md"],
            "frontend": ["*.tsx", "*.jsx"],
        }
        labels = match_files_to_labels(["main.py", "README.md", "App.tsx"], rules)
        assert labels == {"python", "docs", "frontend"}

    def test_wildcard_patterns(self):
        """Test with wildcard patterns"""
        rules = {
            "backend": ["src/api/**"],
            "frontend": ["src/components/**"],
        }
        labels = match_files_to_labels(["src/api/users.py", "src/api/auth/login.py"], rules)
        assert labels == {"backend"}

    def test_nested_paths(self):
        """Test with deeply nested paths"""
        rules = {"python": ["**/*.py"]}
        labels = match_files_to_labels(["deep/nested/path/to/file.py"], rules)
        assert labels == {"python"}

    def test_complex_patterns(self):
        """Test with complex pattern combinations"""
        rules = {
            "documentation": ["**/*.md", "docs/**"],
            "python": ["**/*.py"],
            "tests": ["**/test_*.py", "**/*_test.py", "tests/**"],
            "ci": [".github/**", "*.yml"],
        }
        labels = match_files_to_labels(
            [
                "README.md",
                "src/main.py",
                "tests/test_main.py",
                ".github/workflows/ci.yml",
            ],
            rules,
        )
        assert labels == {"documentation", "python", "tests", "ci"}

    def test_rule_with_empty_patterns(self):
        """Test rule with empty pattern list"""
        rules = {
            "python": ["*.py"],
            "empty": [],
            "docs": ["*.md"],
        }
        labels = match_files_to_labels(["test.py", "README.md"], rules)
        assert labels == {"python", "docs"}
        assert "empty" not in labels

    def test_case_sensitivity(self):
        """Test case sensitivity in pattern matching"""
        rules = {"readme": ["README.md"]}
        labels = match_files_to_labels(["README.md"], rules)
        assert labels == {"readme"}

        # Different case should not match
        labels = match_files_to_labels(["readme.md"], rules)
        assert labels == set()

    def test_edge_case_root_files(self):
        """Test matching files at root level"""
        rules = {"root_config": ["*.yml", "*.yaml"]}
        labels = match_files_to_labels(["config.yml", "docker-compose.yaml"], rules)
        assert labels == {"root_config"}

    def test_edge_case_special_characters(self):
        """Test files with special characters"""
        rules = {"python": ["*.py"]}
        labels = match_files_to_labels(["test-file.py", "test_file.py"], rules)
        assert labels == {"python"}
