#!/usr/bin/env python3
"""AlphaPi 第二期 · 今日头条/西瓜封面（1920×1080）。

和 B 站版同一套视觉，但把全部关键信息压进平台的中心安全区 1080×608
（西瓜/头条封面会在信息流里居中裁切，四周会被 UI 压住）。

用法：~/miniconda3/envs/vibe12/bin/python tools/make_cover_alphapi2_toutiao.py
产物：covers/alphapi2/toutiao-16x9.png
"""
import base64
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.render import find_chromium  # noqa: E402

IMG = ROOT / "assets/alphapi2/images/08-alphapi-zero.png"
OUT = ROOT / "covers/alphapi2/toutiao-16x9.png"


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
.blob{position:absolute;border-radius:50%;filter:blur(2px)}
.b1{width:620px;height:620px;left:-220px;top:120px;background:#BFE6FF;opacity:.45}
.b2{width:520px;height:520px;right:-170px;bottom:60px;background:#C9F0D8;opacity:.5}
/* 中心安全区：1080×608，左上角 (420,236) —— 所有字和图都必须落在这一格 */
.safe{position:absolute;left:420px;top:236px;width:1080px;height:608px}
.kicker{position:absolute;left:4px;top:2px;font-size:24px;letter-spacing:5px;color:#3C7A66;font-weight:600}
h1{position:absolute;left:0;top:48px;width:640px;font-size:76px;line-height:1.2;
  color:#123A5A;font-weight:800;letter-spacing:-1px}
h1 em{font-style:normal;color:#1D8A6B}
.sub{position:absolute;left:2px;top:266px;width:620px;font-size:30px;line-height:1.55;
  color:#3D637D;font-weight:500}
.tags{position:absolute;left:2px;top:378px;display:flex;gap:12px}
.pill{border:2px solid #9BD6C2;border-radius:999px;padding:9px 20px;font-size:22px;
  color:#1D7A62;background:#F2FCF8;font-weight:600}
.pill.solid{background:#1D8A6B;color:#fff;border-color:#1D8A6B}
.quote{position:absolute;left:2px;top:452px;width:640px;font-size:21px;line-height:1.7;color:#5C7F97}
.quote b{color:#123A5A}
.card{position:absolute;right:6px;top:60px;width:386px;height:500px;background:#fff;
  border-radius:20px;box-shadow:0 20px 44px rgba(16,60,90,.16);transform:rotate(-3deg);
  overflow:hidden;border:7px solid #fff}
.card img{width:100%;height:100%;object-fit:cover;object-position:50% 40%}
.badge{position:absolute;right:132px;top:26px;transform:rotate(4deg);
  background:#FF7A59;color:#fff;font-size:21px;font-weight:700;padding:8px 16px;
  border-radius:10px;box-shadow:0 10px 22px rgba(255,90,60,.28)}
.seal{position:absolute;left:2px;bottom:0;width:82px;height:82px;border-radius:8px;
  border:4px solid #C8402F;color:#C8402F;display:flex;align-items:center;justify-content:center;
  font-size:30px;font-weight:800;transform:rotate(-6deg);background:rgba(255,255,255,.72)}
.corner{position:absolute;right:2px;bottom:6px;font-size:20px;color:#6E93A8;letter-spacing:1px}
</style></head><body><div id="stage">
  <div class="blob b1"></div><div class="blob b2"></div>
  <div class="safe">
    <div class="kicker">VIBE · K12 · AlphaPi 第 1 课</div>
    <h1>让 <em>25</em> 颗小灯<br>说出 HELLO</h1>
    <div class="sub">写清单 → 送进 main.py → 重启它跑<br>九行代码，滚字不停</div>
    <div class="tags"><span class="pill solid">小学生也能玩</span>
      <span class="pill">九行代码</span><span class="pill">真板实拍</span></div>
    <div class="quote">25 颗灯一次只亮一个字母，<b>像小火车把 HELLO 滚过去</b></div>
    <div class="card"><img src="__IMG__"></div>
    <div class="badge">第 1 课 · 显示 HELLO</div>
    <div class="seal">灯</div>
    <div class="corner">vibe-k12</div>
  </div>
</div></body></html>"""


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    html = HTML.replace("__IMG__", data_uri(IMG))
    tmp = Path("/tmp/cover_alphapi2_toutiao.html")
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
