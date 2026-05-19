# Config Corruption Forensic Methodology

## When to use this

Gateway was working, then after a restart (via bat file, script, or systemctl), it crashes with
exit code 1 and fails to reconnect. The gateway.log shows `APITimeoutError` or invalid URL errors.

## Step-by-step forensic process

### 1. Compare config with backup

```bash
ls -la ~/.hermes/config.yaml.bak
diff ~/.hermes/config.yaml.bak ~/.hermes/config.yaml | head -80
```

Key fields to check:
- `model.default` — which model is active?
- `model.provider` — which provider?
- `model.base_url` — is the URL correct? (common error: `taotoken.net` vs `api.taotoken.vip`)
- `fallback_providers` — is the fallback chain still valid?

### 2. Analyze gateway crash logs

```bash
grep -E "FAILURE|error|timed.out" ~/.hermes/logs/gateway.log | tail -20
```

Typical crash signature:
```
hermes-gateway.service: Main process exited, code=exited, status=1/FAILURE
openai.APITimeoutError: Request timed out.
```

If the crash repeats every few seconds, it's in a Restart=on-failure loop.

### 3. Hunt for rogue config-modifying processes

These processes can silently corrupt config.yaml:

```bash
pgrep -af "hermes-model-switcher\\|hermes-switch.py\\|cc-switch"
```

Kill them if found:
```bash
kill <PID>
```

Also check for web servers on unexpected ports:
```bash
ss -tlnp | grep -E "5200|5000|8080"
```

### 4. Check the bat file ecosystem

List all bat files in the user's working directory:
```bash
find /mnt/e/Hermes\\ Folder /mnt/c/Users/*/Desktop -name "*.bat" -path "*hermes*" 2>/dev/null
```

| Bat file | Safe? | What it does |
|----------|-------|--------------|
| `start-hermes-webui.bat` | ✅ Safe | Only `systemctl start/stop/restart` |
| `hermes-switch.bat` | ⚠️ Dangerous | Calls `hermes-switch.py` which writes to config.yaml |

### 5. Validate YAML format

**Common issue**: `hermes config set` may produce malformed YAML for array values:
```yaml
# Bad (string instead of array):
models: '[''deepseek-chat'', ''deepseek-coder'']'
fallback_providers: '[''deepseek'', ''zhipu'']'

# Good (proper YAML array):
models:
- deepseek-chat
- deepseek-coder
fallback_providers:
- deepseek
- zhipu
```

**Check for format issues**:
```bash
grep -E "^\s+(models|fallback_providers):" ~/.hermes/config.yaml
```

**Fix**: Use `patch` or direct edit to correct the format:
```yaml
providers:
  deepseek:
    base_url: https://api.deepseek.com
    api_key: sk-xxx
    api_mode: chat_completions
    models:
    - deepseek-chat
    - deepseek-coder
    - deepseek-reasoner
fallback_providers:
- deepseek
- zhipu
```

### 6. Restore and fix

If `config.yaml.bak` exists and is valid:
```bash
cp ~/.hermes/config.yaml.bak ~/.hermes/config.yaml
systemctl --user restart hermes-gateway
```

Otherwise, manually fix the broken fields:
```bash
hermes config set model.default deepseek-v4-pro
hermes config set model.provider deepseek
hermes config set model.base_url https://api.deepseek.com
systemctl --user restart hermes-gateway
```

## Prevention

- Add a warning header to any bat file that modifies config.yaml
- Keep `hermes-switch.bat` in a different directory or rename it to avoid confusion
- Use `hermes config set` (CLI) for model switching instead of external scripts
- Periodically verify: `curl -s http://localhost:8642/health` should return 200

## Real cases

### Case 1: hermes-switch.py (Apr 25, 2026)

Timeline reconstructed from gateway logs and config.yaml.bak:

1. `hermes-switch.bat` was clicked, writing `base_url: https://taotoken.net/api/v1` (wrong)
2. Gateway restarted → `APITimeoutError` → exit code 1
3. `Restart=on-failure` caused crash loop (5+ crashes logged between Apr 25-26)
4. `hermes-model-switcher.py` was also running as background process (PID 271, port 5200)
5. User manually fixed config.yaml to restore `deepseek-v4-pro` with correct base_url
6. `config.yaml.bak` was created at the last healthy state (Apr 25 20:16)

### Case 2: cc-switch (May 2, 2026)

**Symptom**: Model calls failing across all providers after cc-switch installation.

**Root cause**: cc-switch corrupted config.yaml with:
- Malformed YAML arrays (strings instead of lists)
- Possible stale provider entries
- Mixed formatting from multiple config modifications

**Diagnosis**:
```bash
# Check for cc-switch residue
grep -r "cc-switch\\|ccswitch" ~/.hermes/ 2>/dev/null

# Check for malformed arrays
grep -E "^\s+(models|fallback_providers): \[" ~/.hermes/config.yaml
```

**Fix applied**:
1. Uninstalled cc-switch completely
2. Manually patched config.yaml to fix YAML array format
3. Verified provider connectivity with curl test
4. Restarted gateway

**Lesson**: Third-party model switchers (cc-switch, hermes-switch, etc.) are dangerous. Use `hermes config set` or `hermes model` for provider switching.

## Provider API Key Locations

User's API keys are stored in Windows desktop file:
- **Path**: `C:\Users\你的用户名\Desktop\API.txt` (WSL: `/mnt/c/Users/YOUR_WINDOWS_USER/Desktop/API.txt`)
- **Format**: One key per line with label prefix
- **Contents**: MiMo, DeepSeek, GLM keys

When adding new providers, read from this file first.
