---
name: hermes-open-webui
description: Set up browser-based chat for Hermes Agent using Open WebUI connected via the Gateway API Server adapter. Covers pip installation (China-friendly), CPU-only PyTorch optimization, and correct API Server configuration.
version: 1.2.0
tags: [hermes, open-webui, browser-chat, setup]
---

# Hermes + Open WebUI Browser Chat Setup

Connect Open WebUI to Hermes Agent for browser-based chatting, providing a ChatGPT-like interface.

## Architecture

```
Browser → Open WebUI (:3000) → Hermes API Server (:8642/v1) → Hermes Gateway → LLM
```

Open WebUI talks to Hermes via the OpenAI-compatible API Server adapter built into the Hermes Gateway.

## Step 1: Configure Hermes API Server

The API Server adapter reads configuration from **environment variables in `~/.hermes/.env`**, NOT from config.yaml. `hermes config set gateway.api_server.*` writes to config.yaml but the gateway code reads env vars — these settings will NOT take effect.

Add to `~/.hermes/.env`:

```
API_SERVER_ENABLED=true
API_SERVER_KEY=<choose-a-secret-key>
API_SERVER_PORT=8642
API_SERVER_HOST=0.0.0.0
API_SERVER_CORS_ORIGINS=*
GATEWAY_ALLOW_ALL_USERS=true
```

**Critical**: `GATEWAY_ALLOW_ALL_USERS=true` is required or the gateway will refuse all requests with "No user allowlists configured. All unauthorized users will be denied."

Key env vars (from `gateway/config.py` lines ~1051-1075):
- `API_SERVER_ENABLED` — must be `true`/`1`/`yes`
- `API_SERVER_KEY` — API key for authentication (also implicitly enables API server if set)
- `API_SERVER_PORT` — default 8642
- `API_SERVER_HOST` — default 127.0.0.1; use `0.0.0.0` for LAN access
- `API_SERVER_CORS_ORIGINS` — comma-separated origins or `*`
- `API_SERVER_MODEL_NAME` — optional override for the model name reported by /v1/models

## Step 2: Start Hermes Gateway

```bash
# Foreground
hermes gateway run

# Background
nohup hermes gateway run > ~/.hermes/logs/gateway.log 2>&1 &

# Or via systemd (if WSL has systemd=true)
hermes gateway install && hermes gateway start
```

Verify: `curl http://127.0.0.1:8642/health` should return OK.

## Step 3: Install Open WebUI

### Option A: Docker (preferred if network allows)

```bash
docker run -d \
  --name open-webui \
  --restart unless-stopped \
  -p 3000:8080 \
  -v open-webui:/app/backend/data \
  ghcr.io/open-webui/open-webui:main
```

**China caveat**: `ghcr.io` is blocked. Docker Desktop proxy must be configured in Settings → Resources → Proxies. In WSL2, `127.0.0.1` proxy may not work — the Windows host IP is needed. Check with:
```bash
cat /etc/resolv.conf | grep nameserver | awk '{print $2}'  # Windows host IP
ip route show default | awk '{print $3}'                    # Gateway IP
```
Also ensure the proxy software has "Allow LAN" enabled.

Docker Desktop WSL integration must be enabled: Settings → Resources → WSL Integration → toggle on your distro.

### Option B: pip install (Docker-free, China-friendly)

```bash
# 1. Configure pip mirror (China)
pip3 config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
pip3 config set global.trusted-host pypi.tuna.tsinghua.edu.cn

# 2. Create venv (avoids PEP 668 externally-managed-environment error)
python3 -m venv ~/open-webui-venv
source ~/open-webui-venv/bin/activate

# 3. Install PyTorch CPU-only FIRST (avoids 400MB+ CUDA dependencies)
pip install torch --index-url https://download.pytorch.org/whl/cpu

# 4. Install Open WebUI
pip install open-webui
```

**Why CPU PyTorch first**: Open WebUI depends on `sentence-transformers` → `torch`. Without pre-installing CPU torch, pip pulls the default CUDA build (~2GB with nvidia packages). CPU torch is ~200MB and works fine for embedding on non-GPU systems.

