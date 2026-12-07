<p align="center">
  <img src="assets/icon_128.png" width="96" height="96" alt="AGY Panel Logo" />
</p>

<h1 align="center">AGY Panel</h1>

<p align="center">
  <strong>Lightweight, zero-dependency web dashboard for the <code>agy</code> CLI on Linux &amp; fnOS NAS.</strong>
</p>

<p align="center">
  <a href="README_CN.md">简体中文</a> ·
  <a href="#features">Features</a> ·
  <a href="#quick-start">Quick Start</a> ·
  <a href="#fnos-desktop-app-fpk">fnOS Desktop Icon (.fpk)</a> ·
  <a href="#configuration">Configuration</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9%2B-blue?style=flat-square" alt="Python 3.9+" />
  <img src="https://img.shields.io/badge/Dependencies-Zero-brightgreen?style=flat-square" alt="Zero Dependencies" />
  <img src="https://img.shields.io/badge/Platform-Linux%20%7C%20fnOS%20(ARM64%20%2F%20x86__64)-purple?style=flat-square" alt="Platform" />
  <img src="https://img.shields.io/badge/License-MIT-yellow?style=flat-square" alt="MIT License" />
</p>

---

> **Disclaimer:** AGY Panel is an independent, unofficial open-source community tool designed as a convenient local web UI wrapper around the `agy` CLI. It is **not** affiliated with, endorsed by, or sponsored by Google. All icons and code in this repository are 100% original and MIT-licensed. No proprietary binaries are bundled.

---

## Features

- **📊 Real-Time Quota Monitor**: Visual progress bars for Weekly and 5-Hour remaining limits, local reset timestamps, live countdowns, and optional 5-minute auto-refresh.
- **🧩 CLI Management**: One-click inspection of available models (`agy models`), installed plugins (`agy plugin list`), MCP servers (`agy mcp list`), conversation history (`agy conversations list`), and self-updates (`agy update`).
- **📡 Remote Control**: Check status, start, or stop `agy remote-control` directly from the browser.
- **🛠️ NAS & Network Ops Toolkit**:
  - Instant Network & DNS check (interfaces, routes, `/etc/resolv.conf`, IPv4/IPv6 latency)
  - One-click AI network diagnosis
  - System health snapshot (CPU load, RAM, disk usage) & Docker container status/stats
- **⭐ Custom Quick-Action Buttons**: Add and delete your own custom prompt shortcuts right from the web UI (persisted locally in `~/.config/agy-panel/custom_actions.json`).
- **💬 Free-Form AI Prompting**: Send ad-hoc prompts with optional model selection (`--model`) and `Ctrl+Enter` shortcut.
- **🌐 Bilingual UI (ZH / EN)**: Instant Chinese / English toggle in the header.
- **🔐 Optional Token Protection**: Set `AGY_PANEL_TOKEN` to require token authentication before accessing API endpoints.
- **🪶 Ultra-Lightweight**: Pure Python 3 standard library (`ThreadingHTTPServer`), zero `pip` dependencies, tiny memory footprint (~15 MB RAM).

---

## Prerequisites

1. **Python 3.9+** on your Linux host / NAS.
2. **`agy` CLI** installed and signed in under your user account:
   ```bash
   curl -fsSL https://antigravity.google/cli/install.sh | bash
   agy   # Complete one-time sign-in
   ```

---

## Quick Start

### Option 1: One-Line Install (Linux / fnOS)

```bash
git clone https://github.com/alexduringbuilt-svg/agy-panel.git
cd agy-panel
chmod +x scripts/install.sh
./scripts/install.sh
```

Or install directly without cloning:

```bash
AGY_PANEL_REPO="alexduringbuilt-svg/agy-panel" bash -c "$(curl -fsSL https://raw.githubusercontent.com/alexduringbuilt-svg/agy-panel/main/scripts/install.sh)"
```

Once installed, open in your browser:

```text
http://<your-host-ip>:18765
```

### Option 2: Run Manually

```bash
python3 app/server.py
```

---

## fnOS Desktop App (.fpk)

Want an **AGY Panel** icon directly on your fnOS desktop?

1. Install and start the backend service on fnOS using [Quick Start](#quick-start) above.
2. Download the matching `.fpk` package (`arm64` or `x86_64`) from [GitHub Releases](https://github.com/alexduringbuilt-svg/agy-panel/releases) — or build it yourself:
   ```bash
   ./scripts/build-fpk.sh arm64 1.0.0   # or x86_64
   ```
3. Open **fnOS App Center → Manual Install (手动安装)** and upload the `.fpk` file.

---

## Configuration

All settings are controlled via environment variables:

| Variable | Default | Description |
| --- | --- | --- |
| `AGY_PANEL_HOST` | `0.0.0.0` | Listen address |
| `AGY_PANEL_PORT` | `18765` | Listen port |
| `AGY_PANEL_TOKEN` | *(empty)* | Optional access token; when set, the UI prompts for it |
| `AGY_BIN` | auto-detected | Custom path to the `agy` executable |
| `AGY_PANEL_CONFIG_DIR` | `~/.config/agy-panel` | Directory storing custom quick-action buttons |

Example with token protection and custom port:

```bash
AGY_PANEL_PORT=18765 AGY_PANEL_TOKEN="my-secret-token" ./scripts/install.sh
```

---

## Uninstall

```bash
./scripts/uninstall.sh
```

---

## Security Notes

- By default, AGY Panel is intended for **trusted LAN / Tailscale / VPN** environments.
- If you expose it outside your LAN (e.g. via reverse proxy), **always** set `AGY_PANEL_TOKEN` and serve it over HTTPS.

---

## License

[MIT License](LICENSE)
