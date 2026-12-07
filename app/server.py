#!/usr/bin/env python3
"""
AGY Panel - Lightweight, zero-dependency web dashboard for the `agy` CLI.
Unofficial community project. Not affiliated with or endorsed by Google.
"""

import json
import os
import re
import shutil
import socket
import subprocess
import time
import urllib.error
import urllib.request
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

APP_DIR = Path(__file__).resolve().parent
HOME_DIR = Path(os.environ.get("HOME", str(Path.home())))
CONFIG_DIR = Path(os.environ.get("AGY_PANEL_CONFIG_DIR", str(HOME_DIR / ".config" / "agy-panel")))
CUSTOM_ACTIONS_FILE = CONFIG_DIR / "custom_actions.json"
ENGINE_CONFIG_FILE = CONFIG_DIR / "engine.json"

OPENAI_SESSIONS = {}

ENGINE_PRESETS = {
    "agy": {"label": "agy CLI (Default)", "base_url": "", "model": ""},
    "deepseek": {"label": "DeepSeek (国内直连)", "base_url": "https://api.deepseek.com/v1", "model": "deepseek-chat"},
    "qwen": {"label": "通义千问 Qwen (国内直连)", "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1", "model": "qwen-plus"},
    "glm": {"label": "智谱 GLM (国内直连)", "base_url": "https://open.bigmodel.cn/api/paas/v4", "model": "glm-4-flash"},
    "kimi": {"label": "Kimi / Moonshot (国内直连)", "base_url": "https://api.moonshot.cn/v1", "model": "moonshot-v1-8k"},
    "ollama": {"label": "Ollama 本地大模型 (纯离线)", "base_url": "http://127.0.0.1:11434/v1", "model": "qwen2.5:7b"},
    "custom": {"label": "Custom OpenAI-Compatible API", "base_url": "", "model": ""},
}

HOST = os.environ.get("AGY_PANEL_HOST", "0.0.0.0")
PORT = int(os.environ.get("AGY_PANEL_PORT", "18765"))
AUTH_TOKEN = os.environ.get("AGY_PANEL_TOKEN", "").strip()
PROMPT_TIMEOUT = int(os.environ.get("AGY_PANEL_PROMPT_TIMEOUT", "180"))
ALLOW_TOOLS = os.environ.get("AGY_PANEL_ALLOW_TOOLS", "true").strip().lower() not in ("0", "false", "no")


def resolve_agy_bin() -> str:
    env_bin = os.environ.get("AGY_BIN", "").strip()
    if env_bin and Path(env_bin).exists():
        return env_bin
    found = shutil.which("agy")
    if found:
        return found
    default_local = HOME_DIR / ".local" / "bin" / "agy"
    return str(default_local)


AGY_BIN = resolve_agy_bin()
_VERSION_CACHE = {"value": None, "ts": 0.0}


def get_cached_agy_version() -> str:
    now = time.time()
    if _VERSION_CACHE["value"] is not None and (now - _VERSION_CACHE["ts"]) < 300:
        return _VERSION_CACHE["value"]
    ver = run_cmd(cmd=[AGY_BIN, "--version"], timeout=8)
    val = ver["stdout"].strip() or "not-installed"
    _VERSION_CACHE["value"] = val
    _VERSION_CACHE["ts"] = now
    return val

BASE_ENV = os.environ.copy()
BASE_ENV["HOME"] = str(HOME_DIR)
BASE_ENV["PATH"] = f"{HOME_DIR}/.local/bin:/usr/local/bin:/usr/bin:/bin:{BASE_ENV.get('PATH', '')}"
BASE_ENV["LANG"] = BASE_ENV.get("LANG", "en_US.UTF-8")
BASE_ENV["NO_COLOR"] = "1"

NET_CHECK_SCRIPT = r"""
echo "=== 1. Network Interfaces ==="
ip -brief addr show 2>/dev/null | grep -v "DOWN" || ifconfig 2>/dev/null | head -n 20
echo ""
echo "=== 2. Default Route ==="
ip route 2>/dev/null | head -n 8
echo ""
echo "=== 3. DNS (/etc/resolv.conf) ==="
cat /etc/resolv.conf 2>/dev/null
echo ""
echo "=== 4. Connectivity & Latency (IPv4) ==="
for host in https://www.baidu.com https://www.google.com https://api.github.com https://antigravity.google/cli/install.sh; do
  res=$(curl -4 -o /dev/null -s --max-time 6 -w "HTTP %{http_code} | total %{time_total}s (DNS %{time_namelookup}s)" "$host" 2>&1)
  printf "%-45s -> %s\n" "$host" "$res"
done
echo ""
echo "=== 5. IPv6 Check ==="
curl -6 -o /dev/null -s --max-time 4 -w "HTTP %{http_code} | total %{time_total}s\n" https://www.google.com/ || echo "IPv6 unreachable or timed out"
"""

