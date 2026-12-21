#!/usr/bin/env python3
"""生成 B 站 16:9 封面（1920×1080），内容全部落在居中 1440 宽安全区。

为什么要安全区：B 站首页/相关推荐的缩略图按 4:3 居中裁切，16:9 封面左右各
被切掉 240px（1920 → 1440 可见）。规则：文字与主图形只放 .safe 容器
（x 240–1680），背景可满幅。

圆盘规范（2026-12 修正，与成片 templates/scenes.js 的 terms_circle 同构）：
- 24 节气从「立春」起，立春在正上方，顺时针每 15° 一格；
- 四立落在 12 / 3 / 6 / 9 点，春绿 / 夏粉 / 秋橙 / 冬蓝四色分区；
- 冬至 index 21 = 315° 左上；二分二至名字标红。

用法：
    ~/miniconda3/envs/vibe12/bin/python tools/make_cover.py
输出（同步 covers/ 留档与 out/ 工作副本）：
    covers/dongzhi/cover-dial.png + preview-4x3-dial.png   《冬至》B 站封面
    covers/jieqi/cover-bili-16x9.png + preview-4x3.png     《二十四节气的由来》B 站封面
"""
import math
import shutil
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.render import find_chromium  # noqa: E402

TERMS = ["立春", "雨水", "惊蛰", "春分", "清明", "谷雨", "立夏", "小满", "芒种", "夏至",
         "小暑", "大暑", "立秋", "处暑", "白露", "秋分", "寒露", "霜降", "立冬", "小雪",
         "大雪", "冬至", "小寒", "大寒"]
SEASON_FILL = [("#46B865", ".20"), ("#E85A8B", ".17"), ("#F2A43A", ".20"), ("#4A93DD", ".18")]
# 二分二至：春分 3、夏至 9、秋分 15、冬至 21
EQUINOXES = (3, 9, 15, 21)


