"""路径、端口与运行环境配置。"""
from __future__ import annotations

import os
from pathlib import Path

APP_NAME = "vibe-k12 管线台"
APP_SHORT = "管线台"
SERVICE_ID = "vibe12-studio"
APP_VERSION = "1.0.0"

# studio/ 的上一级就是 vibe-k12 仓库根目录
REPO_ROOT = Path(
    os.getenv("VIBE_STUDIO_ROOT", Path(__file__).resolve().parent.parent)
).expanduser().resolve()

DATA_DIR = Path(
    os.getenv(
        "VIBE_STUDIO_DATA_DIR",
        Path.home() / "Library" / "Application Support" / "Vibe12 Studio",
    )
).expanduser()
DATA_DIR.mkdir(parents=True, exist_ok=True)

HOST = os.getenv("VIBE_STUDIO_HOST", "127.0.0.1")
PORT = int(os.getenv("VIBE_STUDIO_PORT", "8775"))
CANDIDATE_PORTS = (8775, 8776, 8777, 8778, 8779)

# 页面上的系统命令需要完整 PATH（从 Finder 启动时 PATH 往往只有 /usr/bin:/bin）
EXTRA_BIN = ("/opt/homebrew/bin", "/usr/local/bin")