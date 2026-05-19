---
name: hermes-user-setup
description: Deploy Hermes Agent for a new user — installation guides, configuration templates, domain knowledge injection, SOUL/MEMORY bootstrapping, and directive system design. Covers the full pipeline from "bare Windows machine" to "fully equipped Hermes tailored to the user's domain."
triggers:
  - "set up hermes for"
  - "install hermes on"
  - "deploy hermes to"
  - "give someone hermes"
  - "configure hermes for"
  - "hermes for someone"
  - "new user hermes"
  - "hermes gift"
  - "hermes setup package"
version: 1.0
created: 2026-05-09
last_updated: 2026-05-09
---

# Hermes User Setup — Deployment Pipeline for New Users

## When to Use
- Someone (friend, colleague, student) wants their own Hermes instance
- You need to create a "Hermes starter package" tailored to a specific domain
- Deploying Hermes to a non-technical user who needs step-by-step guides

## Core Principle
The target user may be a complete beginner. Every step must be self-contained: exact commands, expected outputs, troubleshooting for common failures. Don't assume they know what a terminal is.

## Pipeline Overview

```
1. Analyze Target User
   ├── Technical level (beginner / intermediate / advanced)
   ├── Domain (academic / business / development / general)
   └── Platform (Windows+WSL / macOS / Linux)

2. Prepare Package
   ├── Installation Guide (3-part: OS setup → Hermes install → advanced usage)
   ├── API Key Checklist (what they need, how to register, exact commands)
   ├── Config Template (config.yaml with placeholder keys)
   ├── SOUL.md (domain-specific personality + capabilities)
   ├── MEMORY.md (initial knowledge bootstrap)
   └── Domain Materials (skills, reference docs, data files)

3. Optional: Directive System
   └── Map organizational/governance model onto Hermes delegation

4. Package & Deliver
   ├── Zip everything into a single archive
   ├── Write master README with installation checklist
   └── Provide "for the installer" vs "for the user" views
```

## Step-by-Step

### Phase 1: Analyze Target User

Ask yourself (or the requesting user):
1. Can this person open a terminal? Install software? Use command line?
2. What's their primary domain? (research, coding, writing, business)
3. What language do they prefer? (Chinese, English, etc.)
4. What's their Windows version? (Win10 2004+ or Win11 required for WSL2)
5. Do they have their own API keys, or do they need to register?

### Phase 2: Installation Guide (3-Part Structure)

Always write 3 separate files — keeps each guide focused and digestible:

**Part 1: OS Environment Setup**
- WSL2 installation from scratch (Windows) or Homebrew (macOS)
- Target: complete beginners who've never used a terminal
- Include: screenshot descriptions, exact key combinations, troubleshooting
- Common pitfalls: virtualization not enabled in BIOS, WSL2 not found, DNS issues

**Part 2: Hermes Installation & Configuration**
- Node.js via nvm, Hermes install script, first `hermes setup`
- Provider configuration (DeepSeek cheapest, Zhipu free tier)
- Open WebUI for browser-based chat
- systemd services for auto-start
- Pitfall: Always use nvm for Node.js, not system package manager

**Part 3: Advanced Usage & Domain Integration**
- Skills, memory, sessions, gateway concepts
- Domain-specific workflows (academic research, coding, etc.)
- How to let Hermes self-evolve
- Example conversations to try

### Phase 3: API Key Checklist

Create two files:
1. **API配置清单.md** — Full guide with registration URLs, step-by-step, exact `hermes config set` commands
2. **密钥收集表.txt** — Plain text template where user pastes all keys before configuring

Minimum viable API set:
- Primary LLM (DeepSeek or equivalent regional provider)
- Web search (Tavily free tier)
- Domain-specific integrations (Zotero for academic, GitHub for dev, etc.)

### Phase 4: Config Template

Create `config-template.yaml` with:
- All provider sections with `YOUR_xxx` placeholders
- Sensible defaults for terminal, agent, memory, delegation
- Comments explaining each section
- Domain-specific sections (Zotero for academic, etc.)

### Phase 5: SOUL.md & MEMORY.md

**SOUL.md** — The Hermes personality for this user:
- Identity (name, personality traits, communication style)
- Domain knowledge (what the assistant should know)
- Working philosophy (how to approach tasks)
- Special commands (domain-specific shortcuts)
- Directive system if applicable (see below)

**MEMORY.md** — Bootstrap knowledge:
- User profile (who they are, what they do)
- Domain context (research topic, project details, etc.)
- Working conventions (preferences, standards)
- Reference to transferred materials

### Phase 6: Domain Materials Transfer

Copy relevant files:
- Research documents, literature reviews, data files
- Reference databases (RIS, BibTeX)
- Parsed documents, analysis reports
- Skill templates for the domain

### Phase 7: Directive System (Optional)

For users who want structured task management, map an organizational model onto Hermes:

**Pattern: Governance Model → Hermes Delegation**
1. Identify the "user role" (Emperor, CEO, etc.)
2. Map intermediaries to Hermes's delegation system
3. Create command shortcuts that trigger multi-step workflows
4. Define escalation/review/veto mechanisms

See `references/delegation-patterns.md` for agent delegation patterns.

### Phase 8: Package & Deliver

1. Create directory structure with clear Chinese/English naming
2. Write master README.md with:
   - Quick-start checklist (for the installer)
   - What's included (table format)
   - Architecture overview (if directive system)
3. Zip everything: `python3 -c "import zipfile,os; ..."`
4. Test: Can a beginner follow the guides without help?

## Support Files

- `references/delegation-patterns.md` — Agent delegation patterns for multi-agent workflows
- `references/beginner-pitfalls.md` — Common errors when setting up for non-technical users (WSL2 DNS, nvm, copy-paste, sudo password invisible, Zotero NO_PROXY, etc.)
- `templates/config-new-user.yaml` — Copy-paste config template with `YOUR_xxx` placeholders and comments

## Pitfalls

1. **Don't assume terminal knowledge** — Explain copy/paste (right-click in WSL), sudo password (invisible), Tab completion
2. **DNS issues in WSL2** — Always include DNS configuration step; WSL2 often gets broken DNS
3. **Node.js version** — Always use nvm, never `apt install nodejs` (outdated versions)
4. **API key security** — Remind user not to share keys, not to commit config to git
5. **Config template vs actual config** — Template has placeholders; user needs exact `hermes config set` commands
6. **SOUL.md length** — Keep under 3KB for the directive system; domain knowledge goes in MEMORY or skills
7. **Academic users need Zotero** — It's the #1 integration they'll actually use
8. **Chinese users need Chinese guides** — Don't write English guides for Chinese users
9. **pyzotero + NO_PROXY** — Zotero API must bypass proxy: `NO_PROXY=api.zotero.org`
10. **The zip should be self-contained** — User shouldn't need to download anything else

## Quality Checklist

- [ ] Installation guide has troubleshooting for 5+ common errors
- [ ] Every `hermes config set` command is copy-pasteable
- [ ] API key checklist covers at minimum: LLM + search + domain integration
- [ ] Config template has all sections with comments
- [ ] SOUL.md is under 3KB, focused on personality + commands
- [ ] MEMORY.md bootstraps domain knowledge without overwhelming
- [ ] Domain materials are organized in a clear subdirectory
- [ ] Master README has a numbered installation sequence
- [ ] Zip file is under 500KB (no huge binaries)
