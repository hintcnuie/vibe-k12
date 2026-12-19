#!/usr/bin/env python3
"""生成 B 站 16:9 封面（1920×1080），内容全部落在居中 1440 宽安全区。

为什么要安全区：B 站首页/相关推荐的缩略图按 4:3 居中裁切，16:9 封面左右各
被切掉 240px（1920 → 1440 可见）。旧版把大字和图形铺到画面边缘，缩略图里就
会缺胳膊少腿。规则：文字与主图形只放 .safe 容器（x 240–1680），背景可满幅。

用法：
    ~/miniconda3/envs/vibe12/bin/python tools/make_cover.py            # 输出 out/dongzhi/cover-dial.png + cover-plum.png
自检（一定要做）：
    ffmpeg -i out/dongzhi/cover-dial.png -vf crop=1440:1080:240:0 /tmp/c43.png
    ffmpeg -i /tmp/c43.png -vf scale=520:-1 /tmp/c43s.png     # 520 宽近似站内缩略图

改内容：直接改下面的 html_a / html_b。圆盘文字顺序必须与成片 terms_circle 一致
（从春分起、0° 在正上方、冬至 index 18 = 270° 正左），否则封面和视频自相矛盾。
"""
import math, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path("/Users/think/Documents/dev/vibe-k12")
sys.path.insert(0, str(ROOT))
from engine.render import find_chromium

TERMS = ["春分","清明","谷雨","立夏","小满","芒种","夏至","小暑","大暑","立秋",
         "处暑","白露","秋分","寒露","霜降","立冬","小雪","大雪","冬至","小寒",
         "大寒","立春","雨水","惊蛰"]

def dial_svg(size=620, R=208, lab=252):
    cx = cy = size / 2
    s = [f'<svg viewBox="0 0 {size} {size}" xmlns="http://www.w3.org/2000/svg">']
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="#F4FBFF" stroke="#2C5578" stroke-width="3"/>')
    # 24 条分界线
    for i in range(24):
        a = math.radians(i * 15)
        x, y = cx + R * math.sin(a), cy - R * math.cos(a)
        s.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{x:.1f}" y2="{y:.1f}" '
                 f'stroke="#7FA7C4" stroke-width="1.1" opacity=".55"/>')
    # 冬至扇形（index 18 → 270°，262.5°~277.5°）
    a1, a2 = math.radians(262.5), math.radians(277.5)
    p1 = (cx + R * math.sin(a1), cy - R * math.cos(a1))
    p2 = (cx + R * math.sin(a2), cy - R * math.cos(a2))
    s.append(f'<path d="M{cx},{cy} L{p1[0]:.1f},{p1[1]:.1f} A{R},{R} 0 0 1 '
             f'{p2[0]:.1f},{p2[1]:.1f} Z" fill="#FF5B5B" fill-opacity=".28" '
             f'stroke="#FF5B5B" stroke-width="2.4"/>')
    # 中心
    s.append(f'<circle cx="{cx}" cy="{cy}" r="34" fill="#fff" stroke="#7FA7C4" stroke-width="1.4"/>')
    s.append(f'<text x="{cx}" y="{cy+8}" text-anchor="middle" font-size="21" '
             f'fill="#2C5578" letter-spacing="1">节气</text>')
    # 24 个节气名
    for i, t in enumerate(TERMS):
        a = math.radians(i * 15)
        x, y = cx + lab * math.sin(a), cy - lab * math.cos(a)
        color, weight, fs = "#2C5578", "400", 19
        if i in (0, 6, 12, 18):
            color = "#FF5B5B"
        if i == 18:
            weight, fs = "700", 27
            s.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="46" ry="29" fill="none" '
                     f'stroke="#FF5B5B" stroke-width="3" opacity=".9"/>')
        s.append(f'<text x="{x:.1f}" y="{y+7:.1f}" text-anchor="middle" font-size="{fs}" '
                 f'fill="{color}" font-weight="{weight}" letter-spacing="1">{t}</text>')
    # 0/90/180/270 刻度
    for deg in (0, 90, 180, 270):
        a = math.radians(deg)
        x, y = cx + R * 0.86 * math.sin(a), cy - R * 0.86 * math.cos(a)
        s.append(f'<text x="{x:.1f}" y="{y+5:.1f}" text-anchor="middle" font-size="16" '
                 f'fill="#8FB2CB">{deg}°</text>')
    s.append("</svg>")
    return "".join(s)

