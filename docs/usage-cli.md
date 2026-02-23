# Command Line Interface

## Suggesting a labeler config

To get a suggested `labeler.yml` from your repository structure (any language or layout), run:

```bash
gh-labeler suggest [path]
```

- **`path`** — Repository root to analyze (default: current directory). No token needed.
- **`--output FILE`, `-o FILE`** — Write the suggested config to a file instead of stdout.

The tool scans the repo (respecting `.gitignore` when possible), detects common dirs and file types (docs, tests, languages, CI, config, etc.), and prints a valid `labeler.yml` you can copy or save and then tweak.

Examples:

```bash
# From the repo root: print suggested config
gh-labeler suggest

# Analyze another directory
gh-labeler suggest /path/to/other-repo

# Save to a file (e.g. to review before replacing labeler.yml)
gh-labeler suggest -o labeler.yml.suggested
```

This is **not** run in CI; use it manually when setting up or adjusting labels.

---

## Basic usage (label a PR)

```bash
gh-labeler --token YOUR_GITHUB_TOKEN --repo owner/repo --pr 123 --config labeler.yml
```

## Arguments

### Required

- **`--repo OWNER/REPO`** — Repository (e.g. `octocat/hello-world`)
- **`--pr NUMBER`** — Pull request number

### Optional

- **`--token TOKEN`** — GitHub token (or set `GITHUB_TOKEN` env var)
- **`--config PATH`** — Path to labeler.yml (default: `labeler.yml`)
- **`--dry-run`** — Show labels without applying
- **`--create-missing-labels`** — Create labels if they don't exist (light gray)
- **`--verbose`, `-v`** — Verbose output
- **`--version`** — Show version

## Environment variables

```bash
export GITHUB_TOKEN=ghp_your_token_here
gh-labeler --repo owner/repo --pr 123
```

## Examples

Basic:

```bash
gh-labeler --token ghp_xxxxx --repo myorg/myrepo --pr 42
```

Custom config:

```bash
gh-labeler --token ghp_xxxxx --repo myorg/myrepo --pr 42 --config .github/labeler.yml
```

Dry run:

```bash
gh-labeler --token ghp_xxxxx --repo myorg/myrepo --pr 42 --dry-run
```

Verbose:

```bash
gh-labeler --token ghp_xxxxx --repo myorg/myrepo --pr 42 --verbose
```

With env token:

```bash
export GITHUB_TOKEN=ghp_xxxxx
gh-labeler --repo myorg/myrepo --pr 42
```

## Summary of commands

| Command | Purpose |
|--------|--------|
| `gh-labeler suggest [path] [-o FILE]` | Suggest `labeler.yml` from repo structure (no token) |
| `gh-labeler --repo OWNER/REPO --pr N [options]` | Label a PR using `labeler.yml` (token required) |
