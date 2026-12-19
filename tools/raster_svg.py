#!/usr/bin/env python3
"""把 SVG 插画栅格成 PNG，给 figure 模板用。

为什么必须转换：figure 是 <img src="...">，而这两个插画 SVG 只有 viewBox、
没有 width/height，Chromium 里按 <img> 引用时内在尺寸为 0，画面上只剩一张小白纸
（不报错，最容易漏）。栅格成固定像素的 PNG 后，尺寸稳定。

用法：~/miniconda3/envs/vibe12/bin/python tools/raster_svg.py <in.svg> <out.png> <w> <h>
"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.render import find_chromium  # noqa: E402


def raster(svg: Path, out: Path, w: int, h: int, scale: int = 2):
    html = f"""<!DOCTYPE html><html><body style="margin:0;background:#fff">
<img src="file://{svg}" style="width:{w}px;height:{h}px;display:block"></body></html>"""
    tmp = Path(f"/tmp/_raster_{out.stem}.html")
    tmp.write_text(html, encoding="utf-8")
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=find_chromium())
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale)
        pg.goto(tmp.as_uri())
        pg.wait_for_timeout(800)
        pg.screenshot(path=str(out), omit_background=False)
        b.close()
    print(out, out.stat().st_size)


if __name__ == "__main__":
    raster(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(),
           int(sys.argv[3]), int(sys.argv[4]))
