#!/usr/bin/env python3
"""AlphaPi 期抖音封面：9:16（1080×1920）与 3:4（1080×1440，主页作品卡）。

抖音封面安全区：右下角点赞/评论/头像会压住约 200px，底部文案条也会盖字，
正文一律留在 y<1600 的中间带。

用法：~/miniconda3/envs/vibe12/bin/python tools/make_cover_douyin.py [slug ...]
      slug 缺省生成全部（alphapi / alphapi2 / alphapi3）
产物：covers/<slug>/cover-douyin-9x16.png、cover-douyin-3x4.png
"""
import base64
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.render import find_chromium  # noqa: E402

EPISODES = {
    "alphapi": dict(
        img="assets/alphapi/images/board-front.jpg",
        kicker="VIBE · K12 单片机第一课",
        t1="会看、会听、会摇", t2="小学生也能玩",
        badge="AlphaPi Zero",
        tagline="这块板子叫什么、能做什么 · 5 分钟",
        pills=("真板实拍", "零基础"),
    ),
    "alphapi2": dict(
        img="assets/alphapi2/images/08-alphapi-zero.png",
        kicker="VIBE · K12 单片机第二期",
        t1="让 25 颗小灯", t2="滚出 HELLO",
        badge="AlphaPi Zero",
        tagline="写清单 → 送进去 → 重启它跑 · 6 分钟",
        pills=("九行代码", "真板实拍"),
    ),
    "alphapi3": dict(
        img="assets/alphapi3/images/08-alphapi-zero.png",
        kicker="VIBE · K12 单片机第三期",
        t1="按一下按钮", t2="它就说话",
        badge="AlphaPi Zero",
        tagline="十七行清单 · 按键 → 上升沿 → 发声 · 5 分钟",
        pills=("会听按键", "真板实拍"),
    ),
    "alphapi4": dict(
        img="assets/alphapi4/images/08-alphapi-zero.png",
        kicker="VIBE · K12 单片机第四期",
        t1="三步做出", t2="迎宾小机器人",
        badge="AlphaPi Zero",
        tagline="认端口 → 红外 → 彩灯 → 合起来 · 8 分钟",
        pills=("红外眼睛", "真板实拍"),
    ),
    "alphapi5": dict(
        img="assets/alphapi5/images/08-alphapi-zero.png",
        kicker="VIBE · K12 单片机第五期",
        t1="给 Zero 刷上", t2="小智 AI",
        badge="AlphaPi Zero",
        tagline="备份 → 刷机 → 配网激活 · 9 分钟",
        pills=("先备份", "按住 C 键说话"),
    ),
}


def data_uri(p: Path) -> str:
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


HTML = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:__H__px;overflow:hidden}
body{font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
#stage{position:absolute;inset:0;overflow:hidden;
  background:radial-gradient(110% 70% at 50% 2%,#FFFFFF 0%,#EAFBF3 42%,#D2EDE8 100%)}
#stage::after{content:"";position:absolute;inset:0;pointer-events:none;
  background:repeating-linear-gradient(90deg,rgba(18,58,90,.02) 0 1px,transparent 1px 4px),
             repeating-linear-gradient(0deg,rgba(18,58,90,.014) 0 1px,transparent 1px 5px)}
.kicker{position:absolute;left:0;right:0;top:__KT__px;text-align:center;
  font-size:__KS__px;letter-spacing:4px;color:#3C7A66;font-weight:700}
.t1{position:absolute;left:0;right:0;top:__T1T__px;text-align:center;
  font-size:__T1S__px;font-weight:800;color:#123A5A;letter-spacing:2px}
.t2{position:absolute;left:0;right:0;top:__T2T__px;text-align:center;
  font-size:__T2S__px;font-weight:900;color:#1D8A6B;letter-spacing:-2px}
.card{position:absolute;left:__CL__px;top:__CT__px;width:__CW__px;height:__CH__px;
  background:#fff;border-radius:28px;border:8px solid #fff;overflow:hidden;
  box-shadow:0 30px 70px rgba(16,60,90,.2);transform:rotate(-2.5deg)}
.card img{width:100%;height:100%;object-fit:cover;object-position:50% 52%}
.badge{position:absolute;right:__BR__px;top:__BT__px;transform:rotate(3deg);
  background:#FF7A59;color:#fff;font-size:__BS__px;font-weight:800;padding:12px 26px;
  border-radius:14px;box-shadow:0 12px 26px rgba(255,90,60,.3)}
.tagline{position:absolute;left:0;right:0;top:__LGT__px;text-align:center;font-size:__LGS__px;color:#4E7C90;font-weight:600}
.pills{position:absolute;left:0;right:0;top:__PT__px;display:flex;justify-content:center;gap:18px}
.pill{border:2px solid #9BD6C2;border-radius:999px;padding:14px 30px;font-size:__PS__px;
  color:#1D7A62;background:#F2FCF8;font-weight:700}
.pill.solid{background:#1D8A6B;color:#fff;border-color:#1D8A6B}
</style></head><body><div id="stage">
  <div class="kicker">__KICKER__</div>
  <div class="t1">__T1__</div>
  <div class="t2">__T2__</div>
  <div class="card"><img src="__IMG__"></div>
  <div class="badge">__BADGE__</div>
  <div class="tagline">__TAGLINE__</div>
  <div class="pills"><span class="pill solid">__P1__</span><span class="pill">__P2__</span></div>
</div></body></html>"""

LAYOUTS = {
    "9x16": dict(H=1920, KT=112, KS=34, T1T=168, T1S=88, T2T=280, T2S=138,
                 CL=150, CT=500, CW=780, CH=770, BR=96, BT=568, BS=30,
                 LGT=1362, LGS=30, PT=1436, PS=32),
    "3x4": dict(H=1440, KT=84, KS=30, T1T=128, T1S=76, T2T=218, T2S=116,
                CL=140, CT=376, CW=640, CH=620, BR=86, BT=438, BS=26,
                LGT=1042, LGS=26, PT=1104, PS=28),
}


def build(slug: str, name: str, cfg: dict, ep: dict) -> Path:
    out_dir = ROOT / "covers" / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    html = HTML.replace("__IMG__", data_uri(ROOT / ep["img"]))
    html = (html.replace("__KICKER__", ep["kicker"]).replace("__T1__", ep["t1"])
                .replace("__T2__", ep["t2"]).replace("__BADGE__", ep["badge"])
                .replace("__TAGLINE__", ep["tagline"]).replace("__P1__", ep["pills"][0])
                .replace("__P2__", ep["pills"][1]))
    for k, v in cfg.items():
        html = html.replace(f"__{k}__", str(v))
    tmp = Path(f"/tmp/cover_douyin_{slug}_{name}.html")
    tmp.write_text(html, encoding="utf-8")
    out = out_dir / f"cover-douyin-{name}.png"
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=find_chromium(), args=["--font-render-hinting=none"])
        pg = b.new_page(viewport={"width": 1080, "height": cfg["H"]}, device_scale_factor=1)
        pg.goto(tmp.as_uri())
        pg.wait_for_timeout(1000)
        pg.screenshot(path=str(out))
        b.close()
    print(out)
    return out


if __name__ == "__main__":
    slugs = sys.argv[1:] or list(EPISODES)
    for slug in slugs:
        for n, c in LAYOUTS.items():
            build(slug, n, c, EPISODES[slug])