# Systemd Service Restart Loop Fix

## Symptom
A Hermes systemd service (gateway, dashboard, webui, hudui, kb) keeps auto-restarting with `status=1/FAILURE`, even though the service appears to be running (port is listening).

## Root Cause
An **orphan process** from a previous service instance is still holding the port. systemd tries to start a new instance → port already in use → exits with code 1 → systemd retries (Restart=on-failure) → infinite loop.

Common causes:
- Previous `systemctl stop` didn't clean up child processes
- Multiple instances spawned by different tools (bat, manual, old systemd)
- HTTP server without SO_REUSEADDR

## Diagnosis

```bash
# Check service status and restart counter
systemctl --user status hermes-kb.service --no-pager
# Look for: "Active: activating (auto-restart)" and restart counter > 1

# Check if port is in use (even though service shows failed)
ss -tlnp | grep <PORT>

# If port shows a PID but systemd shows "activating/auto-restart" → orphan process
```

## Fix

```bash
# 1. Find the orphan process on the port
ss -tlnp | grep <PORT>
# Output: "users:(("python3",pid=28123,fd=3))"

# 2. Kill the orphan
kill <PID>

# 3. Reset systemd failure counter to break restart loop
systemctl --user reset-failed hermes-kb.service

# 4. Reload and systemd will auto-start cleanly
systemctl --user daemon-reload
# Wait 5 seconds...

# 5. Verify
systemctl --user is-active hermes-kb.service
ss -tlnp | grep <PORT>
```

## Prevention

- Use `KillMode=control-group` in service file (default) to kill all children on stop
- Add `ExecStopPost=/bin/bash -c "fuser -k <PORT>/tcp 2>/dev/null || true"` only if the service doesn't share the port
- `RestartSec=5` gives the port time to release between retries
