#!/usr/bin/env python3
"""按视频编号规则给历史成片改名（只改名，不重渲、不动内容）。

规则：视频编号 = 系列编号 + '-' + 视频唯一 id
  S01 AlphaPi 单片机 / S02 二十四节气 / S03 四年级 Python /
  S04 英语跟读 / S05 数学思维 / S06 科学实验
  - 本地：out/<ep_id>/<ep_id>*.mp4 → <code>*.mp4（douyin/toutiao 子目录同样处理）
  - NAS：/Volumes/video/2026/<系列>/… 里的 .mp4 → <code>-原文件名.mp4
  - 同一主视频的派生版（-nosub / -douyin / -toutiao / 标题变体）共用主编号，只加后缀/原题名
  - 独立内容 id（如 dongzhi-dy）按自身 id 单独编号
  - 封面、剧本、音频等非 mp4 文件保持原名；历史视频目录名保持不变

用法：
  ~/miniconda3/envs/vibe12/bin/python tools/rename_with_codes.py            # 预演
  ~/miniconda3/envs/vibe12/bin/python tools/rename_with_codes.py --apply    # 执行
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from studio.pipelines import SERIES, video_code_for  # noqa: E402

NAS_ROOT = Path("/Volumes/video/2026")


def local_plan() -> list[tuple[Path, Path]]:
    plan: list[tuple[Path, Path]] = []
    out_root = ROOT / "out"
    for series in SERIES:
        for ep_id in series.get("order") or []:
            code = video_code_for(ep_id, series["id"])
            ep_dir = out_root / ep_id
            if not ep_dir.is_dir():
                continue
            for mp4 in sorted(ep_dir.rglob("*.mp4")):
                rel = mp4.relative_to(ep_dir)
                if mp4.name.startswith(code):
                    continue
                # 只改以 ep_id 开头的成片/变体；其他文件不碰
                if mp4.name == f"{ep_id}.mp4":
                    rest = ".mp4"
                elif mp4.name.startswith(f"{ep_id}-"):
                    rest = mp4.name[len(ep_id):]
                else:
                    continue
                dst = mp4.with_name(f"{code}{rest}")
                if dst.exists():
                    raise SystemExit(f"目标已存在，先人工确认：{dst}")
                plan.append((mp4, dst))
    return plan


def nas_matches(series: dict, ep_id: str) -> list[Path]:
    root = NAS_ROOT / (series.get("nas_dir") or "")
    if not root.is_dir():
        return []
    hint = (series.get("nas_match") or {}).get(ep_id, "")
    if not hint:
        return []
    files: list[Path] = []
    seen: set[Path] = set()
    for d in sorted(root.iterdir()):
        if d.is_dir() and hint in d.name:
            for f in sorted(d.glob("*.mp4")):
                if f not in seen:
                    seen.add(f)
                    files.append(f)
    if not files:
        for f in sorted(root.glob("*.mp4")):
            if hint in f.name and f not in seen:
                seen.add(f)
                files.append(f)
        for d in sorted(root.iterdir()):
            if d.is_dir() and hint not in d.name:
                for f in sorted(d.glob("*.mp4")):
                    if hint in f.name and f not in seen:
                        seen.add(f)
                        files.append(f)
    return files


def nas_plan() -> list[tuple[Path, Path]]:
    plan: list[tuple[Path, Path]] = []
    claimed: set[Path] = set()
    for series in SERIES:
        for ep_id in series.get("order") or []:
            s = series
            # 冬至目录同时放横版与抖音竖版：按文件名里的「抖音」分流到 dongzhi / dongzhi-dy
            if series["id"] == "solar" and ep_id in ("dongzhi", "dongzhi-dy"):
                pass
            code = video_code_for(ep_id, series["id"])
            for mp4 in nas_matches(series, ep_id):
                if mp4 in claimed:
                    continue
                if series["id"] == "solar" and "冬至的故事" in mp4.parent.name:
                    is_dy = "抖音" in mp4.name
                    if (ep_id == "dongzhi-dy") != is_dy:
                        continue
                claimed.add(mp4)
                if mp4.name.startswith(code + "-"):
                    continue
                dst = mp4.with_name(f"{code}-{mp4.name}")
                if dst.exists():
                    raise SystemExit(f"目标已存在，先人工确认：{dst}")
                plan.append((mp4, dst))
    return plan


def main() -> None:
    apply = "--apply" in sys.argv
    plans = [("本地 out/", local_plan())]
    if NAS_ROOT.is_dir():
        plans.append(("NAS /Volumes/video/2026", nas_plan()))
    else:
        print(f"! NAS 未挂载：{NAS_ROOT}，跳过 NAS")

    total = 0
    for label, items in plans:
        print(f"\n== {label}：{len(items)} 个文件 ==")
        for src, dst in items:
            total += 1
            print(f"  {src.relative_to(ROOT) if src.is_relative_to(ROOT) else src}  →  {dst.name}")
            if apply:
                src.rename(dst)
    print(f"\n{'已改名' if apply else '预演'} {total} 个文件；加 --apply 执行。")


if __name__ == "__main__":
    main()