# Beginner Pitfalls — Setting Up Hermes for Non-Technical Users

## WSL2 Installation

### Pitfall: Virtualization disabled in BIOS
- **Symptom**: `wsl --install` fails with "virtualization not enabled"
- **Fix**: Enter BIOS (F2/Del on boot), enable Intel VT-x or AMD-V
- **Guide**: Different for each brand (Lenovo=F2, Dell=F2, HP=F10, ASUS=Del)

### Pitfall: WSL2 DNS resolution fails
- **Symptom**: `apt update` hangs, `curl` times out
- **Fix**: Create `/etc/wsl.conf`:
  ```
  [network]
  generateResolvConf = false
  ```
  Then create `/etc/resolv.conf`:
  ```
  nameserver 223.5.5.5
  nameserver 8.8.8.8
  ```
- **After**: `wsl --shutdown` then reopen

### Pitfall: User doesn't know how to copy-paste in terminal
- **Guide**: In WSL terminal, right-click = paste. Ctrl+Shift+V also works.
- **Don't say**: "just copy and paste this" — they might Ctrl+C which kills the process

### Pitfall: sudo password shows nothing when typing
- **Guide**: "When you type your password, nothing appears on screen — no dots, no asterisks. This is normal. Just type and press Enter."

## Node.js & Hermes

### Pitfall: `apt install nodejs` gives ancient version
- **Fix**: Always use nvm (Node Version Manager)
- **Commands**:
  ```bash
  curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash
  source ~/.bashrc
  nvm install 20
  ```

### Pitfall: `hermes` command not found after install
- **Fix**: Need to source bashrc or open new terminal
- **Check**: `which hermes` should show path

### Pitfall: Hermes install script needs git
- **Fix**: `sudo apt install -y git curl build-essential python3 python3-pip python3-venv`

## API Keys

### Pitfall: DeepSeek registration requires Chinese phone number
- **Note**: platform.deepseek.com accepts Chinese phone numbers
- **Alternative**: Use OpenRouter if they can't register

### Pitfall: Tavily free tier limits
- **Note**: 1000 searches/month on free tier
- **Alternative**: DuckDuckGo (free, no key needed) as fallback

### Pitfall: Zotero API key page is hidden
- **Path**: zotero.org → Settings (top right) → Feeds/API → Create new private key
- **Need both**: user_id (number) AND api_key (string)

## Config & SOUL

### Pitfall: Config YAML indentation wrong
- **Fix**: Use `hermes config set` commands instead of editing YAML directly
- **Example**: `hermes config set providers.deepseek.api_key sk-xxx`

### Pitfall: SOUL.md too long → token waste
- **Fix**: Keep SOUL.md under 3KB. Domain knowledge goes in MEMORY.md or skills.
- **Rule of thumb**: SOUL = personality + commands. MEMORY = facts. Skills = procedures.

### Pitfall: Working directory doesn't exist
- **Fix**: `mkdir -p ~/Hermes` before setting in config
- **Or**: Use Windows path via /mnt/c/Users/...

## Academic Users Specifically

### Pitfall: Zotero integration requires NO_PROXY
- **Fix**: `export NO_PROXY=api.zotero.org` in ~/.bashrc
- **Why**: Clash/proxy intercepts Zotero API calls and fails

### Pitfall: MinerU needs large model download on first use
- **Note**: First PDF parse downloads ~500MB model
- **Guide**: Tell user to expect a wait on first use

### Pitfall: PmagPy requires specific Python packages
- **Fix**: Install in a venv: `python3 -m venv ~/venvs/pmagpy && source ~/venvs/pmagpy/bin/activate && pip install pmagpy`
