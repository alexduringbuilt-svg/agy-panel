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
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

APP_DIR = Path(__file__).resolve().parent
HOME_DIR = Path(os.environ.get("HOME", str(Path.home())))
CONFIG_DIR = Path(os.environ.get("AGY_PANEL_CONFIG_DIR", str(HOME_DIR / ".config" / "agy-panel")))
CUSTOM_ACTIONS_FILE = CONFIG_DIR / "custom_actions.json"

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
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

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
            ver = run_cmd(cmd=[AGY_BIN, "--version"], timeout=10)
            self._send_json(
                {
                    "version": ver["stdout"].strip() or "unknown",
                    "hostname": socket.gethostname(),
                    "user": os.environ.get("USER", HOME_DIR.name),
                    "agy_path": AGY_BIN,
                    "port": PORT,
                    "auth_required": bool(AUTH_TOKEN),
                }
            )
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
        elif path == "/api/prompt":
            prompt = str(payload.get("prompt", "")).strip()
            model = str(payload.get("model", "")).strip()
            effort = str(payload.get("effort", "low")).strip().lower()
            conv_id = str(payload.get("conversation_id", "")).strip()
            if not prompt:
                self._send_json({"ok": False, "stderr": "Prompt cannot be empty"}, status=400)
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
    server = ThreadingHTTPServer((HOST, PORT), PanelHandler)
    print(f"AGY Panel listening on http://{HOST}:{PORT} (agy={AGY_BIN})", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
