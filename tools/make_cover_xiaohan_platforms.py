#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成《小寒》抖音竖版封面（9:16 / 3:4）与今日头条/西瓜 16:9 封面。

沿用 B 站封面的冰蓝雪景底色与右侧「小寒三候 + 腊八粥」插画：
  - 抖音 9:16：1080×1920，重要信息压在上方，底部留给抖音 UI；
  - 抖音 3:4：1080×1440，主页作品卡；
  - 头条 16:9：1920×1080，所有关键信息压进中心 1080×608 安全区。

用法：~/miniconda3/envs/vibe12/bin/python tools/make_cover_xiaohan_platforms.py
"""
import base64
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

VERTICAL_HTML = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:__H__px;overflow:hidden}
body{font-family:__SANS__}
#stage{position:absolute;inset:0;overflow:hidden;
  background:
    radial-gradient(460px 460px at 4% 2%,rgba(150,205,240,.55) 0%,rgba(150,205,240,0) 72%),
    radial-gradient(520px 520px at 100% 8%,rgba(105,175,225,.42) 0%,rgba(105,175,225,0) 72%),
    radial-gradient(500px 500px at -4% 100%,rgba(175,225,245,.60) 0%,rgba(175,225,245,0) 72%),
    radial-gradient(460px 460px at 96% 100%,rgba(205,235,250,.70) 0%,rgba(205,235,250,0) 72%),
    linear-gradient(180deg,#F7FCFF 0%,#E4F1FA 46%,#C9E2F1 100%);}
#stage::after{content:"";position:absolute;inset:0;pointer-events:none;opacity:.70;
  background-image:radial-gradient(rgba(255,255,255,.72) 3px,transparent 3.4px);background-size:82px 82px;}
.kicker{position:absolute;left:0;right:0;top:__KT__px;text-align:center;
  font-size:__KS__px;letter-spacing:.34em;color:#4B7590;font-weight:700;text-indent:.34em}
.title{position:absolute;left:0;right:0;top:__TT__px;text-align:center;
  font-family:__SERIF__;font-size:__TS__px;line-height:1;letter-spacing:.10em;text-indent:.10em;
  color:#16364D;font-weight:700}
.rule{position:absolute;left:50%;top:__RT__px;width:__RW__px;height:6px;margin-left:-__RHW__px;
  border-radius:4px;background:linear-gradient(90deg,#7EC8E8,#3A8FC7,#DDF4FF)}
.sub{position:absolute;left:0;right:0;top:__ST__px;text-align:center;
  font-family:__SERIF__;font-size:__SS__px;letter-spacing:.08em;color:#34546A}
.card{position:absolute;left:__CL__px;top:__CT__px;width:__CW__px;height:__CH__px;
  border-radius:38px;background:#DDECF6;border:10px solid #fff;overflow:hidden;
  transform:rotate(-1.8deg);box-shadow:0 30px 70px rgba(20,60,90,.26);z-index:1}
.card img{width:100%;height:100%;object-fit:cover;object-position:50% 48%;display:block}
.badge{position:absolute;right:__BR__px;top:__BT__px;transform:rotate(3deg);
  background:#E4573D;color:#fff;font-size:__BS__px;font-weight:800;letter-spacing:.08em;
  padding:12px 24px;border-radius:14px;box-shadow:0 12px 26px rgba(180,60,35,.30);z-index:3}
.tagline{position:absolute;left:0;right:0;top:__LT__px;text-align:center;
  font-size:__LS__px;font-weight:600;letter-spacing:.06em;color:#315B74}
.pills{position:absolute;left:0;right:0;top:__PT__px;display:flex;justify-content:center;gap:14px}
.pill{border-radius:999px;background:#fff;border:3px solid rgba(52,143,196,.46);
  color:#2B79A8;letter-spacing:.06em;padding:10px 22px;font-size:__PS__px;font-weight:700}
.pill.red{color:#B6472E;border-color:rgba(228,87,61,.45)}
.pill.green{color:#147C84;border-color:rgba(68,170,180,.5)}
</style></head><body><div id="stage">
  <div class="kicker">二十四节气 · 冬</div>
  <div class="title">小寒</div>
  <div class="rule"></div>
  <div class="sub">小寒连大吕 · 欢鹊垒新巢</div>
  <div class="badge">天文 · 汉字 · 腊八</div>
  <div class="card"><img src="__SANHOU__"></div>
  <div class="tagline">黄经 285° · 一年里最冷的时候到了</div>
  <div class="pills"><span class="pill">「寒」字的来历</span><span class="pill red">圭表测影</span><span class="pill green">腊八粥</span></div>
</div></body></html>"""

