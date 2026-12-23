import json, os, subprocess, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(ROOT, "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)
from studio.pipelines import video_code_for  # noqa: E402
VIDEO_CODE = video_code_for(os.path.basename(ROOT))
B = os.path.join(ROOT, "build")
FF = os.environ.get("FFMPEG") or ("/opt/homebrew/bin/ffmpeg" if os.path.exists("/opt/homebrew/bin/ffmpeg") else "ffmpeg")
OUT = os.path.join(ROOT, "out")
PAGES = os.path.join(ROOT, "pages")      # 课本页底片（2400px 宽的 jpg）
MASTER = os.path.join(B, "master")
OVL = os.path.join(B, "ovl")
SEG = os.path.join(B, "seg_book")
for p in (MASTER, OVL, SEG):
    os.makedirs(p, exist_ok=True)

_dlg = os.path.join(ROOT, "dialogue.json")
data = json.load(open(_dlg if os.path.exists(_dlg) else os.path.join(B, "dialogue.json"), encoding="utf-8"))
lines = data["lines"]
man = json.load(open(os.path.join(B, "audio.json"), encoding="utf-8"))
LIMIT = int(os.environ.get("LIMIT", "0") or 0)   # 冒烟测试：只渲前 N 句，不出整片
if LIMIT:
    lines, man = lines[:LIMIT], man[:LIMIT]
SETTLE = 0.55                     # 镜头移位到位的时长（秒）
GAP_IN, GAP_SEC = 1.00, 1.80      # 同节 / 换节的基础停顿
GAP_CITY = 1.35                   # 城市、图片、活动这类“换一张卡就换一句”的密集段
PAUSE_Q = 0.50                    # 问句后多留一点，给孩子反应和跟读
CITY_SEC = {"weather", "tomorrow", "pictures", "activity"}

def gap_after(i, lines):
    """第 i 句说完后留多长的空白（秒）"""
    if i + 1 >= len(lines):
        return 0.8
    cur, nxt = lines[i], lines[i + 1]
    g = GAP_SEC if nxt["sec"] != cur["sec"] else (GAP_CITY if cur["sec"] in CITY_SEC else GAP_IN)
    if cur["en"].rstrip().endswith("?"):
        g += PAUSE_Q
    return round(g, 2)
FPS = 30

PAGE = {83: "IMG_8083", 84: "IMG_8084", 85: "IMG_8085", 86: "IMG_8086", 87: "IMG_8087", 88: "IMG_8088"}
SEC_PAGE = {"intro": 83, "call": 83, "weather": 84, "tomorrow": 85, "pictures": 86,
            "activity": 87, "postcard": 88, "qa": 88, "outro": 88}
SEC_ZOOM = {"intro": 1.02, "call": 1.35, "weather": 1.70, "tomorrow": 1.85,
            "pictures": 1.85, "activity": 1.85, "postcard": 1.02, "qa": 1.05, "outro": 1.06}

CITY84 = {"Beijing": (0.19, 0.18), "London": (0.41, 0.18), "Toronto": (0.63, 0.18),
          "Sydney": (0.86, 0.18), "Singapore": (0.19, 0.42), "Moscow": (0.86, 0.41)}
COL85 = {"Beijing": (0.26, 0.33), "Sydney": (0.41, 0.33), "Singapore": (0.56, 0.33),
         "London": (0.71, 0.33), "Moscow": (0.86, 0.33)}
CITY86 = {"Harbin": (0.51, 0.35), "Guilin": (0.80, 0.38), "Wuhan": (0.21, 0.73), "Guangzhou": (0.50, 0.72)}
ACT87 = {"sunny": (0.32, 0.22), "cloudy": (0.68, 0.23), "rainy": (0.31, 0.47), "snowy": (0.65, 0.49)}
# Let's talk（8083）七个气泡的归一化中心，按对话先后排列
CALL_AT = [(0.25, 0.19, 1.35), (0.75, 0.21, 1.24), (0.20, 0.385, 1.35), (0.57, 0.395, 1.35),
           (0.18, 0.515, 1.35), (0.70, 0.525, 1.26), (0.257, 0.84, 1.35)]
CALL = {"Mark": (0.19, 0.70), "John": (0.66, 0.72)}


def center(L, idx=None):
    sec, f, spk = L["sec"], L.get("focus", ""), L["speaker"]
    if sec == "call":
        k = L.get("call_i")
        if k is not None and 0 <= k < len(CALL_AT):
            x, y, _z = CALL_AT[k]
            return (x, max(0.0, y - 0.05))       # 气泡略高于画面中心，避开底部字幕
        return CALL.get(spk, (0.42, 0.60))
    if sec == "weather":
        return CITY84.get(f, (0.50, 0.27))
    if sec == "tomorrow":
        return COL85.get(f, (0.55, 0.30))
    if sec == "pictures":
        return CITY86.get(f, (0.50, 0.50))
    if sec == "activity":
        return ACT87.get(f, (0.50, 0.35))
    if sec == "intro":
        return (0.50, 0.45)
    if sec == "outro":
        return (0.45, 0.60)
    return (0.44, 0.63)  # postcard / qa


# ---------- 1) 底板：把课本页放进 3840x2160 画布（保持比例，白底） ----------
def sdims(path):
    o = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", path],
                       capture_output=True, text=True).stdout
    w = int(o.split("pixelWidth:")[1].split()[0]); h = int(o.split("pixelHeight:")[1].split()[0])
    return w, h