Start:
```bash
source ~/open-webui-venv/bin/activate
export HF_ENDPOINT=https://hf-mirror.com  # China: use HF mirror for model downloads
open-webui serve --port 3000
```

**Starting in background with Hermes agent**: Use `terminal(background=true)` with `watch_patterns=["Uvicorn running", "Application startup complete"]` to detect readiness. Then verify with `ss -tlnp | grep 3000`. Note: `process(action='log')` may return empty output for open-webui — rely on port checks instead of log output for readiness.

**First-launch startup time**: On first launch, Open WebUI auto-downloads the sentence-transformers embedding model (~30 files from hf-mirror.com). This takes ~60 seconds. The server won't bind port 3000 until download completes. Subsequent launches are much faster (no download needed).

**China — Embedding model download failure**: Open WebUI auto-downloads a sentence-transformers embedding model on first launch. Even with `HF_ENDPOINT=https://hf-mirror.com`, the actual file download may still hit HF's CDN (`cas-bridge.xethub.hf.co`) which is unreachable from China, causing timeouts. Solutions:

1. **Disable local embedding (recommended)**: Set the embedding engine to use an OpenAI-compatible API instead of local sentence-transformers. Before first launch, pre-create the config in the SQLite DB, or after first launch go to Admin Settings → Documents and set Embedding Model Engine to `openai` with:
   - Embedding API Base URL: `http://127.0.0.1:8642/v1`
   - Embedding API Key: same as `API_SERVER_KEY`
   
2. **Pre-download the model via proxy**: If you have a working proxy, set `HTTPS_PROXY` before launching.

3. **Skip embedding entirely**: If you only need chat (no RAG/document retrieval), you can ignore the embedding errors — Open WebUI will still serve chat functionality once it finishes its startup sequence. The startup just takes longer due to retry timeouts.

## Step 4: Connect Open WebUI to Hermes

1. Open `http://localhost:3000` in browser
2. Create an admin account (first launch)
3. Go to Settings → Connections (or Admin Settings → Connections)
4. Add an OpenAI API connection:
   - **API Base URL**: `http://127.0.0.1:8642/v1`
   - **API Key**: the value of `API_SERVER_KEY` from .env
5. Save — the model `hermes-agent` should appear in the model selector
6. Start a new chat and select `hermes-agent` as the model

## API Server Endpoints

| Endpoint | Description |
|----------|-------------|
| `POST /v1/chat/completions` | OpenAI Chat Completions (stateless; session continuity via `X-Hermes-Session-Id` header) |
| `POST /v1/responses` | OpenAI Responses API (stateful via `previous_response_id`) |
| `GET /v1/models` | Lists `hermes-agent` as available model |
| `GET /health` | Health check |

Any OpenAI-compatible frontend can connect (Open WebUI, LobeChat, LibreChat, AnythingLLM, NextChat, ChatBox, etc.).

## Troubleshooting

