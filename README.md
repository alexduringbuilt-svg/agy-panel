<p align="center">
  <img src="assets/icon_128.png" width="96" height="96" alt="AGY Panel Logo" />
</p>

<h1 align="center">AGY Panel</h1>

<p align="center">
  <strong>轻量级、零依赖的 <code>agy</code> CLI 网页控制面板，专为 Linux 与飞牛 fnOS NAS 打造。</strong><br/>
  <strong>Lightweight, zero-dependency web dashboard for the <code>agy</code> CLI on Linux &amp; fnOS NAS.</strong>
</p>

<p align="center">
  <a href="#中文说明">简体中文</a> ·
  <a href="#english-documentation">English</a> ·
  <a href="https://github.com/alexduringbuilt-svg/agy-panel/releases">Releases (.fpk)</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9%2B-blue?style=flat-square" alt="Python 3.9+" />
  <img src="https://img.shields.io/badge/Dependencies-Zero-brightgreen?style=flat-square" alt="Zero Dependencies" />
  <img src="https://img.shields.io/badge/Platform-Linux%20%7C%20fnOS%20(ARM64%20%2F%20x86__64)-purple?style=flat-square" alt="Platform" />
  <img src="https://img.shields.io/badge/License-MIT-yellow?style=flat-square" alt="MIT License" />
</p>

---

> **免责声明 / Disclaimer:**  
> AGY Panel 是社区独立开发的非官方开源工具，仅作为本地 `agy` 命令行客户端的 Web 图形封装，与 Google 无任何关联、背书或授权关系。本仓库内所有代码与图标均为 100% 原创并采用 MIT 协议开源，不包含任何闭源二进制文件。  
> AGY Panel is an independent, unofficial open-source community web UI wrapper around the `agy` CLI. It is **not** affiliated with, endorsed by, or sponsored by Google. All code and icons in this repository are 100% original and MIT-licensed. No proprietary binaries are bundled.

> [!WARNING]
> **账号风控重要提醒 / Important Google Account Risk Notice:**  
> 在无桌面 Linux / NAS 环境下运行 `agy` CLI（尤其是通过多人共享代理节点、频繁切换出口 IP、或与常用 PC 端同时多设备登录同一个 Google 主号时），**有较高概率触发 Google 安全风控**（如提示 `Eligibility check failed`、要求重新验证甚至触发刷脸/身份核验）。  
> **避坑建议：**  
> 1. **最稳妥方案（推荐）**：直接在面板顶部点 **「⚙️ AI 引擎」** 接入 **DeepSeek、通义千问、智谱 GLM、Kimi 或本地 Ollama**（基于 API Key 或纯本地运行，**完全不会触发 Google 账号风控**）；  
> 2. 若需在 NAS 上使用 `agy` CLI，**切勿使用主力重要 Google 账号**，尽量使用干净固定的单一节点 IP，并避免开启高频自动刷新。  
>
> Running `agy` CLI on a headless Linux/NAS—especially behind shared/rotating proxy IPs or alongside another active PC session on the same Google account—**may trigger Google account security checks or eligibility verification** (`Eligibility check failed` / identity verification).  
> **Recommendations:** Prefer **⚙️ AI Engine** (API-based providers or local **Ollama**, which carry zero account ban/verification risk), or avoid using your primary Google account on headless/shared-IP NAS setups.

---

<a id="中文说明"></a>
## 🇨🇳 中文说明

