"""默认入口：`python -m studio`。

  无参数        → 桌面窗口 + 系统托盘（自动拉起本机 Web 服务）
  --server      → 只启动本机 Web 服务（浏览器访问）
  --no-splash / --capture / --selftest → 桌面程序自检参数
"""
from __future__ import annotations

import sys


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] in ("--server", "--port"):
        from .runtime import main as runtime_main

        return runtime_main(sys.argv[1:])
    from .desktop import main as desktop_main

    return desktop_main()


if __name__ == "__main__":
    sys.exit(main())