#!/usr/bin/env python3
"""把 vibe-k12 管线台打包成 macOS .app 与可安装 DMG。

用法（必须在 vibe12 conda 环境里跑）：
    ~/miniconda3/envs/vibe12/bin/python tools/build_studio_dmg.py

产物：
    dist/vibe-k12 管线台.app
    dist/vibe-k12-studio-1.0.0-arm64.dmg
"""
from __future__ import annotations

import os
import plistlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
BUILD = ROOT / "build" / "studio-dmg"
DIST = ROOT / "dist"
APP_NAME = "vibe-k12 管线台"
APP_PATH = DIST / f"{APP_NAME}.app"
BUNDLE_ID = "com.vibek12.studio"
VERSION = "1.0.0"
DMG_NAME = f"vibe-k12-studio-{VERSION}-arm64.dmg"
DMG_PATH = DIST / DMG_NAME


def run(cmd: list[str], *, cwd: Path | None = None, env: dict | None = None, check: bool = True) -> subprocess.CompletedProcess:
    print("+", " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run(cmd, cwd=str(cwd) if cwd else None, env=env, check=check, text=True)


def make_icns() -> Path:
    """用管线台自己的 Logo 生成 macOS .icns。"""
    from PySide6.QtWidgets import QApplication

    app = QApplication([])
    from studio.desktop import make_logo_pixmap

    iconset = BUILD / "AppIcon.iconset"
    if iconset.exists():
        shutil.rmtree(iconset)
    iconset.mkdir(parents=True)
    specs = [
        (16, "icon_16x16.png"),
        (32, "icon_16x16@2x.png"),
        (32, "icon_32x32.png"),
        (64, "icon_32x32@2x.png"),
        (128, "icon_128x128.png"),
        (256, "icon_128x128@2x.png"),
        (256, "icon_256x256.png"),
        (512, "icon_256x256@2x.png"),
        (512, "icon_512x512.png"),
        (1024, "icon_512x512@2x.png"),
    ]
    for size, name in specs:
        if not make_logo_pixmap(size).save(str(iconset / name), "PNG"):
            raise RuntimeError(f"图标写入失败：{name}")
    icns = BUILD / "studio-icon.icns"
    if icns.exists():
        icns.unlink()
    run(["iconutil", "-c", "icns", str(iconset), "-o", str(icns)])
    app.quit()
    return icns


def build_app(icns: Path) -> None:
    if APP_PATH.exists():
        shutil.rmtree(APP_PATH)
    entry = ROOT / "studio" / "__main__.py"
    ui_src = ROOT / "studio" / "ui"
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm", "--clean", "--log-level", "WARN",
        "--windowed",
        "--name", APP_NAME,
        "--osx-bundle-identifier", BUNDLE_ID,
        "--icon", str(icns),
        "--paths", str(ROOT),
        "--add-data", f"{ui_src}:studio/ui",
        "--collect-submodules", "studio",
        "--hidden-import", "uvicorn.logging",
        "--hidden-import", "uvicorn.loops.auto",
        "--hidden-import", "uvicorn.loops.asyncio",
        "--hidden-import", "uvicorn.protocols.http.auto",
        "--hidden-import", "uvicorn.protocols.http.h11_impl",
        "--hidden-import", "uvicorn.protocols.http.httptools_impl",
        "--hidden-import", "uvicorn.protocols.websockets.auto",
        "--hidden-import", "uvicorn.lifespan.on",
        "--hidden-import", "uvicorn.lifespan.off",
        "--distpath", str(DIST),
        "--workpath", str(BUILD / "pyinstaller"),
        "--specpath", str(BUILD),
        str(entry),
    ]
    run(cmd, cwd=ROOT, env={**os.environ, "VIBE_STUDIO_BUILD": "1"})
    if not APP_PATH.is_dir():
        raise RuntimeError(f"未生成 .app：{APP_PATH}")

    # 补 Info.plist：版本、权限说明
    info_path = APP_PATH / "Contents" / "Info.plist"
    with info_path.open("rb") as fh:
        info = plistlib.load(fh)
    info.update({
        "CFBundleShortVersionString": VERSION,
        "CFBundleVersion": "1",
        "CFBundleDisplayName": APP_NAME,
        "CFBundleName": APP_NAME,
        "NSDocumentsFolderUsageDescription": "管线台需要读取 vibe-k12 仓库里的剧本、成片、封面和文档。",
        "NSNetworkVolumesUsageDescription": "管线台需要读取 NAS 上的视频归档目录，以显示每期的备份状态。",
        "NSRemovableVolumesUsageDescription": "管线台需要读取外接存储上的视频归档目录。",
    })
    with info_path.open("wb") as fh:
        plistlib.dump(info, fh)


def sign_app() -> None:
    run(["codesign", "--force", "--deep", "--sign", "-", "--timestamp=none", str(APP_PATH)])
    run(["codesign", "--verify", "--deep", "--strict", "--verbose=2", str(APP_PATH)])


def make_dmg() -> Path:
    stage = BUILD / "dmg-root"
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True)
    run(["ditto", str(APP_PATH), str(stage / APP_PATH.name)])
    (stage / "Applications").symlink_to("/Applications")
    if DMG_PATH.exists():
        DMG_PATH.unlink()
    run([
        "hdiutil", "create",
        "-volname", APP_NAME,
        "-srcfolder", str(stage),
        "-ov", "-format", "UDZO", "-fs", "HFS+",
        str(DMG_PATH),
    ])
    run(["hdiutil", "verify", str(DMG_PATH)])
    return DMG_PATH


def main() -> int:
    if sys.platform != "darwin":
        print("只能在 macOS 上打 .app / DMG", file=sys.stderr)
        return 1
    arch = subprocess.check_output(["uname", "-m"], text=True).strip()
    if arch != "arm64":
        print(f"注意：当前架构是 {arch}，DMG 文件名仍按 arm64 约定生成", file=sys.stderr)

    BUILD.mkdir(parents=True, exist_ok=True)
    DIST.mkdir(parents=True, exist_ok=True)
    icns = make_icns()
    build_app(icns)
    sign_app()
    dmg = make_dmg()
    size_mb = dmg.stat().st_size / (1024 * 1024)
    print(f"DMG_OK {dmg} ({size_mb:.1f} MB)")
    print(f"APP_OK {APP_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())