#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""成片 MP4 封装 / 编码兼容性自检。

用法:
    python3 tools/check_video.py [mp4 目录或文件 ...]
    不传参数时检查 out/ 下全部 mp4。

检查标准（见 README「成片编码兼容规范」）:
  - moov 在 mdat 之前（faststart，内嵌/网页可边下边播）
  - 视频 h264 / yuv420p / 有限范围 tv（禁止 yuvj420p / pc 标签）
  - 音频 aac LC / 44100 Hz

退出码: 全部合规 0，任一项不达标 1。
"""
import glob
import json
import os
import struct
import subprocess
import sys


def top_boxes(path):
    """解析 MP4 顶层 box，返回 [(类型, 偏移), ...]。"""
    size = os.path.getsize(path)
    off = 0
    boxes = []
    with open(path, "rb") as fh:
        while off < size:
            fh.seek(off)
            h = fh.read(8)
            if len(h) < 8:
                break
            sz = struct.unpack(">I", h[:4])[0]
            typ = h[4:8].decode("latin1")
            if sz == 1:  # 64-bit largesize
                sz = struct.unpack(">Q", fh.read(8))[0]
            elif sz == 0:
                sz = size - off
            boxes.append((typ, off))
            off += sz
    return boxes


def ffprobe(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", path],
        capture_output=True, text=True,
    )
    return json.loads(r.stdout or "{}")


def probe(path):
    boxes = top_boxes(path)
    order = [b[0] for b in boxes]
    moov = next((b for b in boxes if b[0] == "moov"), None)
    mdat = next((b for b in boxes if b[0] == "mdat"), None)
    fast = bool(moov and mdat and moov[1] < mdat[1])

    info = ffprobe(path)
    v = next((s for s in info.get("streams", []) if s["codec_type"] == "video"), None)
    a = next((s for s in info.get("streams", []) if s["codec_type"] == "audio"), None)

    issues = []
    if not fast:
        issues.append("moov 在 mdat 之后（缺 -movflags +faststart）")
    if v:
        if v.get("codec_name") != "h264":
            issues.append(f"视频编码 {v.get('codec_name')} 非 h264")
        if v.get("pix_fmt") != "yuv420p":
            issues.append(f"像素格式 {v.get('pix_fmt')} 非 yuv420p")
        if v.get("color_range") == "pc":
            issues.append("color_range=pc（应为 tv 有限范围）")
    else:
        issues.append("无视频轨")
    if a:
        if a.get("codec_name") != "aac":
            issues.append(f"音频编码 {a.get('codec_name')} 非 aac")
        if str(a.get("sample_rate")) != "44100":
            issues.append(f"音频采样率 {a.get('sample_rate')} 非 44100 Hz")
    else:
        issues.append("无音频轨")

    print("----", os.path.basename(path))
    print("  box:", order, "| faststart:", fast)
    if v:
        print(f"  视频: {v.get('codec_name')} {v.get('profile')} "
              f"{v.get('pix_fmt')} range={v.get('color_range')} "
              f"{v.get('width')}x{v.get('height')}")
    if a:
        print(f"  音频: {a.get('codec_name')} {a.get('sample_rate')}Hz "
              f"{a.get('channels')}ch")
    if issues:
        print("  ✗ 不达标:", "; ".join(issues))
        return False
    print("  ✓ 合规")
    return True


def main():
    args = sys.argv[1:] or ["out"]
    files = []
    for x in args:
        if os.path.isdir(x):
            files += sorted(glob.glob(os.path.join(x, "**", "*.mp4"), recursive=True))
        elif os.path.isfile(x):
            files.append(x)
    ok = True
    for f in files:
        ok = probe(f) and ok
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