BASE = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1920px;height:1080px;overflow:hidden}
body{font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
#stage{position:absolute;inset:0;overflow:hidden;
  background:radial-gradient(120% 95% at 16% 8%,#FFFFFF 0%,#EDF7FF 48%,#DAEDF9 100%);}
#stage::after{content:"";position:absolute;inset:0;pointer-events:none;
  background:repeating-linear-gradient(90deg,rgba(18,58,90,.024) 0 1px,transparent 1px 3px),
             repeating-linear-gradient(0deg,rgba(18,58,90,.016) 0 1px,transparent 1px 4px);}
/* 安全区：x 240–1680（4:3 居中裁切后仍可见） */
.safe{position:absolute;left:240px;top:0;width:1440px;height:1080px}
.kicker{font-size:27px;letter-spacing:.46em;color:#6F8AA0}
.title{font-family:"Songti SC","STSong",serif;font-weight:700;color:#123A5A;
  font-size:236px;line-height:1;letter-spacing:.04em}
.rule{height:6px;border-radius:4px;
  background:linear-gradient(90deg,#FFC53D,#FF5B5B,#16C79A)}
.sub{font-family:"Songti SC","STSong",serif;color:#2C5578;letter-spacing:.03em}
.tag{display:inline-block;border-radius:999px;background:#fff;
  border:3px solid rgba(46,139,240,.5);color:#2E8BF0;letter-spacing:.1em}
.badge{position:absolute;color:#6F8AA0;letter-spacing:.18em}
"""

# ================= 封面 A：圆盘 =================
html_a = f"""<!doctype html><html><head><meta charset="utf-8"><style>{BASE}
.dial{{position:absolute;left:660px;top:196px;width:700px;height:700px}}
.txa{{position:absolute;left:76px;top:206px;width:660px}}
.txa .kicker{{margin-bottom:26px}}
.txa .rule{{width:212px;margin:40px 0 30px}}
.txa .sub{{font-size:58px;line-height:1.44}}
.txa .tag{{margin-top:34px;padding:12px 28px;font-size:28px}}
.badge{{right:58px;bottom:42px;font-size:24px}}
.head{{position:absolute;left:660px;top:144px;width:700px;text-align:center;
  font-size:24px;color:#6F8AA0;letter-spacing:.24em}}
</style></head><body><div id="stage"><div class="safe">
  <div class="txa">
    <div class="kicker">二 十 四 节 气</div>
    <div class="title">冬至</div>
    <div class="rule"></div>
    <div class="sub">白天最短的一天<br>古人却当成大日子过</div>
    <div class="tag">小学生也能听懂</div>
  </div>
  <div class="head">冬至在这里</div>
  <div class="dial">{dial_svg()}</div>
  <div class="badge">冬天的第四个节气</div>
</div></div></body></html>"""

# ================= 封面 B：梅花（数九） =================
def flower(filled, name):
    CX, CY, PR, RR = 50, 44, 24, 12.0
    parts = []
    for k in range(9):
        a = k * 40 * math.pi / 180
        x, y = CX + PR * math.cos(a), CY + PR * math.sin(a)
        cls = "petal on" if k < filled else "petal"
        parts.append(f'<circle class="{cls}" cx="{x:.1f}" cy="{y:.1f}" r="{RR}"/>')
    hot = " hot" if 0 < filled < 9 else ""
    return (f'<div class="fl"><svg viewBox="0 0 100 100">{"".join(parts)}'
            f'<circle class="core" cx="{CX}" cy="{CY}" r="7"/></svg>'
            f'<div class="tagL{hot}">{name}</div></div>')

DAY = 45
NAMES = ["一九","二九","三九","四九","五九","六九","七九","八九","九九"]
flowers = "".join(flower(max(0, min(9, DAY - i * 9)), NAMES[i]) for i in range(9))

html_b = f"""<!doctype html><html><head><meta charset="utf-8"><style>{BASE}
.txb{{position:absolute;left:74px;top:206px;width:520px}}
.txb .kicker{{margin-bottom:24px}}
.txb .rule{{width:200px;margin:38px 0 28px}}
.txb .sub{{font-size:50px;line-height:1.46}}
.txb .tag{{margin-top:32px;padding:12px 26px;font-size:27px}}
.master{{position:absolute;left:600px;top:96px;width:836px;height:868px;background:#fff;
  border-radius:28px;border:3px solid rgba(46,139,240,.24);
  box-shadow:0 30px 70px rgba(18,58,90,.13)}}
.master .hd{{position:absolute;left:0;right:0;top:30px;text-align:center;font-size:23px;
  color:#6F8AA0;letter-spacing:.22em}}
.grid{{position:absolute;left:50%;top:84px;transform:translateX(-50%);
  display:grid;grid-template-columns:repeat(3,152px);grid-template-rows:repeat(3,154px);gap:4px 26px}}
.fl{{display:flex;flex-direction:column;align-items:center;justify-content:center}}
.fl svg{{width:140px;height:140px;display:block}}
.petal{{fill:rgba(18,58,90,.05);stroke:#2C5578;stroke-width:2.4}}
.petal.on{{fill:#FF5B5B;stroke:#FF5B5B}}
.core{{fill:#FFC53D;stroke:#2C5578;stroke-width:2.2}}
.tagL{{font-family:"Songti SC","STSong",serif;font-size:18px;color:#6F8AA0;
  letter-spacing:.12em;margin-top:-4px}}
.tagL.hot{{color:#FF5B5B;font-weight:700}}
.day{{position:absolute;left:0;right:0;bottom:32px;text-align:center;font-size:24px;color:#2C5578}}
.day b{{font-family:"Songti SC","STSong",serif;font-size:38px;color:#FF5B5B;margin:0 7px}}
</style></head><body><div id="stage"><div class="safe">
  <div class="txb">
    <div class="kicker">冬 至 开 始 数 九</div>
    <div class="title" style="font-size:210px">数九</div>
    <div class="rule"></div>
    <div class="sub">一天染一瓣<br>八十一瓣染完<br>春天就到了</div>
    <div class="tag">九九消寒图</div>
  </div>
  <div class="master">
    <div class="hd">九 九 消 寒 图 · 九 朵 梅 × 九 瓣</div>
    <div class="grid">{flowers}</div>
    <div class="day">已经数到<b>{DAY}</b>天 · 染满八十一瓣，春天就到了</div>
  </div>
</div></div></body></html>"""


def shoot(html, out):
    p = Path("/tmp/covers/_tmp.html"); p.write_text(html, encoding="utf-8")
    with sync_playwright() as pw:
        b = pw.chromium.launch(headless=True, executable_path=find_chromium(),
                               args=["--no-sandbox", "--font-render-hinting=none",
                                     "--force-color-profile=srgb"])
        pg = b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        pg.goto("file://" + str(p)); pg.wait_for_timeout(450)
        pg.screenshot(path=out, animations="disabled")
        b.close()
    print("✔", out)


if __name__ == "__main__":
    OUT = ROOT / "out/dongzhi"
    OUT.mkdir(parents=True, exist_ok=True)
    shoot(html_a, str(OUT / "cover-dial.png"))
    shoot(html_b, str(OUT / "cover-plum.png"))