VERTICAL_LAYOUTS = {
    "9x16": dict(H=1920, KT=92, KS=30, TT=136, TS=232, RT=398, RW=210, RHW=105,
                 ST=430, SS=38, CL=160, CT=510, CW=760, CH=950, BR=98, BT=520,
                 BS=25, LT=1486, LS=30, PT=1534, PS=25),
    "3x4": dict(H=1440, KT=58, KS=24, TT=92, TS=176, RT=298, RW=170, RHW=85,
                ST=324, SS=29, CL=280, CT=384, CW=520, CH=650, BR=150, BT=394,
                BS=20, LT=1054, LS=24, PT=1094, PS=21),
}

TOUTIAO_HTML = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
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
  background-image:radial-gradient(rgba(255,255,255,.72) 2.8px,transparent 3.2px);background-size:76px 76px;}}
/* 头条/西瓜信息流封面安全区：中心 1080×608，左上角 (420,236) */
.safe{{position:absolute;left:420px;top:236px;width:1080px;height:608px}}
.kicker{{position:absolute;left:2px;top:0;font-size:23px;letter-spacing:.34em;color:#4B7590;font-weight:700}}
h1{{position:absolute;left:-6px;top:32px;font-family:{BASE_SERIF};font-size:146px;line-height:1;
  letter-spacing:.08em;color:#16364D;font-weight:700}}
.rule{{position:absolute;left:4px;top:196px;width:180px;height:5px;border-radius:4px;
  background:linear-gradient(90deg,#7EC8E8,#3A8FC7,#DDF4FF)}}
.sub{{position:absolute;left:4px;top:218px;width:690px;font-family:{BASE_SERIF};font-size:44px;
  line-height:1.32;letter-spacing:.04em;color:#34546A}}
.tags{{position:absolute;left:4px;top:354px;display:flex;gap:10px}}
.tag{{display:inline-block;border-radius:999px;background:#fff;border:2.5px solid rgba(52,143,196,.46);
  color:#2B79A8;letter-spacing:.04em;padding:8px 18px;font-size:21px;font-weight:700}}
.tag.red{{color:#B6472E;border-color:rgba(228,87,61,.45)}}
.tag.green{{color:#147C84;border-color:rgba(68,170,180,.5)}}
.note{{position:absolute;left:4px;top:412px;width:660px;font-size:21px;line-height:1.58;color:#41657C}}
.note b{{color:#16364D}}
.card{{position:absolute;right:0;top:34px;width:380px;height:475px;border-radius:24px;
  background:#DDECF6;border:8px solid #fff;overflow:hidden;transform:rotate(2deg);
  box-shadow:0 20px 46px rgba(20,60,90,.24);z-index:1}}
.card img{{width:100%;height:100%;object-fit:cover;object-position:50% 48%;display:block}}
.badge{{position:absolute;right:100px;top:2px;transform:rotate(-3deg);background:#E4573D;color:#fff;
  font-size:20px;font-weight:800;letter-spacing:.06em;padding:8px 18px;border-radius:11px;
  box-shadow:0 10px 22px rgba(180,60,35,.28);z-index:3}}
.corner{{position:absolute;right:4px;bottom:2px;font-size:19px;letter-spacing:.12em;color:#5D7C8E}}
</style></head><body><div id="stage"><div class="safe">
  <div class="kicker">二十四节气 · 冬</div>
  <h1>小寒</h1>
  <div class="rule"></div>
  <div class="sub">一年里最冷的时候<br>古人用一根竿子量出来</div>
  <div class="tags"><span class="tag">黄经 285°</span><span class="tag red">圭表测影</span><span class="tag green">腊八粥</span></div>
  <div class="note">北京圭表：<b>80 毫米高的表，正午影长 153.68 毫米</b><br>「寒」字、元稹诗与腊月老习俗，4 分钟讲清</div>
  <div class="card"><img src="{SANHOU}"></div>
  <div class="badge">天文 · 汉字 · 腊八</div>
  <div class="corner">vibe-k12</div>
</div></div></body></html>"""


def shoot(html: str, out: Path, w: int, h: int):
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(f"/tmp/xiaohan_platform_cover_{out.stem}.html")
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


def main():
    covers = ROOT / "covers/xiaohan"
    for name, cfg in VERTICAL_LAYOUTS.items():
        html = VERTICAL_HTML.replace("__SANS__", BASE_SANS).replace("__SERIF__", BASE_SERIF)
        html = html.replace("__SANHOU__", SANHOU)
        for k, v in cfg.items():
            html = html.replace(f"__{k}__", str(v))
        dst = covers / f"cover-douyin-{name}.png"
        shoot(html, dst, 1080, cfg["H"])
        if name == "9x16":
            asset = ROOT / "assets/xiaohan/images/cover-douyin-9x16.png"
            asset.parent.mkdir(parents=True, exist_ok=True)
            asset.write_bytes(dst.read_bytes())
            print("✔", asset)
    shoot(TOUTIAO_HTML, covers / "toutiao-16x9.png", 1920, 1080)


if __name__ == "__main__":
    main()
