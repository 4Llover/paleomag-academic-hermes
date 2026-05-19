---
name: hermes-update
description: Update Hermes Agent when `hermes update` fails or times out. Covers manual git pull, venv pip repair, and safe service restart.
tags: [hermes, update, troubleshooting, venv, pip]
---

# Hermes Agent Update Skill

When `hermes update` fails, times out, or produces unexpected results, use this manual update procedure.

## Prerequisites

- Hermes installed at `~/.hermes/hermes-agent/`
- Venv at `~/.hermes/hermes-agent/venv/` (Python 3.11)
- Services managed by systemd user units: `hermes-gateway.service`, `hermes-dashboard.service`

## Step-by-Step Procedure

### 1. Check if update is actually needed

```bash
cd ~/.hermes/hermes-agent
git fetch origin
git rev-list --count HEAD..origin/main
```

If output is `0`, code is already up to date — skip to Step 3 (reinstall) only if needed.

### 2. Pull latest code

**First, check for local modifications AND untracked files** — both block `git pull`:

```bash
cd ~/.hermes/hermes-agent
git status --short   # Shows M (modified) and ?? (untracked)
```

If there are any local changes or untracked files:
```bash
# --include-untracked catches BOTH modified files AND new untracked files
# (plain `git stash` only saves modified files, leaving untracked ones to block the pull)
git stash --include-untracked
```

Then pull:
```bash
git pull origin main
```

If pull hangs (network issues), try with depth limit:
```bash
git fetch --depth=1 origin main
git reset --hard origin/main
```

### 3. Reinstall the package into venv

**CRITICAL**: The venv may be missing the `pip` module. Always use `python3 -m pip` not bare `pip`.

```bash
# Ensure pip exists in venv (one-time fix if missing)
~/.hermes/hermes-agent/venv/bin/python3 -m ensurepip

# Reinstall hermes-agent in editable mode
~/.hermes/hermes-agent/venv/bin/python3 -m pip install -e ~/.hermes/hermes-agent/
```

**Pitfalls:**
- Do NOT use system `pip` or `pip3` — it will fail with PEP 668 error
- Do NOT use `source venv/bin/activate && pip install` — if pip module is missing from venv, activate won't help
- Always use the full path: `~/.hermes/hermes-agent/venv/bin/python3 -m pip`

### 4. Restart services

**WARNING**: Restarting `hermes-gateway.service` will disconnect the current CLI/chat session.

```bash
# Check which services are running
systemctl --user is-active hermes-gateway.service hermes-dashboard.service

# Restart both (this disconnects active sessions!)
systemctl --user restart hermes-gateway.service hermes-dashboard.service
```

Alternative from Windows desktop:
```
C:\Users\你的用户名\Desktop\start-hermes-webui.bat restart
```

### 5. Verify

```bash
hermes --version
systemctl --user is-active hermes-gateway.service hermes-dashboard.service
```

### 2b. Git completely fails (gnutls / proxy / network dead) — Manual Zip Fallback

When git pull AND git fetch both fail (TLS errors, proxy incompatibility, no network),
fall back to downloading the zip manually.

**When to use this**: Git compiled with gnutls on WSL2 frequently fails with
`gnutls_handshake() failed: The TLS connection was non-properly terminated` when
going through a proxy, even when `curl` works fine through the same proxy.
Windows git (`/mnt/c/Program Files/Git/bin/git.exe`) may also fail due to
"dubious ownership" of WSL paths. When ALL git approaches are exhausted,
use the zip method.

