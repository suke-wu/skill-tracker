# Contributing to skill-tracker

## Commit Convention

We use [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <description>
```

### Types

| Type | Usage |
|------|-------|
| `feat` | New feature |
| `fix` | Bug fix |
| `docs` | Documentation changes |
| `refactor` | Code refactoring (no behavior change) |
| `perf` | Performance improvement |
| `test` | Adding or updating tests |
| `chore` | Build, dependencies, maintenance |

### Examples

```
feat: add weekly trend command
fix(collector): handle empty stdin gracefully
docs: update installation instructions
refactor(db): simplify query builder
```

## Branch Strategy

We use **GitHub Flow**:

- `main` — stable branch, always deployable
- Feature branches: `feat/<short-description>`
- Fix branches: `fix/<short-description>`
- Merge via PR (or direct merge for small changes)

## Versioning

We follow [Semantic Versioning](https://semver.org/): `MAJOR.MINOR.PATCH`

- **PATCH** — bug fixes, no API changes
- **MINOR** — new features, backward compatible
- **MAJOR** — breaking changes

Tags are created on `main` with `v` prefix:

```bash
git tag -a v0.1.0 -m "v0.1.0: initial release"
git push origin v0.1.0
```

## Development Setup

```bash
git clone https://github.com/suke-wu/skill-tracker.git
cd skill-tracker
ln -s "$(pwd)/skill-tracker" ~/.local/bin/skill-tracker
skill-tracker init -g
```

## Requirements

- Python 3.6+ (no external dependencies)
- Claude Code
