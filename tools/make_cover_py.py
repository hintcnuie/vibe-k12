#!/usr/bin/env python3
"""Python 系列封面生成器（B 站 16:9 + 头条 1080×608 安全区），一套模板换文案。

用法：~/miniconda3/envs/vibe12/bin/python tools/make_cover_py.py py34 py56
产物：covers/<id>/cover-bili-16x9.png、covers/<id>/toutiao-16x9.png
自检：ffmpeg -i covers/<id>/cover-bili-16x9.png -vf crop=1440:1080:240:0 covers/<id>/preview-4x3.png
"""
import base64
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.render import find_chromium  # noqa: E402

EPISODES = {
    "py34": {
        "kicker": "VIBE · K12 · PYTHON 第 3–4 课",
        "title": "会挑路，也会绕圈",
        "sub": "从 C++ 转学 Python · 四年级<br>if → elif → while",
        "quote": "C++ 用大括号围一圈，Python 用缩进站队；<br><b>条件后面一个冒号，下一行缩进四格。</b>",
        "badge": "第 3–4 课 · 分支与循环",
        "pills": [("会挑路", True), ("会绕圈", False), ("会刹车", False)],
        "seal": "选",
        "foot": "vibe-k12 · Python 第 3–4 课",
        "foot_short": "vibe-k12 · 第 3–4 课",
    },
    "py56": {
        "kicker": "VIBE · K12 · PYTHON 第 5–6 课",
        "title": "它自己会数数",
        "sub": "从 C++ 转学 Python · 四年级<br>for → range → 嵌套循环",
        "quote": "while 得自己加一，忘了就死循环；<br><b>for 配 range：包头不包尾，终点要加一。</b>",
        "badge": "第 5–6 课 · 循环全家桶",
        "pills": [("for 会数", True), ("range 发牌", False), ("九九表", False)],
        "seal": "数",
        "foot": "vibe-k12 · Python 第 5–6 课",
        "foot_short": "vibe-k12 · 第 5–6 课",
    },
    "py78": {
        "kicker": "VIBE · K12 · PYTHON 第 7–8 课",
        "title": "想装多少装多少",
        "sub": "从 C++ 转学 Python · 四年级<br>列表 → 下标 → 切片",
        "quote": "变量是一个格子只放一个；<br><b>列表是收纳箱：想装多少装多少。</b>",
        "badge": "第 7–8 课 · 列表与切片",
        "pills": [("想装就装", True), ("负下标", False), ("切片蛋糕", False)],
        "seal": "装",
        "foot": "vibe-k12 · Python 第 7–8 课",
        "foot_short": "vibe-k12 · 第 7–8 课",
    },
    "py910": {
        "kicker": "VIBE · K12 · PYTHON 第 9–10 课",
        "title": "会摇骰子的售货机",
        "sub": "从 C++ 转学 Python · 四年级<br>random → def → return",
        "quote": "print 是喇叭，喊一声给你听；<br><b>return 是快递盒，把结果递到你手上。</b>",
        "badge": "第 9–10 课 · 随机与函数",
        "pills": [("摇骰子", True), ("def 配方", False), ("return 出货", False)],
        "seal": "摇",
        "foot": "vibe-k12 · Python 第 9–10 课",
        "foot_short": "vibe-k12 · 第 9–10 课",
    },
    "py1112": {
        "kicker": "VIBE · K12 · PYTHON 第 11–12 课",
        "title": "会猜拳，还会猜数",
        "sub": "从 C++ 转学 Python · 四年级<br>综合项目 → 结业作品",
        "quote": "先跑通最小的一版，再一版一版加功能；<br><b>石头剪刀布、数字猜谜，都是这么写出来的。</b>",
        "badge": "第 11–12 课 · 结业作品",
        "pills": [("石头剪刀布", True), ("数字猜谜", False), ("二分法", False)],
        "seal": "毕",
        "foot": "vibe-k12 · Python 第 11–12 课",
        "foot_short": "vibe-k12 · 第 11–12 课",
    },
}

