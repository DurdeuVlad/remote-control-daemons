# Remote Control Daemons & Watchdog

Persistent, self-healing systemd services and health watchdog script for **Claude Code Remote Control** and **Codex Remote Control**.

## Overview

This repository manages systemd services and automated self-healing scripts for local AI remote control daemons running on `home-server-1`:

1. **Claude Code Remote Control (`claude-remote-control.service`)**
   - Runs `claude rc --name home-server-1 --permission-mode auto` as a persistent multi-session Environment Daemon server (`Capacity: 32`).
   - Network connectivity gating (`ExecStartPre`) waits for `https://api.anthropic.com` before daemon initialization.
   - Infinite restart policy (`Restart=always`, `RestartSec=5`, `StartLimitIntervalSec=0`).

2. **Codex Remote Control (`codex-remote-control.service`)**
   - Runs `codex remote-control start` and monitors `codex app-server --remote-control`.
   - Pre-check waits for internet/auth endpoints before starting.
   - Infinite restart policy (`Restart=always`, `RestartSec=5`, `StartLimitIntervalSec=0`).

3. **Self-Healing Watchdog (`scripts/watchdog.py`)**
   - Triggered every 5 minutes via system cron (`crontab`).
   - Verifies systemd unit statuses and process signatures.
   - Automatically restarts degraded services and logs health status to `/var/log/trinity-watchdog.log`.

## Installation

```bash
sudo ./install.sh
```

## Management & Verification

```bash
# Check service status
systemctl status claude-remote-control.service
systemctl status codex-remote-control.service

# View live logs
journalctl -u claude-remote-control.service -f
journalctl -u codex-remote-control.service -f

# View watchdog logs
tail -n 50 /var/log/trinity-watchdog.log
```
