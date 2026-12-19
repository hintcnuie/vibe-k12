#!/usr/bin/env python3
"""从 out/<id>/timeline.json 生成 B 站简介里的章节时间戳。

用法：~/miniconda3/envs/vibe12/bin/python tools/make_chapters.py alphapi2 "标题0|标题1|..."
标题按场景顺序用 | 分隔；只给开场场景时（比如 statement 承上），标题写 "-" 表示跳过。
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def mmss(sec):
    m, s = divmod(int(round(sec)), 60)
    return f"{m:02d}:{s:02d}"

if __name__ == "__main__":
    pid = sys.argv[1]
    titles = [t.strip() for t in sys.argv[2].split("|")]
    tl = json.loads((ROOT / "out" / pid / "timeline.json").read_text())
    scenes = tl["scenes"]
    assert len(titles) == len(scenes), f"标题 {len(titles)} 条 != 场景 {len(scenes)} 个"
    out = []
    for sc, t in zip(scenes, titles):
        if t == "-":
            continue
        out.append(f"{mmss(sc['start'])} {t}")
    print("\n".join(out))
