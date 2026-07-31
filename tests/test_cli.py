"""
Unit tests for CLI module with mocked GitHubClient
"""

from unittest.mock import MagicMock, patch

import pytest

from gh_labeler.cli import (
    get_github_token,
    labels_from_branch_patterns,
    labels_from_content_patterns,
    run_labeler,
    run_suggest,
    validate_repo_format,
)


class TestGetGitHubToken:
    """Test cases for get_github_token function"""

    def test_token_from_args(self):
        """Test getting token from command line args"""
        args = MagicMock()
        args.token = "ghp_test_token"

        token = get_github_token(args)
        assert token == "ghp_test_token"

    def test_token_from_env(self):
        """Test getting token from environment variable"""
        args = MagicMock()
        args.token = None

        with patch.dict("os.environ", {"GITHUB_TOKEN": "ghp_env_token"}):
            token = get_github_token(args)
            assert token == "ghp_env_token"

    def test_args_token_overrides_env(self):
        """Test that args token takes precedence over env token"""
        args = MagicMock()
        args.token = "ghp_args_token"

        with patch.dict("os.environ", {"GITHUB_TOKEN": "ghp_env_token"}):
            token = get_github_token(args)
            assert token == "ghp_args_token"

    def test_no_token_raises_error(self):
        """Test that missing token raises ValueError"""
        args = MagicMock()
        args.token = None

        with patch.dict("os.environ", {}, clear=True):
            with pytest.raises(ValueError, match="GitHub token is required"):
                get_github_token(args)


class TestLabelsFromBranchPatterns:
    """Test cases for labels_from_branch_patterns function"""

    def test_matching_regex(self):
        rules = {"bug": ["^fix/.*", ".*fix$"], "feature": ["^feat/.*"]}
        assert labels_from_branch_patterns("fix/typo", rules) == {"bug"}
        assert labels_from_branch_patterns("feat/add-button", rules) == {"feature"}
        assert labels_from_branch_patterns("somethingfix", rules) == {"bug"}

    def test_no_match(self):
        rules = {"feature": ["^feat/.*"]}
        assert labels_from_branch_patterns("main", rules) == set()
        assert labels_from_branch_patterns("release/1.0", rules) == set()

    def test_empty_branch_or_rules(self):
        assert labels_from_branch_patterns("", {"feat": ["^feat/"]}) == set()
        assert labels_from_branch_patterns("feat/foo", {}) == set()

    def test_multiple_labels_match(self):
        rules = {"bug": [".*fix.*"], "feature": [".*feat.*"]}
        assert labels_from_branch_patterns("fix/feat-thing", rules) == {"bug", "feature"}


class TestLabelsFromContentPatterns:
    """Test cases for labels_from_content_patterns function"""

    def test_matching_regex_in_title(self):
        rules = {"finops": ["finops"]}
        assert labels_from_content_patterns("Add FinOps report", "", rules) == {"finops"}

    def test_matching_regex_in_body(self):
        rules = {"finops": ["finops"]}
        assert labels_from_content_patterns("Some PR", "This affects FINOPS costs", rules) == {
            "finops"
        }

    def test_case_insensitive_matching(self):
        rules = {"finops": ["finops"]}
        for variant in ["finops", "FinOps", "FINOPS", "FiNoPs"]:
            assert labels_from_content_patterns(variant, "", rules) == {"finops"}

    def test_no_match(self):
        rules = {"finops": ["finops"]}
        assert labels_from_content_patterns("Fix typo", "Nothing relevant here", rules) == set()

    def test_empty_title_body_or_rules(self):
        assert labels_from_content_patterns("", "", {"finops": ["finops"]}) == set()
        assert labels_from_content_patterns("finops", "", {}) == set()

    def test_multiple_labels_match(self):
        rules = {"finops": ["finops"], "security": ["security"]}
        assert labels_from_content_patterns("FinOps and security review", "", rules) == {
            "finops",
            "security",
        }

    def test_invalid_regex_is_skipped(self):
        rules = {"broken": ["(unclosed"], "finops": ["finops"]}
        assert labels_from_content_patterns("finops update", "", rules) == {"finops"}


