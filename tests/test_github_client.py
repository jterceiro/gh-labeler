"""
Unit tests for GitHubClient
"""

from io import StringIO
from unittest.mock import Mock, patch

import pytest

from gh_labeler.github_client import GitHubClient


class TestGetExistingLabels:
    """Test get_existing_labels"""

    @patch("gh_labeler.github_client.Github")
    def test_returns_dict_of_label_names_to_colors(self, mock_github):
        """Retrieving existing labels returns name -> color mapping"""
        mock_repo = Mock()
        mock_label_1 = Mock()
        mock_label_1.name = "bug"
        mock_label_1.color = "d73a4a"
        mock_label_2 = Mock()
        mock_label_2.name = "enhancement"
        mock_label_2.color = "a2eeef"
        mock_repo.get_labels.return_value = [mock_label_1, mock_label_2]
        mock_github.return_value.get_repo.return_value = mock_repo

        client = GitHubClient("fake_token")
        labels = client.get_existing_labels("owner/repo")

        assert labels == {"bug": "d73a4a", "enhancement": "a2eeef"}


class TestCreateLabel:
    """Test create_label"""

    @patch("gh_labeler.github_client.Github")
    def test_calls_repo_create_label_with_name_and_color(self, mock_github):
        """Creating a label calls repo.create_label with correct args"""
        mock_repo = Mock()
        mock_github.return_value.get_repo.return_value = mock_repo

        client = GitHubClient("fake_token")
        client.create_label("owner/repo", "new-label", "ff0000")

        mock_repo.create_label.assert_called_once_with(
            name="new-label", color="ff0000", description=""
        )


class TestGetPRInfo:
    """Test get_pr_info"""

    @patch("gh_labeler.github_client.Github")
    def test_returns_body_from_pr(self, mock_github):
        """PR body is included in the returned PRInfo"""
        mock_repo = Mock()
        mock_pr = Mock()
        mock_pr.number = 1
        mock_pr.title = "Add FinOps dashboard"
        mock_pr.body = "Tracks cloud spend"
        mock_pr.state = "open"
        mock_pr.user.login = "testuser"
        mock_pr.head.ref = "main"
        mock_pr.changed_files = 1
        mock_pr.additions = 10
        mock_pr.deletions = 2
        mock_repo.get_pull.return_value = mock_pr
        mock_github.return_value.get_repo.return_value = mock_repo

        client = GitHubClient("fake_token")
        info = client.get_pr_info("owner/repo", 1)

        assert info["body"] == "Tracks cloud spend"

    @patch("gh_labeler.github_client.Github")
    def test_none_body_becomes_empty_string(self, mock_github):
        """A PR with no description (body=None) returns an empty string, not None"""
        mock_repo = Mock()
        mock_pr = Mock()
        mock_pr.number = 1
        mock_pr.title = "No description"
        mock_pr.body = None
        mock_pr.state = "open"
        mock_pr.user.login = "testuser"
        mock_pr.head.ref = "main"
        mock_pr.changed_files = 1
        mock_pr.additions = 1
        mock_pr.deletions = 0
        mock_repo.get_pull.return_value = mock_pr
        mock_github.return_value.get_repo.return_value = mock_repo

        client = GitHubClient("fake_token")
        info = client.get_pr_info("owner/repo", 1)

        assert info["body"] == ""


class TestApplyLabels:
    """Test apply_labels"""

    @patch("gh_labeler.github_client.Github")
    def test_apply_labels_with_existing_labels(self, mock_github):
        """Applying labels when all exist calls set_labels"""
        mock_repo = Mock()
        mock_pr = Mock()
        mock_issue = Mock()
        mock_issue.labels = []

        mock_label_1 = Mock()
        mock_label_1.name = "bug"
        mock_label_1.color = "d73a4a"
        mock_label_2 = Mock()
        mock_label_2.name = "enhancement"
        mock_label_2.color = "a2eeef"
        mock_repo.get_labels.return_value = [mock_label_1, mock_label_2]

        mock_repo.get_pull.return_value = mock_pr
        mock_pr.as_issue.return_value = mock_issue
        mock_github.return_value.get_repo.return_value = mock_repo

        client = GitHubClient("fake_token")
        client.apply_labels("owner/repo", 1, {"bug"}, create_missing=False)

        mock_issue.set_labels.assert_called_once()

    @patch("gh_labeler.github_client.Github")
    def test_apply_labels_missing_labels_no_create_raises(self, mock_github):
        """Applying non-existent labels without create_missing raises ValueError"""
        mock_repo = Mock()
        mock_label = Mock()
        mock_label.name = "bug"
        mock_label.color = "d73a4a"
        mock_repo.get_labels.return_value = [mock_label]
        mock_github.return_value.get_repo.return_value = mock_repo

        client = GitHubClient("fake_token")

        with pytest.raises(ValueError) as exc_info:
            client.apply_labels("owner/repo", 1, {"missing-label"}, create_missing=False)

        error_msg = str(exc_info.value)
        assert "missing-label" in error_msg
        assert "do not exist" in error_msg
        assert "--create-missing-labels" in error_msg

    @patch("gh_labeler.github_client.Github")
    def test_apply_labels_missing_labels_with_create_creates_and_applies(self, mock_github):
        """Applying with create_missing=True creates missing labels and applies"""
        mock_repo = Mock()
        mock_pr = Mock()
        mock_issue = Mock()
        mock_issue.labels = []

        mock_label = Mock()
        mock_label.name = "bug"
        mock_label.color = "d73a4a"
        mock_repo.get_labels.return_value = [mock_label]

        mock_repo.get_pull.return_value = mock_pr
        mock_pr.as_issue.return_value = mock_issue
        mock_github.return_value.get_repo.return_value = mock_repo

        client = GitHubClient("fake_token")

        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            client.apply_labels("owner/repo", 1, {"missing-label"}, create_missing=True)

        mock_repo.create_label.assert_called_once()
        assert "Created missing label: missing-label" in mock_stdout.getvalue()

    @patch("gh_labeler.github_client.Github")
    def test_apply_labels_multiple_missing_raises_with_all_names(self, mock_github):
        """When multiple labels are missing, error message lists them"""
        mock_repo = Mock()
        mock_label = Mock()
        mock_label.name = "bug"
        mock_label.color = "d73a4a"
        mock_repo.get_labels.return_value = [mock_label]
        mock_github.return_value.get_repo.return_value = mock_repo

        client = GitHubClient("fake_token")

        with pytest.raises(ValueError) as exc_info:
            client.apply_labels(
                "owner/repo", 1, {"bug", "missing1", "missing2"}, create_missing=False
            )

        error_msg = str(exc_info.value)
        assert "missing1" in error_msg
        assert "missing2" in error_msg
