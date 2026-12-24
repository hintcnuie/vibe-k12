#!/usr/bin/env python3
"""AlphaPi 第 6 期封面：B 站版（内容在 1440 宽安全区）+ 头条版（内容压在中心 1080×608）。

技术向单人口播，封面改成纸感编辑风（与成片主题一致），不再沿用童趣色板。
用法：~/miniconda3/envs/vibe12/bin/python tools/make_cover_alphapi6.py
产物：covers/alphapi6/cover-bili-16x9.png、covers/alphapi6/toutiao-16x9.png
自检：ffmpeg -i covers/alphapi6/cover-bili-16x9.png -vf crop=1440:1080:240:0 covers/alphapi6/preview-4x3.png
"""
import base64
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.render import find_chromium  # noqa: E402

IMG = ROOT / "assets/alphapi6/images/cover-art.png"
OUTDIR = ROOT / "covers/alphapi6"

TITLE = "给小智 AI 接一座<br>NAS 媒体库"
SUB = "刷完小智之后：本地有声书、本地音乐，一次接进小智"
QUOTE = "板子只管问，NAS 负责答。<br><b>8bit / 24000Hz / 单声道 PCM，服务端实时转码。</b>"
BADGE = "AlphaPi 第 6 期"


def data_uri(p: Path) -> str:
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


