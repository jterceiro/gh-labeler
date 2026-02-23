# GitHub Token

You need a GitHub personal access token with permission to read PRs and add labels.

## Creating a token

1. GitHub → **Settings** → **Developer settings** → **Personal access tokens** → **Tokens (classic)**
2. **Generate new token (classic)**
3. Scopes:
   - **repo** (full control of private repos), or
   - **public_repo** (for public repos only)
4. Generate and copy the token.

## Security

- **Do not** commit the token to the repository.
- Use environment variables (`GITHUB_TOKEN`) or your CI’s secret storage.
- In GitHub Actions, `github.token` is provided automatically; use it unless you need a different scope.