```bash
# Step 1: Ask user to download the zip
# URL: https://github.com/NousResearch/hermes-agent/archive/refs/heads/main.zip
# User downloads via Windows browser (fast through proxy)
# User places it somewhere accessible from WSL, e.g.:
#   /mnt/e/你的用户名/Downloads/hermes-agent-main.zip
#   /mnt/e/Hermes Folder/temp/hermes-agent-main.zip

# Step 2: Verify the zip
ls -lh /path/to/hermes-agent-main.zip
# Expected: ~15MB

# Step 3: Back up current code (excluding huge dirs)
python3 << 'PYEOF'
import os, shutil
HERMES_DIR = os.path.expanduser("~/.hermes/hermes-agent")
BACKUP_DIR = os.path.expanduser("~/.hermes/hermes-agent.bak")
if os.path.exists(BACKUP_DIR):
    shutil.rmtree(BACKUP_DIR)
os.makedirs(BACKUP_DIR, exist_ok=True)
EXCLUDE = {'.git', 'venv', '.venv', '__pycache__', '.pytest_cache', 'node_modules'}
for item in os.listdir(HERMES_DIR):
    if item not in EXCLUDE:
        src = os.path.join(HERMES_DIR, item)
        dst = os.path.join(BACKUP_DIR, item)
        if os.path.isdir(src):
            shutil.copytree(src, dst, dirs_exist_ok=True)
        else:
            shutil.copy2(src, dst)
print("Backup complete:", BACKUP_DIR)
PYEOF

# Step 4: Extract and sync new code (Python-based, no unzip needed)
python3 << 'PYEOF'
import os, shutil, zipfile, tempfile

HERMES_DIR = os.path.expanduser("~/.hermes/hermes-agent")
ZIP_PATH = "/path/to/hermes-agent-main.zip"  # <-- adjust

# Extract to temp
TMP_DIR = tempfile.mkdtemp(prefix="hermes-update-")
with zipfile.ZipFile(ZIP_PATH, 'r') as zf:
    zf.extractall(TMP_DIR)

# Find extracted dir (zip has top-level dir like "hermes-agent-main/")
extracted = [d for d in os.listdir(TMP_DIR) if os.path.isdir(os.path.join(TMP_DIR, d))]
NEW_SRC = os.path.join(TMP_DIR, extracted[0])

# Sync: delete old files, copy new ones (skip .git, venv, node_modules)
EXCLUDE = {'.git', 'venv', '.venv', '__pycache__', '.pytest_cache', 'node_modules'}
for root, dirs, files in os.walk(HERMES_DIR):
    dirs[:] = [d for d in dirs if d not in EXCLUDE]
    for f in files:
        rel = os.path.relpath(os.path.join(root, f), HERMES_DIR)
        if os.path.exists(os.path.join(NEW_SRC, rel)):
            os.remove(os.path.join(root, f))

for root, dirs, files in os.walk(NEW_SRC):
    dirs[:] = [d for d in dirs if d not in EXCLUDE]
    rel = os.path.relpath(root, NEW_SRC)
    dest = os.path.join(HERMES_DIR, rel)
    os.makedirs(dest, exist_ok=True)
    for f in files:
        shutil.copy2(os.path.join(root, f), os.path.join(dest, f))

shutil.rmtree(TMP_DIR)
print("Sync complete. Files in new source:", sum(1 for _ in os.walk(NEW_SRC)))
PYEOF
```

Then continue with Step 3 (pip reinstall) and Step 4 (restart services).

**Pitfall**: The zip has no `.git` directory, so `hermes --version` may report
"X commits behind" — this is cosmetic and resolves on next `git pull`.

## Common Issues

| Issue | Cause | Fix |
|-------|-------|-----|
| `hermes update` times out | Network slow or git conflict | Manual git pull (Step 2) |
| `No module named pip` in venv | pip not installed in venv | `ensurepip` (Step 3) |
| PEP 668 error | Using system pip instead of venv | Use `venv/bin/python3 -m pip` |
| "65 commits behind" but git shows 0 diff | Stale version cache in hermes | Reinstall package (Step 3) + restart gateway (Step 4) |
| Session disconnects on restart | Gateway restart kills active connection | Warn user before restarting, schedule restart for later |
| `gnutls_handshake() failed` in WSL2 | Git compiled with gnutls, incompatible with CONNECT proxy | Try Windows git via `/mnt/c/`, or use Manual Zip Fallback (Step 2b) |
| Windows git "dubious ownership" on WSL paths | Cross-filesystem ownership mismatch | `git config --global --add safe.directory '<wsl-path>'` or use Manual Zip Fallback |
| `curl` works but `git` doesn't | Git uses gnutls; curl uses OpenSSL | Manual Zip Fallback (Step 2b) — user downloads via browser, then sync via Python |
| "1 commit behind" after zip update | Zip has no `.git` metadata | Cosmetic — ignore. Resolves on next successful `git pull` |

## Case Studies

- `references/v0.12.0-upgrade-case-study.md` — 1,059-commit mega-upgrade with untracked file blocker
