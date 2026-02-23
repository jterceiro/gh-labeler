"""
Tests for the suggest module (labeler.yml suggestion from repo structure).
"""

import tempfile
from pathlib import Path

import yaml

from gh_labeler.suggest import get_repo_files, suggest_labeler_config, suggest_labeler_yml


class TestGetRepoFiles:
    """Test get_repo_files with and without git."""

    def test_empty_dir_returns_empty_list(self):
        with tempfile.TemporaryDirectory() as d:
            assert get_repo_files(d) == []

    def test_dir_with_files_no_git(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "foo.txt").write_text("x")
            (Path(d) / "bar.md").write_text("y")
            paths = get_repo_files(d)
            assert set(paths) == {"foo.txt", "bar.md"}

    def test_nested_dir_no_git(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "src" / "a.py").parent.mkdir(parents=True)
            (Path(d) / "src" / "a.py").write_text("")
            paths = get_repo_files(d)
            assert "src/a.py" in paths


class TestSuggestLabelerConfig:
    """Test suggest_labeler_config only suggests labels that match files."""

    def test_empty_repo_returns_empty_config(self):
        with tempfile.TemporaryDirectory() as d:
            assert suggest_labeler_config(d) == {}

    def test_python_files_suggest_python_label(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "main.py").write_text("")
            config = suggest_labeler_config(d)
            assert "python" in config
            assert "**/*.py" in config["python"]

    def test_md_and_docs_suggest_documentation(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "README.md").write_text("")
            (Path(d) / "docs" / "api.md").parent.mkdir(parents=True)
            (Path(d) / "docs" / "api.md").write_text("")
            config = suggest_labeler_config(d)
            assert "documentation" in config
            assert "**/*.md" in config["documentation"]
            assert "docs/**" in config["documentation"]

    def test_tests_dir_suggests_tests_label(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "tests" / "test_foo.py").parent.mkdir(parents=True)
            (Path(d) / "tests" / "test_foo.py").write_text("")
            config = suggest_labeler_config(d)
            assert "tests" in config

    def test_only_suggests_labels_that_match(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "main.py").write_text("")
            config = suggest_labeler_config(d)
            assert "python" in config
            assert "rust" not in config
            assert "go" not in config


class TestSuggestLabelerYml:
    """Test suggest_labeler_yml output format and --output."""

    def test_output_is_valid_yaml(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "x.py").write_text("")
            content = suggest_labeler_yml(d)
            parsed = yaml.safe_load(content)
            assert isinstance(parsed, dict)
            assert "python" in parsed
            assert isinstance(parsed["python"], list)

    def test_output_to_file(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "x.py").write_text("")
            out_file = Path(d) / "labeler.suggested.yml"
            suggest_labeler_yml(d, output_path=str(out_file))
            assert out_file.exists()
            parsed = yaml.safe_load(out_file.read_text())
            assert "python" in parsed
