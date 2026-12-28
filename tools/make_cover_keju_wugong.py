#!/usr/bin/env python3
"""S07 科举与制度 第 1 期封面（2026-12-28 改版）：
  淡蓝科技风 + 彩色横向线条，主标题「贡生有五种，也是科举正途，你知道吗？」，
  右侧主体为「五贡构成图」（五贡围中心、例贡划掉不算）。
产物：covers/keju-wugong/cover-bili-16x9.png、toutiao-16x9.png
      + 4:3 安全区预览 preview-4x3.png（裁 1440×1080，x=240）
用法：~/miniconda3/envs/vibe12/bin/python tools/make_cover_keju_wugong.py
"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.render import find_chromium  # noqa: E402

OUTDIR = ROOT / "covers/keju-wugong"

TITLE = ("<div class='t1'>贡生有五种，</div>"
         "<div class='t2'>也是<span class='em'>科举正途</span>，</div>"
         "<div class='t2'>你知道吗？</div>")
SUB = "清代科举里的「科甲」与「五贡」"


def wugong_svg(uid="w"):
    cards = [
        (367, 50, "恩", "恩贡", "恩诏加贡", "登极 · 大婚 · 庆典"),
        (40, 176, "优", "优贡", "学政考选 · 与拔贡并重", "三年一次 · 大省 5–6 名"),
        (684, 176, "拔", "拔贡", "学政考选 · 最珍贵", "十二年一次 · 名额极少"),
        (90, 470, "岁", "岁贡", "廪生挨序", "俗称“挨贡” · 多授训导"),
        (634, 470, "副", "副贡", "乡试副榜", "准作贡生 · 不是举人"),
    ]
    cw, ch = 256, 124
    links = [
        "M495 176 L495 248",
        "M296 238 C352 238 392 280 414 308",
        "M684 238 C632 238 598 280 576 308",
        "M320 476 C365 474 398 462 420 448",
        "M670 476 C625 474 592 462 570 448",
    ]
    card_svg = []
    for x, y, seal, name, l1, l2 in cards:
        card_svg.append(f'''
        <g filter="url(#shadow-{uid})">
          <rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="18" fill="#FFFFFF" stroke="#B6D5EC" stroke-width="2.2"/>
          <circle cx="{x+46}" cy="{y+50}" r="27" fill="#C0392B"/>
          <text class="c-seal" x="{x+46}" y="{y+60}" text-anchor="middle">{seal}</text>
          <text class="c-name" x="{x+86}" y="{y+57}">{name}</text>
          <text class="c-l1" x="{x+22}" y="{y+90}">{l1}</text>
          <text class="c-l2" x="{x+22}" y="{y+113}">{l2}</text>
        </g>''')
    return f'''
    <svg class="wg-svg" viewBox="0 0 980 760" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <radialGradient id="hub-{uid}" cx="34%" cy="28%" r="82%">
          <stop offset="0" stop-color="#E15B46"/><stop offset="1" stop-color="#B93325"/>
        </radialGradient>
        <filter id="shadow-{uid}" x="-20%" y="-20%" width="140%" height="150%">
          <feDropShadow dx="0" dy="8" stdDeviation="9" flood-color="#123A5A" flood-opacity=".13"/>
        </filter>
      </defs>
      <text class="dg-k" x="2" y="26">五贡构成图</text>
      <text class="dg-s" x="978" y="26" text-anchor="end">五种功名资格 · 不是五种官职</text>
      {''.join(f'<path class="dg-link" d="{d}"/>' for d in links)}
      {''.join(card_svg)}
      <g filter="url(#shadow-{uid})">
        <circle cx="495" cy="372" r="128" fill="none" stroke="rgba(192,57,43,.34)" stroke-width="2.6" stroke-dasharray="4 9"/>
        <circle cx="495" cy="372" r="110" fill="url(#hub-{uid})"/>
        <text class="hub-t" x="495" y="370" text-anchor="middle">五贡</text>
        <text class="hub-s" x="495" y="403" text-anchor="middle">正途出身</text>
      </g>
      <g filter="url(#shadow-{uid})">
        <rect x="345" y="644" width="310" height="88" rx="18" fill="#F1F9FE" stroke="#8FB7D4" stroke-width="2.2" stroke-dasharray="8 6"/>
        <text class="eg-t" x="368" y="683">例贡（捐纳）</text>
        <text class="eg-s" x="368" y="710">不算五贡 · 属于异途</text>
        <path d="M610 674 L632 696 M632 674 L610 696" stroke="#C0392B" stroke-width="4.4" stroke-linecap="round" fill="none"/>
      </g>
    </svg>'''


HEAD = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1920px;height:1080px;overflow:hidden}
body{font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;color:#123A5A}
#stage{position:absolute;inset:0;overflow:hidden;
  background:
    radial-gradient(280px 280px at 4% 2%, rgba(255,197,61,.48) 0%, rgba(255,197,61,0) 70%),
    radial-gradient(360px 360px at 99% 12%, rgba(22,199,154,.34) 0%, rgba(22,199,154,0) 72%),
    radial-gradient(380px 380px at -2% 98%, rgba(46,139,240,.28) 0%, rgba(46,139,240,0) 72%),
    radial-gradient(320px 320px at 98% 96%, rgba(139,92,246,.20) 0%, rgba(139,92,246,0) 72%),
    linear-gradient(90deg, rgba(46,139,240,0) 0%, rgba(46,139,240,.62) 30%, rgba(46,139,240,.62) 70%, rgba(46,139,240,0) 100%),
    linear-gradient(90deg, rgba(233,162,28,0) 0%, rgba(233,162,28,.72) 35%, rgba(233,162,28,.72) 65%, rgba(233,162,28,0) 100%),
    linear-gradient(90deg, rgba(20,143,134,0) 0%, rgba(20,143,134,.58) 32%, rgba(20,143,134,.58) 68%, rgba(20,143,134,0) 100%),
    linear-gradient(90deg, rgba(192,57,43,0) 0%, rgba(192,57,43,.46) 35%, rgba(192,57,43,.46) 65%, rgba(192,57,43,0) 100%),
    linear-gradient(90deg, rgba(124,92,224,0) 0%, rgba(124,92,224,.50) 32%, rgba(124,92,224,.50) 68%, rgba(124,92,224,0) 100%),
    linear-gradient(90deg, rgba(46,139,240,0) 0%, rgba(46,139,240,.22) 18%, rgba(46,139,240,.22) 82%, rgba(46,139,240,0) 100%),
    linear-gradient(90deg, rgba(20,143,134,0) 0%, rgba(20,143,134,.20) 18%, rgba(20,143,134,.20) 82%, rgba(20,143,134,0) 100%),
    linear-gradient(90deg, rgba(233,162,28,0) 0%, rgba(233,162,28,.22) 18%, rgba(233,162,28,.22) 82%, rgba(233,162,28,0) 100%),
    linear-gradient(180deg,#F5FBFF 0%,#E3F2FF 44%,#DBF4F0 100%);
  background-repeat:no-repeat;
  background-size:280px 280px,360px 360px,380px 380px,320px 320px,52% 4px,17% 3px,41% 3px,20% 3px,24% 3px,100% 2px,100% 2px,100% 2px,100% 100%;
  background-position:0 0,100% 0,0 100%,100% 100%,4% 7%,72% 12.5%,50% 18%,6% 76%,72% 82%,0 37%,0 62%,0 91%,0 0;
}
#stage::after{content:"";position:absolute;inset:0;pointer-events:none;
  background-image:radial-gradient(rgba(18,58,90,.055) 1.6px, transparent 1.9px);
  background-size:44px 44px;opacity:.6}
.serif{font-family:"Songti SC","STSong","Noto Serif CJK SC",serif}
.kicker{font-size:26px;letter-spacing:7px;color:#148F86;font-weight:700}
.title{font-family:"Songti SC","STSong",serif;font-weight:800;color:#123A5A}
.title .t1{font-size:128px;line-height:1.08;letter-spacing:2px}
.title .t2{font-size:106px;line-height:1.14;letter-spacing:2px}
.title .em{color:#C0392B}
.rule{height:4px;background:linear-gradient(90deg,#148F86,#2E8BF0 45%,#C0392B);border-radius:2px}
.sub{font-family:"Songti SC","STSong",serif;font-size:37px;line-height:1.4;color:#163F60;font-weight:700;letter-spacing:1px}
.pill{display:inline-flex;align-items:center;border-radius:999px;font-weight:700;font-size:22px;padding:10px 20px}
.pill.teal{background:#148F86;color:#fff;box-shadow:0 8px 18px rgba(20,143,134,.22)}
.pill.blue{border:2px solid #7FB9EE;background:rgba(255,255,255,.82);color:#1B6FBF}
.pill.red{border:2px solid #DD9A92;background:rgba(255,255,255,.82);color:#C0392B}
.note{font-size:25px;line-height:1.75;color:#396482;letter-spacing:.5px}
.note b{color:#123A5A}
.src{font-size:20px;letter-spacing:2px;color:#6689A6}
.seal{width:74px;height:74px;border:4px solid #C0392B;color:#C0392B;border-radius:8px;
  display:flex;align-items:center;justify-content:center;font-family:"Songti SC",serif;font-weight:700;font-size:40px;transform:rotate(-6deg);background:rgba(255,255,255,.55)}
.badge{position:absolute;background:#C0392B;color:#fff;border-radius:12px;font-weight:800;
  box-shadow:0 10px 22px rgba(192,57,43,.26);transform:rotate(3deg)}
.panel{position:absolute;background:rgba(255,255,255,.42);border:1.5px solid rgba(46,139,240,.20);
  border-radius:34px;box-shadow:0 26px 70px rgba(18,58,90,.12);backdrop-filter:blur(5px)}
.wg-svg{display:block;width:100%;height:100%}
.dg-k{font-family:"Songti SC",serif;font-size:23px;font-weight:700;fill:#148F86;letter-spacing:.12em}
.dg-s{font-size:16px;fill:#6689A6;letter-spacing:.08em}
.dg-link{fill:none;stroke:#148F86;stroke-width:3.2;stroke-linecap:round}
.c-seal{font-family:"Songti SC",serif;font-size:25px;font-weight:700;fill:#FFF8F4}
.c-name{font-family:"Songti SC",serif;font-size:29px;font-weight:800;fill:#123A5A;letter-spacing:.04em}
.c-l1{font-size:15.5px;font-weight:600;fill:#2E5C7E}
.c-l2{font-size:14.5px;fill:#6689A6}
.hub-t{font-family:"Songti SC",serif;font-size:46px;font-weight:700;fill:#fff;letter-spacing:.08em}
.hub-s{font-size:15.5px;fill:#E8F5FB;letter-spacing:.14em}
.eg-t{font-family:"Songti SC",serif;font-size:25px;font-weight:700;fill:#2E5C7E}
.eg-s{font-size:16px;fill:#6689A6}
</style></head><body><div id="stage">
"""