HEAD = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1920px;height:1080px;overflow:hidden}
body{font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;color:#1B1A17}
#stage{position:absolute;inset:0;overflow:hidden;
  background:radial-gradient(120% 90% at 78% 12%,#FCFAF5 0%,#F4F0E5 52%,#E6DFCE 100%)}
#stage::after{content:"";position:absolute;inset:0;pointer-events:none;
  background:repeating-linear-gradient(90deg,rgba(120,105,80,.035) 0 1px,transparent 1px 4px),
             repeating-linear-gradient(0deg,rgba(120,105,80,.025) 0 1px,transparent 1px 5px),
             radial-gradient(120% 100% at 50% 50%,transparent 58%,rgba(90,75,50,.10) 100%)}
.blob{position:absolute;border-radius:50%;filter:blur(2px)}
.b1{width:560px;height:560px;left:-220px;top:-240px;background:#BFE0D8;opacity:.45}
.b2{width:460px;height:460px;right:-170px;bottom:-180px;background:#F2D9B8;opacity:.55}
.arch{position:absolute;border-radius:18px;background:#123A5A;color:#EAF7F2;
  font-weight:700;box-shadow:0 18px 36px rgba(18,58,90,.22);letter-spacing:1px}
.arch small{display:block;font-weight:500;color:#9BD6C2;letter-spacing:1px}
.kicker{font-size:26px;letter-spacing:7px;color:#2E6B63;font-weight:700}
.pill{display:inline-flex;align-items:center;border-radius:999px;font-weight:700;
  border:2px solid #8CC7B7;background:#F1FAF6;color:#1D7A62}
.pill.dark{background:#2E6B63;border-color:#2E6B63;color:#fff}
.card{position:absolute;background:#fff;border-radius:26px;box-shadow:0 30px 70px rgba(30,35,30,.20);
  overflow:hidden;border:9px solid #fff}
.card img{width:100%;height:100%;object-fit:cover;object-position:50% 16%}
.tape{position:absolute;background:rgba(255,197,61,.82);box-shadow:0 2px 6px rgba(0,0,0,.08)}
.seal{position:absolute;border:4px solid #A93226;color:#A93226;border-radius:8px;
  display:flex;align-items:center;justify-content:center;font-family:"Songti SC",serif;
  font-weight:700;background:rgba(255,255,255,.6);transform:rotate(-6deg)}
.rule{height:3px;background:linear-gradient(90deg,#2E6B63,#A93226);border-radius:2px}
</style></head><body><div id="stage">
  <div class="blob b1"></div><div class="blob b2"></div>
"""

BI = """<div style="position:absolute;left:240px;top:0;width:1440px;height:1080px">
  <div class="kicker" style="position:absolute;left:52px;top:142px">VIBE · K12 · ALPHAPI 第 6 期</div>
  <div style="position:absolute;left:52px;top:190px;width:820px;font-size:88px;line-height:1.18;
       font-weight:800;letter-spacing:-2px;color:#1B1A17">{title}</div>
  <div class="rule" style="position:absolute;left:54px;top:424px;width:360px"></div>
  <div style="position:absolute;left:52px;top:458px;width:760px;font-size:30px;line-height:1.5;
       color:#463F35;font-weight:500">{sub}</div>
  <div style="position:absolute;left:52px;top:560px;display:flex;gap:12px">
    <span class="pill dark" style="padding:10px 22px;font-size:23px">MyXiaoZhi :8100</span>
    <span class="pill" style="padding:10px 22px;font-size:23px">本地有声书</span>
    <span class="pill" style="padding:10px 22px;font-size:23px">本地音乐</span>
  </div>
  <div style="position:absolute;left:52px;top:664px;width:760px;font-size:24px;line-height:1.8;
       color:#5C564B">{quote}</div>
  <div style="position:absolute;left:52px;top:852px;font-size:21px;letter-spacing:2px;color:#8B857A">
    AlphaPi STEM · 小智 AI · Synology NAS
  </div>
  <div class="seal" style="left:54px;top:928px;width:74px;height:74px;font-size:38px">媒</div>
  <div style="position:absolute;right:52px;bottom:64px;font-size:21px;color:#8B857A;letter-spacing:2px">vibe-k12 · 技术向单人口播</div>

  <div class="card" style="right:30px;top:158px;width:520px;height:674px;transform:rotate(3.2deg)">
    <img src="__IMG__">
  </div>
  <div class="tape" style="right:232px;top:124px;width:150px;height:34px;transform:rotate(-4deg)"></div>
  <div class="arch" style="right:248px;top:812px;padding:14px 24px;font-size:22px;transform:rotate(-2.6deg)">
    NAS · MyXiaoZhi_MediaServer<small style="font-size:18px">Docker :8100 · 8bit PCM 实时转码</small>
  </div>
  <div style="position:absolute;right:150px;top:98px;background:#A93226;color:#fff;border-radius:12px;
       padding:10px 20px;font-size:24px;font-weight:800;transform:rotate(4deg);
       box-shadow:0 10px 22px rgba(169,50,38,.28)">{badge}</div>
</div>
"""

TT = """<div style="position:absolute;left:420px;top:236px;width:1080px;height:608px">
  <div class="kicker" style="position:absolute;left:4px;top:2px;font-size:22px;letter-spacing:5px">VIBE · K12 · ALPHAPI 第 6 期</div>
  <div style="position:absolute;left:0;top:48px;width:610px;font-size:64px;line-height:1.18;
       font-weight:800;letter-spacing:-1.5px;color:#1B1A17">{title}</div>
  <div class="rule" style="position:absolute;left:2px;top:224px;width:280px"></div>
  <div style="position:absolute;left:2px;top:250px;width:570px;font-size:25px;line-height:1.5;
       color:#463F35;font-weight:500">{sub}</div>
  <div style="position:absolute;left:2px;top:364px;display:flex;gap:9px">
    <span class="pill dark" style="padding:8px 16px;font-size:19px">MyXiaoZhi :8100</span>
    <span class="pill" style="padding:8px 16px;font-size:19px">本地有声书</span>
  </div>
  <div style="position:absolute;left:2px;top:446px;width:580px;font-size:19px;line-height:1.7;
       color:#5C564B">{quote}</div>
  <div class="card" style="right:10px;top:52px;width:402px;height:516px;transform:rotate(3.2deg)">
    <img src="__IMG__">
  </div>
  <div class="arch" style="right:186px;top:538px;padding:10px 18px;font-size:17px;transform:rotate(-2.6deg)">
    NAS · MyXiaoZhi_MediaServer<small style="font-size:14px">:8100 · 8bit PCM 实时转码</small>
  </div>
  <div style="position:absolute;right:126px;top:36px;background:#A93226;color:#fff;border-radius:9px;
       padding:7px 14px;font-size:18px;font-weight:800;transform:rotate(4deg)">{badge}</div>
  <div class="seal" style="left:4px;bottom:2px;width:58px;height:58px;font-size:30px">媒</div>
  <div style="position:absolute;right:2px;bottom:6px;font-size:18px;color:#8B857A;letter-spacing:1px">vibe-k12</div>
</div>
"""


def render(body: str, out: Path):
    html = HEAD + body.replace("{title}", TITLE).replace("{sub}", SUB) \
        .replace("{quote}", QUOTE).replace("{badge}", BADGE).replace("__IMG__", data_uri(IMG)) \
        + "</div></body></html>"
    tmp = Path(f"/tmp/_cover_alphapi6_{out.stem}.html")
    tmp.write_text(html, encoding="utf-8")
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=find_chromium(), args=["--font-render-hinting=none"])
        pg = b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        pg.goto(tmp.as_uri())
        pg.wait_for_timeout(1200)
        pg.screenshot(path=str(out), type="png")
        b.close()
    print("cover →", out)


if __name__ == "__main__":
    OUTDIR.mkdir(parents=True, exist_ok=True)
    render(BI, OUTDIR / "cover-bili-16x9.png")
    render(TT, OUTDIR / "toutiao-16x9.png")