ART = ROOT / "assets/python4/images/py-art.png"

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
  <div style="position:absolute;left:52px;top:196px;font-size:26px;letter-spacing:6px;color:#2A6496;font-weight:600">{kicker}</div>
  <div style="position:absolute;left:52px;top:250px;width:800px;font-size:84px;line-height:1.16;color:#123A5A;font-weight:800;letter-spacing:-1px">{title}</div>
  <div style="position:absolute;left:52px;top:502px;width:760px;font-size:33px;line-height:1.55;color:#3D637D;font-weight:500">{sub}</div>
  <div style="position:absolute;left:52px;top:628px;display:flex;gap:14px">{pills}</div>
  <div style="position:absolute;left:52px;top:706px;width:740px;font-size:24px;line-height:1.8;color:#5C7F97;font-weight:400">{quote}</div>
  <div class="card" style="right:44px;top:190px;width:540px;height:660px"><img src="__IMG__"></div>
  <div class="badge" style="right:10px;top:126px;font-size:24px;padding:10px 20px">{badge}</div>
  <div class="seal" style="left:52px;bottom:86px;width:96px;height:96px;font-size:34px;line-height:1.05;text-align:center;letter-spacing:2px">{seal}</div>
  <div style="position:absolute;right:60px;bottom:96px;font-size:22px;color:#6E93A8;letter-spacing:1px">{foot}</div>
</div>
"""

TT = """<div style="position:absolute;left:420px;top:244px;width:1080px;height:600px">
  <div style="position:absolute;left:44px;top:4px;font-size:22px;letter-spacing:4px;color:#2A6496;font-weight:600">{kicker}</div>
  <div style="position:absolute;left:40px;top:44px;width:620px;font-size:66px;line-height:1.2;color:#123A5A;font-weight:800;letter-spacing:-1px">{title}</div>
  <div style="position:absolute;left:42px;top:238px;width:590px;font-size:27px;line-height:1.55;color:#3D637D;font-weight:500">{sub}</div>
  <div style="position:absolute;left:42px;top:340px;display:flex;gap:12px">{pills_tt}</div>
  <div style="position:absolute;left:42px;top:404px;width:590px;font-size:19px;line-height:1.7;color:#5C7F97">{quote}</div>
  <div class="card" style="right:66px;top:52px;width:318px;height:404px"><img src="__IMG__"></div>
  <div class="badge" style="right:186px;top:16px;font-size:19px;padding:7px 14px">{badge}</div>
  <div class="seal" style="left:42px;bottom:16px;width:72px;height:72px;font-size:26px">{seal}</div>
  <div style="position:absolute;right:60px;bottom:12px;font-size:18px;color:#6E93A8;letter-spacing:1px">{foot_short}</div>
</div>
"""


def data_uri(p: Path) -> str:
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def render(body: str, cfg: dict, out: Path):
    pills_tt = "".join(
        f'<span class="pill{" solid" if solid else ""}" style="padding:8px 18px;font-size:20px">{t}</span>'
        for t, solid in cfg["pills"])
    pills_bi = "".join(
        f'<span class="pill{" solid" if solid else ""}" style="padding:11px 24px;font-size:25px">{t}</span>'
        for t, solid in cfg["pills"])
    html = HEAD + (body.replace("{kicker}", cfg["kicker"]).replace("{title}", cfg["title"])
                   .replace("{sub}", cfg["sub"]).replace("{quote}", cfg["quote"])
                   .replace("{badge}", cfg["badge"]).replace("{seal}", cfg["seal"])
                   .replace("{foot}", cfg["foot"]).replace("{foot_short}", cfg["foot_short"])
                   .replace("{pills}", pills_bi).replace("{pills_tt}", pills_tt)
                   .replace("__IMG__", data_uri(ART))) + "</div></body></html>"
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
    ids = sys.argv[1:] or list(EPISODES)
    for eid in ids:
        cfg = EPISODES[eid]
        outdir = ROOT / "covers" / eid
        outdir.mkdir(parents=True, exist_ok=True)
        render(BI, cfg, outdir / "cover-bili-16x9.png")
        render(TT, cfg, outdir / "toutiao-16x9.png")


if __name__ == "__main__":
    main()
