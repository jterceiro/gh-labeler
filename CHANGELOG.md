# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Support for labeling based on PR title/body content: `content: [regex, ...]` rules, matched case-insensitively (e.g. `finops`, `FinOps`, `FINOPS`)

## [1.0.0] - (initial release)

### Added

- CLI tool for labeling GitHub PRs based on file patterns (`labeler.yml`)
- Reusable GitHub Action (`jterceiro/gh-labeler`)
- Glob pattern matching via pathspec (gitwildmatch)
- Validation of label names (length, no control characters)
- Option to create missing labels (`--create-missing-labels`)
- Support for YAML config with `any`/`all` keys in pattern definitions
