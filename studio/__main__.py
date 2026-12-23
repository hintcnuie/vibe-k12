"""默认入口：`python -m studio` 或打包后的 .app 可执行文件。

  无参数        → 桌面窗口 + 系统托盘（自动拉起本机 Web 服务）
  --server      → 只启动本机 Web 服务（浏览器访问；打包后由桌面端子进程调用）
  --no-splash / --capture / --selftest → 桌面程序自检参数
"""
from __future__ import annotations

import sys


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] in ("--server", "--port"):
        if __package__:
            from .runtime import main as runtime_main
        else:
            from studio.runtime import main as runtime_main

        return runtime_main(sys.argv[1:])
    if __package__:
        from .desktop import main as desktop_main
    else:
        from studio.desktop import main as desktop_main

    return desktop_main()


if __name__ == "__main__":
    sys.exit(main())