BI = """
<div style="position:absolute;left:92px;top:98px;width:800px">
  <div class="kicker">VIBE · K12 · 科举与制度 第 1 期</div>
  <div class="title" style="margin-top:24px">{title}</div>
  <div class="rule" style="width:340px;margin:24px 0 18px"></div>
  <div class="sub">{sub}</div>
  <div style="display:flex;gap:11px;margin-top:30px">
    <span class="pill teal">五贡 = 恩 · 拔 · 副 · 岁 · 优</span>
    <span class="pill blue">五贡是科举正途</span>
    <span class="pill red">例贡 ≠ 五贡</span>
  </div>
  <div class="note" style="margin-top:34px">五贡是五种<b>功名资格</b>，不是五种官职。<br>从生员到进士，一层层看清科举的台阶。</div>
</div>
<div style="position:absolute;left:92px;top:914px;display:flex;align-items:center;gap:26px">
  <div class="seal">贡</div>
  <div class="src">《清史稿·选举志一》·《清史稿·选举志五》· 光绪《大清会典》</div>
</div>
<div style="position:absolute;right:64px;bottom:44px;font-size:20px;color:#6689A6;letter-spacing:2px">vibe-k12 · 科举与制度</div>
<div class="badge" style="right:72px;top:62px;padding:10px 20px;font-size:24px">S07 · 第 1 期</div>
<div class="panel" style="left:884px;top:120px;width:972px;height:812px"></div>
<div style="position:absolute;left:908px;top:146px;width:924px;height:760px">
  {svg}
</div>
"""

