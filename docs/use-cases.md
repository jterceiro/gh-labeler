# Use Cases

## GitHub Action (recommended)

Minimal workflow:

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
      - uses: jterceiro/gh-labeler@v1
```

See [Usage - Action](usage-action.md) for full options.

## Local development

Test rules without applying labels:

```bash
gh-labeler --repo myorg/myrepo --pr 123 --dry-run --verbose
```

## CI/CD as CLI (alternative)

Use the CLI in a workflow instead of the action:

```yaml
name: "Pull Request Labeler"
on: [pull_request_target]

permissions:
  contents: read
  pull-requests: write
  issues: write

jobs:
  label:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.x'
      - name: Install gh-labeler
        run: |
          pip install PyGithub pathspec PyYAML
          pip install -e .
      - name: Run labeler
        run: gh-labeler --repo ${{ github.repository }} --pr ${{ github.event.pull_request.number }}
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

If the config is not in the repo root: `--config .github/labeler.yml`

## Automation scripts

Use gh-labeler as a library:

```python
from gh_labeler.config import ConfigParser
from gh_labeler.github_client import GitHubClient
from gh_labeler.matcher import match_files_to_labels

config = ConfigParser('labeler.yml')
rules = config.load()

client = GitHubClient('your_token')
files = client.get_pr_files('owner/repo', 123)
labels = match_files_to_labels(files, rules)

# create_missing=True to create labels that don't exist
client.apply_labels('owner/repo', 123, labels)
```

See the [examples/](../examples/) directory for runnable scripts.
