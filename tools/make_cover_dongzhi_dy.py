#!/usr/bin/env python3
"""冬至抖音竖版封面：9:16（1080×1920）与 3:4（1080×1440）。

沿用 AlphaPi 抖音封面的版式（顶部栏目名 + 两行大标题 + 倾斜主卡 + 要点胶囊），
主图是冬至二十四节气圆盘（立春置顶、冬至落在左上 315°，与成片 terms_circle 同构），
副图是九九消寒图九朵梅。右下与底部 380px 不放关键信息，避免被抖音 UI 压住。

用法：~/miniconda3/envs/vibe12/bin/python tools/make_cover_dongzhi_dy.py
产物：covers/dongzhi/cover-douyin-9x16.png / cover-douyin-3x4.png
"""
import math
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.render import find_chromium  # noqa: E402

TERMS = ["立春","雨水","惊蛰","春分","清明","谷雨","立夏","小满","芒种","夏至",
         "小暑","大暑","立秋","处暑","白露","秋分","寒露","霜降","立冬","小雪",
         "大雪","冬至","小寒","大寒"]
SEASON_FILL = [("#46B865", ".25"), ("#E85A8B", ".22"), ("#F2A43A", ".25"), ("#4A93DD", ".23")]


def dial_svg():
    size, R, lab = 620, 208, 252
    cx = cy = size / 2
    s = [f'<svg viewBox="0 0 {size} {size}" xmlns="http://www.w3.org/2000/svg">']
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="#F4FBFF" stroke="none"/>')
    # 24 块四季色带（春绿 / 夏粉 / 秋橙 / 冬蓝），每块之间留细白缝
    for i in range(24):
        color, op = SEASON_FILL[i // 6]
        a0, a1 = math.radians(i * 15 - 6.9), math.radians(i * 15 + 6.9)
        x0, y0 = cx + R * math.sin(a0), cy - R * math.cos(a0)
        x1, y1 = cx + R * math.sin(a1), cy - R * math.cos(a1)
        s.append(f'<path d="M{cx:.1f},{cy:.1f} L{x0:.1f},{y0:.1f} A{R},{R} 0 0 1 {x1:.1f},{y1:.1f} Z" '
                 f'fill="{color}" fill-opacity="{op}"/>')
    for i in range(24):
        a = math.radians(i * 15)
        x, y = cx + R * math.sin(a), cy - R * math.cos(a)
        w, op = (1.9, ".85") if i % 6 == 0 else (1.25, ".42")
        s.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="#2C5578" stroke-width="{w}" opacity="{op}"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="#2C5578" stroke-width="3"/>')
    a1, a2 = math.radians(307.5), math.radians(322.5)
    p1 = (cx + R * math.sin(a1), cy - R * math.cos(a1))
    p2 = (cx + R * math.sin(a2), cy - R * math.cos(a2))
    s.append(f'<path d="M{cx},{cy} L{p1[0]:.1f},{p1[1]:.1f} A{R},{R} 0 0 1 {p2[0]:.1f},{p2[1]:.1f} Z" fill="#FF5B5B" fill-opacity=".30" stroke="#FF5B5B" stroke-width="2.4"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="34" fill="#fff" stroke="#7FA7C4" stroke-width="1.4"/>')
    s.append(f'<text x="{cx}" y="{cy+8}" text-anchor="middle" font-size="21" fill="#2C5578" letter-spacing="1">节气</text>')
    for i, t in enumerate(TERMS):
        a = math.radians(i * 15)
        x, y = cx + lab * math.sin(a), cy - lab * math.cos(a)
        color, weight, fs = "#2C5578", "400", 19
        if i in (3, 9, 15, 21):
            color = "#FF5B5B"
        if i == 21:
            weight, fs = "700", 27
            s.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="46" ry="29" fill="none" stroke="#FF5B5B" stroke-width="3" opacity=".9"/>')
        s.append(f'<text x="{x:.1f}" y="{y+7:.1f}" text-anchor="middle" font-size="{fs}" fill="{color}" font-weight="{weight}" letter-spacing="1">{t}</text>')
    s.append("</svg>")
    return "".join(s)


def flower_svg(filled):
    CX, CY, PR, RR = 50, 44, 24, 12.0
    parts = []
    for k in range(9):
        a = k * 40 * math.pi / 180
        x, y = CX + PR * math.cos(a), CY + PR * math.sin(a)
        cls = "petal on" if k < filled else "petal"
        parts.append(f'<circle class="{cls}" cx="{x:.1f}" cy="{y:.1f}" r="{RR}"/>')
    return (f'<svg viewBox="0 0 100 100">{"".join(parts)}'
            f'<circle class="core" cx="{CX}" cy="{CY}" r="7"/></svg>')


NAMES = ["一九","二九","三九","四九","五九","六九","七九","八九","九九"]
# 第 45 天：前五朵染满，第六朵染了一半，其余留白
FILLS = [9, 9, 9, 9, 9, 0, 0, 0, 0]
flowers = "".join(f'<div class="fl">{flower_svg(FILLS[i])}<div class="tagL{" hot" if i==5 else ""}">{NAMES[i]}</div></div>' for i in range(9))

HTML = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:__H__px;overflow:hidden}
body{font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
#stage{position:absolute;inset:0;overflow:hidden;
  background:radial-gradient(115% 70% at 50% 2%,#FFFFFF 0%,#EAFBF3 42%,#D2EDE8 100%)}
#stage::after{content:"";position:absolute;inset:0;pointer-events:none;
  background:repeating-linear-gradient(90deg,rgba(18,58,90,.02) 0 1px,transparent 1px 4px),
             repeating-linear-gradient(0deg,rgba(18,58,90,.014) 0 1px,transparent 1px 5px)}
.kicker{position:absolute;left:0;right:0;top:__KT__px;text-align:center;
  font-size:__KS__px;letter-spacing:4px;color:#3C7A66;font-weight:700}
.t1{position:absolute;left:0;right:0;top:__T1T__px;text-align:center;
  font-family:"Songti SC","STSong",serif;font-weight:700;
  font-size:__T1S__px;color:#123A5A;letter-spacing:4px}
.t2{position:absolute;left:0;right:0;top:__T2T__px;text-align:center;
  font-family:"Songti SC","STSong",serif;font-weight:900;-webkit-text-stroke:2px #1D8A6B;
  font-size:__T2S__px;color:#1D8A6B;letter-spacing:2px}
.card{position:absolute;left:__CL__px;top:__CT__px;width:__CW__px;height:__CH__px;
  background:#F4FBFF;border-radius:28px;border:8px solid #fff;overflow:hidden;
  box-shadow:0 30px 70px rgba(16,60,90,.2);transform:rotate(-2.5deg)}
.card svg{width:100%;height:100%;display:block}
.badge{position:absolute;right:__BR__px;top:__BT__px;transform:rotate(3deg);
  background:#FF7A59;color:#fff;font-size:__BS__px;font-weight:800;padding:12px 26px;
  border-radius:14px;box-shadow:0 12px 26px rgba(255,90,60,.3)}
.plum{position:absolute;left:__PL__px;top:__PT2__px;width:__PW__px;height:__PH__px;
  background:#fff;border-radius:24px;border:6px solid #fff;overflow:hidden;
  box-shadow:0 22px 52px rgba(16,60,90,.18);transform:rotate(3deg);padding:20px 14px 12px}
.plum .hd{text-align:center;font-size:__PHS__px;color:#6F8AA0;letter-spacing:2px;margin-bottom:8px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:2px 0}
.fl{display:flex;flex-direction:column;align-items:center}
.fl svg{width:__FLS__px;height:__FLS__px;display:block}
.petal{fill:rgba(18,58,90,.05);stroke:#2C5578;stroke-width:2.4}
.petal.on{fill:#FF5B5B;stroke:#FF5B5B}
.core{fill:#FFC53D;stroke:#2C5578;stroke-width:2.2}
.tagL{font-family:"Songti SC","STSong",serif;font-size:__TGS__px;color:#6F8AA0;margin-top:-4px}
.tagL.hot{color:#FF5B5B;font-weight:700}
.tagline{position:absolute;left:0;right:0;top:__LGT__px;text-align:center;font-size:__LGS__px;color:#4E7C90;font-weight:600}
.pills{position:absolute;left:0;right:0;top:__PLLT__px;display:flex;justify-content:center;gap:18px}
.pill{border:2px solid #9BD6C2;border-radius:999px;padding:14px 30px;font-size:__PS__px;
  color:#1D7A62;background:#F2FCF8;font-weight:700}
.pill.solid{background:#1D8A6B;color:#fff;border-color:#1D8A6B}
</style></head><body><div id="stage">
  <div class="kicker">VIBE · K12 二十四节气</div>
  <div class="t1">冬至大如年</div>
  <div class="t2">数九过冬天</div>
  <div class="card">__DIAL__</div>
  <div class="plum"><div class="hd">九九消寒图</div><div class="grid">__FLOWERS__</div></div>
  <div class="badge">二十四节气</div>
  <div class="tagline">白天最短的一天 · 吃饺子 · 画消寒图 · 4 分钟</div>
  <div class="pills"><span class="pill solid">小学生也能听懂</span><span class="pill">数九消寒图</span></div>
</div></body></html>"""

LAYOUTS = {
    "9x16": dict(H=1920, KT=112, KS=30, T1T=168, T1S=84, T2T=276, T2S=140,
                 CL=104, CT=520, CW=570, CH=570, BR=46, BT=452, BS=30,
                 PL=640, PT2=560, PW=300, PH=430, PHS=18, FLS=66, TGS=14,
                 LGT=1348, LGS=28, PLLT=1422, PS=30),
    "3x4": dict(H=1440, KT=84, KS=26, T1T=126, T1S=66, T2T=212, T2S=112,
                CL=96, CT=374, CW=430, CH=430, BR=54, BT=328, BS=24,
                PL=552, PT2=404, PW=236, PH=336, PHS=14, FLS=50, TGS=11,
                LGT=1016, LGS=22, PLLT=1072, PS=24),
}


def render(html, out, w, h):
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(f"/tmp/cover_dongzhi_dy_{out.stem}.html")
    tmp.write_text(html, encoding="utf-8")
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=find_chromium(), args=["--font-render-hinting=none"])
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        pg.goto(tmp.as_uri())
        pg.wait_for_timeout(600)
        pg.screenshot(path=str(out))
        b.close()
    print(out)


if __name__ == "__main__":
    for name, cfg in LAYOUTS.items():
        html = HTML
        for k, v in cfg.items():
            html = html.replace(f"__{k}__", str(v))
        html = html.replace("__DIAL__", dial_svg()).replace("__FLOWERS__", flowers)
        render(html, ROOT / "covers" / "dongzhi" / f"cover-douyin-{name}.png", 1080, cfg["H"])
