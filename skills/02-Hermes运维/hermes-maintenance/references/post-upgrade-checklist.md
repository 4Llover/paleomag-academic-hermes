# Post-Upgrade Feature Discovery Checklist

Template for Hermes version upgrades. Run after `git pull` + `pip install` + service restart.

## Quick Scan

```bash
# Commit count since last tag
cd ~/.hermes/hermes-agent
git describe --tags --abbrev=0 2>/dev/null  # last tag
git log --oneline HEAD...$(git describe --tags --abbrev=0 2>/dev/null || echo HEAD~50) | wc -l

# Recent commits (scan for new features)
git log --oneline -30

# New optional skills
find optional-skills/ -name "SKILL.md" | sort

# Config changes (new options)
git diff $(git describe --tags --abbrev=0 2>/dev/null || echo HEAD~50)..HEAD -- hermes_cli/config.py | grep "^+" | grep -v "^+++"
```

## Categories

### Config Options
- New display settings → `hermes config set <key> <value>`
- New feature flags → check if default is appropriate

### Search/Backend Providers
- Check `tools/web_providers/` for new providers
- Set API key in `~/.hermes/.env`
- Set `web.search_backend` or `web.extract_backend` in config

### Optional Skills
- List: `find ~/.hermes/hermes-agent/optional-skills/ -name "SKILL.md"`
- Install: `cp -r ~/.hermes/hermes-agent/optional-skills/<cat>/<name> ~/.hermes/skills/<cat>/`

### New Toolsets
- `hermes tools list` → check for new disabled toolsets
- `hermes tools enable <name>` if relevant

### Breaking Changes
- Check CHANGELOG or commit messages for `BREAKING:` or `feat!:` prefixes
- Verify existing services still start after upgrade

## v0.13.0 Upgrade Case Study (2026-05-09)

**From**: v0.12.0 (2026-04-30) → **To**: HEAD (~150 commits)

New features configured:
1. `display.tui_auto_resume_recent: true` — auto-resume last session in TUI
2. `web.search_backend: brave-free` — added Brave Search (2k free/mo), needs API key
3. Installed `watchers` optional skill — RSS/JSON/GitHub polling via cron

Not applicable to current setup:
- Computer Use (no display server)
- `hermes doctor` improvements (already working)
- Kanban multi-profile (single profile)

## Pitfalls

1. **Config version mismatch**: After upgrade, run `hermes config check` to detect deprecated options
2. **Service restart required**: Config changes don't take effect until gateway restart
3. **New env vars**: Some features need API keys — check `.env` for missing vars with `hermes doctor`