geom = {}
for n, name in PAGE.items():
    src = os.path.join(PAGES, name + ".jpg")
    dst = os.path.join(MASTER, f"{n}.png")
    if not os.path.exists(dst):
        subprocess.run([FF, "-y", "-v", "error", "-i", src, "-vf",
                        "scale=3840:2160:force_original_aspect_ratio=increase,"
                        "crop=3840:2160", dst], check=True)
    pw, ph = sdims(src)
    sc = max(3840 / pw, 2160 / ph)
    geom[n] = ((3840 - pw * sc) / 2, (2160 - ph * sc) / 2, pw * sc, ph * sc)

# ---------- 2) 字幕条（透明 PNG） ----------
TPL = os.path.join(ROOT, "overlay.html")
html = open(TPL if os.path.exists(TPL) else os.path.join(B, "overlay.html"), encoding="utf-8").read()
html = html.replace("/*DATA*/", json.dumps(data, ensure_ascii=False))
tmp = os.path.join(B, "_ovl_filled.html")
open(tmp, "w", encoding="utf-8").write(html)
if not os.path.exists(os.path.join(OVL, f"{len(lines)-1:03d}.png")):
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        pg.goto("file://" + tmp)
        pg.wait_for_timeout(300)
        for i in range(len(lines)):
            pg.evaluate(f"window.render({i})")
            pg.wait_for_timeout(60)
            pg.screenshot(path=os.path.join(OVL, f"{i:03d}.png"), omit_background=True)
        br.close()

# ---------- 3) 每句一段：镜头推进 + 字幕 ----------
for _i, _L in enumerate(lines):
    if _L["sec"] == "call":
        _L["call_i"] = sum(1 for _x in lines[:_i] if _x["sec"] == "call")

segs = []
prev_c = None
for i, L in enumerate(lines):
    dur = man[i]["dur"] + gap_after(i, lines)
    n = max(2, int(round(dur * FPS)))
    page = SEC_PAGE[L["sec"]]
    z = SEC_ZOOM[L["sec"]]
    if L["sec"] == "call" and 0 <= L.get("call_i", -1) < len(CALL_AT):
        z = CALL_AT[L["call_i"]][2]              # 长句气泡单独放宽，别把句子切掉
    ox, oy, pw, ph = geom[page]
    cx1, cy1 = center(L)
    cx0, cy0 = prev_c if prev_c else (cx1, cy1)
    prev_c = (cx1, cy1)
    # 归一化到 master 像素比例
    mx0 = (ox + cx0 * pw) / 3840; mx1 = (ox + cx1 * pw) / 3840
    my0 = (oy + cy0 * ph) / 2160; my1 = (oy + cy1 * ph) / 2160
    prog = f"min(on/{max(1,int(SETTLE*FPS))},1)"   # 0.55 秒内到位，之后稳住不动
    xexpr = f"clip(({mx0:.5f}+({mx1:.5f}-{mx0:.5f})*{prog})*iw-(iw/zoom)/2,0,iw-iw/zoom)"
    yexpr = f"clip(({my0:.5f}+({my1:.5f}-{my0:.5f})*{prog})*ih-(ih/zoom)/2,0,ih-ih/zoom)"
    zexpr = f"{z:.3f}"
    o = os.path.join(SEG, f"{i:03d}.mp4")
    subprocess.run([FF, "-y", "-v", "error", "-loop", "1", "-i", os.path.join(MASTER, f"{page}.png"),
                    "-loop", "1", "-i", os.path.join(OVL, f"{i:03d}.png"),
                    "-filter_complex",
                    f"[0:v]zoompan=z='{zexpr}':x='{xexpr}':y='{yexpr}':d={n}:s=1920x1080:fps={FPS}[bg];"
                    f"[bg][1:v]overlay=0:0,format=yuv420p[v]",
                    "-map", "[v]", "-frames:v", str(n), "-r", str(FPS),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", o], check=True)
    segs.append(o)
    if i % 10 == 0:
        print("seg", i, flush=True)

with open(os.path.join(B, "seg_book.txt"), "w") as f:
    for s in segs:
        f.write(f"file '{s}'\n")

# ---------- 4) 拼接 + 音轨 ----------
alist = [os.path.join(B, "gap_in.wav")]
cmd = [FF, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(B, "seg_book.txt")]
for m in man:
    cmd += ["-i", m["wav"]]
# 逐段音频拼接（含节间停顿）
import wave
def silence(sec):
    p = os.path.join(B, f"_s{sec}.wav")
    if not os.path.exists(p):
        subprocess.run([FF, "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
                        "-t", str(sec), "-c:a", "pcm_s16le", p], check=True)
    return p
seq = []
for i, m in enumerate(man):
    seq.append(m["wav"])
    seq.append(silence(gap_after(i, lines)))
with open(os.path.join(B, "a_book.txt"), "w") as f:
    for s in seq:
        f.write(f"file '{s}'\n")
voice = os.path.join(B, "voice_gw.wav")
subprocess.run([FF, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i",
                os.path.join(B, "a_book.txt"), "-c", "copy", voice], check=True)

if LIMIT:
    print("smoke ok:", len(segs), "segments"); sys.exit(0)
final = os.path.join(OUT, f"{VIDEO_CODE}.mp4")
subprocess.run([FF, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i",
                os.path.join(B, "seg_book.txt"), "-i", voice,
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                "-shortest", "-movflags", "+faststart", final], check=True)
print("out:", final, round(os.path.getsize(final) / 1e6, 1), "MB")