- **Gateway says "No messaging platforms enabled"**: API Server env vars not loaded. Verify `.env` has `API_SERVER_ENABLED=true` and restart the gateway. Also ensure `GATEWAY_ALLOW_ALL_USERS=true` is set.
- **Gateway says "No user allowlists configured"**: Add `GATEWAY_ALLOW_ALL_USERS=true` to `~/.hermes/.env`. Without it, all requests are denied.
- **Port 8642 not listening**: Gateway may not have started the API Server adapter. Check `~/.hermes/logs/errors.log` and `agent.log`.
- **Open WebUI can't connect**: Check CORS — set `API_SERVER_CORS_ORIGINS=*`. If running in Docker, use `http://host.docker.internal:8642/v1` instead of `127.0.0.1`.
- **Rate limit errors (429)**: The GLM/Zhipu API has rate limits. Auxiliary model calls (session summarization, etc.) can trigger these. Consider setting a different provider for auxiliary tasks.
- **pip install slow**: Use the Tsinghua mirror as shown above.
- **Embedding model download hangs/times out (China)**: `HF_ENDPOINT=https://hf-mirror.com` usually works for both metadata and file downloads (tested successfully — 30 files downloaded in ~60s). If it still fails, the actual file download may hit HF's CDN (`cas-bridge.xethub.hf.co`) which is unreachable from China. See the "China — Embedding model download failure" section in Step 3 for solutions.
- **Gateway starts but port 8642 not listening after a few seconds**: Check if the gateway process actually stayed running. The gateway may exit silently if env vars are missing. Check `~/.hermes/logs/errors.log` for shutdown diagnostics. Use `ss -tlnp | grep 8642` to verify port is bound.
- **Gateway logs empty / no output**: The gateway may write logs to `~/.hermes/logs/errors.log` and `agent.log` instead of stdout. Check those files. Also try `hermes gateway run -v` or `-vv` for verbose output.
- **Dashboard fails with "Web UI npm install failed"**: The Dashboard web UI must be built before first use. Run manually:
  ```bash
  cd ~/.hermes/hermes-agent/web
  npm config set registry https://registry.npmmirror.com   # China: use Taobao mirror
  npm install && npm run build
  ```
  This produces `~/.hermes/hermes-agent/hermes_cli/web_dist/`. After building, `hermes dashboard --no-open` will work. Without the Taobao mirror, `npm install` hangs indefinitely in China.
- **WSL2 proxy: `$(hostname).local` DNS resolution fails**: In some WSL2 setups, `$(hostname).local` (e.g. `LAPTOP-XXXX.local`) cannot be resolved by DNS. Use the Windows host IP directly instead:
  ```bash
  # Get the WSL gateway IP (Windows host)
  ip route show default | awk '{print $3}'
  # Typical result: 172.31.128.1
  # Use it for proxy:
  export http_proxy="http://172.31.128.1:7890"
  export https_proxy="http://172.31.128.1:7890"
  ```
- **Open WebUI Ollama connection errors**: Open WebUI logs errors like `Cannot connect to host localhost:11434` on startup. These are harmless — it's auto-discovering Ollama which isn't installed. Can be safely ignored; they don't affect chat functionality.
- **Open WebUI service file missing — systemctl unit not found**: If `systemctl --user status hermes-open-webui.service` returns "could not be found", the service file was lost (deleted or never persisted). Recreate it from scratch:
  ```bash
  cat > ~/.config/systemd/user/hermes-open-webui.service << 'EOF'
  [Unit]
  Description=Hermes Open WebUI
  After=network-online.target hermes-gateway.service
  Wants=network-online.target hermes-gateway.service

  [Service]
  Type=simple
  Environment="DATA_DIR=/home/user/open-webui-data"
  Environment="OPENAI_API_BASE_URL=http://localhost:8642/v1"
  Environment="OPENAI_API_KEY=<your-api-server-key>"
  Environment="WEBUI_PORT=3000"
  Environment="WEBUI_HOST=0.0.0.0"
  Environment="no_proxy=localhost,127.0.0.1,.local"
  ExecStart=/home/user/open-webui-venv/bin/open-webui serve --host 0.0.0.0 --port 3000
  Restart=on-failure
  RestartSec=5

  [Install]
  WantedBy=default.target
  EOF
  systemctl --user daemon-reload
  systemctl --user enable --now hermes-open-webui.service
  ```
  Replace `<your-api-server-key>` with the actual key from `~/.hermes/.env` (API_SERVER_KEY). No data is lost — Open WebUI stores its state in the SQLite database in its data directory, which persists across service recreation.