### 🎬 视频演示（Video Demo）
[![AGY Panel 中文演示视频](assets/demo_preview.jpg)](https://www.bilibili.com/video/BV1ZwkUzWEHw/)

- 📺 **B站在线观看（中文解说 · 1080p 双语字幕）**：https://www.bilibili.com/video/BV1ZwkUzWEHw/
- ▶️ **YouTube 在线观看（English · 1080p 双语字幕）**：https://youtu.be/L23Xl7LCDbM
- 📥 **离线下载（GitHub Releases）**：[中文版 MP4](https://github.com/alexduringbuilt-svg/agy-panel/releases/download/v1.2.0/AGY_Panel_v1.2_ZH_Bilibili.mp4) · [English MP4](https://github.com/alexduringbuilt-svg/agy-panel/releases/download/v1.2.0/AGY_Panel_v1.2_EN_YouTube.mp4)

### 功能特性
- **📊 实时额度监控**：彩色进度条直观展示「每周剩余额度」与「5 小时剩余额度」，附带本地重置时间、实时倒计时及 5 分钟自动刷新开关。
- **🧩 CLI 生态管理**：一键查看可用模型（`agy models`）、已装插件（`agy plugin list`）、MCP 服务（`agy mcp list`）、历史会话（`agy conversations list`）及一键升级（`agy update`）。
- **📡 远程控制管理**：网页内一键查看/启动/停止 `agy remote-control`，随时用手机或浏览器远程接管。
- **🛠️ NAS & 网络运维工具箱**：
  - 网络 & DNS 快速体检（网卡、路由、DNS、IPv4/IPv6 与常用站点延迟）
  - AI 一键诊断主机网络
  - 系统资源监控（CPU 负载、内存、磁盘）与 Docker 容器运行状态/资源快照
- **⭐ 自定义快捷按钮**：支持在网页端自由添加/删除常用 Prompt 按钮（持久化保存在 `~/.config/agy-panel/custom_actions.json`）。
- **🧠 多 AI 引擎自由切换（支持国内直连 & 本地离线模型）**：除默认 `agy` CLI 外，点击顶部 **「⚙️ AI 引擎」** 即可一键接入 **DeepSeek、通义千问 Qwen、智谱 GLM、Kimi、Ollama 本地大模型** 或任意 OpenAI 兼容 API，无外网环境也能畅享 AI 管家！
- **💬 多轮连续对话记忆**：支持记住上下文连续追问（基于 `conversation_id`），随时点击「新对话」重置；支持下拉选择模型（`--model`）与推理速度（`low`/`medium`/`high`），`Ctrl + Enter` 快捷发送。
- **🌐 中/英文界面一键切换**：右上角随时切换中文与英文界面。
- **🔐 可选访问令牌保护**：配置 `AGY_PANEL_TOKEN` 后自动启用令牌校验，防止未授权访问。
- **🪶 极度轻量**：纯 Python 3 标准库编写，无需 `pip install`，常驻内存仅约 15 MB。

### 前置要求
1. Linux / 飞牛 NAS 已安装 **Python 3.9+**（飞牛 Debian 12 默认自带 Python 3.11）。
2. 已在当前用户下安装并登录 **`agy` CLI**：
   ```bash
   curl -fsSL https://antigravity.google/cli/install.sh | bash
   agy   # 按提示完成首次登录授权
   ```

### 快速部署（Linux / 飞牛 NAS）
**一键远程安装（自动配置开机自启）：**
```bash
AGY_PANEL_REPO="alexduringbuilt-svg/agy-panel" bash -c "$(curl -fsSL https://raw.githubusercontent.com/alexduringbuilt-svg/agy-panel/main/scripts/install.sh)"
```
或克隆仓库安装：
```bash
git clone https://github.com/alexduringbuilt-svg/agy-panel.git
cd agy-panel
chmod +x scripts/install.sh
./scripts/install.sh
```
安装完成后访问：`http://<你的NAS或服务器IP>:18765`

### 飞牛 fnOS 桌面图标（.fpk）
1. 先按上方步骤在飞牛宿主机启动后端服务；
2. 前往 [GitHub Releases](https://github.com/alexduringbuilt-svg/agy-panel/releases) 下载对应架构的安装包（ARM 飞牛选 `arm64`，x86 飞牛选 `x86_64`）；
3. 打开飞牛网页 → **应用中心** → **手动安装**，上传 `.fpk` 即可在飞牛桌面看到 **AGY Panel** 图标。

### 环境变量配置
| 变量名 | 默认值 | 说明 |
| --- | --- | --- |
| `AGY_PANEL_HOST` | `0.0.0.0` | 监听地址 |
| `AGY_PANEL_PORT` | `18765` | 监听端口 |
| `AGY_PANEL_TOKEN` | *(空)* | 可选访问密码/令牌，设置后网页需输入令牌才能操作 |
| `AGY_PANEL_PROMPT_TIMEOUT` | `180` | AI 单次指令超时时间（秒） |
| `AGY_PANEL_ALLOW_TOOLS` | `true` | 是否允许 AI 自主执行排查命令（开启时附加 `--dangerously-skip-permissions` 以避免无交互模式卡住） |
| `AGY_BIN` | 自动探测 | 自定义 `agy` 可执行文件路径 |

带密码保护安装示例：
```bash
AGY_PANEL_PORT=18765 AGY_PANEL_TOKEN="你的访问令牌" ./scripts/install.sh
```

### 卸载
```bash
./scripts/uninstall.sh
```

---

<a id="english-documentation"></a>
## 🇬🇧 English Documentation

### 🎬 Video Demo
[![AGY Panel Demo Video](assets/demo_preview.jpg)](https://youtu.be/L23Xl7LCDbM)

- ▶️ **Watch on YouTube (English · 1080p Bilingual Subtitles)**: https://youtu.be/L23Xl7LCDbM
- 📺 **Watch on Bilibili (Chinese · 1080p Bilingual Subtitles)**: https://www.bilibili.com/video/BV1ZwkUzWEHw/
- 📥 **Direct Downloads**: [English MP4](https://github.com/alexduringbuilt-svg/agy-panel/releases/download/v1.2.0/AGY_Panel_v1.2_EN_YouTube.mp4) · [Chinese MP4](https://github.com/alexduringbuilt-svg/agy-panel/releases/download/v1.2.0/AGY_Panel_v1.2_ZH_Bilibili.mp4)

### Features
- **📊 Real-Time Quota Monitor**: Visual progress bars for Weekly and 5-Hour remaining limits, local reset timestamps, live countdowns, and optional 5-minute auto-refresh.
- **🧩 CLI Management**: One-click inspection of available models (`agy models`), installed plugins (`agy plugin list`), MCP servers (`agy mcp list`), conversation history (`agy conversations list`), and self-updates (`agy update`).
- **📡 Remote Control**: Check status, start, or stop `agy remote-control` directly from the browser.
- **🛠️ NAS & Network Ops Toolkit**: Instant Network & DNS diagnostics, one-click AI network diagnosis, system health snapshot (CPU, RAM, disk), and Docker container status/stats.
- **⭐ Custom Quick-Action Buttons**: Add and delete custom prompt shortcuts directly from the UI (persisted in `~/.config/agy-panel/custom_actions.json`).
- **🧠 Multi-AI Engine Support (China-Direct & Local Offline)**: Beyond the default `agy` CLI, click **⚙️ AI Engine** to connect **DeepSeek, Qwen, GLM, Kimi, local Ollama**, or any OpenAI-compatible API — works even in offline or domestic-only networks!
- **💬 Multi-Turn Chat with Memory**: Persists `conversation_id` across turns so you can ask follow-ups and let `agy` execute tasks step by step, with a 1-click **New Chat** button, model & effort selectors (`low`/`medium`/`high`), and `Ctrl+Enter`.
- **🌐 Bilingual UI (ZH / EN)**: Instant Chinese / English toggle in the header.
- **🔐 Optional Token Auth**: Set `AGY_PANEL_TOKEN` to protect all API endpoints.
- **🪶 Ultra-Lightweight**: Pure Python 3 standard library (`ThreadingHTTPServer`), zero `pip` dependencies (~15 MB RAM).

### Quick Start
1. Ensure **Python 3.9+** and **`agy` CLI** are installed and signed in (`agy`).
2. Run the one-line installer (auto-configures `@reboot` autostart):
   ```bash
   AGY_PANEL_REPO="alexduringbuilt-svg/agy-panel" bash -c "$(curl -fsSL https://raw.githubusercontent.com/alexduringbuilt-svg/agy-panel/main/scripts/install.sh)"
   ```
3. Open `http://<your-host-ip>:18765` in your browser.

### fnOS Desktop App (.fpk)
1. Start the backend service on your fnOS host via Quick Start above.
2. Download the matching `.fpk` (`arm64` or `x86_64`) from [GitHub Releases](https://github.com/alexduringbuilt-svg/agy-panel/releases) — or build locally with `./scripts/build-fpk.sh arm64 1.0.1`.
3. Go to **fnOS App Center → Manual Install** and upload the `.fpk`.

### Configuration
| Variable | Default | Description |
| --- | --- | --- |
| `AGY_PANEL_HOST` | `0.0.0.0` | Listen address |
| `AGY_PANEL_PORT` | `18765` | Listen port |
| `AGY_PANEL_TOKEN` | *(empty)* | Optional access token |
| `AGY_PANEL_PROMPT_TIMEOUT` | `180` | Timeout (seconds) for AI prompt execution |
| `AGY_PANEL_ALLOW_TOOLS` | `true` | Pass `--dangerously-skip-permissions` in headless mode so tool-calling prompts do not stall waiting for approval |
| `AGY_BIN` | auto-detected | Custom path to `agy` executable |

### Security Notes
- Designed for trusted **LAN / Tailscale / VPN** environments.
- If exposed to the public internet (e.g. via reverse proxy), **always** set `AGY_PANEL_TOKEN` and enable HTTPS.

### License
[MIT License](LICENSE)
