#!/usr/bin/env bash
set -euo pipefail

REPO="${AGY_PANEL_REPO:-}"
INSTALL_DIR="${AGY_PANEL_DIR:-$HOME/agy-panel}"
PORT="${AGY_PANEL_PORT:-18765}"
TOKEN="${AGY_PANEL_TOKEN:-}"

echo "=== AGY Panel Installer ==="

if ! command -v python3 >/dev/null 2>&1; then
  echo "[ERROR] python3 is required (Python 3.9+)." >&2
  exit 1
fi

mkdir -p "$INSTALL_DIR"

if [ -f "./app/server.py" ] && [ -f "./app/index.html" ]; then
  echo "-> Installing from local repository..."
  cp ./app/server.py "$INSTALL_DIR/server.py"
  cp ./app/index.html "$INSTALL_DIR/index.html"
  cp ./app/icon.png "$INSTALL_DIR/icon.png"
elif [ -n "$REPO" ]; then
  echo "-> Downloading latest files from GitHub ($REPO)..."
  BASE_URL="https://raw.githubusercontent.com/${REPO}/main/app"
  curl -4 -fsSL "$BASE_URL/server.py" -o "$INSTALL_DIR/server.py"
  curl -4 -fsSL "$BASE_URL/index.html" -o "$INSTALL_DIR/index.html"
  curl -4 -fsSL "$BASE_URL/icon.png" -o "$INSTALL_DIR/icon.png"
else
  echo "[ERROR] Run this script from the cloned repo or set AGY_PANEL_REPO=<owner/repo>." >&2
  exit 1
fi

chmod +x "$INSTALL_DIR/server.py"

# Stop existing instance if running
OLD_PID=$(pgrep -f "$INSTALL_DIR/server.py" || true)
if [ -n "$OLD_PID" ]; then
  kill $OLD_PID 2>/dev/null || true
  sleep 0.5
fi

# Create launcher wrapper
cat > "$INSTALL_DIR/start.sh" <<EOF
#!/usr/bin/env bash
export AGY_PANEL_PORT="${PORT}"
export AGY_PANEL_TOKEN="${TOKEN}"
exec /usr/bin/python3 "${INSTALL_DIR}/server.py"
EOF
chmod +x "$INSTALL_DIR/start.sh"

# Start now in background
setsid nohup "$INSTALL_DIR/start.sh" >"$INSTALL_DIR/panel.log" 2>&1 </dev/null &
sleep 1

# Configure autostart via crontab (@reboot)
if command -v crontab >/dev/null 2>&1; then
  (crontab -l 2>/dev/null | grep -v "$INSTALL_DIR/start.sh" || true; echo "@reboot sleep 10 && $INSTALL_DIR/start.sh >$INSTALL_DIR/panel.log 2>&1 &") | crontab -
  echo "-> Autostart configured via crontab (@reboot)."
fi

# Verify
if curl -sf "http://127.0.0.1:${PORT}/api/health" >/dev/null 2>&1; then
  IP=$(hostname -I 2>/dev/null | awk '{print $1}' || echo "127.0.0.1")
  echo ""
  echo "✅ AGY Panel is running!"
  echo "   URL: http://${IP}:${PORT}"
  echo "   Log: ${INSTALL_DIR}/panel.log"
else
  echo "[WARN] Panel started, but health check did not respond yet. Check ${INSTALL_DIR}/panel.log"
fi
