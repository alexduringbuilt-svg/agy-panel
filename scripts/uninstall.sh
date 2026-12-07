#!/usr/bin/env bash
set -euo pipefail

INSTALL_DIR="${AGY_PANEL_DIR:-$HOME/agy-panel}"

OLD_PID=$(pgrep -f "$INSTALL_DIR/server.py" || true)
if [ -n "$OLD_PID" ]; then
  kill $OLD_PID 2>/dev/null || true
fi

if command -v crontab >/dev/null 2>&1; then
  (crontab -l 2>/dev/null | grep -v "$INSTALL_DIR/start.sh" || true) | crontab -
fi

rm -rf "$INSTALL_DIR"
echo "✅ AGY Panel uninstalled."
