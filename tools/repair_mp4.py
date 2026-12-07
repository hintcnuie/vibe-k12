#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按 README 规范批量重编码旧 MP4。

修复内容：moov 前置（faststart）+ yuv420p/tv 有限范围 + AAC 44100Hz。
先写到同目录临时文件，成功后替换原文件。

用法:
    python3 tools/repair_mp4.py [mp4 目录或文件 ...]
    不传参数时处理 out/ 下全部 mp4。
"""
import glob
import os
import subprocess
import sys
import tempfile

VIDEO = [
    "-c:v", "libx264", "-profile:v", "high", "-level", "4.0",
    "-pix_fmt", "yuv420p", "-color_range", "tv", "-crf", "19",
]
AUDIO = [
    "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "160k",
]
FLAGS = ["-movflags", "+faststart"]


def repair(src):
    directory = os.path.dirname(src)
    fd, tmp = tempfile.mkstemp(suffix=".mp4", dir=directory)
    os.close(fd)
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", src, *VIDEO, *AUDIO, *FLAGS, tmp],
            check=True,
        )
        os.replace(tmp, src)
        print("修复:", os.path.basename(src))
    except Exception:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def main():
    args = sys.argv[1:] or ["out"]
    files = []
    for x in args:
        if os.path.isdir(x):
            files += sorted(glob.glob(os.path.join(x, "**", "*.mp4"), recursive=True))
        elif os.path.isfile(x):
            files.append(x)
    for f in files:
        repair(f)


if __name__ == "__main__":
    main()
