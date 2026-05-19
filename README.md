# skill-tracker

Claude Code skill usage monitoring tool. Track which skills your AI uses, how often, and across which projects.

<p align="center">
  <a href="README.md">English</a> &bull;
  <a href="README_zh.md">中文</a>
</p>

## How It Works

```
Claude Code calls a Skill
  → PostToolUse hook fires
    → skill-tracker collect captures the call
      → Stores in local SQLite database
        → You view stats anytime
```

## Installation

```bash
# Clone and link
git clone https://github.com/suke-wu/skill-tracker.git
cd skill-tracker
ln -s "$(pwd)/skill-tracker" ~/.local/bin/skill-tracker

# Or use curl (once published)
# curl -fsSL https://raw.githubusercontent.com/suke-wu/skill-tracker/main/install.sh | sh

# Register the hook
skill-tracker init -g

# Restart Claude Code
```

## Usage

```bash
# View overall statistics
skill-tracker stats

# Top 10 most-used skills
skill-tracker top

# Top 5
skill-tracker top 5

# Recent calls
skill-tracker recent

# Daily trend
skill-tracker daily

# Weekly trend
skill-tracker weekly

# Usage by project
skill-tracker by-project

# Usage by source type (plugin/global/project)
skill-tracker by-type

# Generate HTML report (opens in browser)
skill-tracker html

# JSON output (all commands)
skill-tracker stats --format json

# Filter by project
skill-tracker stats --project /path/to/project

# Filter by date range
skill-tracker stats --from 2026-05-01 --to 2026-05-15
```

## Example Output

```
$ skill-tracker stats

Skill Tracker - Usage Overview
==================================================
Total calls:       42
Unique skills:     8
Unique projects:   3
First call:        2026-05-15
Last call:         2026-05-19

By Type:
  plugin          21 (50%) █████████░░░░░░░░░░░
  global          14 (33%) ██████░░░░░░░░░░░░░░░
  project          7 (17%) ███░░░░░░░░░░░░░░░░░░
```

## Architecture

```
skill-tracker/
├── skill-tracker              # CLI entry point
├── src/
│   ├── db.py                  # SQLite operations
│   ├── collector.py           # Hook data collection
│   ├── stats.py               # Statistics queries
│   ├── render.py              # Terminal ASCII rendering
│   ├── html_report.py         # HTML report generation
│   └── init_install.py        # Init/uninstall commands
├── install.sh                 # One-line installer
└── openspec/                  # Design documents
```

**Data storage:** OS standard paths (macOS: `~/Library/Application Support/skill-tracker/usage.db`, Linux: `~/.local/share/skill-tracker/usage.db`)

**Auto-cleanup:** Records older than 90 days are automatically purged.

## Uninstall

```bash
skill-tracker uninstall -g          # Remove hook
skill-tracker uninstall -g --purge  # Also delete database
```

## Requirements

- Python 3.6+ (no external dependencies)
- Claude Code

## License

MIT
