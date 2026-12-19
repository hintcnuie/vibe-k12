#!/usr/bin/env python3
"""AlphaPi 期 B站投稿封面（16:9 与 4:3 两版）。

B站封面规范（2025 创作中心）：
- 1146×717 起，最低 960×600，≤5MB，PNG/JPEG
- 底部约 120px 会被播放量/时长压住，右上角 120×120 留给热门角标
- 压字高度 ≥140px 才在信息流里看得清

用法：~/miniconda3/envs/vibe12/bin/python tools/make_cover_bili.py
产物：covers/alphapi/cover-bili-16x9.png、cover-bili-4x3.png
"""
import base64
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.render import find_chromium  # noqa: E402

IMG = ROOT / "assets/alphapi/images/board-front.jpg"
OUT_DIR = ROOT / "covers/alphapi"


def data_uri(p: Path) -> str:
    return "data:image/jpeg;base64," + base64.b64encode(p.read_bytes()).decode()


HTML = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:__W__px;height:1080px;overflow:hidden}
body{font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
#stage{position:absolute;inset:0;overflow:hidden;
  background:radial-gradient(120% 95% at 82% 8%,#FFFFFF 0%,#EAFBF3 46%,#D6EFEA 100%)}
#stage::after{content:"";position:absolute;inset:0;pointer-events:none;
  background:repeating-linear-gradient(90deg,rgba(18,58,90,.02) 0 1px,transparent 1px 4px),
             repeating-linear-gradient(0deg,rgba(18,58,90,.014) 0 1px,transparent 1px 5px)}
.blob{position:absolute;border-radius:50%;filter:blur(3px)}
.b1{width:560px;height:560px;left:-190px;top:-180px;background:#BFE6FF;opacity:.5}
.b2{width:460px;height:460px;right:-170px;bottom:-150px;background:#C9F0D8;opacity:.55}
.kicker{position:absolute;left:__L__px;top:138px;font-size:28px;letter-spacing:5px;
  color:#3C7A66;font-weight:700}
h1{position:absolute;left:__L__px;top:186px;width:__TW__px;color:#123A5A;font-weight:900}
h1 .l1{font-size:__H1A__px;line-height:1.08;letter-spacing:2px}
h1 .l2{font-size:__H1B__px;line-height:1.02;letter-spacing:-2px;color:#1D8A6B;margin-top:6px}
.sub{position:absolute;left:__L__px;top:__SUBT__px;width:__TW__px;font-size:48px;line-height:1.35;
  color:#33586F;font-weight:700}
.tags{position:absolute;left:__L__px;top:__TAGST__px;display:flex;gap:16px}
.pill{border:2px solid #9BD6C2;border-radius:999px;padding:12px 24px;font-size:26px;
  color:#1D7A62;background:#F2FCF8;font-weight:700}
.pill.solid{background:#1D8A6B;color:#fff;border-color:#1D8A6B}
.card{position:absolute;right:__CR__px;top:__CT__px;width:__CW__px;height:__CH__px;background:#fff;
  border-radius:26px;box-shadow:0 26px 60px rgba(16,60,90,.18);transform:rotate(-3.5deg);
  overflow:hidden;border:8px solid #fff}
.card img{width:100%;height:100%;object-fit:cover;object-position:50% 40%}
.badge{position:absolute;right:__CR__px;top:__BT__px;transform:rotate(4deg);
  background:#FF7A59;color:#fff;font-size:26px;font-weight:800;padding:10px 22px;
  border-radius:12px;box-shadow:0 10px 22px rgba(255,90,60,.3)}
.corner{position:absolute;left:__L__px;bottom:132px;font-size:22px;color:#5C8AA0;letter-spacing:1px}
</style></head><body><div id="stage">
  <div class="blob b1"></div><div class="blob b2"></div>
  <div class="kicker">VIBE · K12 单片机第一课</div>
  <h1><div class="l1">给小学生介绍</div><div class="l2">AlphaPi</div></h1>
  <div class="sub">顺便普及一点单片机知识</div>
  <div class="tags"><span class="pill solid">小学生也能玩</span><span class="pill">真板实拍</span></div>
  <div class="card"><img src="__IMG__"></div>
  <div class="badge">AlphaPi Zero</div>
  <div class="corner">vibe-k12 · 芯片、两个小脑子、摇一摇</div>
</div></body></html>"""

# 16:9 / 4:3 两套版面参数（都留出底部 120px 与右上角 120×120）
LAYOUTS = {
    "16x9": dict(W=1920, L=120, TW=880, H1A=96, H1B=152, SUBT=500, TAGST=610,
                 CR=60, CT=170, CW=640, CH=740, BT=140),
    "4x3": dict(W=1440, L=92, TW=720, H1A=84, H1B=132, SUBT=452, TAGST=556,
                CR=48, CT=150, CW=540, CH=640, BT=120),
}


def build(name: str, cfg: dict) -> Path:
    html = HTML.replace("__IMG__", data_uri(IMG))
    for k, v in cfg.items():
        html = html.replace(f"__{k}__", str(v))
    tmp = Path(f"/tmp/cover_bili_{name}.html")
    tmp.write_text(html, encoding="utf-8")
    out = OUT_DIR / f"cover-bili-{name}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=find_chromium(), args=["--font-render-hinting=none"])
        pg = b.new_page(viewport={"width": cfg["W"], "height": 1080}, device_scale_factor=1)
        pg.goto(tmp.as_uri())
        pg.wait_for_timeout(1000)
        pg.screenshot(path=str(out))
        b.close()
    print(out)
    return out


if __name__ == "__main__":
    for n, c in LAYOUTS.items():
        build(n, c)
