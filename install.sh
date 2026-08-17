#!/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "==> Installing systemd services..."
cp "$SCRIPT_DIR/systemd/claude-remote-control.service" /etc/systemd/system/
cp "$SCRIPT_DIR/systemd/codex-remote-control.service" /etc/systemd/system/

echo "==> Installing watchdog script..."
mkdir -p /opt/runner-gateway
cp "$SCRIPT_DIR/scripts/watchdog.py" /opt/runner-gateway/
chmod +x /opt/runner-gateway/watchdog.py

echo "==> Reloading systemd..."
systemctl daemon-reload

echo "==> Enabling and restarting services..."
systemctl enable claude-remote-control.service
systemctl restart claude-remote-control.service

systemctl enable codex-remote-control.service
systemctl restart codex-remote-control.service

echo "==> Verifying service status..."
systemctl status claude-remote-control.service --no-pager
systemctl status codex-remote-control.service --no-pager

echo "==> Done!"
