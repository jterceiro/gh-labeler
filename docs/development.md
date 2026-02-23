# Development

## Project structure

```
gh-labeler/
├── action.yml                # Reusable GitHub Action definition
├── src/gh_labeler/            # Main package
├── tests/                    # Pytest unit tests
├── examples/                 # Runnable usage examples
├── docs/                     # Documentation
├── .github/workflows/        # CI and example workflow
├── labeler.yml               # Label rules for this repo
├── requirements.txt
├── requirements-dev.txt
├── setup.py
└── pyproject.toml
```

## Requirements

- Python 3.8+
- PyGithub >= 2.1.1
- pathspec >= 0.11.2
- PyYAML >= 6.0.1

## Setup

```bash
git clone https://github.com/jterceiro/gh-labeler.git
cd gh-labeler

pip install -r requirements.txt
pip install -r requirements-dev.txt
pip install -e .

# Optional: pre-commit hooks
pip install pre-commit && pre-commit install
```

## Code quality

- **black** — formatting (line length 100)
- **isort** — import sorting (profile black)
- **flake8** — linting
- **mypy** — type checking
- **pytest** — tests

Run checks:

```bash
black src/ tests/ examples/
isort src/ tests/ examples/
flake8 src/ tests/ examples/
mypy src/
pytest tests/ -v
```

## Running tests

```bash
pytest tests/ -v
```

## Examples

```bash
python examples/custom_rules_matching.py   # No token
python examples/label_pr_with_api.py      # Needs GITHUB_TOKEN
```

## CI

On every push and PR, GitHub Actions runs tests (Python 3.8–3.12), flake8, black, isort, and mypy.

See [CONTRIBUTING.md](../CONTRIBUTING.md) for the full contribution guide.
