"""路径、端口与运行环境配置。"""
from __future__ import annotations

import os
import sys
from pathlib import Path

APP_NAME = "vibe-k12 管线台"
APP_SHORT = "管线台"
SERVICE_ID = "vibe12-studio"
APP_VERSION = "1.0.0"

DATA_DIR = Path(
    os.getenv(
        "VIBE_STUDIO_DATA_DIR",
        Path.home() / "Library" / "Application Support" / "Vibe12 Studio",
    )
).expanduser()
DATA_DIR.mkdir(parents=True, exist_ok=True)


def _looks_like_repo(path: Path) -> bool:
    return (path / "studio" / "pipelines.py").is_file() and (path / "content").is_dir()


def _resolve_repo_root() -> Path:
    """定位 vibe-k12 仓库。

    源码运行：studio/ 的上一级；打包成 .app 后：优先环境变量 VIBE_STUDIO_ROOT、
    数据目录下的 repo.txt，其次是本机常见仓库位置 / ~/Documents/dev/*。
    """
    env = os.getenv("VIBE_STUDIO_ROOT")
    if env:
        return Path(env).expanduser().resolve()

    frozen = bool(getattr(sys, "frozen", False))
    if not frozen:
        src_root = Path(__file__).resolve().parent.parent
        if _looks_like_repo(src_root):
            return src_root

    pointer = DATA_DIR / "repo.txt"
    if pointer.is_file():
        try:
            pointed = Path(pointer.read_text(encoding="utf-8").strip()).expanduser()
            if pointed and _looks_like_repo(pointed):
                return pointed.resolve()
        except OSError:
            pass

    candidates = [
        Path.home() / "Documents" / "dev" / "vibe12",
        Path.home() / "vibe12",
        Path.home() / "Documents" / "vibe12",
        Path.home() / "dev" / "vibe12",
    ]
    dev_dir = Path.home() / "Documents" / "dev"
    if dev_dir.is_dir():
        try:
            for child in sorted(dev_dir.iterdir()):
                if child.is_dir():
                    candidates.append(child)
        except OSError:
            pass
    for path in candidates:
        try:
            if _looks_like_repo(path):
                return path.resolve()
        except OSError:
            continue

    # 找不到时退回默认路径，页面会显示空状态，health 会标记 repo_exists=false
    return (Path.home() / "Documents" / "dev" / "vibe12").resolve()


# studio/ 的上一级就是 vibe-k12 仓库根目录（打包后按本机仓库定位）
REPO_ROOT = _resolve_repo_root()

HOST = os.getenv("VIBE_STUDIO_HOST", "127.0.0.1")
# NAS 归档根目录（测试或换 NAS 路径时可用环境变量覆盖）
NAS_ROOT = Path(os.getenv("VIBE_STUDIO_NAS_ROOT", "/Volumes/video/2026")).expanduser()
PORT = int(os.getenv("VIBE_STUDIO_PORT", "8775"))
CANDIDATE_PORTS = (8775, 8776, 8777, 8778, 8779)

# 页面上的系统命令需要完整 PATH（从 Finder 启动时 PATH 往往只有 /usr/bin:/bin）
EXTRA_BIN = ("/opt/homebrew/bin", "/usr/local/bin")
