---
name: "hermes-model-management"
title: "Hermes Model Management"
description: "Comprehensive guide to managing AI models in Hermes Agent, including built-in tools and Web UI alternatives"
version: "1.0.0"
tags: ["hermes", "ai-models", "configuration", "web-ui"]
---

# Hermes Model Management Guide

This skill covers how to manage AI models in Hermes Agent, including troubleshooting when external tools like cc-switch aren't available.

## Overview

Hermes Agent provides comprehensive built-in model management capabilities that often surpass third-party tools like cc-switch. This guide covers both CLI and Web UI approaches.

## Built-in Model Management

### 1. Model Selection and Configuration

**View current model configuration:**
```bash
hermes config
```

**Interactive model selection:**
```bash
hermes model
```

**Set specific model configuration:**
```bash
hermes config set model <model-name>
hermes config set provider <provider-name>
hermes config set base-url <api-url>
```

### 2. Authentication Management

**List current credentials:**
```bash
hermes auth list
```

**Add new provider authentication:**
```bash
hermes auth add <provider>
```

**Check provider status:**
```bash
hermes auth status <provider>
```

**Reset authentication:**
```bash
hermes auth reset <provider>
```

**Remove credentials:**
```bash
hermes auth remove <provider> <credential-id>
```

### 3. Common Providers and Models

**Current Setup Example:**
```yaml
Model: {'default': 'glm-4-plus', 'provider': 'zhipu', 'base_url': 'https://open.bigmodel.cn/api/paas/v4'}
```

**Other Supported Providers:**
- OpenAI (GPT-4, GPT-3.5, etc.)
- Anthropic (Claude series)
- OpenRouter
- Local models
- Custom endpoints

## Web UI Dashboard

### 1. Starting the Web UI

**Basic startup:**
```bash
hermes dashboard
```

**Custom startup options:**
```bash
hermes dashboard --port 9119 --no-open
hermes dashboard --host 0.0.0.0 --insecure  # DANGEROUS: exposes API keys
```

### 2. Web UI Features

- **Configuration Management**: Edit config files directly
- **API Key Management**: Secure credential storage
- **Model Selection**: Interactive model switching
- **Session Management**: Browse and resume sessions
- **System Status**: Monitor service health
- **Platform Integration**: Configure messaging platforms

### 3. Accessing the Web UI

**Default URL:** `http://127.0.0.1:9119`

**In WSL/Windows environments:**
- Access from Windows browser: `http://localhost:9119`
- Works across system boundaries

## Troubleshooting Common Issues

### 1. When External Tools Fail

**Problem:** `cc-switch` not available or not working
**Solution:** Use Hermes built-in tools instead

**Check if cc-switch exists:**
```bash
which cc-switch
pip show cc-switch
```

**If not available:**
```bash
# Use hermes model command instead
hermes model

# Or use Web UI
hermes dashboard
```

### 2. Authentication Issues

**Provider not recognized:**
```bash
hermes auth status <provider>
hermes auth reset <provider>
```

**API key not working:**
```bash
# Check environment variables
echo $GLM_API_KEY
echo $OPENAI_API_KEY

# Re-authenticate
hermes auth add <provider>
```

### 3. Port Conflicts

**If port 9119 is busy:**
```bash
hermes dashboard --port <alternative-port>
```

**Check port usage:**
```bash
ss -tlnp | grep 9119
netstat -tlnp | grep 9119
```

## Advanced Configuration

### 1. Multiple Model Setup

```bash
# Set different models for different tasks
hermes config set model gpt-4
hermes config set provider openai

# Or use provider-specific models
hermes config set model claude-3-sonnet
hermes config set provider anthropic
```

### 2. Performance Tuning

```bash
# Adjust context compression
hermes config set context-compression.enabled true
hermes config set context-compression.threshold 50%
```

### 3. Session Management

```bash
# List all sessions
hermes sessions list

# Resume a specific session
hermes --resume <session-id>

# Browse sessions interactively
hermes sessions browse
```

## Best Practices

### 1. Security
- Never use `--insecure` flag on public networks
- Use environment variables for API keys
- Regularly review authentication status

### 2. Performance
- Use context compression for long conversations
- Monitor session limits (default: 60 turns)
- Use appropriate models for different tasks

### 3. Organization
- Use meaningful session names
- Regularly cleanup old sessions
- Backup important configurations

## Model Switching Workflow (Verified)

Model switching is done via Hermes CLI — no third-party tools needed. After switching, Gateway must be restarted for the new model to take effect.