- **localhost:3000 returns 502 Bad Gateway**: The HTTP proxy (`http_proxy`/`https_proxy`) is intercepting localhost traffic and the proxy can't route it. Add `no_proxy=localhost,127.0.0.1,.local` to the systemd service environment (see service template above). Verify the fix with `curl --noproxy '*' http://localhost:3000/` which should return 200 with HTML content. After fixing, reload: `systemctl --user daemon-reload && systemctl --user restart hermes-open-webui.service`.
- **Open WebUI upgrade fails with npm build errors**: `pip install open-webui` from a local source tarball triggers `npm run build` as part of the hatch build hook. In China, this fails because npm tries to fetch from `cdn.jsdelivr.net` and PyPI (for pyodide packages) — both unreachable without proxy. Fix: set proxy before installing: `export http_proxy=http://<windows-host-ip>:7890 && export https_proxy=http://<windows-host-ip>:7890`. Alternatively, use the pre-built wheel from pip mirror: `pip install open-webui` (Tsinghua mirror has pre-built wheels that skip the npm build step entirely). **Pitfall**: If `pip install` from local source fails mid-build, the old version is still installed — no data loss, just restart the service.
- **`ss -tlnp` doesn't show port 3000 but curl returns a response**: Open WebUI may bind the port late in initialization (after DB migrations + model downloads). `ss` might not catch it during a brief window, but `curl` is the real readiness check. Always verify with curl, not ss alone.
- **Debug workflow for "localhost connection refused"**: (1) `systemctl --user status hermes-gateway hermes-dashboard hermes-open-webui` — check all three services; (2) `ss -tlnp | grep -E '3000|8642|9119'` — verify ports; (3) `curl -s -o /dev/null -w '%{http_code}' http://localhost:3000/` — test WebUI response; (4) `journalctl --user -u hermes-open-webui.service --no-pager -n 30` — check for errors; (5) if service file missing, recreate per template above.

## Database Recovery

Open WebUI uses SQLite at `$DATA_DIR/webui.db`. Key tables:

| Table | Purpose |
|-------|---------|
| `chat` | All conversations; `folder_id` column links to folder |
| `folder` | Sidebar folder groups (expandable sections) |
| `tag` | Chat tags (metadata labels) |
| `chatidtag` | Chat-to-tag mapping (`tag_name`, `chat_id`) |

**Folders vs Tags**: These are separate systems. Folders organize the sidebar visually; tags are metadata. They don't auto-sync — assigning a tag doesn't create a folder. **Chinese UI**: users may call folders "分组" (groups) — when they say "分组乱了", check the `folder` table first.

### Recovering Lost Folders from Tags

If `folder` table is empty but `tag` + `chatidtag` data exists:

1. Stop service: `systemctl --user stop open-webui`
2. Inspect tags and verify data:
   ```bash
   python3 -c "import sqlite3; c=sqlite3.connect('webui.db').cursor(); \
     c.execute('SELECT DISTINCT tag_name FROM chatidtag'); print('Tags:', c.fetchall()); \
     c.execute('SELECT count(*) FROM chat WHERE folder_id IS NOT NULL'); print('Foldered chats:', c.fetchone()[0])"
   ```
3. Insert folders and link chats:
   ```python
   import sqlite3, uuid, time, json
   conn = sqlite3.connect('webui.db')
   c = conn.cursor()
   c.execute("SELECT id FROM user LIMIT 1")
   user_id = c.fetchone()[0]
   now = int(time.time())
   # Map tag names to desired folder names
   tag_map = {'🧬Hermes进化': '🧬 Hermes进化', '💻开发': '💻 项目开发'}
   for tag, folder_name in tag_map.items():
       fid = str(uuid.uuid4())
       # Insert folder — all 10 columns in order:
       # id, parent_id, user_id, name, items, meta, is_expanded, created_at, updated_at, data
       c.execute(
           "INSERT INTO folder (id, parent_id, user_id, name, items, meta, is_expanded, created_at, updated_at, data) "
           "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
           (fid, None, user_id, folder_name, '[]', '{}', 1, now, now, '{}'))
       c.execute("UPDATE chat SET folder_id=? WHERE id IN (SELECT chat_id FROM chatidtag WHERE tag_name=?)", (fid, tag))
   conn.commit()

   # IMPORTANT: Populate items field with actual chat IDs (UI may need this)
   for tag, _ in tag_map.items():
       c.execute("SELECT id FROM chat WHERE folder_id IN "
                 "(SELECT id FROM folder WHERE name=?)", (folder_name,))
       chat_ids = [r[0] for r in c.fetchall()]
       c.execute("UPDATE folder SET items=? WHERE name=?",
                 (json.dumps(chat_ids), folder_name))
   conn.commit()
   ```
