#!/usr/bin/env python3
"""四年级 Python 第 1–2 课封面：B 站版（内容在 1440 宽安全区）+ 头条版（内容压在中心 1080×608）。

用法：~/miniconda3/envs/vibe12/bin/python tools/make_cover_python4.py
产物：covers/python4/cover-bili-16x9.png、covers/python4/toutiao-16x9.png
自检：ffmpeg -i covers/python4/cover-bili-16x9.png -vf crop=1440:1080:240:0 covers/python4/preview-4x3.png
"""
import base64
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.render import find_chromium  # noqa: E402

IMG = ROOT / "assets/python4/images/py-art.png"
OUTDIR = ROOT / "covers/python4"

TITLE = "两行代码<br>就能打招呼"
SUB = "从 C++ 转学 Python · 四年级<br>print → input → 变量 → 五个符号"
QUOTE = "C++ 写一屏，Python 只写两行；<br><b>一个斜杠得小数，两个斜杠得整数。</b>"
BADGE = "第 1–2 课 · 打印与算数"
PILLS = ["会说话", "会算数", "名字有规矩"]


def data_uri(p: Path) -> str:
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


HEAD = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1920px;height:1080px;overflow:hidden}
body{font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
#stage{position:absolute;inset:0;overflow:hidden;
  background:radial-gradient(120% 95% at 84% 6%,#FFFFFF 0%,#EFF4FF 46%,#E6F2FF 100%)}
#stage::after{content:"";position:absolute;inset:0;pointer-events:none;
  background:repeating-linear-gradient(90deg,rgba(18,58,90,.02) 0 1px,transparent 1px 4px),
             repeating-linear-gradient(0deg,rgba(18,58,90,.014) 0 1px,transparent 1px 5px)}
.blob{position:absolute;border-radius:50%;filter:blur(2px)}
.b1{width:520px;height:520px;left:-180px;top:-170px;background:#BFD9FF;opacity:.5}
.b2{width:420px;height:420px;right:-150px;bottom:-140px;background:#C9E9F0;opacity:.55}
.card{position:absolute;background:#fff;border-radius:24px;box-shadow:0 26px 60px rgba(16,60,90,.16);
  transform:rotate(-3.2deg);overflow:hidden;border:8px solid #fff}
.card img{width:100%;height:100%;object-fit:cover;object-position:50% 50%}
.badge{position:absolute;transform:rotate(4deg);background:#2F6FD0;color:#fff;font-weight:700;
  border-radius:12px;box-shadow:0 10px 22px rgba(47,111,208,.3)}
.pill{border:2px solid #9BC4F0;border-radius:999px;color:#1D5C9E;background:#F2F8FF;font-weight:600}
.pill.solid{background:#1D6BC0;color:#fff;border-color:#1D6BC0}
.seal{position:absolute;border-radius:8px;border:4px solid #C8402F;color:#C8402F;
  display:flex;align-items:center;justify-content:center;font-weight:800;transform:rotate(-6deg);
  background:rgba(255,255,255,.72)}
</style></head><body><div id="stage">
  <div class="blob b1"></div><div class="blob b2"></div>
"""

BI = """<div style="position:absolute;left:240px;top:0;width:1440px;height:1080px">
  <div style="position:absolute;left:52px;top:196px;font-size:26px;letter-spacing:6px;color:#2A6496;font-weight:600">VIBE · K12 · PYTHON 第 1–2 课</div>
  <div style="position:absolute;left:52px;top:250px;width:800px;font-size:84px;line-height:1.16;color:#123A5A;font-weight:800;letter-spacing:-1px">{title}</div>
  <div style="position:absolute;left:52px;top:502px;width:760px;font-size:33px;line-height:1.55;color:#3D637D;font-weight:500">{sub}</div>
  <div style="position:absolute;left:52px;top:628px;display:flex;gap:14px">
    <span class="pill solid" style="padding:11px 24px;font-size:25px">P1 会说话</span>
    <span class="pill" style="padding:11px 24px;font-size:25px">P2 会算数</span>
    <span class="pill" style="padding:11px 24px;font-size:25px">随时上机</span></div>
  <div style="position:absolute;left:52px;top:706px;width:740px;font-size:24px;line-height:1.8;color:#5C7F97;font-weight:400">{quote}</div>
  <div class="card" style="right:44px;top:190px;width:540px;height:660px"><img src="__IMG__"></div>
  <div class="badge" style="right:10px;top:126px;font-size:24px;padding:10px 20px">{badge}</div>
  <div class="seal" style="left:52px;bottom:86px;width:96px;height:96px;font-size:34px;line-height:1.05;text-align:center;letter-spacing:2px">码</div>
  <div style="position:absolute;right:60px;bottom:96px;font-size:22px;color:#6E93A8;letter-spacing:1px">vibe-k12 · Python 第 1–2 课</div>
</div>
"""

TT = """<div style="position:absolute;left:420px;top:244px;width:1080px;height:600px">
  <div style="position:absolute;left:44px;top:4px;font-size:22px;letter-spacing:4px;color:#2A6496;font-weight:600">VIBE · K12 · PYTHON 第 1–2 课</div>
  <div style="position:absolute;left:40px;top:44px;width:620px;font-size:66px;line-height:1.2;color:#123A5A;font-weight:800;letter-spacing:-1px">{title}</div>
  <div style="position:absolute;left:42px;top:238px;width:590px;font-size:27px;line-height:1.55;color:#3D637D;font-weight:500">{sub}</div>
  <div style="position:absolute;left:42px;top:340px;display:flex;gap:12px">
    <span class="pill solid" style="padding:8px 18px;font-size:20px">P1 会说话</span>
    <span class="pill" style="padding:8px 18px;font-size:20px">P2 会算数</span>
    <span class="pill" style="padding:8px 18px;font-size:20px">随时上机</span></div>
  <div style="position:absolute;left:42px;top:404px;width:590px;font-size:19px;line-height:1.7;color:#5C7F97">{quote}</div>
  <div class="card" style="right:66px;top:52px;width:318px;height:404px"><img src="__IMG__"></div>
  <div class="badge" style="right:186px;top:16px;font-size:19px;padding:7px 14px">{badge}</div>
  <div class="seal" style="left:42px;bottom:16px;width:72px;height:72px;font-size:26px">码</div>
  <div style="position:absolute;right:60px;bottom:12px;font-size:18px;color:#6E93A8;letter-spacing:1px">vibe-k12</div>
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
