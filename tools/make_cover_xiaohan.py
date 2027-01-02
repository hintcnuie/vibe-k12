#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成《小寒》B 站封面（1920×1080）与 4:3 预览。

用法：~/miniconda3/envs/vibe12/bin/python tools/make_cover_xiaohan.py
"""
import base64
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.render import find_chromium  # noqa: E402

BASE_SANS = '"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif'
BASE_SERIF = '"Songti SC","STSong","Source Han Serif SC",serif'


def data_uri(path: Path, mime="image/png") -> str:
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


SANHOU = data_uri(ROOT / "assets/xiaohan/images/cover-sanhou.png")

HTML = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1920px;height:1080px;overflow:hidden}}
body{{font-family:{BASE_SANS}}}
#stage{{position:absolute;inset:0;overflow:hidden;
  background:
    radial-gradient(420px 420px at 4% 2%,rgba(150,205,240,.52) 0%,rgba(150,205,240,0) 72%),
    radial-gradient(500px 500px at 100% 8%,rgba(105,175,225,.40) 0%,rgba(105,175,225,0) 72%),
    radial-gradient(500px 500px at -4% 100%,rgba(175,225,245,.58) 0%,rgba(175,225,245,0) 72%),
    radial-gradient(460px 460px at 96% 100%,rgba(205,235,250,.68) 0%,rgba(205,235,250,0) 72%),
    linear-gradient(180deg,#F7FCFF 0%,#E4F1FA 46%,#C9E2F1 100%);}}
#stage::after{{content:"";position:absolute;inset:0;pointer-events:none;opacity:.70;
  background-image:radial-gradient(rgba(255,255,255,.70) 2.8px,transparent 3.2px);background-size:76px 76px;}}
.safe{{position:absolute;left:240px;top:0;width:1440px;height:1080px}}
.txt{{position:absolute;left:74px;top:160px;width:660px}}
.kicker{{font-size:27px;letter-spacing:.4em;color:#4B7590;font-weight:700;margin-bottom:22px}}
.title{{font-family:{BASE_SERIF};font-size:246px;line-height:1;letter-spacing:.08em;
  color:#16364D;font-weight:700;text-indent:.08em}}
.rule{{width:230px;height:6px;margin:32px 0 26px;border-radius:4px;
  background:linear-gradient(90deg,#7EC8E8,#3A8FC7,#DDF4FF)}}
.sub{{font-family:{BASE_SERIF};font-size:58px;line-height:1.35;color:#34546A;letter-spacing:.06em}}
.tags{{margin-top:30px;display:flex;gap:14px;flex-wrap:wrap}}
.tag{{display:inline-block;border-radius:999px;background:#fff;border:3px solid rgba(52,143,196,.46);
  color:#2B79A8;letter-spacing:.08em;padding:12px 24px;font-size:25px;font-weight:600}}
.tag.red{{color:#B6472E;border-color:rgba(228,87,61,.45)}}
.tag.green{{color:#147C84;border-color:rgba(68,170,180,.5)}}
.corner{{position:absolute;left:74px;bottom:58px;font-size:23px;letter-spacing:.18em;color:#5D7C8E}}
.card{{position:absolute;left:744px;top:132px;width:620px;height:800px;border-radius:38px;
  background:#DDECF6;border:10px solid #fff;overflow:hidden;transform:rotate(1.8deg);
  box-shadow:0 28px 64px rgba(20,60,90,.24);z-index:1}}
.card img{{width:100%;height:100%;object-fit:cover;object-position:50% 48%;display:block}}
.badge{{position:absolute;z-index:3;left:700px;top:106px;transform:rotate(-4deg);background:#E4573D;color:#fff;
  font-size:26px;font-weight:800;padding:12px 24px;border-radius:14px;letter-spacing:.08em;
  box-shadow:0 12px 26px rgba(180,60,35,.28)}}
</style></head><body><div id="stage"><div class="safe">
  <div class="txt">
    <div class="kicker">二十四节气 · 冬</div>
    <div class="title">小寒</div>
    <div class="rule"></div>
    <div class="sub">小寒连大吕<br>欢鹊垒新巢</div>
    <div class="tags"><span class="tag">黄经 285°</span><span class="tag red">「寒」字的来历</span><span class="tag green">圭表测影</span></div>
  </div>
  <div class="badge">天文 · 汉字 · 腊八</div>
  <div class="card"><img src="{SANHOU}"></div>
  <div class="corner">二十四节气 · 小寒｜炉火与腊八粥，等春天</div>
</div></div></body></html>"""


def shoot(html: str, out: Path, w: int, h: int):
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(f"/tmp/xiaohan_cover_{out.stem}.html")
    tmp.write_text(html, encoding="utf-8")
    with sync_playwright() as pw:
        b = pw.chromium.launch(headless=True, executable_path=find_chromium(),
                               args=["--no-sandbox", "--font-render-hinting=none",
                                     "--force-color-profile=srgb"])
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        pg.goto(tmp.as_uri())
        pg.wait_for_timeout(500)
        pg.screenshot(path=str(out), animations="disabled")
        b.close()
    print("✔", out)


def preview_4x3(src: Path, dst: Path):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src),
                    "-vf", "crop=1440:1080:240:0", str(dst)], check=True)
    print("✔", dst)


if __name__ == "__main__":
    bili = ROOT / "covers/xiaohan/cover-bili-16x9.png"
    shoot(HTML, bili, 1920, 1080)
    preview_4x3(bili, ROOT / "covers/xiaohan/preview-4x3.png")
    # 供成片首屏整图封面使用（engine/build.py 会把 assets/<id> 复制到 out/<id>/assets）
    asset = ROOT / "assets/xiaohan/images/cover-bili-16x9.png"
    asset.parent.mkdir(parents=True, exist_ok=True)
    asset.write_bytes(bili.read_bytes())
    print("✔", asset)