4. Verify before restart:
   ```python
   c.execute("SELECT count(*) FROM folder"); print(f"Folders: {c.fetchone()[0]}")
   c.execute("SELECT count(*) FROM chat WHERE folder_id IS NOT NULL"); print(f"Linked chats: {c.fetchone()[0]}")
   ```
5. Restart: `systemctl --user start open-webui`

**Pitfall — Backup timing**: Always verify backup integrity BEFORE restoring. Check `folder` table row count: `sqlite3 webui.db "SELECT count(*) FROM folder"`. A backup taken after the damage is useless.

**Pitfall — WAL file**: Copy BOTH `webui.db` AND `webui.db-wal` together. The WAL file may contain uncommitted folder changes. If you only copy `webui.db`, you lose data. After copying, force a checkpoint: `python3 -c "import sqlite3; c=sqlite3.connect('webui.db'); c.execute('PRAGMA wal_checkpoint(TRUNCATE)'); c.close()"`.

**Pitfall — ENABLE_FOLDERS flag**: Check `ENABLE_FOLDERS` config isn't disabled. In the router source, `if request.app.state.config.ENABLE_FOLDERS is False` blocks all folder API calls. Default is `True`; only an env var `ENABLE_FOLDERS=false` would disable it.

### Other Recovery Notes

- **venv internal db**: `~/open-webui-venv/lib/python3.12/site-packages/open_webui/data/webui.db` contains the default/demo data from initial install. Its chat IDs won't match your actual data — only useful for schema reference.
- **WAL checkpoint**: If data seems missing, force a WAL checkpoint: `python3 -c "import sqlite3; c=sqlite3.connect('webui.db'); c.execute('PRAGMA wal_checkpoint(TRUNCATE)'); c.close()"`. Checkpoint returns `(0, N, N)` where N is pages written.
- **Backup strategy**: Copy BOTH `webui.db` AND `webui.db-wal` together. The WAL may contain uncommitted changes. After copying, verify folder count matches expectations: `sqlite3 webui.db "SELECT count(*) FROM folder"`.
- **Folder `items` field**: The `FolderModel.items` is `Optional[dict]` in the Python model, but the DB column is `JSON`. After inserting folders, populate `items` with a JSON array of chat IDs — some UI versions require this to display folder contents correctly.
- **Source install vs wheel**: `pip install open-webui` from PyPI mirror (Tsinghua) downloads a pre-built wheel that skips the npm build step entirely. Source install (`/tmp/open-webui-X.Y.Z/`) triggers `npm run build` which needs external network (cdn.jsdelivr.net, PyPI). In China, always prefer the wheel from mirror.
- **Upgrade checklist**: (1) Stop service, (2) Backup db + wal, (3) Verify backup has folder data, (4) Set proxy env vars, (5) `pip install --upgrade open-webui`, (6) Start service, (7) Verify folders in UI.

## One-Click Startup Script

For a `~/start-webui.sh` that launches Gateway + Dashboard + Open WebUI + opens browser:

```bash
#!/bin/bash
# Usage: bash ~/start-webui.sh [start|stop|restart|status]
# Key features:
#   - Skips services already running (idempotent)
#   - Auto-builds Dashboard web UI if missing
#   - Uses HF mirror for embedding model downloads
#   - Opens browser via /mnt/c/Windows/explorer.exe (WSL2)
#   - stop/restart/status subcommands
#   - PROXY_HOST variable at top for easy proxy toggle

# Windows desktop shortcut (PowerShell):
# Target: wsl.exe -d Ubuntu -- bash ~/start-webui.sh
# WindowStyle: 7 (minimized)
```
