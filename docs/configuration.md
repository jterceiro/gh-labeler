# Configuration

Create a `labeler.yml` file in your repository root (or pass its path with `--config`). Label names must exist in the repo, or use `--create-missing-labels` (CLI) / `create-missing-labels: 'true'` (Action) to create them.

## Labels from branch name (regex)

You can add labels when the PR branch name matches a regex. Each label can have a `branch` entry with a list of regex patterns; if any pattern matches the branch name, that label is applied.

```yaml
# Only branch patterns (no file patterns)
bug:
  - branch: ['^fix/.*', '^bugfix/.*', '.*fix$']
feature:
  - branch: ['^feat/.*', '^feature/.*']

# Mix file patterns and branch patterns for the same label
documentation:
  - '*.md'
  - 'docs/**/*'
  - branch: ['^doc/.*', '^docs/.*']
```

- Branch `fix/typo` or `bugfix/123` → label `bug`
- Branch `feat/add-button` or `feature/new-api` → label `feature`
- Branch `main` → no label from these rules

Patterns use Python’s `re` (regex); invalid patterns are skipped. These labels are added in addition to any labels from file patterns.

## Labels from PR title/body (content)

You can add labels when the PR title or body matches a regex, matched **case-insensitively**. Each label can have a `content` entry with a list of regex patterns; if any pattern matches the title or body, that label is applied.

```yaml
# Only content patterns (no file patterns)
finops:
  - content: ['finops']

# Mix file patterns and content patterns for the same label
security:
  - 'src/auth/**/*'
  - content: ['\bsecurity\b', 'CVE-\d+']
```

- Title or body containing `FinOps`, `finops`, or `FINOPS` → label `finops`
- Title or body containing `Security` or `CVE-1234` → label `security`

Patterns use Python's `re` (regex) and are matched against `"{title}\n{body}"`; invalid patterns are skipped. These labels are added in addition to any labels from file patterns and branch name.

## Basic format (file patterns)

```yaml
# Label name -> glob patterns
documentation:
  - '*.md'
  - 'docs/**/*'

python:
  - '**/*.py'

frontend:
  - 'src/components/**/*'
  - '**/*.css'

tests:
  - 'test/**/*'
  - '**/*.test.js'
```

## Pattern syntax

The tool uses [pathspec](https://github.com/cpburnz/python-pathspec) with **gitwildmatch** (same as `.gitignore`):

| Pattern | Meaning |
|--------|--------|
| `*` | Any characters except `/` |
| `**` | Any characters including `/` |
| `?` | Any single character |
| `[abc]` | Any character in the set |
| `**/*.js` | All JS files in any directory |
| `src/**/*` | All files under `src/` |

## Label rules

- Names are validated before calling the API (max 50 chars, no control characters, no leading/trailing spaces).
- Invalid names in `labeler.yml` cause the tool to fail with a clear error.
