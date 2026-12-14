#!/usr/bin/env python3
"""渲染抖音竖版 1080×1920：复用横版逐帧管线，换一个竖版播放页。

做法：把 templates/player-v.html（16:9 舞台按 0.5625 缩进卡片 + 大字幕）
连同 timeline.js/scenes.js 等拷到 out/alphapi/dy/，直接逐帧截图，
音频从横版母版 out/alphapi/alphapi-nosub.mp4 复用，编码成竖版成片。

用法：.venv/bin/python tools/build_douyin.py
产物：out/alphapi/douyin/alphapi-douyin.mp4
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.render import render_frames  # noqa: E402

OUT = ROOT / "out/alphapi"
DY = OUT / "dy"
SRC_AUDIO = OUT / "alphapi-nosub.mp4"   # 无字幕母版，只取音轨
FINAL = OUT / "douyin/alphapi-douyin.mp4"


def main(clip: float | None = None) -> None:
    tl = json.loads((OUT / "timeline.json").read_text())
    total = float(tl["total"])
    DY.mkdir(parents=True, exist_ok=True)
    for f in ("player-v.html", "style.css", "scenes.js", "icons.js"):
        shutil.copy2(ROOT / "templates" / f, DY / f)
    shutil.copy2(OUT / "timeline.js", DY / "timeline.js")
    if not (DY / "assets").exists():
        (DY / "assets").symlink_to(OUT / "assets")

    frames = DY / "frames"
    n = render_frames(str(DY / "player-v.html"), str(frames), total, 30, 1080, 1920,
                      clip=clip, fmt="jpg", quality=92, log=print)
    FINAL.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-framerate", "30", "-i", str(frames / "f_%05d.jpg"),
           "-i", str(SRC_AUDIO),
           "-vf", "scale=out_range=tv:in_range=full",
           "-c:v", "libx264", "-preset", "medium", "-crf", "19",
           "-profile:v", "high", "-level", "4.0",
           "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709",
           "-c:a", "aac", "-b:a", "128k", "-ar", "44100",
           "-shortest", "-movflags", "+faststart", str(FINAL)]
    subprocess.run(cmd, check=True)
    size = FINAL.stat().st_size / 1e6
    print(f"抖音版：{FINAL}  {total:.1f}s  {size:.1f}MB  帧数 {n}")
    shutil.rmtree(frames, ignore_errors=True)


if __name__ == "__main__":
    clip = float(sys.argv[1]) if len(sys.argv) > 1 else None
    main(clip)
