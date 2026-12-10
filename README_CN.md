<p align="center">
  <img src="assets/icon_128.png" width="96" height="96" alt="AGY Panel Logo" />
</p>

<h1 align="center">AGY Panel</h1>

<p align="center">
  <strong>轻量级、零依赖的 <code>agy</code> CLI 网页控制面板，专为 Linux 与飞牛 fnOS NAS 打造。</strong>
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="#功能特性">功能特性</a> ·
  <a href="#快速部署">快速部署</a> ·
  <a href="#飞牛-fnos-桌面图标fpk">飞牛桌面图标 (.fpk)</a> ·
  <a href="#环境变量配置">环境变量配置</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9%2B-blue?style=flat-square" alt="Python 3.9+" />
  <img src="https://img.shields.io/badge/依赖-零第三方依赖-brightgreen?style=flat-square" alt="零依赖" />
  <img src="https://img.shields.io/badge/平台-Linux%20%7C%20fnOS%20(ARM64%20%2F%20x86__64)-purple?style=flat-square" alt="平台" />
  <img src="https://img.shields.io/badge/License-MIT-yellow?style=flat-square" alt="MIT License" />
</p>

---

> **免责声明：** AGY Panel 是社区独立开发的非官方开源工具，仅作为本地 `agy` 命令行客户端的 Web 图形封装，与 Google 无任何关联、背书或授权关系。本仓库内所有代码与图标均为 100% 原创并采用 MIT 协议开源，不包含任何闭源二进制文件。

> [!WARNING]
> **重要风险提示（使用 `agy` CLI 前必看）：**  
> 在无桌面 Linux / NAS 上运行 `agy` CLI（尤其是经过共享机场节点、出口 IP 波动、或与 PC 客户端同时多端登录同一个 Google 账号），**很容易触发 Google 安全风控**（例如 `Eligibility check failed`、账号异常拦截甚至要求人脸/身份验证）。  
> **强烈建议：**  
> 1. **优先使用内置「⚙️ AI 引擎」**：一键接入 **DeepSeek、通义千问、智谱 GLM、Kimi 或本地 Ollama**，通过 API Key 或本地模型驱动，**零封号/零风控风险**，且无需外网；  
> 2. 如果一定要在 NAS 上登录 `agy` CLI，**请勿绑定主力 Google 账号**，保持代理节点 IP 长期固定干净，且不要长期挂着高频自动刷新。

---

## 🎬 视频演示

[![AGY Panel 中文演示视频](assets/demo_preview.jpg)](https://www.bilibili.com/video/BV1ZwkUzWEHw/)

- 📺 **B站在线观看（中文解说 · 1080p 双语字幕）**：https://www.bilibili.com/video/BV1ZwkUzWEHw/
- ▶️ **YouTube 在线观看（English · 1080p 双语字幕）**：https://youtu.be/L23Xl7LCDbM
- 📥 **离线下载（GitHub Releases）**：[中文版 MP4](https://github.com/alexduringbuilt-svg/agy-panel/releases/download/v1.2.0/AGY_Panel_v1.2_ZH_Bilibili.mp4) · [English MP4](https://github.com/alexduringbuilt-svg/agy-panel/releases/download/v1.2.0/AGY_Panel_v1.2_EN_YouTube.mp4)

---

## 功能特性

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

---

## 前置要求

1. Linux / 飞牛 NAS 已安装 **Python 3.9+**（飞牛 Debian 12 默认自带 Python 3.11）。
2. 已在当前用户下安装并登录 **`agy` CLI**：
   ```bash
   curl -fsSL https://antigravity.google/cli/install.sh | bash
   agy   # 按提示完成首次登录授权
   ```

---

## 快速部署

### 方式一：一键脚本安装（推荐，自动配置开机自启）

```bash
git clone https://github.com/alexduringbuilt-svg/agy-panel.git
cd agy-panel
chmod +x scripts/install.sh
./scripts/install.sh
```

或者无需克隆，直接远程安装：

```bash
AGY_PANEL_REPO="alexduringbuilt-svg/agy-panel" bash -c "$(curl -fsSL https://raw.githubusercontent.com/alexduringbuilt-svg/agy-panel/main/scripts/install.sh)"
```

安装完成后，在浏览器打开：

```text
http://<你的NAS或服务器IP>:18765
```

### 方式二：直接手动运行

```bash
python3 app/server.py
```

---

## 飞牛 fnOS 桌面图标（.fpk）

希望在飞牛桌面直接点击图标打开 **AGY Panel**？

1. 先按上方 [快速部署](#快速部署) 在飞牛宿主机启动后端服务；
2. 前往 [GitHub Releases](https://github.com/alexduringbuilt-svg/agy-panel/releases) 下载对应架构的安装包（ARM 飞牛选 `arm64`，x86 飞牛选 `x86_64`），或者自行打包：
   ```bash
   ./scripts/build-fpk.sh arm64 1.0.0   # 或 x86_64
   ```
3. 打开飞牛网页 → **应用中心** → **手动安装**，上传 `.fpk` 文件即可。

---

## 环境变量配置

| 变量名 | 默认值 | 说明 |
| --- | --- | --- |
| `AGY_PANEL_HOST` | `0.0.0.0` | 监听地址 |
| `AGY_PANEL_PORT` | `18765` | 监听端口 |
| `AGY_PANEL_TOKEN` | *(空)* | 可选访问密码/令牌，设置后网页需输入令牌才能操作 |
| `AGY_BIN` | 自动探测 | 自定义 `agy` 可执行文件路径 |
| `AGY_PANEL_CONFIG_DIR` | `~/.config/agy-panel` | 自定义快捷按钮配置文件目录 |

带密码保护与自定义端口的安装示例：

```bash
AGY_PANEL_PORT=18765 AGY_PANEL_TOKEN="你的访问令牌" ./scripts/install.sh
```

---

## 卸载

```bash
./scripts/uninstall.sh
```

---

## 安全提示

- 本面板默认面向 **内网 / Tailscale / VPN** 环境使用。
- 如需通过反向代理暴露至公网，**务必**设置 `AGY_PANEL_TOKEN` 并启用 HTTPS。

---

## 开源协议

[MIT License](LICENSE)
