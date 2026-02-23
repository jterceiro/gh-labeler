# gh-labeler

[![CI](https://github.com/jterceiro/gh-labeler/actions/workflows/ci.yml/badge.svg)](https://github.com/jterceiro/gh-labeler/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

Automatically label GitHub pull requests based on file patterns. Use it as a **GitHub Action** or from the **CLI**.

Uses glob patterns via [pathspec](https://github.com/cpburnz/python-pathspec), validates label names, and can create missing labels on demand.

## Features

- Label PRs from a `labeler.yml` config
- **`gh-labeler suggest`** — suggest a `labeler.yml` from repo structure (any language/repo)
- Glob patterns (gitwildmatch, like `.gitignore`)
- GitHub Action or CLI
- Validates label names; optional `--create-missing-labels`

## Quick start

### As a GitHub Action

```yaml
on: [pull_request]
permissions:
  contents: read
  pull-requests: write
  issues: write
jobs:
  label:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: jterceiro/gh-labeler@v1
```

### From the CLI

```bash
gh-labeler --repo owner/repo --pr 123
# Set GITHUB_TOKEN or use --token
```

[Installation →](docs/installation.md) · [Configuration →](docs/configuration.md)

## Documentation

| Topic | Description |
|-------|-------------|
| [Installation](docs/installation.md) | Install from source or pip |
| [Usage – Action](docs/usage-action.md) | Inputs, examples, workflow options |
| [Usage – CLI](docs/usage-cli.md) | Arguments, env vars, examples |
| [Configuration](docs/configuration.md) | `labeler.yml` format and pattern syntax |
| [GitHub Token](docs/github-token.md) | Creating and using a token |
| [Use Cases](docs/use-cases.md) | Action, CLI in CI, local dev, scripts |
| [Development](docs/development.md) | Project layout, setup, tests, CI |

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT — [LICENSE](LICENSE).