### Switch Model

```bash
# Change model and provider
hermes config set model deepseek-chat
hermes config set model.provider deepseek

# Restart Gateway (MANDATORY — otherwise old model stays active)
systemctl --user restart hermes-gateway.service
```

Dashboard, Open WebUI, HUDUI, and KB Server do NOT need restart — they connect through Gateway's API and pick up the new model automatically.

### Current Providers (config.yaml)

```
deepseek:   base_url=https://api.deepseek.com        models: deepseek-v4-pro, deepseek-chat, deepseek-reasoner
zhipu:      base_url=https://open.bigmodel.cn/api/paas/v4   models: glm-5.1, glm-4-plus, glm-4-flash
taotoken:   base_url=https://api.taotoken.vip/v1     models: claude-sonnet-4, gpt-4o, gpt-4o-mini, deepseek-chat, deepseek-reasoner, glm-4-plus, glm-4-flash
```

Fallback provider: zhipu

### ⚠️ Deleted: hermes-switch (Third-Party Tool)

The custom `hermes-switch.bat` / `hermes-switch.py` / `hermes-model-switcher.py` tools were **deleted on 2026-04-30** because they directly modified `~/.hermes/config.yaml` and could corrupt it (e.g., writing wrong base_url `taotoken.net` instead of `api.taotoken.vip`, causing Gateway crash loops).

**Do NOT reinstall these tools.** Use `hermes config set` + `systemctl restart gateway` instead.

## Third-Party API Configuration

### Adding a Custom Provider to Hermes

1. **Edit `~/.hermes/config.yaml`**: Set `model.default`, `model.provider`, `model.base_url`
2. **Edit `~/.hermes/.env`**: Add API key (e.g., `TAOTOKEN_API_KEY=sk-xxx`)
3. **Restart Gateway**: `systemctl --user restart hermes-gateway.service`

### Critical Configuration Pitfalls
- `base_url` must NOT include `/chat/completions` suffix (Hermes appends it automatically)
- `api_mode` should be `chat_completions`, NOT the model name
- `model.provider` controls which provider logic is used; `custom` for OpenAI-compatible endpoints
- After config changes, Gateway MUST be restarted for runtime config to take effect
- Tool-based operations (memory, skills, file, terminal) take effect immediately without restart

### WebUI vs CLI Session Behavior
- **Memory/Skills**: Shared across both (same backend, same disk storage)
- **Sessions**: NOT shared — CLI sessions in `~/.hermes/sessions/`, WebUI sessions in its own SQLite DB
- **Model switching in WebUI**: Use Open WebUI's built-in model dropdown, NOT Hermes slash commands
- **Config changes**: Same effect from either interface when using agent tools (memory, skill_manage, etc.)

## Provider-Specific References

Detailed integration notes for specific providers — quirks, reliability data, and known pitfalls:

- `references/mimo-integration.md` — Xiaomi MiMo V2.5 Pro: reasoning model behavior (50-90% reasoning overhead), tool calling reliability matrix, TTS endpoint status, Token Plan vs pay-per-use config
- `references/model-benchmarking.md` — 12-test standard battery for evaluating any new model's Hermes compatibility: tool calling (simple + complex + consistency), Chinese, code, reasoning, safety, speed

## Migration from Third-party Tools (Archived)

Third-party switching tools (hermes-switch, cc-switch, model-switcher) were deleted 2026-04-30. All model management is now done via Hermes CLI.

## Commands Quick Reference

| Command | Description |
|---------|-------------|
| `hermes config` | View current configuration |
| `hermes model` | Interactive model selection |
| `hermes config set model <name>` | Change model |
| `hermes config set model.provider <provider>` | Change provider |
| `systemctl --user restart hermes-gateway` | Apply changes |
| `hermes auth list` | List credentials |
| `hermes dashboard` | Start Dashboard Web UI |
| `hermes sessions list` | List sessions |
| `hermes --resume <id>` | Resume session |

## Example Workflow

```bash
# 1. Check current setup
hermes config

# 2. Switch model via CLI
hermes config set model glm-4-flash
hermes config set model.provider zhipu

# 3. Apply changes (MANDATORY)
systemctl --user restart hermes-gateway.service

# 4. Verify
systemctl --user status hermes-gateway.service

# 5. Start Dashboard for visual management
hermes dashboard --no-open

# 6. Monitor sessions
hermes sessions list

# 7. Resume previous work
hermes --resume <session-id>
```