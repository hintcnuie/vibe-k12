#!/usr/bin/env python3
"""AlphaPi 第二期 B 站封面（1920×1080，内容全在居中 1440 宽安全区）。

用法：~/miniconda3/envs/vibe12/bin/python tools/make_cover_alphapi2.py
产物：covers/alphapi2/cover-bili-16x9.png（入库留档，out/ 被 gitignore）
自检：ffmpeg -i covers/alphapi2/cover-bili-16x9.png -vf crop=1440:1080:240:0 covers/alphapi2/preview-4x3.png
"""
import base64
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.render import find_chromium  # noqa: E402

IMG = ROOT / "assets/alphapi2/images/08-alphapi-zero.png"
OUT = ROOT / "covers/alphapi2/cover-bili-16x9.png"


def data_uri(p: Path) -> str:
    return "data:image/jpeg;base64," + base64.b64encode(p.read_bytes()).decode()


HTML = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1920px;height:1080px;overflow:hidden}
body{font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
#stage{position:absolute;inset:0;overflow:hidden;
  background:radial-gradient(120% 95% at 84% 6%,#FFFFFF 0%,#EAFBF3 46%,#D8F0EC 100%)}
#stage::after{content:"";position:absolute;inset:0;pointer-events:none;
  background:repeating-linear-gradient(90deg,rgba(18,58,90,.02) 0 1px,transparent 1px 4px),
             repeating-linear-gradient(0deg,rgba(18,58,90,.014) 0 1px,transparent 1px 5px)}
.safe{position:absolute;left:240px;top:0;width:1440px;height:1080px}
.blob{position:absolute;border-radius:50%;filter:blur(2px)}
.b1{width:520px;height:520px;left:-180px;top:-170px;background:#BFE6FF;opacity:.5}
.b2{width:420px;height:420px;right:-150px;bottom:-140px;background:#C9F0D8;opacity:.55}
.kicker{position:absolute;left:52px;top:196px;font-size:26px;letter-spacing:6px;
  color:#3C7A66;font-weight:600}
h1{position:absolute;left:52px;top:250px;width:760px;font-size:84px;line-height:1.18;
  color:#123A5A;font-weight:800;letter-spacing:-1px}
h1 em{font-style:normal;color:#1D8A6B}
.sub{position:absolute;left:52px;top:512px;width:700px;font-size:36px;line-height:1.6;
  color:#3D637D;font-weight:500}
.tags{position:absolute;left:52px;top:640px;display:flex;gap:16px}
.pill{border:2px solid #9BD6C2;border-radius:999px;padding:12px 26px;font-size:26px;
  color:#1D7A62;background:#F2FCF8;font-weight:600}
.pill.solid{background:#1D8A6B;color:#fff;border-color:#1D8A6B}
.quote{position:absolute;left:52px;top:742px;width:700px;font-size:25px;line-height:1.85;
  color:#5C7F97}
.quote b{color:#123A5A}
.card{position:absolute;right:40px;top:196px;width:530px;height:660px;background:#fff;
  border-radius:26px;box-shadow:0 26px 60px rgba(16,60,90,.16);transform:rotate(-3.5deg);
  overflow:hidden;border:8px solid #fff}
.card img{width:100%;height:100%;object-fit:cover;object-position:50% 40%}
.badge{position:absolute;right:6px;top:132px;transform:rotate(4deg);
  background:#FF7A59;color:#fff;font-size:24px;font-weight:700;padding:10px 20px;
  border-radius:12px;box-shadow:0 10px 22px rgba(255,90,60,.28)}
.seal{position:absolute;left:52px;bottom:86px;width:96px;height:96px;border-radius:8px;
  border:4px solid #C8402F;color:#C8402F;display:flex;align-items:center;justify-content:center;
  font-size:34px;font-weight:800;line-height:1.05;text-align:center;letter-spacing:2px;
  transform:rotate(-6deg);background:rgba(255,255,255,.72)}
.corner{position:absolute;right:60px;bottom:96px;font-size:22px;color:#6E93A8;letter-spacing:1px}
</style></head><body><div id="stage"><div class="safe">
  <div class="blob b1"></div><div class="blob b2"></div>
  <div class="kicker">VIBE · K12 · AlphaPi 第 1 课</div>
  <h1>让 <em>25</em> 颗小灯<br>说出 HELLO</h1>
  <div class="sub">写清单 → 送进 main.py → 重启它跑<br>九行代码，滚字不停。</div>
  <div class="tags"><span class="pill solid">小学生也能玩</span>
    <span class="pill">九行代码</span><span class="pill">真板实拍</span></div>
  <div class="quote">25 颗灯一次只亮一个字母，<b>像小火车把 HELLO 滚过去</b>；<br>
    三点五秒是试出来的，不是课本规定。</div>
  <div class="card"><img src="__IMG__"></div>
  <div class="badge">第 1 课 · 显示 HELLO</div>
  <div class="seal">灯</div>
  <div class="corner">vibe-k12 · AlphaPi 第 1 课</div>
</div></div></body></html>"""


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    html = HTML.replace("__IMG__", data_uri(IMG))
    tmp = Path("/tmp/cover_alphapi2.html")
    tmp.write_text(html, encoding="utf-8")
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=find_chromium(), args=["--font-render-hinting=none"])
        pg = b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        pg.goto(tmp.as_uri())
        pg.wait_for_timeout(1200)
        pg.screenshot(path=str(OUT))
        b.close()
    print(OUT)


if __name__ == "__main__":
    main()