# 头条 16:9：实际展示区域约中心 1080×608（x 420..1500, y 236..844），内容压进安全区
TT = """
<div style="position:absolute;left:430px;top:244px;width:480px;height:590px">
  <div class="kicker" style="font-size:19px;letter-spacing:5px">VIBE · K12 · 科举与制度 第 1 期</div>
  <div class="title" style="margin-top:14px">
    <div style="font-size:68px;line-height:1.08">贡生有五种，</div>
    <div style="font-size:56px;line-height:1.14">也是<span style="color:#C0392B">科举正途</span>，</div>
    <div style="font-size:56px;line-height:1.14">你知道吗？</div>
  </div>
  <div class="rule" style="width:220px;margin:14px 0 12px"></div>
  <div class="sub" style="font-size:23px">清代科举里的「科甲」与「五贡」</div>
  <div style="display:flex;flex-wrap:wrap;gap:7px;margin-top:16px">
    <span class="pill teal" style="font-size:15px;padding:6px 12px">五贡 = 恩 · 拔 · 副 · 岁 · 优</span>
    <span class="pill red" style="font-size:15px;padding:6px 12px">例贡 ≠ 五贡</span>
  </div>
  <div class="note" style="font-size:17px;margin-top:16px">五贡是五种<b>功名资格</b>，不是五种官职。</div>
  <div class="seal" style="width:50px;height:50px;font-size:27px;border-width:3px;margin-top:16px">贡</div>
</div>
<div class="badge" style="left:432px;top:210px;padding:6px 12px;font-size:17px;display:none">S07</div>
<div class="panel" style="left:912px;top:258px;width:566px;height:548px;border-radius:24px"></div>
<div style="position:absolute;left:924px;top:270px;width:542px;height:526px">
  {svg}
</div>
"""


def render(body_tpl: str, out: Path, svg_scale_note=""):
    html = HEAD + body_tpl.replace("{title}", TITLE).replace("{sub}", SUB) \
        .replace("{svg}", wugong_svg("bi")) + "</div></body></html>"
    tmp = Path(f"/tmp/_cover_keju_{out.stem}.html")
    tmp.write_text(html, encoding="utf-8")
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=find_chromium(), args=["--font-render-hinting=none"])
        pg = b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        pg.goto(tmp.as_uri())
        pg.wait_for_timeout(900)
        pg.screenshot(path=str(out), type="png")
        b.close()
    print("cover →", out)


def make_preview(src: Path, dst: Path):
    import subprocess
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src),
                    "-vf", "crop=1440:1080:240:0", str(dst)], check=True)
    print("preview →", dst)


if __name__ == "__main__":
    OUTDIR.mkdir(parents=True, exist_ok=True)
    bi = OUTDIR / "cover-bili-16x9.png"
    tt = OUTDIR / "toutiao-16x9.png"
    render(BI, bi)
    render(TT, tt)
    make_preview(bi, OUTDIR / "preview-4x3.png")
