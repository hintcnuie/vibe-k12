#!/usr/bin/env python3
"""S07 科举与制度 第 1 期封面：B 站版（内容在 1440 宽安全区）+ 头条版（内容压在中心 1080×608）。

纸感编辑风 + 论文书页实物卡，和成片 theme=paper 统一。
用法：~/miniconda3/envs/vibe12/bin/python tools/make_cover_keju_wugong.py
产物：covers/keju-wugong/cover-bili-16x9.png、toutiao-16x9.png
自检：ffmpeg -i covers/keju-wugong/cover-bili-16x9.png -vf crop=1440:1080:240:0 covers/keju-wugong/preview-4x3.png
"""
import base64
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.render import find_chromium  # noqa: E402

IMG = ROOT / "assets/keju-wugong/images/p1.png"
OUTDIR = ROOT / "covers/keju-wugong"

TITLE = "不是举人，<br>也能做官？"
SUB = "清代科举里的「科甲」与「五贡」"
QUOTE = "科甲是塔尖，五贡是侧梯。<br><b>古文引文附来源，片尾列全部文献。</b>"
BADGE = "S07 · 第 1 期"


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
.b1{width:560px;height:560px;left:-220px;top:-240px;background:#BFE0D8;opacity:.40}
.b2{width:460px;height:460px;right:-170px;bottom:-180px;background:#F2D9B8;opacity:.52}
.serif{font-family:"Songti SC","STSong","Noto Serif CJK SC",serif}
.kicker{font-size:26px;letter-spacing:7px;color:#2E6B63;font-weight:700}
.pill{display:inline-flex;align-items:center;border-radius:999px;font-weight:700;
  border:2px solid #8CC7B7;background:#F1FAF6;color:#1D7A62}
.pill.dark{background:#2E6B63;border-color:#2E6B63;color:#fff}
.pill.red{border-color:#D49B93;background:#FBF2EF;color:#A93226}
.card{position:absolute;background:#fff;border-radius:20px;box-shadow:0 30px 70px rgba(30,35,30,.20);
  overflow:hidden;border:9px solid #fff}
.card img{width:100%;height:100%;object-fit:contain;object-position:50% 50%;padding:10px;background:#fff}
.card::after{content:"";position:absolute;inset:0;box-shadow:inset 0 0 0 1px rgba(27,26,23,.08)}
.tape{position:absolute;background:rgba(255,197,61,.82);box-shadow:0 2px 6px rgba(0,0,0,.08)}
.seal{position:absolute;border:4px solid #A93226;color:#A93226;border-radius:8px;
  display:flex;align-items:center;justify-content:center;font-family:"Songti SC",serif;
  font-weight:700;background:rgba(255,255,255,.62);transform:rotate(-6deg)}
.rule{height:3px;background:linear-gradient(90deg,#2E6B63,#A93226);border-radius:2px}
.qcard{position:absolute;background:#FBF8F0;border:1.5px solid rgba(27,26,23,.14);border-left:6px solid #A93226;
  border-radius:10px;box-shadow:0 14px 30px rgba(55,42,20,.12);padding:16px 22px}
.qcard .qt{font-family:"Songti SC","STSong",serif;font-size:25px;line-height:1.55;color:#1B1A17;font-weight:700}
.qcard .qs{margin-top:8px;font-size:18px;color:#A93226;letter-spacing:.06em}
.tag{position:absolute;background:#fff;border:1.5px solid rgba(27,26,23,.16);border-radius:12px;
  box-shadow:0 12px 26px rgba(55,42,20,.14);color:#463F35;font-weight:600}
</style></head><body><div id="stage">
  <div class="blob b1"></div><div class="blob b2"></div>
"""

BI = """<div style="position:absolute;left:240px;top:0;width:1440px;height:1080px">
  <div class="kicker" style="position:absolute;left:52px;top:130px">VIBE · K12 · 科举与制度 第 1 期</div>
  <div class="serif" style="position:absolute;left:48px;top:176px;width:900px;font-size:106px;line-height:1.16;
       font-weight:800;letter-spacing:0;color:#1B1A17">{title}</div>
  <div class="rule" style="position:absolute;left:54px;top:452px;width:360px"></div>
  <div class="serif" style="position:absolute;left:52px;top:484px;width:760px;font-size:37px;line-height:1.45;
       color:#2E2A24;font-weight:700">{sub}</div>
  <div style="position:absolute;left:52px;top:572px;display:flex;gap:11px">
    <span class="pill dark" style="padding:10px 20px;font-size:22px">科甲 = 文举人 + 文进士</span>
    <span class="pill" style="padding:10px 20px;font-size:22px">五贡：恩 · 拔 · 副 · 岁 · 优</span>
    <span class="pill red" style="padding:10px 20px;font-size:22px">例贡 ≠ 五贡</span>
  </div>
  <div style="position:absolute;left:52px;top:668px;width:800px;font-size:25px;line-height:1.75;
       color:#5C564B">{quote}</div>
  <div style="position:absolute;left:52px;top:852px;font-size:21px;letter-spacing:2px;color:#8B857A">
    清史稿 · 钦定大清会典 · 光绪大清会典 · 论文书页
  </div>
  <div class="seal" style="left:54px;top:926px;width:76px;height:76px;font-size:40px">贡</div>
  <div style="position:absolute;right:52px;bottom:64px;font-size:21px;color:#8B857A;letter-spacing:2px">vibe-k12 · 科举与制度</div>

  <div class="card" style="right:22px;top:176px;width:548px;height:436px;transform:rotate(1.8deg)">
    <img src="__IMG__">
  </div>
  <div class="tape" style="right:228px;top:144px;width:150px;height:34px;transform:rotate(-4deg)"></div>
  <div class="tag" style="right:150px;top:632px;padding:11px 20px;font-size:20px;transform:rotate(-1.4deg)">
    论文书页 · 程氏 7 举人 / 庄氏 28 五贡
  </div>
  <div class="qcard" style="right:22px;top:716px;width:548px;transform:rotate(-.8deg)">
    <div class="qt">“文进士、文举人出身者，<br>均谓之科甲出身。”</div>
    <div class="qs">—— 光绪《大清会典》卷一〇五</div>
  </div>
  <div style="position:absolute;right:76px;top:96px;background:#A93226;color:#fff;border-radius:12px;
       padding:10px 20px;font-size:24px;font-weight:800;transform:rotate(4deg);
       box-shadow:0 10px 22px rgba(169,50,38,.28)">{badge}</div>
</div>
"""

TT = """<div style="position:absolute;left:420px;top:236px;width:1080px;height:608px">
  <div class="kicker" style="position:absolute;left:4px;top:2px;font-size:22px;letter-spacing:5px">VIBE · K12 · 科举与制度 第 1 期</div>
  <div class="serif" style="position:absolute;left:0;top:44px;width:660px;font-size:74px;line-height:1.15;
       font-weight:800;color:#1B1A17">{title}</div>
  <div class="rule" style="position:absolute;left:2px;top:236px;width:280px"></div>
  <div class="serif" style="position:absolute;left:2px;top:258px;width:610px;font-size:28px;line-height:1.45;
       color:#2E2A24;font-weight:700">{sub}</div>
  <div style="position:absolute;left:2px;top:330px;display:flex;gap:8px">
    <span class="pill dark" style="padding:7px 14px;font-size:18px">科甲 = 文举人 + 文进士</span>
    <span class="pill" style="padding:7px 14px;font-size:18px">五贡：恩 · 拔 · 副 · 岁 · 优</span>
  </div>
  <div style="position:absolute;left:2px;top:392px;width:610px;font-size:20px;line-height:1.7;
       color:#5C564B">{quote}</div>
  <div class="card" style="right:8px;top:36px;width:352px;height:286px;transform:rotate(1.8deg)">
    <img src="__IMG__">
  </div>
  <div class="tag" style="right:46px;top:330px;padding:8px 14px;font-size:15px;transform:rotate(-1.4deg)">
    论文书页 · 程氏 7 举人 / 庄氏 28 五贡
  </div>
  <div class="qcard" style="right:8px;top:396px;width:352px;padding:11px 16px;transform:rotate(-.8deg)">
    <div class="qt" style="font-size:17px">“文进士、文举人出身者，<br>均谓之科甲出身。”</div>
    <div class="qs" style="font-size:14px">—— 光绪《大清会典》卷一〇五</div>
  </div>
  <div style="position:absolute;right:62px;top:18px;background:#A93226;color:#fff;border-radius:9px;
       padding:7px 14px;font-size:18px;font-weight:800;transform:rotate(4deg)">{badge}</div>
  <div class="seal" style="left:4px;bottom:2px;width:58px;height:58px;font-size:30px">贡</div>
  <div style="position:absolute;right:2px;bottom:6px;font-size:18px;color:#8B857A;letter-spacing:1px">vibe-k12</div>
</div>
"""


def render(body: str, out: Path):
    html = HEAD + body.replace("{title}", TITLE).replace("{sub}", SUB) \
        .replace("{quote}", QUOTE).replace("{badge}", BADGE).replace("__IMG__", data_uri(IMG)) \
        + "</div></body></html>"
    tmp = Path(f"/tmp/_cover_keju_{out.stem}.html")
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