#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""截取圭表 Three.js 互动网页的「小寒」专属动画：
冬至 270° → 小寒 285°（用 65% 时长走 15°，其余 35% 停在 285° 定格），
共 12 秒 / 30fps / 360 帧。输出 WebP 帧序列到 assets/xiaohan/clip，
供模板 guibiao_clip（默认读取 assets/clip/f_XXXX.webp）逐帧播放。

用法：
    ~/miniconda3/envs/vibe12/bin/python tools/capture_xiaohan_guibiao.py
"""
import glob
import io
import os
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
HTML = "file:///Users/think/Documents-Local/dev/guibiao-beijing-solar-terms/deliverables/圭表与二十四节气-ThreeJS互动演示.html"
OUT = ROOT / "assets" / "xiaohan" / "clip"
FPS = 30
SECONDS = 12
N = FPS * SECONDS
W, H = 1600, 900

CSS = """
html,body{width:1920px!important;height:1080px!important;overflow:hidden!important;background:#eef3fa!important}
.wrap{max-width:none!important;margin:0!important;padding:14px 20px 0!important}
header,.bar,footer,.notes{display:none!important}
.stage{gap:14px!important}
.panel-head{padding:8px 14px!important;font-size:20px!important}
.panel-head small{font-size:14px!important}
.canvasbox{height:550px!important}
.hud{left:12px!important;right:12px!important;bottom:12px!important;padding:8px 14px!important;font-size:16px!important;line-height:1.5!important;border-radius:10px!important}
.readouts{margin:10px 0!important;gap:10px!important}
.card{padding:9px 12px!important}
.card .k{font-size:14px!important}
.card .v{font-size:24px!important}
.lower{grid-template-columns:1fr!important;gap:0!important}
.chartbox{padding:8px 14px 10px!important}
.chartbox .panel-head{margin:-8px -14px 6px!important;padding:6px 14px!important;font-size:16px!important}
.chartbox canvas{height:252px!important}
.hud .warn{display:none!important}
"""


def lam_of(i: int) -> float:
    """前 65% 从冬至 270° 走到小寒 285°，后 35% 停在小寒定格。"""
    hold_at = int(N * 0.65)
    if i >= hold_at:
        return 285.0
    return 270.0 + 15.0 * i / hold_at


def main():
    exe = sorted(glob.glob(os.path.expanduser(
        "~/Library/Caches/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-mac-*/chrome-headless-shell")))[-1]
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("f_*.webp"):
        old.unlink()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, executable_path=exe, args=[
            "--no-sandbox", "--use-gl=angle", "--use-angle=swiftshader",
            "--enable-webgl", "--ignore-gpu-blocklist", "--force-color-profile=srgb"])
        page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        page.goto(HTML)
        page.wait_for_timeout(700)
        page.add_style_tag(content=CSS)
        page.wait_for_timeout(250)
        for i in range(N):
            lam = lam_of(i)
            page.locator("#lamSlider").evaluate(
                "(el,v)=>{el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}))}", lam)
            page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
            png = page.screenshot(type="png")
            im = Image.open(io.BytesIO(png)).convert("RGB").resize((W, H), Image.LANCZOS)
            im.save(OUT / f"f_{i:04d}.webp", quality=84, method=4)
            if i % 30 == 0:
                print(f"  {i}/{N}  lambda={lam:.2f}", flush=True)
        browser.close()
    print("done", N, "frames →", OUT)
    total = sum(p.stat().st_size for p in OUT.glob("f_*.webp"))
    print(f"total {total / 1024 / 1024:.1f} MB")


if __name__ == "__main__":
    main()