SYS_STATUS_SCRIPT = r"""
echo "=== System ==="
uname -a
uptime
echo ""
echo "=== Memory ==="
free -h 2>/dev/null || vm_stat 2>/dev/null
echo ""
echo "=== Disk Usage ==="
df -h / /vol1 2>/dev/null || df -h /
"""

DOCKER_STATUS_SCRIPT = r"""
if ! command -v docker >/dev/null 2>&1; then
  echo "Docker CLI is not installed on this host."
  exit 0
fi
echo "=== Running Containers ==="
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Image}}" 2>&1
echo ""
echo "=== Resource Usage (Snapshot) ==="
docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.MemPerc}}" 2>&1
"""

def build_agy_prompt_cmd(
    prompt: str,
    model: str = "",
    effort: str = "low",
    conversation_id: str = "",
    json_output: bool = False,
):
    cmd = [AGY_BIN]
    if ALLOW_TOOLS:
        cmd.append("--dangerously-skip-permissions")
    if model:
        cmd += ["--model", model]
    if effort in ("low", "medium", "high", "xhigh", "max"):
        cmd += ["--effort", effort]
    if conversation_id:
        cmd += ["--conversation", conversation_id]
    if json_output:
        cmd += ["--output-format", "json"]
    cmd += ["--print-timeout", f"{max(PROMPT_TIMEOUT - 5, 30)}s", "-p", prompt]
    return cmd


ACTIONS = {
    "usage": {
        "label": "Quota Usage (agy usage)",
        "cmd": [AGY_BIN, "usage"],
        "timeout": 25,
    },
    "models": {
        "label": "Available Models (agy models)",
        "cmd": [AGY_BIN, "models"],
        "timeout": 25,
    },
    "plugins": {
        "label": "Installed Plugins (agy plugin list)",
        "cmd": [AGY_BIN, "plugin", "list"],
        "timeout": 25,
    },
    "mcp": {
        "label": "MCP Servers (agy mcp list)",
        "cmd": [AGY_BIN, "mcp", "list"],
        "timeout": 25,
    },
    "conversations": {
        "label": "Conversations (agy conversations list)",
        "cmd": [AGY_BIN, "conversations", "list"],
        "timeout": 25,
    },
    "net_check": {
        "label": "Network & DNS Check",
        "shell": NET_CHECK_SCRIPT,
        "timeout": 35,
    },
    "ai_net_debug": {
        "label": "AI Network Diagnosis",
        "cmd": build_agy_prompt_cmd(
            "Check this host's network interfaces, default routes, DNS configuration, and IPv4 connectivity (using curl -4 --max-time 5) to common domestic and international endpoints. Summarize the status concisely and list any optimization tips.",
            effort="low",
        ),
        "timeout": PROMPT_TIMEOUT,
    },
    "remote_status": {
        "label": "Remote Control Status",
        "cmd": [AGY_BIN, "remote-control", "status"],
        "timeout": 20,
    },
    "remote_start": {
        "label": "Start Remote Control",
        "cmd": [AGY_BIN, "remote-control", "start"],
        "timeout": 30,
    },
    "remote_stop": {
        "label": "Stop Remote Control",
        "cmd": [AGY_BIN, "remote-control", "stop"],
        "timeout": 20,
    },
    "sys_status": {
        "label": "System Resources",
        "shell": SYS_STATUS_SCRIPT,
        "timeout": 15,
    },
    "docker_status": {
        "label": "Docker Containers",
        "shell": DOCKER_STATUS_SCRIPT,
        "timeout": 20,
    },
    "agy_update": {
        "label": "Update agy CLI",
        "cmd": [AGY_BIN, "update"],
        "timeout": 90,
    },
}


