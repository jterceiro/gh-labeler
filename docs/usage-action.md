# Using the GitHub Action

The easiest way to use gh-labeler is as a reusable GitHub Action.

## Minimal workflow

```yaml
name: "Pull Request Labeler"
on:
  pull_request:
    types: [opened, synchronize, reopened]

permissions:
  contents: read
  pull-requests: write
  issues: write

jobs:
  label:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Label PR
        uses: jterceiro/gh-labeler@v1
        with:
          config-path: 'labeler.yml'  # optional
```

**Permissions:** Labels are applied via the GitHub Issues API, so the workflow needs `issues: write` (in addition to `contents: read` and `pull-requests: write`).

**Note:** The action is designed for workflows triggered by `pull_request`. The defaults for `repo` and `pr-number` come from that event. If you use it in another event (e.g. `workflow_dispatch`), pass `repo` and `pr-number` explicitly.

## Action inputs

| Input | Description | Default |
|-------|-------------|---------|
| `repo` | Repository in format `owner/repo` | `${{ github.repository }}` |
| `pr-number` | Pull request number | `${{ github.event.pull_request.number }}` |
| `config-path` | Path to labeler.yml | `labeler.yml` |
| `token` | GitHub token | `${{ github.token }}` |
| `dry-run` | Show labels without applying (true/false) | `false` |
| `verbose` | Verbose output (true/false) | `false` |
| `create-missing-labels` | Create labels if missing (true/false) | `false` |

## Examples

Basic (all defaults):

```yaml
- uses: jterceiro/gh-labeler@v1
```

Custom config path:

```yaml
- uses: jterceiro/gh-labeler@v1
  with:
    config-path: '.github/labeler.yml'
```

Dry run:

```yaml
- uses: jterceiro/gh-labeler@v1
  with:
    dry-run: 'true'
    verbose: 'true'
```

Specific ref:

```yaml
- uses: jterceiro/gh-labeler@main
```

Custom token:

```yaml
- uses: jterceiro/gh-labeler@v1
  with:
    token: ${{ secrets.CUSTOM_GITHUB_TOKEN }}
```

Complete workflow:

```yaml
name: "Pull Request Labeler"
on:
  pull_request:
    types: [opened, synchronize, reopened]

permissions:
  contents: read
  pull-requests: write
  issues: write

jobs:
  label:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Label PR based on file changes
        uses: jterceiro/gh-labeler@v1
        with:
          config-path: '.github/labeler.yml'
          verbose: 'true'
```
