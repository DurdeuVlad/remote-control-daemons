# Remote Control Daemons & Watchdog

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Linux](https://img.shields.io/badge/OS-Linux-blue.svg)](https://www.kernel.org/)
[![Systemd](https://img.shields.io/badge/Systemd-Enabled-green.svg)](https://systemd.io/)
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)

Automated, persistent, and self-healing systemd services paired with an active health-monitoring watchdog for **Claude Code Remote Control** (`claude rc`) and **OpenAI Codex Remote Control** (`codex remote-control`).

---

## 💡 Why This Exists

Remote control daemons for AI coding assistants are essential for managing local workspace sessions from mobile apps or web UI clients. However, default daemon setups often fail silently when:
1. **System Reboots**: Services try to launch before network interface initialization or DNS resolution finish, triggering startup timeout failures.
2. **Network Drops**: Temporary network disconnections cause daemons to crash without automatic reconnection.
3. **Static Oneshot Units**: `oneshot` systemd units do not monitor underlying background processes once spawned, remaining marked as "active" even after process crashes.

This project solves these pain points with a **dual-layer self-healing architecture**: network gating + systemd process supervision + periodic cron health checks.

---

## 🏗️ Architecture

```mermaid
flowchart TD
    A[System Boot / Event] --> B{Network Online Check}
    B -- Network Waiting --> B
    B -- Reachable --> C[Launch Remote Control Daemons]
    
    subgraph Systemd Supervision Layer
        C --> D1[claude-remote-control.service]
        C --> D2[codex-remote-control.service]
        D1 -- Process Crash / Exit --> D1
        D2 -- Process Crash / Exit --> D2
    end
    
    subgraph Active Watchdog Layer
        E[Cron Cronjob: every 5 min] --> F[watchdog.py Health Audit]
        F -- Service Inactive / Degraded --> G[Execute systemctl restart]
        F -- Healthy --> H[Log Status]
    end
```

---

## ✨ Features

- **Network Readiness Pre-Check (`ExecStartPre`)**: Prevents premature service launch by probing endpoint reachability (`api.anthropic.com`, `auth.codex.com`, `api.openai.com`) prior to daemon execution.
- **Infinite Self-Healing Policy (`StartLimitIntervalSec=0`)**: Eliminates systemd burst restart limits, guaranteeing endless automatic retry on failure.
- **Persistent Multi-Session Daemon Mode**: Configures `claude rc` in multi-session environment mode (`--spawn same-dir`) using dynamic hostname identification.
- **Background Process Monitoring**: Tracks `codex app-server --remote-control` worker processes directly inside `Type=simple` systemd execution loops.
- **Secondary Watchdog Supervisor**: Python watchdog script (`watchdog.py`) runs periodically via cron to audit process signatures and auto-recover degraded units.
- **Zero Secrets / Security Assured**: Fully decoupled from API tokens and credentials; relies strictly on existing local CLI authentication state.

---

## 🚀 Quick Start

### Prerequisites

- Linux OS with `systemd`
- [Claude Code CLI](https://docs.anthropic.com/) logged in (`claude login`)
- [Codex CLI](https://developers.openai.com/) logged in (`codex login`)
- Python 3.8+

### Installation

Clone the repository and run the automated installer with root privileges:

```bash
git clone https://github.com/DurdeuVlad/remote-control-daemons.git
cd remote-control-daemons
sudo ./install.sh
```

The installer will:
1. Copy systemd unit files to `/etc/systemd/system/`.
2. Install the health watchdog script to `/opt/runner-gateway/watchdog.py`.
3. Reload systemd configuration.
4. Enable and start both daemons immediately.

---

## ⚙️ Configuration

### Custom Server Name

By default, the Claude Code remote control environment name resolves dynamically to the system's hostname (`$(hostname)`). You can specify a custom server name by setting `SERVER_NAME` in the service environment or `/etc/environment`:

```ini
Environment=SERVER_NAME=my-custom-server-name
```

---

## 🔍 Diagnostics & Monitoring

### Service Status Checks

```bash
# Verify Claude Code Remote Control daemon
systemctl status claude-remote-control.service

# Verify Codex Remote Control daemon
systemctl status codex-remote-control.service
```

### Viewing Logs

```bash
# Stream live logs for Claude Remote Control
journalctl -u claude-remote-control.service -f

# Stream live logs for Codex Remote Control
journalctl -u codex-remote-control.service -f

# Inspect watchdog health audit log
tail -n 50 /var/log/trinity-watchdog.log
```

---

## 🔒 Security Best Practices

- **No Hardcoded Tokens**: This project contains **zero hardcoded credentials, secret keys, or private API tokens**. Daemons inherit existing local user authentication files created by official CLI tools (`~/.claude` and `~/.codex`).
- **Minimal Privilege Scope**: Systemd units execute inside bounded working directories (`/root/workspace` or user workspace).
- **Public Open-Source Safe**: Contains clean, generic shell logic suitable for public repository hosting and enterprise compliance audits.

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to check the [issues page](https://github.com/DurdeuVlad/remote-control-daemons/issues).

---

## 📜 License

This project is licensed under the [MIT License](LICENSE).
