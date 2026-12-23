"""服务端入口：`python -m studio.runtime --server`。

桌面程序与浏览器共用同一个本机服务；不做第二套业务逻辑。
"""
from __future__ import annotations

import argparse
import os
import sys


def run_server(port: int | None = None) -> None:
    import uvicorn

    from . import config
    from .server import app as fastapi_app

    p = port or int(os.getenv("VIBE_STUDIO_PORT", str(config.PORT)))
    uvicorn.run(
        fastapi_app,
        host=config.HOST,
        port=p,
        log_level="info",
        access_log=False,
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="vibe-k12 管线台服务")
    ap.add_argument("--server", action="store_true", help="只运行本机 Web 服务")
    ap.add_argument("--port", type=int, default=None)
    args = ap.parse_args(argv)
    if args.server:
        run_server(args.port)
        return 0
    raise SystemExit("用法：python -m studio.runtime --server")


if __name__ == "__main__":
    sys.exit(main())