def dial_svg(highlight=None, label=None, size=620, R=208, lab=252):
    """四季圆盘。highlight 为要高亮扇形的 index（冬至=21）；label 为加红圈的 index（如立春=0）。"""
    cx = cy = size / 2
    s = [f'<svg viewBox="0 0 {size} {size}" xmlns="http://www.w3.org/2000/svg">']
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="#F4FBFF" stroke="none"/>')
    # 24 块四季色带，每块之间留细白缝
    for i in range(24):
        color, op = SEASON_FILL[i // 6]
        a0, a1 = math.radians(i * 15 - 6.9), math.radians(i * 15 + 6.9)
        x0, y0 = cx + R * math.sin(a0), cy - R * math.cos(a0)
        x1, y1 = cx + R * math.sin(a1), cy - R * math.cos(a1)
        s.append(f'<path d="M{cx:.1f},{cy:.1f} L{x0:.1f},{y0:.1f} A{R},{R} 0 0 1 {x1:.1f},{y1:.1f} Z" '
                 f'fill="{color}" fill-opacity="{op}"/>')
    # 24 条等距辐条：四立（每 6 格）粗一些且四条完全等粗，其余统一细线
    for i in range(24):
        a = math.radians(i * 15)
        x, y = cx + R * math.sin(a), cy - R * math.cos(a)
        w, op = (1.9, ".85") if i % 6 == 0 else (1.25, ".42")
        s.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{x:.1f}" y2="{y:.1f}" '
                 f'stroke="#2C5578" stroke-width="{w}" opacity="{op}"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="#2C5578" stroke-width="3"/>')
    if highlight is not None:
        a1, a2 = math.radians(highlight * 15 - 7.5), math.radians(highlight * 15 + 7.5)
        p1 = (cx + R * math.sin(a1), cy - R * math.cos(a1))
        p2 = (cx + R * math.sin(a2), cy - R * math.cos(a2))
        s.append(f'<path d="M{cx},{cy} L{p1[0]:.1f},{p1[1]:.1f} A{R},{R} 0 0 1 '
                 f'{p2[0]:.1f},{p2[1]:.1f} Z" fill="#FF5B5B" fill-opacity=".30" '
                 f'stroke="#FF5B5B" stroke-width="2.4"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="34" fill="#fff" stroke="#7FA7C4" stroke-width="1.4"/>')
    s.append(f'<text x="{cx}" y="{cy+8}" text-anchor="middle" font-size="21" '
             f'fill="#2C5578" letter-spacing="1">节气</text>')
    for i, t in enumerate(TERMS):
        a = math.radians(i * 15)
        x, y = cx + lab * math.sin(a), cy - lab * math.cos(a)
        color, weight, fs = "#2C5578", "400", 19
        if i in EQUINOXES:
            color = "#FF5B5B"
        if label is not None and i == label:
            color, weight, fs = "#FF5B5B", "700", 27
            s.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="46" ry="29" fill="none" '
                     f'stroke="#FF5B5B" stroke-width="3" opacity=".9"/>')
        s.append(f'<text x="{x:.1f}" y="{y+7:.1f}" text-anchor="middle" font-size="{fs}" '
                 f'fill="{color}" font-weight="{weight}" letter-spacing="1">{t}</text>')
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
  background:linear-gradient(90deg,#46B865,#E85A8B,#F2A43A,#4A93DD)}
.sub{font-family:"Songti SC","STSong",serif;color:#2C5578;letter-spacing:.03em}
.tag{display:inline-block;border-radius:999px;background:#fff;
  border:3px solid rgba(46,139,240,.5);color:#2E8BF0;letter-spacing:.1em}
.badge{position:absolute;color:#6F8AA0;letter-spacing:.18em}
.txa{position:absolute;left:76px;top:206px;width:620px}
.txa .kicker{margin-bottom:26px}
.txa .rule{width:212px;margin:40px 0 30px}
.txa .sub{font-size:56px;line-height:1.44}
.txa .tag{margin-top:34px;padding:12px 28px;font-size:28px}
.dial{position:absolute;left:660px;top:196px;width:700px;height:700px}
.head{position:absolute;left:660px;top:144px;width:700px;text-align:center;
  font-size:24px;color:#6F8AA0;letter-spacing:.18em}
.badge{right:58px;bottom:42px;font-size:24px}
"""

# ================= 《冬至》B 站封面 =================
html_dongzhi = f"""<!doctype html><html><head><meta charset="utf-8"><style>{BASE}</style></head>
<body><div id="stage"><div class="safe">
  <div class="txa">
    <div class="kicker">二 十 四 节 气</div>
    <div class="title">冬至</div>
    <div class="rule"></div>
    <div class="sub">白天最短的一天<br>古人却当成大日子过</div>
    <div class="tag">小学生也能听懂</div>
  </div>
  <div class="head">冬至在这里 · 立春从正上方开始</div>
  <div class="dial">{dial_svg(highlight=21, label=21)}</div>
  <div class="badge">冬天的第四个节气</div>
</div></div></body></html>"""

# ================= 《二十四节气的由来》B 站封面 =================
html_jieqi = f"""<!doctype html><html><head><meta charset="utf-8"><style>{BASE}
.txa{{top:188px}}
.txa .title{{font-size:230px}}
.txa .sub{{font-size:52px}}
</style></head>
<body><div id="stage"><div class="safe">
  <div class="txa">
    <div class="kicker">二 十 四 节 气</div>
    <div class="title">由来</div>
    <div class="rule"></div>
    <div class="sub">太阳走一大圈<br>一年分成二十四格</div>
    <div class="tag">3 分钟讲清黄道与农时</div>
  </div>
  <div class="head">立春从这里开始 · 每 15° 一个节气</div>
  <div class="dial">{dial_svg(label=0)}</div>
  <div class="badge">春生 · 夏长 · 秋收 · 冬藏</div>
</div></div></body></html>"""


def shoot(html, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(f"/tmp/cover_{out.parent.name}_{out.stem}.html")
    tmp.write_text(html, encoding="utf-8")
    with sync_playwright() as pw:
        b = pw.chromium.launch(headless=True, executable_path=find_chromium(),
                               args=["--no-sandbox", "--font-render-hinting=none",
                                     "--force-color-profile=srgb"])
        pg = b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        pg.goto(tmp.as_uri())
        pg.wait_for_timeout(500)
        pg.screenshot(path=str(out), animations="disabled")
        b.close()
    print("✔", out)


def preview_4x3(src, dst):
    """B 站列表缩略图按 4:3 居中裁切：宽 1440 高 1080，从 x=240 起。"""
    import subprocess
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src),
                    "-vf", "crop=1440:1080:240:0", str(dst)], check=True)
    print("✔", dst)


if __name__ == "__main__":
    targets = [
        (html_dongzhi, ROOT / "covers/dongzhi/cover-dial.png", ROOT / "covers/dongzhi/preview-4x3-dial.png", ROOT / "out/dongzhi/cover-dial.png"),
        (html_jieqi, ROOT / "covers/jieqi/cover-bili-16x9.png", ROOT / "covers/jieqi/preview-4x3.png", ROOT / "out/jieqi/cover-bili-16x9.png"),
    ]
    for html, cover, preview, out_copy in targets:
        shoot(html, cover)
        preview_4x3(cover, preview)
        out_copy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(cover, out_copy)