# Contributing to gh-labeler

Thank you for your interest in contributing. This document explains how to get set up and submit changes.

## Development setup

1. **Clone and install**

   ```bash
   git clone https://github.com/jterceiro/gh-labeler.git
   cd gh-labeler
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   pip install -e .
   ```

2. **Install pre-commit hooks (recommended)**

   ```bash
   pip install pre-commit
   pre-commit install
   ```

   This will run black, isort, flake8, and mypy on staged files before each commit.

## Running checks locally

Before opening a pull request, ensure all checks pass:

```bash
# Format code
black src/ tests/ examples/
isort src/ tests/ examples/

# Lint and style
flake8 src/ tests/ examples/ --max-line-length=100 --max-complexity=10

# Type check
mypy src/ --ignore-missing-imports --no-strict-optional

# Tests
pytest tests/ -v
```

The same checks run in CI on every push and pull request.

## Pull request process

1. Open an issue to discuss larger changes, or go ahead with a small fix.
2. Create a branch from `main` and make your changes.
3. Ensure tests pass and code is formatted (see above).
4. Open a pull request with a clear description of the change.
5. Address any review feedback. Once approved, a maintainer will merge.

## Code style

- **Formatting**: black (line length 100), isort (profile black).
- **Linting**: flake8; keep complexity low where possible.
- **Types**: mypy is used; type hints are appreciated for new code.

## Questions

If something is unclear, open a discussion or an issue and we’ll help.
