#!/usr/bin/env python3
"""AlphaPi 第 4 课封面：B 站版（内容在 1440 宽安全区）+ 头条版（内容压在中心 1080×608）。

用法：~/miniconda3/envs/vibe12/bin/python tools/make_cover_alphapi5.py
产物：covers/alphapi5/cover-bili-16x9.png、covers/alphapi5/toutiao-16x9.png
自检：ffmpeg -i covers/alphapi5/cover-bili-16x9.png -vf crop=1440:1080:240:0 covers/alphapi5/preview-4x3.png
"""
import base64
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.render import find_chromium  # noqa: E402

IMG = ROOT / "assets/alphapi5/images/cover-art.png"
OUTDIR = ROOT / "covers/alphapi5"

TITLE = "给 Zero<br>刷上小智 AI"
SUB = "备份 → 刷机 → 配网激活<br>换一本「大书」，住进一个小伙伴"
QUOTE = "波特率只用 115200；<br><b>旧激活码不作数，先切官方模式重启。</b>"
BADGE = "第 4 课 · 刷小智 AI"


def data_uri(p: Path) -> str:
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


HEAD = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1920px;height:1080px;overflow:hidden}
body{font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
#stage{position:absolute;inset:0;overflow:hidden;
  background:radial-gradient(120% 95% at 84% 6%,#FFFFFF 0%,#EAFBF3 46%,#D8F0EC 100%)}
#stage::after{content:"";position:absolute;inset:0;pointer-events:none;
  background:repeating-linear-gradient(90deg,rgba(18,58,90,.02) 0 1px,transparent 1px 4px),
             repeating-linear-gradient(0deg,rgba(18,58,90,.014) 0 1px,transparent 1px 5px)}
.blob{position:absolute;border-radius:50%;filter:blur(2px)}
.b1{width:520px;height:520px;left:-180px;top:-170px;background:#BFE6FF;opacity:.5}
.b2{width:420px;height:420px;right:-150px;bottom:-140px;background:#C9F0D8;opacity:.55}
.card{position:absolute;background:#fff;border-radius:24px;box-shadow:0 26px 60px rgba(16,60,90,.16);
  transform:rotate(-3.2deg);overflow:hidden;border:8px solid #fff}
.card img{width:100%;height:100%;object-fit:cover;object-position:50% 16%}
.badge{position:absolute;transform:rotate(4deg);background:#FF7A59;color:#fff;font-weight:700;
  border-radius:12px;box-shadow:0 10px 22px rgba(255,90,60,.28)}
.pill{border:2px solid #9BD6C2;border-radius:999px;color:#1D7A62;background:#F2FCF8;font-weight:600}
.pill.solid{background:#1D8A6B;color:#fff;border-color:#1D8A6B}
.seal{position:absolute;border-radius:8px;border:4px solid #C8402F;color:#C8402F;
  display:flex;align-items:center;justify-content:center;font-weight:800;transform:rotate(-6deg);
  background:rgba(255,255,255,.72)}
</style></head><body><div id="stage">
  <div class="blob b1"></div><div class="blob b2"></div>
"""

BI = """<div style="position:absolute;left:240px;top:0;width:1440px;height:1080px">
  <div style="position:absolute;left:52px;top:196px;font-size:26px;letter-spacing:6px;color:#3C7A66;font-weight:600">VIBE · K12 · AlphaPi 第 4 课</div>
  <div style="position:absolute;left:52px;top:250px;width:780px;font-size:82px;line-height:1.18;color:#123A5A;font-weight:800;letter-spacing:-1px">{title}</div>
  <div style="position:absolute;left:52px;top:500px;width:720px;font-size:34px;line-height:1.55;color:#3D637D;font-weight:500">{sub}</div>
  <div style="position:absolute;left:52px;top:622px;display:flex;gap:14px">
    <span class="pill solid" style="padding:11px 24px;font-size:25px">先备份</span>
    <span class="pill" style="padding:11px 24px;font-size:25px">网页刷机</span>
    <span class="pill" style="padding:11px 24px;font-size:25px">按住 C 键说话</span></div>
  <div style="position:absolute;left:52px;top:706px;width:720px;font-size:24px;line-height:1.8;color:#5C7F97;font-weight:400">{quote}</div>
  <div class="card" style="right:44px;top:190px;width:540px;height:660px"><img src="__IMG__"></div>
  <div class="badge" style="right:10px;top:126px;font-size:24px;padding:10px 20px">{badge}</div>
  <div class="seal" style="left:52px;bottom:86px;width:96px;height:96px;font-size:34px;line-height:1.05;text-align:center;letter-spacing:2px">智</div>
  <div style="position:absolute;right:60px;bottom:96px;font-size:22px;color:#6E93A8;letter-spacing:1px">vibe-k12 · AlphaPi 第 4 课</div>
</div>
"""

TT = """<div style="position:absolute;left:420px;top:236px;width:1080px;height:608px">
  <div style="position:absolute;left:4px;top:2px;font-size:24px;letter-spacing:5px;color:#3C7A66;font-weight:600">VIBE · K12 · AlphaPi 第 4 课</div>
  <div style="position:absolute;left:0;top:48px;width:650px;font-size:76px;line-height:1.2;color:#123A5A;font-weight:800;letter-spacing:-1px">{title}</div>
  <div style="position:absolute;left:2px;top:266px;width:620px;font-size:30px;line-height:1.55;color:#3D637D;font-weight:500">{sub}</div>
  <div style="position:absolute;left:2px;top:378px;display:flex;gap:12px">
    <span class="pill solid" style="padding:9px 20px;font-size:22px">先备份</span>
    <span class="pill" style="padding:9px 20px;font-size:22px">网页刷机</span>
    <span class="pill" style="padding:9px 20px;font-size:22px">按住 C 键说话</span></div>
  <div style="position:absolute;left:2px;top:452px;width:640px;font-size:21px;line-height:1.7;color:#5C7F97">{quote}</div>
  <div class="card" style="right:6px;top:60px;width:386px;height:500px"><img src="__IMG__"></div>
  <div class="badge" style="right:132px;top:26px;font-size:21px;padding:8px 16px">{badge}</div>
  <div class="seal" style="left:2px;bottom:0;width:82px;height:82px;font-size:30px">智</div>
  <div style="position:absolute;right:2px;bottom:6px;font-size:20px;color:#6E93A8;letter-spacing:1px">vibe-k12</div>
</div>
"""


def render(body: str, out: Path):
    html = HEAD + body.replace("{title}", TITLE).replace("{sub}", SUB) \
        .replace("{quote}", QUOTE).replace("{badge}", BADGE).replace("__IMG__", data_uri(IMG)) \
        + "</div></body></html>"
    tmp = Path(f"/tmp/_cover_{out.stem}.html")
    tmp.write_text(html, encoding="utf-8")
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=find_chromium(), args=["--font-render-hinting=none"])
        pg = b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        pg.goto(tmp.as_uri())
        pg.wait_for_timeout(1200)
        pg.screenshot(path=str(out))
        b.close()
    print(out)


def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)
    render(BI, OUTDIR / "cover-bili-16x9.png")
    render(TT, OUTDIR / "toutiao-16x9.png")


if __name__ == "__main__":
    main()
