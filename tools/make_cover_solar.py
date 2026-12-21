#!/usr/bin/env python3
"""补生成二十四节气系列缺失的封面。

已有封面（不在此脚本内）：
- 《二十四节气的由来》B站封面：covers/jieqi/cover-bili-16x9.png（tools/make_cover.py）
- 《冬至》B站封面：covers/dongzhi/cover-dial.png（tools/make_cover.py）
- 《冬至大如年》抖音封面：covers/dongzhi/cover-douyin-9x16.png / -3x4.png（tools/make_cover_dongzhi_dy.py）

本脚本补：
- covers/lidong/cover-bili-16x9.png（1920×1080，纸感主题，四季圈「冬」高亮）
- covers/daxue/cover-bili-16x9.png（1920×1080，kids 主题 + assets/daxue/cover-bear.png）
- covers/daxue/cover-douyin-9x16.png / cover-douyin-3x4.png（抖音竖版与主页卡）
- covers/dong/cover-3x4.png、covers/xue/cover-3x4.png（1080×1440，与成片同比例）

用法：~/miniconda3/envs/vibe12/bin/python tools/make_cover_solar.py
"""
import base64
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.render import find_chromium  # noqa: E402


def data_uri(path: Path, mime="image/png") -> str:
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


BASE_SANS = '"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif'
BASE_SERIF = '"Songti SC","STSong","Source Han Serif SC",serif'

# ================= 立冬（B站 16:9，纸感主题） =================
HTML_LIDONG = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1920px;height:1080px;overflow:hidden}}
body{{font-family:{BASE_SANS}}}
#stage{{position:absolute;inset:0;overflow:hidden;
  background:radial-gradient(130% 90% at 50% -10%,#FCFAF5 0%,#F5F2E9 55%,#E9E4D6 100%);}}
#stage::after{{content:"";position:absolute;inset:0;pointer-events:none;
  background:repeating-linear-gradient(90deg,rgba(120,105,80,.030) 0 1px,transparent 1px 3px),
             repeating-linear-gradient(0deg,rgba(120,105,80,.022) 0 1px,transparent 1px 4px),
             radial-gradient(120% 100% at 50% 50%,transparent 55%,rgba(90,75,50,.10) 100%);}}
