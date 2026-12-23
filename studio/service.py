"""本机服务生命周期管理：单实例复用、启动子进程、健康检查、日志。"""
from __future__ import annotations

import json
import os
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from . import config


class ServiceError(RuntimeError):
    pass


class StudioService:
    """负责找到/拉起 vibe-k12 管线台的本机 FastAPI 服务。"""

    def __init__(self) -> None:
        self.port: int | None = None
        self.proc: subprocess.Popen | None = None
        self._log_path = config.DATA_DIR / "server.log"
        self._log_fh = None
        self._started_here = False
        self.started_at = time.time()

    # ---------- 探测 ----------
    @property
    def url(self) -> str:
        return f"http://{config.HOST}:{self.port}"

    def health(self, port: int, timeout: float = 0.8) -> dict | None:
        try:
            with urllib.request.urlopen(f"http://{config.HOST}:{port}/api/health", timeout=timeout) as resp:
                if resp.status != 200:
                    return None
                data = json.loads(resp.read().decode("utf-8"))
                if data.get("service") == config.SERVICE_ID and data.get("ok"):
                    return data
        except (urllib.error.URLError, OSError, ValueError, TimeoutError):
            return None
        return None

    @staticmethod
    def _port_free(port: int) -> bool:
        # 先探测是否已有监听（macOS 上 SO_REUSEADDR 可能让通配监听端口仍可被 127.0.0.1 绑定）
        probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        probe.settimeout(0.18)
        try:
            if probe.connect_ex((config.HOST, port)) == 0:
                return False
        except OSError:
            pass
        finally:
            probe.close()

        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.bind((config.HOST, port))
            return True
        except OSError:
            return False
        finally:
            s.close()

    def find_existing(self) -> int | None:
        env_port = os.getenv("VIBE_STUDIO_PORT")
        ports = [int(env_port)] if env_port else list(config.CANDIDATE_PORTS)
        for p in ports:
            if self.health(p):
                return p
        return None

    def pick_port(self) -> int:
        env_port = os.getenv("VIBE_STUDIO_PORT")
        if env_port:
            p = int(env_port)
            if self._port_free(p):
                return p
            raise ServiceError(f"端口 {p} 已被占用，且不是 vibe-k12 管线台服务。")
        for p in config.CANDIDATE_PORTS:
            if self._port_free(p):
                return p
        raise ServiceError(f"{config.CANDIDATE_PORTS[0]}–{config.CANDIDATE_PORTS[-1]} 端口都被占用，无法启动本机服务。")

    # ---------- 启动 / 停止 ----------
    def ensure_started(self, timeout: float = 25.0) -> str:
        existing = self.find_existing()
        if existing:
            self.port = existing
            self._started_here = False
            return self.url

        self.port = self.pick_port()
        self._log_path.parent.mkdir(parents=True, exist_ok=True)
        self._log_fh = self._log_path.open("a", encoding="utf-8", buffering=1)
        self._log_fh.write(f"\n\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} starting studio service on port {self.port} =====\n")
        env = os.environ.copy()
        env["VIBE_STUDIO_PORT"] = str(self.port)
        env["VIBE_STUDIO_ROOT"] = str(config.REPO_ROOT)
        env["PYTHONUNBUFFERED"] = "1"
        # 让 GUI 启动的子进程拥有可用的 homebrew / conda 工具路径
        extra = [str(Path(p)) for p in config.EXTRA_BIN if Path(p).is_dir()]
        env["PATH"] = os.pathsep.join(extra + [env.get("PATH", "/usr/bin:/bin")])

        if getattr(sys, "frozen", False):
            # PyInstaller 打包后 sys.executable 是 .app 内的可执行文件，不能带 -m
            cmd = [sys.executable, "--server", "--port", str(self.port)]
        else:
            cmd = [sys.executable, "-m", "studio.runtime", "--server", "--port", str(self.port)]
        kwargs: dict = {}
        if os.name == "posix":
            kwargs["start_new_session"] = True
        cwd = config.REPO_ROOT if config.REPO_ROOT.is_dir() else Path.home()
        self.proc = subprocess.Popen(
            cmd,
            cwd=str(cwd),
            env=env,
            stdout=self._log_fh,
            stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
            **kwargs,
        )
        self._started_here = True

        deadline = time.time() + timeout
        while time.time() < deadline:
            if self.proc.poll() is not None:
                tail = self.tail_log(12)
                raise ServiceError(
                    f"本机服务启动失败（退出码 {self.proc.returncode}）。\n\n{tail}"
                )
            if self.health(self.port):
                return self.url
            time.sleep(0.15)
        self.stop()
        raise ServiceError(f"等待本机服务超时（{timeout:.0f}s）。\n\n{self.tail_log(12)}")

    def stop(self) -> None:
        proc = self.proc
        self.proc = None
        if proc is not None and self._started_here and proc.poll() is None:
            try:
                if os.name == "posix":
                    os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
                else:
                    proc.terminate()
                proc.wait(timeout=3)
            except Exception:  # noqa: BLE001
                try:
                    if os.name == "posix":
                        os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
                    else:
                        proc.kill()
                except Exception:  # noqa: BLE001
                    pass
        if self._log_fh is not None:
            try:
                self._log_fh.close()
            except OSError:
                pass
            self._log_fh = None
        self._started_here = False

    # ---------- 其他 ----------
    @property
    def log_path(self) -> Path:
        return self._log_path

    def tail_log(self, lines: int = 200) -> str:
        if not self._log_path.is_file():
            return "（暂无日志）"
        try:
            text = self._log_path.read_text(encoding="utf-8", errors="replace")
            arr = text.splitlines()
            return "\n".join(arr[-lines:]) or "（暂无日志）"
        except OSError as e:
            return f"（日志读取失败：{e}）"

    def refresh_data(self) -> bool:
        if not self.port:
            return False
        try:
            req = urllib.request.Request(
                f"{self.url}/api/refresh", data=b"{}", method="POST",
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.status == 200
        except Exception:  # noqa: BLE001
            return False

    def is_running(self) -> bool:
        return bool(self.port) and self.health(self.port, timeout=0.5) is not None