def run_cmd(cmd=None, shell_script=None, timeout=60):
    started = time.time()
    try:
        if shell_script is not None:
            proc = subprocess.run(
                ["bash", "-c", shell_script],
                env=BASE_ENV,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
        else:
            proc = subprocess.run(
                cmd,
                env=BASE_ENV,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
        elapsed = round(time.time() - started, 2)
        return {
            "ok": proc.returncode == 0,
            "code": proc.returncode,
            "stdout": proc.stdout or "",
            "stderr": proc.stderr or "",
            "elapsed": elapsed,
        }
    except subprocess.TimeoutExpired:
        elapsed = round(time.time() - started, 2)
        return {
            "ok": False,
            "code": -1,
            "stdout": "",
            "stderr": f"Command timed out after {timeout}s",
            "elapsed": elapsed,
        }
    except Exception as exc:
        elapsed = round(time.time() - started, 2)
        return {
            "ok": False,
            "code": -1,
            "stdout": "",
            "stderr": str(exc),
            "elapsed": elapsed,
        }


def get_usage_data():
    res_json = run_cmd(cmd=[AGY_BIN, "usage", "--json"], timeout=25)
    parsed = None
    raw_text = (res_json["stdout"] + "\n" + res_json["stderr"]).strip()
    if res_json["ok"] and res_json["stdout"].strip():
        try:
            parsed = json.loads(res_json["stdout"])
            if isinstance(parsed, dict) and parsed.get("response"):
                raw_text = parsed["response"].strip()
        except Exception:
            parsed = None

    lower = raw_text.lower()
    not_logged_in = (
        not res_json["ok"]
        and any(
            kw in lower
            for kw in (
                "not logged in",
                "sign in",
                "authenticate",
                "unauthorized",
                "login",
                "credentials",
                "token",
                "keyring",
            )
        )
    )
    return {
        "ok": res_json["ok"],
        "logged_in": not not_logged_in and res_json["ok"],
        "not_logged_in": not_logged_in,
        "parsed": parsed,
        "raw": raw_text,
        "elapsed": res_json["elapsed"],
    }


def get_models_list():
    res = run_cmd(cmd=[AGY_BIN, "models"], timeout=20)
    models = []
    if res["ok"]:
        for line in res["stdout"].splitlines():
            s = line.strip()
            if not s or s.startswith(("Model", "---", "===")):
                continue
            token = re.split(r"\s{2,}|\t", s)[0].strip(" *•-")
            if token and len(token) < 64 and not token.lower().startswith("available"):
                if token not in models:
                    models.append(token)
    return {"ok": res["ok"], "models": models, "raw": res["stdout"].strip()}


def load_custom_actions():
    if not CUSTOM_ACTIONS_FILE.exists():
        return []
    try:
        data = json.loads(CUSTOM_ACTIONS_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def save_custom_actions(items):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CUSTOM_ACTIONS_FILE.write_text(
        json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def load_engine_config():
    default_cfg = {
        "provider": os.environ.get("AGY_PANEL_PROVIDER", "agy"),
        "base_url": os.environ.get("AGY_PANEL_API_BASE", ""),
        "api_key": os.environ.get("AGY_PANEL_API_KEY", ""),
        "model": os.environ.get("AGY_PANEL_API_MODEL", ""),
    }
    if ENGINE_CONFIG_FILE.exists():
        try:
            saved = json.loads(ENGINE_CONFIG_FILE.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                default_cfg.update({k: v for k, v in saved.items() if v is not None})
        except Exception:
            pass
    return default_cfg


def save_engine_config(cfg):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    ENGINE_CONFIG_FILE.write_text(
        json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    try:
        os.chmod(ENGINE_CONFIG_FILE, 0o600)
    except Exception:
        pass


def call_openai_compatible(cfg, prompt: str, model_override: str = "", conv_id: str = ""):
    started = time.time()
    base_url = cfg.get("base_url", "").rstrip("/")
    api_key = cfg.get("api_key", "").strip()
    model = (model_override or cfg.get("model") or "").strip()
    if not base_url or not model:
        return {
            "ok": False, "code": -1, "stdout": "",
            "stderr": "Please configure API Base URL and Model Name in AI Engine settings first.",
            "elapsed": 0.0, "conversation_id": conv_id, "total_tokens": None,
        }

    cid = conv_id or uuid.uuid4().hex[:12]
    history = OPENAI_SESSIONS.get(cid)
    if not history:
        sys_info = run_cmd(shell_script="uname -srm; free -h | head -n 2; df -h / /vol1 2>/dev/null | head -n 3", timeout=5)
        sys_ctx = sys_info["stdout"].strip()
        history = [{
            "role": "system",
            "content": (
                "You are a helpful AI assistant embedded inside AGY Panel on a Linux / fnOS NAS host. "
                "Answer concisely in the user's language with practical, safe steps.\n"
                f"Host snapshot:\n{sys_ctx}"
            ),
        }]
    history.append({"role": "user", "content": prompt})
    if len(history) > 21:
        history = [history[0]] + history[-20:]

    url = f"{base_url}/chat/completions"
    body = json.dumps({"model": model, "messages": history}, ensure_ascii=False).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=PROMPT_TIMEOUT) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        elapsed = round(time.time() - started, 2)
        reply = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        tokens = data.get("usage", {}).get("total_tokens")
        history.append({"role": "assistant", "content": reply})
        OPENAI_SESSIONS[cid] = history
        return {
            "ok": True, "code": 0, "stdout": reply, "stderr": "",
            "elapsed": elapsed, "conversation_id": cid, "total_tokens": tokens,
        }
    except urllib.error.HTTPError as exc:
        elapsed = round(time.time() - started, 2)
        err_body = exc.read().decode("utf-8", errors="replace")[:500]
        return {
            "ok": False, "code": exc.code, "stdout": "",
            "stderr": f"HTTP {exc.code}: {err_body}",
            "elapsed": elapsed, "conversation_id": cid, "total_tokens": None,
        }
    except Exception as exc:
        elapsed = round(time.time() - started, 2)
        return {
            "ok": False, "code": -1, "stdout": "",
            "stderr": str(exc),
            "elapsed": elapsed, "conversation_id": cid, "total_tokens": None,
        }


class PanelHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def _is_authorized(self) -> bool:
        if not AUTH_TOKEN:
            return True
        header_token = self.headers.get("X-Auth-Token", "").strip()
        if header_token == AUTH_TOKEN:
            return True
        query = parse_qs(urlparse(self.path).query)
        if query.get("token", [""])[0].strip() == AUTH_TOKEN:
            return True
        return False

    def _send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        try:
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def _send_file(self, path: Path, content_type: str):
        if not path.exists():
            self.send_error(404, "Not Found")
            return
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        if content_type.startswith("image/"):
            self.send_header("Cache-Control", "public, max-age=86400")
        else:
            self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(data)

    def _read_json_body(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        return json.loads(raw.decode("utf-8"))

    def do_GET(self):
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            self._send_file(APP_DIR / "index.html", "text/html; charset=utf-8")
            return
        if path in ("/icon.png", "/favicon.ico"):
            self._send_file(APP_DIR / "icon.png", "image/png")
            return
        if path == "/api/health":
            self._send_json({"ok": True, "auth_required": bool(AUTH_TOKEN)})
            return

        if not self._is_authorized():
            self._send_json({"ok": False, "error": "Unauthorized", "auth_required": True}, status=401)
            return

        if path == "/api/info":
            eng = load_engine_config()
            self._send_json(
                {
                    "version": get_cached_agy_version(),
                    "hostname": socket.gethostname(),
                    "user": os.environ.get("USER", HOME_DIR.name),
                    "agy_path": AGY_BIN,
                    "port": PORT,
                    "auth_required": bool(AUTH_TOKEN),
                    "provider": eng.get("provider", "agy"),
                    "provider_model": eng.get("model", ""),
                }
            )
        elif path == "/api/engine":
            eng = load_engine_config()
            self._send_json({
                "ok": True,
                "provider": eng.get("provider", "agy"),
                "base_url": eng.get("base_url", ""),
                "model": eng.get("model", ""),
                "has_api_key": bool(eng.get("api_key")),
                "presets": ENGINE_PRESETS,
            })
        elif path == "/api/usage":
            self._send_json(get_usage_data())
        elif path == "/api/models":
            self._send_json(get_models_list())
        elif path == "/api/custom-actions":
            self._send_json({"ok": True, "items": load_custom_actions()})
        else:
            self.send_error(404, "Not Found")

    def do_POST(self):
        if not self._is_authorized():
            self._send_json({"ok": False, "error": "Unauthorized", "auth_required": True}, status=401)
            return

        path = urlparse(self.path).path
        try:
            payload = self._read_json_body()
        except Exception:
            self._send_json({"ok": False, "stderr": "Invalid JSON body"}, status=400)
            return

        if path == "/api/action":
            action_id = str(payload.get("action", "")).strip()
            spec = ACTIONS.get(action_id)
            if not spec:
                self._send_json({"ok": False, "stderr": f"Unknown action: {action_id}"}, status=400)
                return
            res = run_cmd(
                cmd=spec.get("cmd"),
                shell_script=spec.get("shell"),
                timeout=spec.get("timeout", 60),
            )
            res["label"] = spec["label"]
            self._send_json(res)
        elif path == "/api/engine":
            eng = load_engine_config()
            provider = str(payload.get("provider", "agy")).strip()
            base_url = str(payload.get("base_url", "")).strip()
            model = str(payload.get("model", "")).strip()
            api_key = str(payload.get("api_key", "")).strip()
            eng["provider"] = provider
            eng["base_url"] = base_url
            eng["model"] = model
            if api_key:
                eng["api_key"] = api_key
            elif provider in ("agy", "ollama") and payload.get("clear_key"):
                eng["api_key"] = ""
            save_engine_config(eng)
            self._send_json({
                "ok": True,
                "provider": eng["provider"],
                "base_url": eng["base_url"],
                "model": eng["model"],
                "has_api_key": bool(eng.get("api_key")),
            })
        elif path == "/api/prompt":
            prompt = str(payload.get("prompt", "")).strip()
            model = str(payload.get("model", "")).strip()
            effort = str(payload.get("effort", "low")).strip().lower()
            conv_id = str(payload.get("conversation_id", "")).strip()
            if not prompt:
                self._send_json({"ok": False, "stderr": "Prompt cannot be empty"}, status=400)
                return
            eng = load_engine_config()
            if eng.get("provider", "agy") != "agy":
                res = call_openai_compatible(eng, prompt, model_override=model, conv_id=conv_id)
                short = prompt[:42] + ("..." if len(prompt) > 42 else "")
                res["label"] = f"{eng.get('provider')} ({model or eng.get('model')}) · \"{short}\""
                self._send_json(res)
                return
            cmd = build_agy_prompt_cmd(
                prompt=prompt,
                model=model,
                effort=effort,
                conversation_id=conv_id,
                json_output=True,
            )
            res = run_cmd(cmd=cmd, timeout=PROMPT_TIMEOUT)
            new_conv_id = conv_id
            tokens = None
            if res["stdout"].strip():
                try:
                    parsed = json.loads(res["stdout"])
                    if isinstance(parsed, dict):
                        if parsed.get("conversation_id"):
                            new_conv_id = parsed["conversation_id"]
                        if "response" in parsed and parsed["response"] is not None:
                            res["stdout"] = str(parsed["response"])
                        if isinstance(parsed.get("usage"), dict):
                            tokens = parsed["usage"].get("total_tokens")
                except Exception:
                    pass
            res["conversation_id"] = new_conv_id
            res["total_tokens"] = tokens
            short = prompt[:42] + ("..." if len(prompt) > 42 else "")
            res["label"] = f"agy{' --model ' + model if model else ''} -p \"{short}\""
            self._send_json(res)
        elif path == "/api/custom-actions":
            title = str(payload.get("title", "")).strip()[:40]
            prompt = str(payload.get("prompt", "")).strip()[:500]
            if not title or not prompt:
                self._send_json({"ok": False, "stderr": "Title and prompt are required"}, status=400)
                return
            items = load_custom_actions()
            item = {"id": uuid.uuid4().hex[:8], "title": title, "prompt": prompt}
            items.append(item)
            save_custom_actions(items)
            self._send_json({"ok": True, "item": item, "items": items})
        else:
            self.send_error(404, "Not Found")

    def do_DELETE(self):
        if not self._is_authorized():
            self._send_json({"ok": False, "error": "Unauthorized", "auth_required": True}, status=401)
            return

        path = urlparse(self.path).path
        if path.startswith("/api/custom-actions/"):
            target_id = path.rsplit("/", 1)[-1]
            items = [x for x in load_custom_actions() if x.get("id") != target_id]
            save_custom_actions(items)
            self._send_json({"ok": True, "items": items})
        else:
            self.send_error(404, "Not Found")


def main():
    # Pre-warm agy version cache before accepting requests so /api/info is always <1ms
    get_cached_agy_version()
    server = ThreadingHTTPServer((HOST, PORT), PanelHandler)
    print(f"AGY Panel listening on http://{HOST}:{PORT} (agy={AGY_BIN})", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