class TestValidateRepoFormat:
    """Test cases for validate_repo_format function"""

    def test_valid_repo_format(self):
        """Test valid repository format"""
        assert validate_repo_format("owner/repo") is True
        assert validate_repo_format("octocat/hello-world") is True
        assert validate_repo_format("my-org/my-repo") is True

    def test_invalid_no_slash(self):
        """Test invalid format without slash"""
        with pytest.raises(ValueError, match="Invalid repository format"):
            validate_repo_format("ownerrepo")

    def test_invalid_empty_owner(self):
        """Test invalid format with empty owner"""
        with pytest.raises(ValueError, match="Invalid repository format"):
            validate_repo_format("/repo")

    def test_invalid_empty_repo(self):
        """Test invalid format with empty repo"""
        with pytest.raises(ValueError, match="Invalid repository format"):
            validate_repo_format("owner/")

    def test_invalid_multiple_slashes(self):
        """Test invalid format with multiple slashes"""
        with pytest.raises(ValueError, match="Invalid repository format"):
            validate_repo_format("owner/repo/extra")


class TestRunLabeler:
    """Test cases for run_labeler function with mocked GitHubClient"""

    @patch("gh_labeler.cli.GitHubClient")
    @patch("gh_labeler.cli.ConfigParser")
    def test_run_labeler_success(self, mock_config_parser, mock_github_client):
        """Test successful labeler run"""
        # Mock configuration
        mock_parser = MagicMock()
        mock_parser.load.return_value = {
            "python": ["**/*.py"],
            "docs": ["**/*.md"],
        }
        mock_config_parser.return_value = mock_parser

        # Mock GitHub client
        mock_client = MagicMock()
        mock_client.get_pr_info.return_value = {
            "title": "Test PR",
            "author": "testuser",
            "state": "open",
            "head_ref": "main",
            "files_changed": 2,
        }
        mock_client.get_pr_files.return_value = ["main.py", "README.md"]
        mock_github_client.return_value = mock_client
        mock_parser.get_branch_rules.return_value = {}
        mock_parser.get_content_rules.return_value = {}

        result = run_labeler(
            token="ghp_test",
            repo="owner/repo",
            pr_number=1,
            config_path="labeler.yml",
            dry_run=False,
            verbose=False,
        )

        assert result == 0
        mock_client.apply_labels.assert_called_once()
        call_args = mock_client.apply_labels.call_args
        assert call_args[0][0] == "owner/repo"
        assert call_args[0][1] == 1
        assert "python" in call_args[0][2]
        assert "docs" in call_args[0][2]

    @patch("gh_labeler.cli.GitHubClient")
    @patch("gh_labeler.cli.ConfigParser")
    def test_run_labeler_dry_run(self, mock_config_parser, mock_github_client):
        """Test dry run mode doesn't apply labels"""
        # Mock configuration
        mock_parser = MagicMock()
        mock_parser.load.return_value = {"python": ["**/*.py"]}
        mock_config_parser.return_value = mock_parser

        # Mock GitHub client
        mock_client = MagicMock()
        mock_client.get_pr_info.return_value = {
            "title": "Test PR",
            "author": "testuser",
            "state": "open",
            "head_ref": "feat/foo",
            "files_changed": 1,
        }
        mock_client.get_pr_files.return_value = ["main.py"]
        mock_github_client.return_value = mock_client
        mock_parser.get_branch_rules.return_value = {}
        mock_parser.get_content_rules.return_value = {}

        result = run_labeler(
            token="ghp_test",
            repo="owner/repo",
            pr_number=1,
            config_path="labeler.yml",
            dry_run=True,
            verbose=False,
        )

        assert result == 0
        mock_client.apply_labels.assert_not_called()

    @patch("gh_labeler.cli.GitHubClient")
    @patch("gh_labeler.cli.ConfigParser")
    def test_run_labeler_no_matches(self, mock_config_parser, mock_github_client):
        """Test when no labels match"""
        # Mock configuration
        mock_parser = MagicMock()
        mock_parser.load.return_value = {"python": ["**/*.py"]}
        mock_config_parser.return_value = mock_parser

        # Mock GitHub client
        mock_client = MagicMock()
        mock_client.get_pr_info.return_value = {
            "title": "Test PR",
            "author": "testuser",
            "state": "open",
            "head_ref": "main",
            "files_changed": 1,
        }
        mock_client.get_pr_files.return_value = ["main.go"]
        mock_github_client.return_value = mock_client
        mock_parser.get_branch_rules.return_value = {}
        mock_parser.get_content_rules.return_value = {}

        result = run_labeler(
            token="ghp_test",
            repo="owner/repo",
            pr_number=1,
            config_path="labeler.yml",
            dry_run=False,
            verbose=False,
        )

        assert result == 0
        mock_client.apply_labels.assert_not_called()

    @patch("gh_labeler.cli.GitHubClient")
    @patch("gh_labeler.cli.ConfigParser")
    def test_run_labeler_adds_label_from_branch_regex(self, mock_config_parser, mock_github_client):
        """Test that branch name matching regex adds corresponding label"""
        mock_parser = MagicMock()
        mock_parser.load.return_value = {"python": ["**/*.py"]}
        mock_parser.get_branch_rules.return_value = {
            "feature": ["^feat/.*", "^feature/.*"],
        }
        mock_parser.get_content_rules.return_value = {}
        mock_config_parser.return_value = mock_parser

        mock_client = MagicMock()
        mock_client.get_pr_info.return_value = {
            "title": "Test PR",
            "author": "testuser",
            "state": "open",
            "head_ref": "feat/add-button",
            "files_changed": 1,
        }
        mock_client.get_pr_files.return_value = ["main.go"]  # no file-based match
        mock_github_client.return_value = mock_client

        result = run_labeler(
            token="ghp_test",
            repo="owner/repo",
            pr_number=1,
            config_path="labeler.yml",
            dry_run=False,
            verbose=False,
        )

        assert result == 0
        mock_client.apply_labels.assert_called_once()
        labels = mock_client.apply_labels.call_args[0][2]
        assert labels == {"feature"}

    @patch("gh_labeler.cli.GitHubClient")
    @patch("gh_labeler.cli.ConfigParser")
    def test_run_labeler_adds_label_from_content_match(
        self, mock_config_parser, mock_github_client
    ):
        """Test that PR title/body content matching regex adds corresponding label"""
        mock_parser = MagicMock()
        mock_parser.load.return_value = {"python": ["**/*.py"]}
        mock_parser.get_branch_rules.return_value = {}
        mock_parser.get_content_rules.return_value = {"finops": ["finops"]}
        mock_config_parser.return_value = mock_parser

        mock_client = MagicMock()
        mock_client.get_pr_info.return_value = {
            "title": "Add FinOps dashboard",
            "body": "Tracks cloud spend",
            "author": "testuser",
            "state": "open",
            "head_ref": "main",
            "files_changed": 1,
        }
        mock_client.get_pr_files.return_value = ["main.go"]  # no file-based match
        mock_github_client.return_value = mock_client

        result = run_labeler(
            token="ghp_test",
            repo="owner/repo",
            pr_number=1,
            config_path="labeler.yml",
            dry_run=False,
            verbose=False,
        )

        assert result == 0
        mock_client.apply_labels.assert_called_once()
        labels = mock_client.apply_labels.call_args[0][2]
        assert labels == {"finops"}

    @patch("gh_labeler.cli.GitHubClient")
    @patch("gh_labeler.cli.ConfigParser")
    def test_run_labeler_strips_refs_heads_prefix_for_branch_labels(
        self, mock_config_parser, mock_github_client
    ):
        """Test that head_ref like refs/heads/fix/test is normalized so branch regex still matches"""
        mock_parser = MagicMock()
        mock_parser.load.return_value = {}
        mock_parser.get_branch_rules.return_value = {"bug": ["^fix/.*"]}
        mock_parser.get_content_rules.return_value = {}
        mock_config_parser.return_value = mock_parser

        mock_client = MagicMock()
        mock_client.get_pr_info.return_value = {
            "title": "Fix",
            "author": "user",
            "state": "open",
            "head_ref": "refs/heads/fix/test",
            "files_changed": 0,
        }
        mock_client.get_pr_files.return_value = []
        mock_github_client.return_value = mock_client

        result = run_labeler(
            token="ghp_test",
            repo="owner/repo",
            pr_number=1,
            config_path="labeler.yml",
            dry_run=False,
            verbose=False,
        )

        assert result == 0
        mock_client.apply_labels.assert_called_once()
        labels = mock_client.apply_labels.call_args[0][2]
        assert labels == {"bug"}

    @patch("gh_labeler.cli.GitHubClient")
    @patch("gh_labeler.cli.ConfigParser")
    def test_run_labeler_create_missing_labels_passed_to_client(
        self, mock_config_parser, mock_github_client
    ):
        """Test that create_missing_labels=True is passed to apply_labels"""
        mock_parser = MagicMock()
        mock_parser.load.return_value = {"python": ["**/*.py"]}
        mock_config_parser.return_value = mock_parser

        mock_client = MagicMock()
        mock_client.get_pr_info.return_value = {
            "title": "Test PR",
            "author": "testuser",
            "state": "open",
            "head_ref": "main",
            "files_changed": 1,
        }
        mock_client.get_pr_files.return_value = ["main.py"]
        mock_github_client.return_value = mock_client
        mock_parser.get_branch_rules.return_value = {}
        mock_parser.get_content_rules.return_value = {}

        result = run_labeler(
            token="ghp_test",
            repo="owner/repo",
            pr_number=1,
            config_path="labeler.yml",
            dry_run=False,
            verbose=False,
            create_missing_labels=True,
        )

        assert result == 0
        mock_client.apply_labels.assert_called_once()
        call_args = mock_client.apply_labels.call_args[0]
        assert call_args[3] is True  # create_missing_labels passed as 4th positional

    @patch("gh_labeler.cli.ConfigParser")
    def test_run_labeler_invalid_repo_format(self, mock_config_parser):
        """Test with invalid repository format"""
        result = run_labeler(
            token="ghp_test",
            repo="invalid-repo",
            pr_number=1,
            config_path="labeler.yml",
            dry_run=False,
            verbose=False,
        )

        assert result == 1

    @patch("gh_labeler.cli.ConfigParser")
    def test_run_labeler_config_not_found(self, mock_config_parser):
        """Test with non-existent config file"""
        mock_parser = MagicMock()
        mock_parser.load.side_effect = FileNotFoundError("Config not found")
        mock_config_parser.return_value = mock_parser

        result = run_labeler(
            token="ghp_test",
            repo="owner/repo",
            pr_number=1,
            config_path="nonexistent.yml",
            dry_run=False,
            verbose=False,
        )

        assert result == 1


class TestRunSuggest:
    """Test run_suggest command."""

    def test_run_suggest_returns_zero_and_prints_yaml(self, tmp_path):
        (tmp_path / "foo.py").write_text("")
        result = run_suggest(path=str(tmp_path), output_path=None)
        assert result == 0

    def test_run_suggest_with_output_file(self, tmp_path):
        (tmp_path / "bar.md").write_text("")
        out = tmp_path / "out.yml"
        result = run_suggest(path=str(tmp_path), output_path=str(out))
        assert result == 0
        assert out.exists()
        assert "documentation" in out.read_text()