.safe{{position:absolute;left:240px;top:0;width:1440px;height:1080px}}
.txt{{position:absolute;left:76px;top:176px;width:620px}}
.kicker{{font-size:28px;letter-spacing:.42em;color:#8B857A;margin-bottom:30px}}
.title{{font-family:{BASE_SERIF};font-size:250px;line-height:1;letter-spacing:.10em;
  color:#1B1A17;font-weight:600;text-indent:.10em}}
.rule{{width:252px;height:3px;margin:38px 0 30px;border-radius:2px;
  background:linear-gradient(90deg,#A93226,#C8A25A,#2E6B63);opacity:.75}}
.sub{{font-family:{BASE_SERIF};font-size:62px;line-height:1.35;letter-spacing:.14em;color:#463F35}}
.tags{{margin-top:34px;display:flex;gap:16px;flex-wrap:wrap}}
.tag{{font-size:27px;padding:12px 28px;border-radius:999px;color:#A93226;
  border:2px solid rgba(169,50,38,.5);background:rgba(255,255,255,.45);letter-spacing:.08em}}
.seal{{position:absolute;left:596px;top:150px;width:64px;padding:12px 6px;text-align:center;
  font-family:{BASE_SERIF};font-size:34px;line-height:1.1;color:#A93226;border:3px solid #A93226;
  border-radius:6px;letter-spacing:.06em;opacity:.86}}
.corner{{position:absolute;left:76px;bottom:64px;font-size:22px;letter-spacing:.22em;color:#8B857A}}
.card{{position:absolute;left:668px;top:156px;width:652px;height:768px;border-radius:34px;
  background:rgba(255,255,255,.48);border:1.5px solid rgba(27,26,23,.14);
  box-shadow:0 26px 60px rgba(70,55,35,.13);padding:38px 44px}}
.card-hd{{text-align:center;font-size:24px;letter-spacing:.4em;color:#8B857A;margin-bottom:34px}}
.grid{{display:grid;grid-template-columns:repeat(2,240px);grid-template-rows:repeat(2,266px);
  column-gap:56px;row-gap:28px;justify-content:center}}
.season{{display:flex;flex-direction:column;align-items:center;justify-content:center}}
.circle{{width:212px;height:212px;border-radius:50%;border:1.5px solid rgba(27,26,23,.18);
  background:rgba(255,255,255,.3);display:flex;align-items:center;justify-content:center}}
.season.on .circle{{background:#1B1A17;border-color:#1B1A17;box-shadow:0 14px 30px rgba(27,26,23,.22)}}
.ch{{font-family:{BASE_SERIF};font-size:112px;line-height:1;color:#1B1A17}}
.season.on .ch{{color:#F6F3EC}}
.sl{{font-size:25px;letter-spacing:.24em;color:#8B857A;margin-top:10px}}
.season.on .sl{{color:#463F35;font-weight:600}}
</style></head><body><div id="stage"><div class="safe">
  <div class="txt">
    <div class="kicker">二 十 四 节 气 · 冬</div>
    <div class="title">立冬</div>
    <div class="rule"></div>
    <div class="sub">冬天的<br>第一个节气</div>
    <div class="tags"><span class="tag">四立之一</span><span class="tag">立冬补冬</span></div>
  </div>
  <div class="seal">冬</div>
  <div class="card">
    <div class="card-hd">一 年 四 季</div>
    <div class="grid">
      <div class="season"><div class="circle"><div class="ch">春</div></div><div class="sl">生长</div></div>
      <div class="season"><div class="circle"><div class="ch">夏</div></div><div class="sl">壮大</div></div>
      <div class="season"><div class="circle"><div class="ch">秋</div></div><div class="sl">收获</div></div>
      <div class="season on"><div class="circle"><div class="ch">冬</div></div><div class="sl">休息</div></div>
    </div>
  </div>
  <div class="corner">01 / 二十四节气 · 冬天的第一个节气</div>
</div></div></body></html>"""

# ================= 大雪（B站 16:9，kids 主题 + 小熊插画） =================
BEAR = data_uri(ROOT / "assets/daxue/cover-bear.png")

HTML_DAXUE_BILI = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1920px;height:1080px;overflow:hidden}}
body{{font-family:{BASE_SANS}}}
#stage{{position:absolute;inset:0;overflow:hidden;
  background:
    radial-gradient(260px 260px at 5% 3%,rgba(255,197,61,.55) 0%,rgba(255,197,61,0) 70%),
    radial-gradient(340px 340px at 99% 14%,rgba(22,199,154,.42) 0%,rgba(22,199,154,0) 72%),
    radial-gradient(360px 360px at -2% 97%,rgba(46,139,240,.32) 0%,rgba(46,139,240,0) 72%),
    radial-gradient(300px 300px at 98% 94%,rgba(255,91,91,.26) 0%,rgba(255,91,91,0) 72%),
    linear-gradient(180deg,#F2FBFF 0%,#DDF0FF 42%,#D5F7EB 100%);}}
#stage::after{{content:"";position:absolute;inset:0;pointer-events:none;opacity:.8;
  background-image:radial-gradient(rgba(18,58,90,.06) 2.6px,transparent 3px);background-size:76px 76px;}}
.safe{{position:absolute;left:240px;top:0;width:1440px;height:1080px}}
.txt{{position:absolute;left:74px;top:168px;width:640px}}
.kicker{{font-size:27px;letter-spacing:.4em;color:#3C7A66;font-weight:700;margin-bottom:22px}}
.title{{font-family:{BASE_SERIF};font-size:238px;line-height:1;letter-spacing:.08em;
  color:#123A5A;font-weight:700;text-indent:.08em}}
.rule{{width:230px;height:6px;margin:34px 0 28px;border-radius:4px;
  background:linear-gradient(90deg,#FFC53D,#FF5B5B,#16C79A)}}
.sub{{font-family:{BASE_SERIF};font-size:66px;line-height:1.3;color:#2E5C7E;letter-spacing:.05em}}
.tags{{margin-top:32px;display:flex;gap:14px;flex-wrap:wrap}}
.tag{{display:inline-block;border-radius:999px;background:#fff;border:3px solid rgba(46,139,240,.45);
  color:#2E8BF0;letter-spacing:.08em;padding:12px 26px;font-size:26px;font-weight:600}}
.tag.green{{color:#0E9C79;border-color:rgba(22,199,154,.55)}}
.corner{{position:absolute;left:74px;bottom:58px;font-size:23px;letter-spacing:.18em;color:#6F8AA0}}
.card{{position:absolute;left:722px;top:142px;width:624px;height:790px;border-radius:38px;
  background:#fff;border:10px solid #fff;overflow:hidden;transform:rotate(1.8deg);
  box-shadow:0 28px 64px rgba(18,58,90,.2)}}
.card img{{width:100%;height:100%;object-fit:cover;object-position:50% 50%;display:block}}
.badge{{position:absolute;z-index:3;left:684px;top:120px;transform:rotate(-4deg);background:#FF7A59;color:#fff;
  font-size:26px;font-weight:800;padding:12px 24px;border-radius:14px;letter-spacing:.08em;
  box-shadow:0 12px 26px rgba(255,90,60,.28)}}
.card{{z-index:1}}
</style></head><body><div id="stage"><div class="safe">
  <div class="txt">
    <div class="kicker">二十四节气 · 冬 · 汉字课</div>
    <div class="title">大雪</div>
    <div class="rule"></div>
    <div class="sub">瑞雪兆丰年</div>
    <div class="tags"><span class="tag">柳宗元《江雪》</span><span class="tag green">「兆」字的来历</span></div>
  </div>
  <div class="badge">节气 · 汉字</div>
  <div class="card"><img src="{BEAR}"></div>
  <div class="corner">鹅毛大雪 · 瑞雪兆丰年 · 1 分 37 秒</div>
</div></div></body></html>"""

# ================= 大雪（抖音 9:16 / 3:4） =================
DAXUE_DY_TEMPLATE = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:__H__px;overflow:hidden}
body{font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
#stage{position:absolute;inset:0;overflow:hidden;
  background:
    radial-gradient(260px 260px at 5% 3%,rgba(255,197,61,.55) 0%,rgba(255,197,61,0) 70%),
    radial-gradient(340px 340px at 99% 14%,rgba(22,199,154,.42) 0%,rgba(22,199,154,0) 72%),
    radial-gradient(360px 360px at -2% 97%,rgba(46,139,240,.32) 0%,rgba(46,139,240,0) 72%),
    radial-gradient(300px 300px at 98% 94%,rgba(255,91,91,.26) 0%,rgba(255,91,91,0) 72%),
    linear-gradient(180deg,#F2FBFF 0%,#DDF0FF 42%,#D5F7EB 100%);}
#stage::after{content:"";position:absolute;inset:0;pointer-events:none;opacity:.8;
  background-image:radial-gradient(rgba(18,58,90,.06) 2.6px,transparent 3px);background-size:76px 76px}
.kicker{position:absolute;left:0;right:0;top:__KT__px;text-align:center;
  font-size:__KS__px;letter-spacing:.34em;color:#3C7A66;font-weight:700}
.title{position:absolute;left:0;right:0;top:__TT__px;text-align:center;
  font-family:"Songti SC","STSong",serif;font-weight:700;font-size:__TS__px;line-height:1;
  color:#123A5A;letter-spacing:.1em;text-indent:.1em}
.sub{position:absolute;left:0;right:0;top:__ST__px;text-align:center;
  font-family:"Songti SC","STSong",serif;font-size:__SS__px;color:#2E5C7E;letter-spacing:.06em}
.rule{position:absolute;left:50%;top:__RT__px;transform:translateX(-50%);
  width:__RW__px;height:__RH__px;border-radius:4px;
  background:linear-gradient(90deg,#FFC53D,#FF5B5B,#16C79A)}
.card{position:absolute;left:__CL__px;top:__CT__px;width:__CW__px;height:__CH__px;
  background:#fff;border-radius:__CR__px;border:__CB__px solid #fff;overflow:hidden;
  transform:rotate(-2deg);box-shadow:0 26px 60px rgba(18,58,90,.2)}
.card img{width:100%;height:100%;object-fit:cover;object-position:50% 50%;display:block}
.badge{position:absolute;right:__BR__px;top:__BT__px;transform:rotate(4deg);
  background:#FF7A59;color:#fff;font-size:__BS__px;font-weight:800;padding:12px 24px;
  border-radius:14px;box-shadow:0 12px 26px rgba(255,90,60,.3)}
.pills{position:absolute;left:0;right:0;top:__PT__px;display:flex;justify-content:center;gap:16px}
.pill{border:2px solid rgba(46,139,240,.45);border-radius:999px;padding:12px 24px;
  font-size:__PS__px;color:#2E8BF0;background:#fff;font-weight:700}
.pill.solid{background:#1D8A6B;color:#fff;border-color:#1D8A6B}
</style></head><body><div id="stage">
  <div class="kicker">VIBE · K12 二十四节气 · 冬</div>
  <div class="title">大雪</div>
  <div class="sub">瑞雪兆丰年</div>
  <div class="rule"></div>
  <div class="card"><img src="__BEAR__"></div>
  <div class="badge">节气 · 汉字</div>
  <div class="pills"><span class="pill solid">柳宗元《江雪》</span><span class="pill">「兆」字的来历</span></div>
</div></body></html>"""

DAXUE_LAYOUTS = {
    "9x16": dict(H=1920, KT=122, KS=30, TT=176, TS=232, ST=438, SS=76, RT=548, RW=210, RH=8,
                 CL=112, CT=602, CW=856, CH=756, CR=40, CB=12, BR=48, BT=560, BS=32,
                 PT=1408, PS=33),
    "3x4": dict(H=1440, KT=74, KS=26, TT=110, TS=176, ST=304, SS=58, RT=386, RW=170, RH=6,
                CL=130, CT=432, CW=820, CH=688, CR=32, CB=10, BR=58, BT=398, BS=25,
                PT=1154, PS=28),
}

# ================= 冬 / 雪（3:4 竖版封面） =================
def char_cover_html(ch: str, sub: str, tags: list[str], extra: str = "") -> str:
    chips = "".join(f'<span class="chip">{t}</span>' for t in tags)
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1440px;overflow:hidden}}
body{{font-family:{BASE_SANS}}}
#stage{{position:absolute;inset:0;overflow:hidden;
  background:
    radial-gradient(260px 260px at 5% 3%,rgba(255,197,61,.55) 0%,rgba(255,197,61,0) 70%),
    radial-gradient(340px 340px at 99% 14%,rgba(22,199,154,.42) 0%,rgba(22,199,154,0) 72%),
    radial-gradient(360px 360px at -2% 97%,rgba(46,139,240,.32) 0%,rgba(46,139,240,0) 72%),
    radial-gradient(300px 300px at 98% 94%,rgba(255,91,91,.26) 0%,rgba(255,91,91,0) 72%),
    linear-gradient(180deg,#F2FBFF 0%,#DDF0FF 42%,#D5F7EB 100%);}}
#stage::after{{content:"";position:absolute;inset:0;pointer-events:none;opacity:.8;
  background-image:radial-gradient(rgba(18,58,90,.06) 2.6px,transparent 3px);background-size:76px 76px}}
.top{{position:absolute;left:72px;top:68px;font-size:28px;letter-spacing:.36em;color:#3C7A66;font-weight:700}}
.corner{{position:absolute;right:72px;top:70px;font-size:24px;letter-spacing:.2em;color:#6F8AA0}}
.card{{position:absolute;left:116px;top:206px;width:848px;height:678px;border-radius:48px;
  background:rgba(255,255,255,.82);border:6px solid #fff;
  box-shadow:0 26px 60px rgba(18,58,90,.16);display:flex;align-items:center;justify-content:center}}
.ch{{font-family:"Kaiti SC","STKaiti","Songti SC",serif;font-size:510px;line-height:1;
  color:#123A5A;font-weight:600;margin-top:-14px}}
.title{{position:absolute;left:0;right:0;top:952px;text-align:center;font-family:{BASE_SERIF};
  font-size:76px;letter-spacing:.08em;color:#123A5A;font-weight:700}}
.sub{{position:absolute;left:0;right:0;top:1062px;text-align:center;font-family:{BASE_SERIF};
  font-size:42px;letter-spacing:.08em;color:#2E5C7E}}
.chips{{position:absolute;left:0;right:0;top:1184px;display:flex;justify-content:center;gap:18px}}
.chip{{border:2px solid rgba(46,139,240,.45);border-radius:999px;background:#fff;
  padding:14px 30px;font-size:30px;color:#2E8BF0;font-weight:700;letter-spacing:.06em}}
.chip:last-child{{background:#1D8A6B;color:#fff;border-color:#1D8A6B}}
</style></head><body><div id="stage">
  <div class="top">汉字里的冬天</div>
  <div class="corner">汉字演变</div>
  {extra}
  <div class="card"><div class="ch">{ch}</div></div>
  <div class="title">「{ch}」字的故事</div>
  <div class="sub">{sub}</div>
  <div class="chips">{chips}</div>
</div></body></html>"""


def shoot(html: str, out: Path, w: int, h: int):
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(f"/tmp/solar_cover_{out.parent.name}_{out.stem}.html")
    tmp.write_text(html, encoding="utf-8")
    with sync_playwright() as pw:
        b = pw.chromium.launch(headless=True, executable_path=find_chromium(),
                               args=["--no-sandbox", "--font-render-hinting=none",
                                     "--force-color-profile=srgb"])
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        pg.goto(tmp.as_uri())
        pg.wait_for_timeout(500)
        pg.screenshot(path=str(out), animations="disabled")
        b.close()
    print("✔", out)


def preview_4x3(src: Path, dst: Path):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src),
                    "-vf", "crop=1440:1080:240:0", str(dst)], check=True)
    print("✔", dst)


if __name__ == "__main__":
    # 立冬
    shoot(HTML_LIDONG, ROOT / "covers/lidong/cover-bili-16x9.png", 1920, 1080)
    preview_4x3(ROOT / "covers/lidong/cover-bili-16x9.png", ROOT / "covers/lidong/preview-4x3.png")

    # 大雪 B站
    shoot(HTML_DAXUE_BILI, ROOT / "covers/daxue/cover-bili-16x9.png", 1920, 1080)
    preview_4x3(ROOT / "covers/daxue/cover-bili-16x9.png", ROOT / "covers/daxue/preview-4x3.png")

    # 大雪 抖音
    for name, cfg in DAXUE_LAYOUTS.items():
        html = DAXUE_DY_TEMPLATE.replace("__BEAR__", BEAR)
        for k, v in cfg.items():
            html = html.replace(f"__{k}__", str(v))
        shoot(html, ROOT / f"covers/daxue/cover-douyin-{name}.png", 1080, cfg["H"])

    # 冬 / 雪 3:4
    snow = ('<div class="snow" style="position:absolute;inset:0;pointer-events:none">'
            + "".join(
                f'<span style="position:absolute;left:{x}px;top:{y}px;width:{s}px;height:{s}px;'
                f'border-radius:50%;background:rgba(255,255,255,.85);'
                f'box-shadow:0 0 0 2px rgba(46,139,240,.08)"></span>'
                for x, y, s in [(130, 180, 22), (900, 260, 16), (860, 860, 20), (188, 930, 14),
                                (960, 520, 12), (90, 560, 12)])
            + "</div>")
    shoot(char_cover_html("冬", "一个字，看见一年走到尽头", ["甲骨文", "金文", "小篆", "楷体"]),
          ROOT / "covers/dong/cover-3x4.png", 1080, 1440)
    shoot(char_cover_html("雪", "从空中飘落的白色结晶", ["甲骨文", "金文", "小篆", "楷体"], extra=snow),
          ROOT / "covers/xue/cover-3x4.png", 1080, 1440)