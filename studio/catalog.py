"""扫描 vibe-k12 仓库，生成「管线总览 + 分系列制作历史」数据。

所有数据都从仓库里的真实文件推导：
  - content/<id>.json（剧本元信息、屏数、台词、音色）
  - out/<id>/（成片、时间轴、混音、联系表、音轨片段）
  - covers/<id>/（封面成品）
  - docs/（发布清单、BV 号、审核记录）
  - english/*/dialogue.json + pages + build + out（English 跟读线）
  - NAS /Volumes/video/2026/…（已归档文件，可选）
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import quote

from . import animations, config
from .pipelines import PIPELINES, SERIES, pipeline_for_series, series_meta, video_code_for

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"}
VIDEO_EXT = {".mp4", ".mov", ".m4v"}
NAS_YEAR_ROOT = config.NAS_ROOT

COVER_LABELS = {
    "cover-bili-16x9.png": "B站 16:9",
    "preview-4x3.png": "4:3 裁切预览",
    "cover-bili-4x3.png": "B站 4:3",
    "cover-douyin-9x16.png": "抖音 9:16",
    "cover-douyin-3x4.png": "抖音 3:4",
    "toutiao-16x9.png": "头条 16:9",
    "cover-dial.png": "B站圆盘 16:9",
    "preview-4x3-dial.png": "4:3 预览（圆盘）",
    "cover-plum.png": "梅花版 16:9",
    "preview-4x3-plum.png": "4:3 预览（梅花）",
    "cover-3x4.png": "3:4 封面",
    "cover-alphapi.png": "16:9 主封面",
    "cover-douyin.png": "抖音封面",
}
COVER_ORDER = list(COVER_LABELS.keys())

# 期 id -> 额外关联的文档（有些文档名不是以 id 开头）
EXTRA_DOCS = {
    "dongzhi": ["dongzhi-douyin-publish.md"],
    "dongzhi-dy": ["dongzhi-douyin-publish.md"],
    "jieqi": ["solar-terms-dial-audit.md"],
    "lidong": ["solar-terms-dial-audit.md"],
    "daxue": ["solar-terms-dial-audit.md"],
    "dong": ["solar-terms-dial-audit.md"],
    "xue": ["solar-terms-dial-audit.md"],
}

_MP4_CACHE: dict[tuple, dict] = {}
_DURATION_CACHE: dict[tuple, float | None] = {}


# ---------------- 基础工具 ----------------
def _rel(p: Path) -> str:
    try:
        return p.resolve().relative_to(config.REPO_ROOT).as_posix()
    except Exception:
        return str(p)


def _media_url(p: Path) -> str | None:
    if not p.is_file():
        return None
    try:
        rel = p.resolve().relative_to(config.REPO_ROOT).as_posix()
    except Exception:
        return None
    return "/media/" + quote(rel, safe="/")


def _utc(path: Path) -> str | None:
    """从 mtime 取一个本地日期时间字符串。"""
    if not path.exists():
        return None
    try:
        ts = path.stat().st_mtime
        return datetime.fromtimestamp(ts).strftime("%Y-%m-%d")
    except OSError:
        return None


def _size_mb(path: Path) -> float:
    try:
        if path.is_file():
            return round(path.stat().st_size / 1024 / 1024, 2)
        if path.is_dir():
            return round(sum(f.stat().st_size for f in path.rglob("*") if f.is_file()) / 1024 / 1024, 2)
    except OSError:
        pass
    return 0.0


def _tool(name: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    for d in config.EXTRA_BIN:
        p = Path(d) / name
        if p.exists():
            return str(p)
    return name


def _episode_code(ep_id: str, series_cfg: dict) -> str:
    return video_code_for(ep_id, series_cfg.get("id"))


def _episode_video_paths(out_dir: Path, ep_id: str, code: str) -> tuple[Path, Path, Path]:
    """优先使用带视频编号的文件名，兼容未改名的旧文件。"""
    def pick(*names: str) -> Path:
        for n in names:
            cand = out_dir / n
            if cand.is_file():
                return cand
        return out_dir / names[0]

    video_path = pick(f"{code}.mp4", f"{ep_id}.mp4")
    nosub_path = pick(f"{code}-nosub.mp4", f"{ep_id}-nosub.mp4")
    douyin_path = pick(f"douyin/{code}-douyin.mp4", f"douyin/{ep_id}-douyin.mp4")
    return video_path, nosub_path, douyin_path


def _file_entry(path: Path, label: str | None = None) -> dict:
    exists = path.is_file()
    return {
        "label": label or path.name,
        "name": path.name,
        "path": _rel(path),
        "exists": exists,
        "size_mb": _size_mb(path) if exists else 0.0,
        "mtime": _utc(path),
        "url": _media_url(path) if exists else None,
    }


def _fmt_file(entry: dict | None, fallback: str = "未生成") -> str:
    if not entry:
        return fallback
    if not entry.get("exists"):
        return f"{entry.get('path') or entry.get('name')}（未找到）"
    bits = [entry["path"]]
    if entry.get("size_mb"):
        bits.append(f"{entry['size_mb']:.2f} MB")
    return " · ".join(bits)


def _count_files(path: Path, pattern: str = "*") -> int:
    if not path.is_dir():
        return 0
    return sum(1 for p in path.glob(pattern) if p.is_file() and p.name != ".DS_Store")


# ---------------- MP4 探查 ----------------
def _top_boxes(path: Path) -> list[tuple[str, int]]:
    size = path.stat().st_size
    off = 0
    boxes: list[tuple[str, int]] = []
    with path.open("rb") as fh:
        while off < size:
            fh.seek(off)
            h = fh.read(8)
            if len(h) < 8:
                break
            sz = int.from_bytes(h[:4], "big")
            typ = h[4:8].decode("latin1")
            if sz == 1:
                sz = int.from_bytes(fh.read(8), "big")
            elif sz == 0:
                sz = size - off
            boxes.append((typ, off))
            if sz <= 0:
                break
            off += sz
    return boxes


def inspect_mp4(path: Path) -> dict:
    """检查封装与轨道参数（带 mtime/size 缓存）。"""
    try:
        st = path.stat()
    except OSError as e:
        return {"exists": False, "error": str(e)}
    key = (str(path), st.st_size, int(st.st_mtime))
    if key in _MP4_CACHE:
        return _MP4_CACHE[key]

    data: dict[str, Any] = {
        "exists": True,
        "faststart": False,
        "video_codec": None,
        "profile": None,
        "pix_fmt": None,
        "color_range": None,
        "width": None,
        "height": None,
        "fps": None,
        "audio_codec": None,
        "sample_rate": None,
        "channels": None,
        "duration": None,
        "issues": [],
        "ok_main": False,
        "ok_english": False,
    }
    try:
        boxes = _top_boxes(path)
        moov = next((o for t, o in boxes if t == "moov"), None)
        mdat = next((o for t, o in boxes if t == "mdat"), None)
        data["faststart"] = bool(moov is not None and mdat is not None and moov < mdat)

        proc = subprocess.run(
            [
                _tool("ffprobe"), "-v", "error", "-print_format", "json",
                "-show_streams", "-show_format", str(path),
            ],
            capture_output=True, text=True, timeout=6,
        )
        info = json.loads(proc.stdout or "{}")
        streams = info.get("streams") or []
        v = next((s for s in streams if s.get("codec_type") == "video"), None)
        a = next((s for s in streams if s.get("codec_type") == "audio"), None)
        fmt = info.get("format") or {}

        if fmt.get("duration"):
            try:
                data["duration"] = round(float(fmt["duration"]), 1)
            except (TypeError, ValueError):
                pass
        if v:
            data.update(
                video_codec=v.get("codec_name"),
                profile=v.get("profile"),
                pix_fmt=v.get("pix_fmt"),
                color_range=v.get("color_range"),
                width=v.get("width"),
                height=v.get("height"),
            )
            rate = v.get("r_frame_rate") or ""
            if "/" in rate:
                try:
                    n, d = rate.split("/", 1)
                    data["fps"] = round(float(n) / float(d), 2) if float(d) else None
                except (ValueError, ZeroDivisionError):
                    pass
        if a:
            data.update(
                audio_codec=a.get("codec_name"),
                sample_rate=str(a.get("sample_rate")) if a.get("sample_rate") else None,
                channels=a.get("channels"),
            )

        issues: list[str] = []
        if not data["faststart"]:
            issues.append("moov 在 mdat 之后（缺 -movflags +faststart）")
        if not v:
            issues.append("无视频轨")
        else:
            if data["video_codec"] != "h264":
                issues.append(f"视频编码 {data['video_codec']} 非 h264")
            if data["pix_fmt"] != "yuv420p":
                issues.append(f"像素格式 {data['pix_fmt']} 非 yuv420p")
            if data["color_range"] == "pc":
                issues.append("color_range=pc（应为 tv）")
        if not a:
            issues.append("无音频轨")
        else:
            if data["audio_codec"] != "aac":
                issues.append(f"音频编码 {data['audio_codec']} 非 aac")
            if data["sample_rate"] not in ("44100", "48000"):
                issues.append(f"音频采样率 {data['sample_rate']} 非 44.1/48k")
        data["issues"] = issues
        data["ok_main"] = not issues and data["sample_rate"] == "44100"
        data["ok_english"] = not issues and data["sample_rate"] == "48000"
    except Exception as e:  # noqa: BLE001
        data["error"] = f"{type(e).__name__}: {e}"
    _MP4_CACHE[key] = data
    return data


def probe_duration(path: Path, timeout: float = 3.0) -> float | None:
    try:
        st = path.stat()
    except OSError:
        return None
    key = (str(path), st.st_size, int(st.st_mtime))
    if key in _DURATION_CACHE:
        return _DURATION_CACHE[key]
    try:
        proc = subprocess.run(
            [
                _tool("ffprobe"), "-v", "error", "-show_entries", "format=duration",
                "-of", "csv=p=0", str(path),
            ],
            capture_output=True, text=True, timeout=timeout,
        )
        val = round(float(proc.stdout.strip()), 1) if proc.stdout.strip() else None
    except Exception:  # noqa: BLE001
        val = None
    _DURATION_CACHE[key] = val
    return val


def _timeline_total(out_dir: Path) -> float | None:
    p = out_dir / "timeline.json"
    if not p.is_file():
        return None
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        total = data.get("total")
        return round(float(total), 1) if total is not None else None
    except Exception:  # noqa: BLE001
        return None


# ---------------- 封面 / 文档 / NAS ----------------
def find_covers(ep_id: str, base_id: str | None = None) -> list[dict]:
    dirs: list[Path] = []
    if base_id and base_id != ep_id:
        dirs.append(config.REPO_ROOT / "covers" / base_id)
    dirs.append(config.REPO_ROOT / "covers" / ep_id)
    # 去重
    seen_dirs: set[Path] = set()
    files: list[Path] = []
    seen: set[Path] = set()
    for d in dirs:
        if d in seen_dirs or not d.is_dir():
            continue
        seen_dirs.add(d)
        for f in d.iterdir():
            if not f.is_file() or f.suffix.lower() not in IMAGE_EXT or f.name.startswith("."):
                continue
            if f.name not in COVER_LABELS:
                continue
            if f not in seen:
                seen.add(f)
                files.append(f)

    def order_key(p: Path) -> tuple[int, str]:
        name = p.name
        if ep_id.endswith("-dy") and "douyin" in name:
            return (-1, name)
        return (COVER_ORDER.index(name) if name in COVER_ORDER else 999, name)

    out = []
    for f in sorted(files, key=order_key):
        e = _file_entry(f, COVER_LABELS.get(f.name, f.stem))
        e["kind"] = "cover"
        out.append(e)
    return out


def _thumbnail(covers: list[dict], prefer_douyin: bool, out_dir: Path, fallback: Path | None = None) -> str | None:
    # 抖音竖版优先选 9:16 封面；其余优先 B 站 16:9，再用联系表 / 3:4 兜底
    by_name = {c["name"]: c for c in covers}
    if prefer_douyin:
        for n in ("cover-douyin-9x16.png", "cover-douyin-3x4.png"):
            if n in by_name and by_name[n].get("url"):
                return by_name[n]["url"]
    for n in (
        "cover-bili-16x9.png", "cover-dial.png", "cover-3x4.png", "cover-alphapi.png",
        "cover-douyin-9x16.png", "preview-4x3.png",
    ):
        if n in by_name and by_name[n].get("url"):
            return by_name[n]["url"]
    sheet = out_dir / "sheet.jpg"
    if sheet.is_file():
        return _media_url(sheet)
    if covers and covers[0].get("url"):
        return covers[0]["url"]
    if fallback and fallback.is_file():
        return _media_url(fallback)
    return None


def find_docs(ep_id: str) -> list[dict]:
    docs_dir = config.REPO_ROOT / "docs"
    if not docs_dir.is_dir():
        return []
    candidates: list[Path] = []
    for p in sorted(docs_dir.glob("*.md")):
        if p.name.startswith(ep_id + "-") or p.name.startswith(ep_id + ".") or p.stem == ep_id:
            if p not in candidates:
                candidates.append(p)
    for name in EXTRA_DOCS.get(ep_id, []):
        p = docs_dir / name
        if p.exists() and p not in candidates:
            candidates.append(p)

    out = []
    bv_re = re.compile(r"BV[0-9A-Za-z]{10}")
    date_re = re.compile(r"(20\d{2}-\d{2}-\d{2})")
    for p in candidates:
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        title = p.stem
        for line in text.splitlines():
            if line.startswith("# "):
                title = line[2:].strip()
                break
        is_publish = ("publish" in p.name.lower()) or ("投稿清单" in text[:300]) or ("发布清单" in text[:300])
        bvs = sorted(set(bv_re.findall(text))) if (is_publish or p.stem.startswith(ep_id)) else []
        m = date_re.search(text)
        out.append({
            **_file_entry(p, title),
            "title": title,
            "kind": "publish" if is_publish else "doc",
            "bv": bvs,
            "date": m.group(1) if m else None,
        })
    # 发布清单优先
    out.sort(key=lambda d: (0 if d["kind"] == "publish" else 1, d["name"]))
    return out


def find_nas_archive(ep_id: str, series_cfg: dict) -> dict:
    nas_dir = series_cfg.get("nas_dir") or ""
    if not nas_dir:
        return {"mounted": False, "dir": None, "files": [], "videos": [], "covers": []}
    year_root = NAS_YEAR_ROOT
    root = year_root / nas_dir
    if not year_root.exists() or not root.exists():
        return {"mounted": False, "dir": None, "files": [], "videos": [], "covers": []}

    hint = (series_cfg.get("nas_match") or {}).get(ep_id, "")
    matches: list[Path] = []
    if hint:
        # 先把「目录名包含 hint」的期目录整个纳进来
        for d in sorted(root.iterdir()):
            if d.is_dir() and hint in d.name:
                try:
                    matches.extend(sorted(f for f in d.iterdir() if f.is_file() and not f.name.startswith(".")))
                except OSError:
                    pass
        if not matches:
            # 否则在根目录 / 二级目录按文件名匹配
            try:
                for f in root.glob("*"):
                    if f.is_file() and hint in f.name:
                        matches.append(f)
                    elif f.is_dir():
                        for ff in f.glob("*"):
                            if ff.is_file() and hint in ff.name:
                                matches.append(ff)
            except OSError:
                pass

    files = []
    seen = set()
    for f in matches:
        key = str(f)
        if key in seen:
            continue
        seen.add(key)
        files.append({
            "name": f.name,
            "path": str(f),
            "dir": str(f.parent),
            "kind": "video" if f.suffix.lower() in VIDEO_EXT else ("cover" if f.suffix.lower() in IMAGE_EXT else "other"),
            "size_mb": _size_mb(f),
        })
    videos = [f for f in files if f["kind"] == "video"]
    covers = [f for f in files if f["kind"] == "cover"]
    return {
        "mounted": True,
        "dir": str(files[0]["dir"]) if files else None,
        "files": files,
        "videos": videos,
        "covers": covers,
    }


# ---------------- 剧集构建 ----------------
def _parse_voice_profiles(cfg: dict) -> tuple[list[dict], str]:
    profiles: list[dict] = []
    v = cfg.get("voice")
    if isinstance(v, dict) and v:
        profiles.append({"role": "主讲", **v})
    voices = cfg.get("voices")
    if isinstance(voices, dict):
        for role, vc in voices.items():
            if isinstance(vc, dict):
                profiles.append({"role": role, **vc})
            elif isinstance(vc, str):
                profiles.append({"role": role, "name": vc})

    names: list[str] = []
    engines: list[str] = []
    for p in profiles:
        if p.get("engine") and p["engine"] not in engines:
            engines.append(str(p["engine"]))
        n = p.get("name")
        if n and n not in names:
            names.append(str(n))
    if not profiles:
        summary = "未配置音色"
    else:
        eng = " / ".join(engines) or "默认"
        summary = f"{eng} · " + " + ".join(names) if names else eng
    return profiles, summary


def _max_date(paths: list[Path]) -> str | None:
    best: tuple[float, str] | None = None
    for p in paths:
        try:
            if p.exists():
                ts = p.stat().st_mtime
                if best is None or ts > best[0]:
                    best = (ts, datetime.fromtimestamp(ts).strftime("%Y-%m-%d"))
        except OSError:
            pass
    return best[1] if best else None


def _main_episode(script_path: Path, series_cfg: dict, ordinal_label: str | None) -> dict:
    cfg = json.loads(script_path.read_text(encoding="utf-8"))
    meta = cfg.get("meta") or {}
    ep_id = str(meta.get("id") or script_path.stem)
    base_id = meta.get("base_id")
    width = int(meta.get("width") or 1920)
    height = int(meta.get("height") or 1080)
    fps = int(meta.get("fps") or 30)
    theme = meta.get("theme") or "kids"

    scenes = cfg.get("scenes") or []
    templates: list[str] = []
    chars = 0
    utterance_count = 0
    say_count = 0
    for sc in scenes:
        t = sc.get("template")
        if t and t not in templates:
            templates.append(t)
        lines = sc.get("lines") or []
        if lines:
            for ln in lines:
                text = (ln.get("text") or "").strip()
                chars += len(text)
                if text:
                    utterance_count += 1
                    if (ln.get("say") or "").strip():
                        say_count += 1
        else:
            narr = (sc.get("narration") or "").strip()
            chars += len(narr)
            if narr:
                utterance_count += 1
                if (sc.get("say") or "").strip():
                    say_count += 1

    profiles, voice_summary = _parse_voice_profiles(cfg)

    code = _episode_code(ep_id, series_cfg)
    out_dir = config.REPO_ROOT / "out" / ep_id
    video_path, nosub_path, douyin_path = _episode_video_paths(out_dir, ep_id, code)
    timeline_path = out_dir / "timeline.json"
    timeline_js = out_dir / "timeline.js"
    mix_path = out_dir / "mix.wav"
    sheet_path = out_dir / "sheet.jpg"
    player_path = out_dir / "player.html"
    audio_dir = out_dir / "audio"
    frames_dir = out_dir / "frames"

    covers = find_covers(ep_id, base_id)
    docs = find_docs(ep_id)
    nas = find_nas_archive(ep_id, series_cfg)

    video_meta = _file_entry(video_path)
    # 如果本机成片不在，但 alphapi 有 nosub 母版，也反映出来
    alt_video = None
    if not video_path.is_file() and nosub_path.is_file():
        alt_video = _file_entry(nosub_path, "无字幕母版")
    douyin_meta = _file_entry(douyin_path)

    inspect_video = inspect_mp4(video_path) if video_path.is_file() else None
    inspect_douyin = inspect_mp4(douyin_path) if douyin_path.is_file() else None

    duration = _timeline_total(out_dir)
    if duration is None and inspect_video and inspect_video.get("duration"):
        duration = inspect_video["duration"]
    if duration is None and douyin_path.is_file() and inspect_douyin:
        duration = inspect_douyin.get("duration")
    if duration is None and nas["videos"]:
        duration = probe_duration(Path(nas["videos"][0]["path"]))

    nas_has_video = bool(nas.get("videos"))
    local_video_ok = video_path.is_file()
    if local_video_ok or nas_has_video:
        status = "complete"
        status_text = "已出片"
    else:
        status = "draft"
        status_text = "仅剧本"

    asset_dir = config.REPO_ROOT / "assets" / (base_id or ep_id)
    asset_count = _count_files(asset_dir, "**/*") if asset_dir.is_dir() else 0
    out_asset_dir = out_dir / "assets"
    out_asset_count = _count_files(out_asset_dir, "**/*") if out_asset_dir.is_dir() else 0

    bvs: list[str] = []
    for d in docs:
        for bv in d.get("bv") or []:
            if bv not in bvs:
                bvs.append(bv)

    tags: list[str] = []
    if status == "draft":
        tags.append("待出片")
    else:
        tags.append("已出片")
    if covers:
        tags.append("有封面")
    if douyin_meta["exists"]:
        tags.append("抖音竖版")
    if nas_has_video:
        tags.append("NAS")
    if bvs:
        tags.append(bvs[0])

    thumb = _thumbnail(covers, ep_id.endswith("-dy"), out_dir)
    latest = _max_date([script_path, video_path, timeline_path, mix_path, sheet_path, douyin_path] + [config.REPO_ROOT / c["path"] for c in covers])

    return {
        "id": ep_id,
        "code": code,
        "series_id": series_cfg["id"],
        "series_name": series_cfg["name"],
        "series_short": series_cfg.get("short", series_cfg["name"]),
        "series_color": series_cfg.get("color", "#2b6ef0"),
        "pipeline_id": pipeline_for_series(series_cfg["id"]),
        "ordinal_label": ordinal_label or "",
        "kind": "main",
        "title": meta.get("title") or ep_id,
        "subtitle": f"{ep_id} · {theme} · {width}×{height}",
        "width": width,
        "height": height,
        "fps": fps,
        "theme": theme,
        "base_id": base_id,
        "duration": duration,
        "scenes": len(scenes),
        "utterance_count": utterance_count,
        "chars": chars,
        "say_count": say_count,
        "templates": templates,
        "voice_profiles": profiles,
        "voice_summary": voice_summary,
        "status": status,
        "status_text": status_text,
        "updated_at": latest,
        "tags": tags,
        "bv": bvs,
        "thumb_url": thumb,
        "cover_url": thumb,
        "cover_count": len(covers),
        "doc_count": len(docs),
        "video_exists": local_video_ok,
        "douyin_exists": douyin_meta["exists"],
        "nas_archived": nas_has_video,
        # 明细字段
        "script_path": _rel(script_path),
        "script_file": _file_entry(script_path, "剧本 JSON"),
        "meta_info": {
            "lead_in": meta.get("lead_in", 0.8),
            "tail": meta.get("tail", 2.2),
            "bgm_gain": meta.get("bgm_gain", 0.085),
            "bgm_seed": meta.get("bgm_seed", 11),
            "voice_gain_db": meta.get("voice_gain_db", 3.0),
            "peak_target": meta.get("peak_target", 0.89),
            "subtitles": meta.get("subtitles", True),
        },
        "files": {
            "script": _file_entry(script_path, "剧本 JSON"),
            "video": video_meta,
            "alt_video": alt_video,
            "douyin": douyin_meta,
            "timeline": _file_entry(timeline_path, "时间轴 JSON"),
            "timeline_js": _file_entry(timeline_js, "时间轴 JS"),
            "mix": _file_entry(mix_path, "混音母带"),
            "sheet": _file_entry(sheet_path, "联系表"),
            "player": _file_entry(player_path, "播放页"),
            "audio_dir": {
                "label": "配音分段目录",
                "path": _rel(audio_dir),
                "exists": audio_dir.is_dir(),
                "size_mb": _size_mb(audio_dir) if audio_dir.is_dir() else 0.0,
                "mtime": _utc(audio_dir),
                "url": None,
                "count": _count_files(audio_dir, "*.wav"),
            },
            "frames_dir": {
                "label": "渲染帧目录",
                "path": _rel(frames_dir),
                "exists": frames_dir.is_dir(),
                "size_mb": _size_mb(frames_dir) if frames_dir.is_dir() else 0.0,
                "mtime": _utc(frames_dir),
                "url": None,
                "count": _count_files(frames_dir, "f_*"),
            },
            "asset_dir": {
                "label": "专属素材",
                "path": _rel(asset_dir),
                "exists": asset_dir.is_dir(),
                "size_mb": _size_mb(asset_dir) if asset_dir.is_dir() else 0.0,
                "mtime": _utc(asset_dir),
                "url": None,
                "count": asset_count,
            },
            "out_asset_dir": {
                "label": "输出素材副本",
                "path": _rel(out_asset_dir),
                "exists": out_asset_dir.is_dir(),
                "size_mb": _size_mb(out_asset_dir) if out_asset_dir.is_dir() else 0.0,
                "mtime": _utc(out_asset_dir),
                "url": None,
                "count": out_asset_count,
            },
        },
        "inspect_video": inspect_video,
        "inspect_douyin": inspect_douyin,
        "covers": covers,
        "docs": docs,
        "nas": nas,
        "animation": animations.build_episode_animation(
            ep_id, code, str(meta.get("title") or ep_id), series_cfg["id"], "main", cfg),
    }


def _english_episode(unit_dir: Path, series_cfg: dict, ordinal_label: str | None) -> dict:
    ep_id = unit_dir.name
    dlg_path = unit_dir / "dialogue.json"
    data = json.loads(dlg_path.read_text(encoding="utf-8"))
    lines = data.get("lines") or []
    voices = data.get("voices") or {}
    title = data.get("title") or ep_id
    code = _episode_code(ep_id, series_cfg)
    out_dir = unit_dir / "out"
    video_path, _, _ = _episode_video_paths(out_dir, ep_id, code)
    build_dir = unit_dir / "build"
    audio_dir = build_dir / "audio"
    audio_json = build_dir / "audio.json"
    master_dir = build_dir / "master"
    ovl_dir = build_dir / "ovl"
    seg_dir = build_dir / "seg_book"
    pages_dir = unit_dir / "pages"
    page_files = sorted(p for p in pages_dir.glob("*.*") if p.suffix.lower() in IMAGE_EXT) if pages_dir.is_dir() else []

    chars = sum(len(str(ln.get("en") or "")) + len(str(ln.get("zh") or "")) for ln in lines)
    unique_voices = []
    for v in voices.values():
        if v not in unique_voices:
            unique_voices.append(v)
    voice_summary = "index · " + " + ".join(unique_voices) if unique_voices else "未配置音色"

    video_meta = _file_entry(video_path)
    inspect_video = inspect_mp4(video_path) if video_path.is_file() else None
    duration = None
    if inspect_video and inspect_video.get("duration"):
        duration = inspect_video["duration"]
    if duration is None:
        # README 里记录「294 秒跟读视频」
        for cand in (unit_dir / "README.md", unit_dir / "对话稿.md"):
            if cand.is_file():
                try:
                    txt = cand.read_text(encoding="utf-8", errors="replace")
                    m = re.search(r"(\d+(?:\.\d+)?)\s*秒", txt)
                    if m:
                        duration = round(float(m.group(1)), 1)
                        break
                except OSError:
                    pass

    nas = find_nas_archive(ep_id, series_cfg)
    docs = []
    doc_specs = [
        (unit_dir / "README.md", "本期制作记录"),
        (unit_dir / "对话稿.md", "对话稿"),
        (config.REPO_ROOT / "english" / "README.md", "English 系列说明"),
    ]
    for p, label in doc_specs:
        if p.is_file():
            e = _file_entry(p, label)
            e["title"] = label
            e["kind"] = "doc"
            e["bv"] = []
            e["date"] = None
            docs.append(e)

    video_exists = video_path.is_file()
    status = "complete" if video_exists else "recorded"
    status_text = "已出片" if video_exists else "文档已记录"
    thumb = None
    for cand in (pages_dir / "IMG_8083.jpg",):
        if cand.is_file():
            thumb = _media_url(cand)
            break
    latest = _max_date([dlg_path, video_path, unit_dir / "README.md"] + page_files)
    tags = ["英语跟读", "已出片" if status == "complete" else "成片不在本机"]
    if nas.get("videos"):
        tags.append("NAS")

    return {
        "id": ep_id,
        "code": code,
        "series_id": series_cfg["id"],
        "series_name": series_cfg["name"],
        "series_short": series_cfg.get("short", series_cfg["name"]),
        "series_color": series_cfg.get("color", "#e67e22"),
        "pipeline_id": "english",
        "ordinal_label": ordinal_label or "",
        "kind": "english",
        "title": title,
        "subtitle": f"{ep_id} · 课本原图 · 1080P",
        "width": 1920,
        "height": 1080,
        "fps": 30,
        "theme": "课本原图",
        "base_id": None,
        "duration": duration,
        "scenes": len(lines),
        "utterance_count": len(lines),
        "chars": chars,
        "say_count": 0,
        "templates": ["zoompan", "subtitle-overlay"],
        "voice_profiles": [{"role": role, "engine": "index", "name": v} for role, v in voices.items()],
        "voice_summary": voice_summary,
        "status": status,
        "status_text": status_text,
        "updated_at": latest,
        "tags": tags,
        "bv": [],
        "thumb_url": thumb,
        "cover_url": thumb,
        "cover_count": 0,
        "doc_count": len(docs),
        "video_exists": video_exists,
        "douyin_exists": False,
        "nas_archived": bool(nas.get("videos")),
        "script_path": _rel(dlg_path),
        "script_file": _file_entry(dlg_path, "对话稿"),
        "meta_info": {
            "speed": 0.90,
            "settle": 0.55,
            "gap_in": 1.0,
            "gap_city": 1.35,
            "gap_sec": 1.8,
            "pause_q": 0.5,
        },
        "files": {
            "script": _file_entry(dlg_path, "对话稿"),
            "video": video_meta,
            "pages_dir": {
                "label": "课本页底片",
                "path": _rel(pages_dir),
                "exists": pages_dir.is_dir(),
                "size_mb": _size_mb(pages_dir) if pages_dir.is_dir() else 0.0,
                "mtime": _utc(pages_dir),
                "url": None,
                "count": len(page_files),
            },
            "audio_dir": {
                "label": "逐句配音目录",
                "path": _rel(audio_dir),
                "exists": audio_dir.is_dir(),
                "size_mb": _size_mb(audio_dir) if audio_dir.is_dir() else 0.0,
                "mtime": _utc(audio_dir),
                "url": None,
                "count": _count_files(audio_dir, "*.wav"),
            },
            "master_dir": {
                "label": "4K 母版目录",
                "path": _rel(master_dir),
                "exists": master_dir.is_dir(),
                "size_mb": _size_mb(master_dir) if master_dir.is_dir() else 0.0,
                "mtime": _utc(master_dir),
                "url": None,
                "count": _count_files(master_dir, "*.png"),
            },
            "ovl_dir": {
                "label": "字幕 PNG 目录",
                "path": _rel(ovl_dir),
                "exists": ovl_dir.is_dir(),
                "size_mb": _size_mb(ovl_dir) if ovl_dir.is_dir() else 0.0,
                "mtime": _utc(ovl_dir),
                "url": None,
                "count": _count_files(ovl_dir, "*.png"),
            },
            "seg_dir": {
                "label": "分段视频目录",
                "path": _rel(seg_dir),
                "exists": seg_dir.is_dir(),
                "size_mb": _size_mb(seg_dir) if seg_dir.is_dir() else 0.0,
                "mtime": _utc(seg_dir),
                "url": None,
                "count": _count_files(seg_dir, "*.mp4"),
            },
            "audio_json": _file_entry(audio_json, "配音清单 JSON"),
        },
        "inspect_video": inspect_video,
        "inspect_douyin": None,
        "covers": [],
        "docs": docs,
        "nas": nas,
        "animation": animations.build_episode_animation(
            ep_id, code, str(title), series_cfg["id"], "english", None),
    }


def scan_episodes() -> list[dict]:
    """扫描 content/*.json + english/*/dialogue.json，按系列配置排序。"""
    episodes: list[dict] = []
    assigned: set[str] = set()

    # 先按系列配置的顺序构建
    for series_cfg in SERIES:
        labels = series_cfg.get("ordinal_labels") or []
        for idx, ep_id in enumerate(series_cfg.get("order") or []):
            label = labels[idx] if idx < len(labels) else f"第 {idx + 1} 期"
            if series_cfg.get("pipeline") == "english":
                unit = config.REPO_ROOT / "english" / ep_id
                if (unit / "dialogue.json").is_file():
                    episodes.append(_english_episode(unit, series_cfg, label))
                    assigned.add(ep_id)
            else:
                script = config.REPO_ROOT / "content" / f"{ep_id}.json"
                if script.is_file():
                    try:
                        episodes.append(_main_episode(script, series_cfg, label))
                        assigned.add(ep_id)
                    except Exception as e:  # noqa: BLE001
                        episodes.append({
                            "id": ep_id, "code": _episode_code(ep_id, series_cfg),
                            "series_id": series_cfg["id"], "series_name": series_cfg["name"],
                            "series_short": series_cfg.get("short", ""), "series_color": series_cfg.get("color", "#64748b"),
                            "pipeline_id": "main", "ordinal_label": label, "kind": "main",
                            "title": f"{ep_id}（读取失败）", "subtitle": str(e), "width": 0, "height": 0, "fps": 30,
                            "theme": "", "base_id": None, "duration": None, "scenes": 0, "utterance_count": 0,
                            "chars": 0, "say_count": 0, "templates": [], "voice_profiles": [], "voice_summary": "—",
                            "status": "draft", "status_text": "读取失败", "updated_at": None, "tags": ["错误"],
                            "bv": [], "thumb_url": None, "cover_url": None, "cover_count": 0, "doc_count": 0,
                            "video_exists": False, "douyin_exists": False, "nas_archived": False,
                            "script_path": _rel(script), "script_file": _file_entry(script, "剧本 JSON"),
                            "meta_info": {}, "files": {}, "inspect_video": None, "inspect_douyin": None,
                            "covers": [], "docs": [], "nas": {"mounted": False, "files": [], "videos": [], "covers": []},
                            "animation": None,
                        })
                        assigned.add(ep_id)

    # 归入「未分组」：仓库里新建了 content/*.json 但还没登记系列
    other = series_meta("other")
    for script in sorted((config.REPO_ROOT / "content").glob("*.json")):
        if script.stem in assigned:
            continue
        try:
            ep = _main_episode(script, other, "")
            episodes.append(ep)
            assigned.add(ep["id"])
        except Exception:  # noqa: BLE001
            continue

    # english 下新增但未登记的单元
    english_dir = config.REPO_ROOT / "english"
    if english_dir.is_dir():
        eng_series = series_meta("english")
        for unit in sorted(english_dir.iterdir()):
            if unit.is_dir() and (unit / "dialogue.json").is_file() and unit.name not in assigned:
                try:
                    episodes.append(_english_episode(unit, eng_series, ""))
                    assigned.add(unit.name)
                except Exception:  # noqa: BLE001
                    continue

    return episodes


def build_stage_actual(ep: dict) -> dict[str, dict]:
    """把本期的真实参数 / 产物按 stage id 映射出来，供流程详情区显示。"""
    pid = ep.get("pipeline_id") or "main"
    files = ep.get("files") or {}
    covers = ep.get("covers") or []
    docs = ep.get("docs") or []
    nas = ep.get("nas") or {}
    inspect_video = ep.get("inspect_video")
    meta_info = ep.get("meta_info") or {}
    actual: dict[str, dict] = {}

    def item(label: str, entry: dict | None) -> dict:
        return {"label": label, "value": _fmt_file(entry)}

    def dir_item(label: str, key: str) -> dict:
        d = files.get(key) or {}
        if not d:
            return {"label": label, "value": "—"}
        if d.get("exists"):
            return {"label": label, "value": f"{d['path']} · {d.get('count', 0)} 个文件 · {d.get('size_mb', 0):.2f} MB"}
        return {"label": label, "value": f"{d.get('path', '')}（未构建）"}

    if pid == "main":
        actual["script"] = {
            "status": "done" if ep.get("script_file", {}).get("exists") else "pending",
            "inputs": [{"label": "选题", "value": ep.get("title", "")}],
            "outputs": [item("剧本 JSON", ep.get("script_file"))],
            "params": [
                {"label": "画幅 / 帧率", "value": f"{ep['width']}×{ep['height']} @ {ep['fps']}fps"},
                {"label": "主题", "value": f"{ep.get('theme') or 'kids'}"},
                {"label": "节奏", "value": f"lead_in={meta_info.get('lead_in', 0.8)}s · tail={meta_info.get('tail', 2.2)}s"},
                {"label": "规模", "value": f"{ep['scenes']} 屏 · {ep['utterance_count']} 句 · {ep['chars']} 字 · say 修正 {ep['say_count']} 处"},
                {"label": "模板", "value": " / ".join(ep.get("templates") or []) or "—"},
                {"label": "配音", "value": ep.get("voice_summary", "—")},
            ],
            "note": "场景时长 = 旁白 + pad；有 say 的句子字幕仍显示 text。",
        }

        asset = files.get("asset_dir") or {}
        out_asset = files.get("out_asset_dir") or {}
        actual["assets"] = {
            "status": "done" if (asset.get("count") or out_asset.get("count") or ep.get("video_exists") or ep.get("nas_archived")) else "partial",
            "inputs": [{"label": "专属素材", "value": f"{asset.get('path', '—')} · {asset.get('count', 0)} 个文件" + ("" if asset.get("count") else "（无专属素材，使用通用模板）")}],
            "outputs": [{"label": "输出副本", "value": f"{out_asset.get('path', '—')} · {out_asset.get('count', 0)} 个文件"}],
            "params": [
                {"label": "主题", "value": ep.get("theme") or "kids"},
                {"label": "画幅", "value": f"{ep['width']}×{ep['height']}"},
                {"label": "base_id", "value": ep.get("base_id") or "—（使用自身 id）"},
            ],
            "note": "素材目录会被整体复制到 out/<id>/assets/；SVG 需先栅格成 PNG。",
        }

        audio_dir = files.get("audio_dir") or {}
        voice_details = []
        for p in ep.get("voice_profiles") or []:
            bits = [str(p.get("role") or ""), str(p.get("engine") or ""), str(p.get("name") or "")]
            extra = []
            for k in ("rate", "pitch", "speed", "duration_factor"):
                if p.get(k) not in (None, "", 1.0):
                    extra.append(f"{k}={p[k]}")
            voice_details.append(" · ".join([x for x in bits if x] + extra))
        actual["tts"] = {
            "status": "done" if (audio_dir.get("count") or ep.get("video_exists") or ep.get("nas_archived")) else "pending",
            "inputs": [{"label": "文本", "value": f"{ep['utterance_count']} 句 / {ep['chars']} 字；say 覆盖 {ep['say_count']} 句"}],
            "outputs": [{"label": "配音分段", "value": f"{audio_dir.get('path', '—')} · {audio_dir.get('count', 0)} 个 wav"}],
            "params": [
                {"label": "音色档案", "value": "；".join(voice_details) or "—"},
                {"label": "采样", "value": "44.1kHz 单声道 s16le（Index 原始 24kHz 重采样）"},
                {"label": "对话拼接", "value": "lines[].gap 默认 0.32s · VOICE_LEAD=0.15s"},
            ],
            "note": "中间 wav 未打包时会随清理消失；只要 timeline / 成片在，说明本阶段曾完成。",
        }

        tl = files.get("timeline") or {}
        mix = files.get("mix") or {}
        actual["timeline"] = {
            "status": "done" if tl.get("exists") else ("partial" if (ep.get("video_exists") or ep.get("nas_archived")) else "pending"),
            "inputs": [{"label": "音频分段 + 剧本", "value": f"{ep['scenes']} 屏 · {audio_dir.get('count', 0)} 段音频"}],
            "outputs": [item("时间轴", tl), item("混音母带", mix)],
            "params": [
                {"label": "总时长", "value": f"{ep['duration']:.1f}s" if ep.get("duration") is not None else "—"},
                {"label": "BGM", "value": f"seed={meta_info.get('bgm_seed', 11)} · bpm=62 · gain={meta_info.get('bgm_gain', 0.085)}"},
                {"label": "人声增益", "value": f"voice_gain_db=+{meta_info.get('voice_gain_db', 3.0)}dB"},
                {"label": "峰值", "value": f"peak_target={meta_info.get('peak_target', 0.89)}"},
            ],
            "note": "时间轴是 player.html 和成片帧的唯一时间源。",
        }

        player = files.get("player") or {}
        frames_dir = files.get("frames_dir") or {}
        actual["render"] = {
            "status": "done" if (frames_dir.get("count") or ep.get("video_exists") or ep.get("nas_archived")) else "pending",
            "inputs": [{"label": "播放页", "value": f"{player.get('path', '—')}{' ✓' if player.get('exists') else '（未找到）'}"}],
            "outputs": [{"label": "帧序列", "value": f"{frames_dir.get('path', '—')} · {frames_dir.get('count', 0)} 帧（渲染后可能已清理）"}],
            "params": [
                {"label": "viewport", "value": f"{ep['width']}×{ep['height']} @ {ep['fps']}fps"},
                {"label": "渲染器", "value": "Playwright headless Chromium · window.renderFrame(t)"},
                {"label": "帧格式", "value": "jpg q95（默认）/ png；device_scale_factor=1"},
            ],
            "note": "每帧 t=i/fps；模板 update 必须是纯函数，保证任意跳帧一致。",
        }

        video = files.get("video") or {}
        douyin = files.get("douyin") or {}
        alt_video = files.get("alt_video") or None
        video_outputs = [item("成片 MP4", video)]
        if alt_video:
            video_outputs.append(item("无字幕母版", alt_video))
        if douyin.get("exists"):
            video_outputs.append(item("抖音竖版", douyin))
        if nas.get("videos"):
            video_outputs.append({"label": "NAS 归档", "value": " / ".join(v["name"] for v in nas["videos"])})
        actual["encode"] = {
            "status": "done" if (ep.get("video_exists") or ep.get("nas_archived")) else "pending",
            "inputs": [{"label": "帧 + 音轨", "value": f"{frames_dir.get('count', 0)} 帧 + {mix.get('path', 'mix.wav')}"}],
            "outputs": video_outputs,
            "params": [
                {"label": "画幅 / 帧率", "value": f"{ep['width']}×{ep['height']} @ {ep['fps']}fps"},
                {"label": "时长", "value": f"{ep['duration']:.1f}s" if ep.get("duration") is not None else "—"},
                {"label": "编码", "value": "H.264 High@4.0 · CRF 18 · yuv420p/tv · AAC 44.1k · +faststart"},
            ],
            "note": "本机 out/ 没留成片时看 NAS 归档；抖音竖版单独在 out/<id>/douyin/。",
        }

        sheet = files.get("sheet") or {}
        issues = (inspect_video or {}).get("issues") or []
        if inspect_video and inspect_video.get("faststart"):
            qa_status = "done" if inspect_video.get("ok_main") else "partial"
        elif ep.get("nas_archived"):
            qa_status = "partial"
        else:
            qa_status = "pending"
        qa_params = []
        if inspect_video:
            qa_params = [
                {"label": "faststart", "value": "✓ moov 前置" if inspect_video.get("faststart") else "✗ moov 后置"},
                {"label": "视频", "value": f"{inspect_video.get('video_codec')} · {inspect_video.get('profile')} · {inspect_video.get('pix_fmt')} · range={inspect_video.get('color_range')}"},
                {"label": "音频", "value": f"{inspect_video.get('audio_codec')} · {inspect_video.get('sample_rate')}Hz · {inspect_video.get('channels')}ch"},
                {"label": "检查结果", "value": "合规 ✓" if inspect_video.get("ok_main") else "；".join(issues) or "需复检"},
            ]
        else:
            qa_params = [{"label": "本机成片", "value": "不在本机，需在归档盘或重新拉取后复检"}]
        actual["qa"] = {
            "status": qa_status,
            "inputs": [{"label": "成片", "value": _fmt_file(video)}],
            "outputs": [item("联系表", sheet)],
            "params": qa_params,
            "note": "封装检查之外，还要跑全片解码 0 行 + 抽帧肉眼验收。",
        }

        packaging_params = []
        if covers:
            packaging_params.append({"label": "封面数量", "value": f"{len(covers)} 张"})
            packaging_params.append({"label": "封面清单", "value": " / ".join(c["name"] for c in covers)})
        else:
            packaging_params.append({"label": "封面", "value": "covers/<id>/ 暂无成品"})
        if ep.get("douyin_exists"):
            packaging_params.append({"label": "抖音竖版", "value": _fmt_file(douyin)})
        elif ep.get("douyin") or (ep.get("id") == "dongzhi"):
            packaging_params.append({"label": "抖音竖版", "value": "暂无本地成片"})
        actual["packaging"] = {
            "status": "done" if covers else "pending",
            "inputs": [{"label": "成片 / 主视觉", "value": _fmt_file(video)}],
            "outputs": [
                {"label": "封面", "value": f"{len(covers)} 张（covers/{ep.get('base_id') or ep['id']}/）"},
                {"label": "抖音竖版", "value": _fmt_file(douyin) if douyin.get("exists") else "—"},
            ],
            "params": packaging_params,
            "note": "封面必须按 B站 16:9 中心 1440px 安全区并检查 4:3 裁切预览。",
        }

        pub_items = [
            item(d.get("title") or d["name"], d) for d in docs if d.get("kind") == "publish"
        ]
        if not pub_items:
            pub_items = [{"label": "发布清单", "value": "暂无发布清单文档"}]
        pub_params = []
        if ep.get("bv"):
            pub_params.append({"label": "B站稿件", "value": " / ".join(ep["bv"])})
        if nas.get("mounted"):
            pub_params.append({"label": "NAS 目录", "value": nas.get("dir") or "未匹配到目录"})
            pub_params.append({"label": "NAS 文件", "value": f"{len(nas.get('files') or [])} 个"})
        else:
            pub_params.append({"label": "NAS", "value": "未挂载或该系列未归档"})
        actual["publish"] = {
            "status": "done" if (docs or nas.get("files") or ep.get("bv")) else "pending",
            "inputs": [{"label": "交付物", "value": f"成片 {ep['width']}×{ep['height']} · {ep['duration'] or '—'}s · 封面 {len(covers)} 张"}],
            "outputs": pub_items,
            "params": pub_params,
            "note": "B站更新要重新上传成片并确认新封面 / 新 cid；上传本机视频不要走代理。",
        }
        return actual

    # ---------- English pipeline ----------
    lines = ep.get("utterance_count", 0)
    pages = files.get("pages_dir") or {}
    audio = files.get("audio_dir") or {}
    master = files.get("master_dir") or {}
    ovl = files.get("ovl_dir") or {}
    seg = files.get("seg_dir") or {}
    video = files.get("video") or {}
    actual["en-script"] = {
        "status": "done" if ep.get("script_file", {}).get("exists") else "pending",
        "inputs": [{"label": "课本原图", "value": f"{pages.get('path', '—')} · {pages.get('count', 0)} 页"}],
        "outputs": [item("对话稿", ep.get("script_file"))],
        "params": [
            {"label": "句子", "value": f"{lines} 条 · {ep.get('chars', 0)} 字符"},
            {"label": "角色音色", "value": ep.get("voice_summary", "—")},
            {"label": "语速", "value": "0.90"},
        ],
        "note": "替换句型必须逐条补全；手写笔记不读不写。",
    }
    actual["en-tts"] = {
        "status": "done" if audio.get("count") else "pending",
        "inputs": [{"label": "台词", "value": f"{lines} 句（按 speaker 取音色）"}],
        "outputs": [{"label": "逐句音频", "value": f"{audio.get('path', '—')} · {audio.get('count', 0)} 个 wav"}, item("配音清单", files.get("audio_json"))],
        "params": [
            {"label": "接口", "value": "POST /tts {text, voice, speed:0.90, lang}"},
            {"label": "原始输出", "value": "24kHz 单声道（后续重采样 48k）"},
        ],
        "note": "本系列用 synth.py 直连网关，不走 engine/tts_index.py。",
    }
    actual["en-caption"] = {
        "status": "done" if (master.get("count") and ovl.get("count")) else "pending",
        "inputs": [{"label": "课本页", "value": f"{pages.get('count', 0)} 页"}],
        "outputs": [{"label": "4K 母版", "value": f"{master.get('path', '—')} · {master.get('count', 0)} 张"}, {"label": "字幕 PNG", "value": f"{ovl.get('path', '—')} · {ovl.get('count', 0)} 张"}],
        "params": [
            {"label": "母版", "value": "3840×2160 cover 裁切"},
            {"label": "字幕", "value": "1920×1080 透明 PNG；明信片板块移到顶部"},
        ],
        "note": "字幕先由 Playwright 渲成透明 PNG，再 overlay。",
    }
    actual["en-shot"] = {
        "status": "done" if seg.get("count") else "pending",
        "inputs": [{"label": "母版 + 字幕 + 坐标表", "value": "CITY84 / COL85 / CITY86 / ACT87 / CALL_AT"}],
        "outputs": [{"label": "分段视频", "value": f"{seg.get('path', '—')} · {seg.get('count', 0)} 段"}],
        "params": [
            {"label": "镜头", "value": "SETTLE=0.55s 到位后静止 · FPS=30"},
            {"label": "留白", "value": "句间 1.0s · 换卡 1.35s · 换节 1.8s · 问句 +0.5s"},
            {"label": "缩放", "value": "SEC_ZOOM 1.02–1.85"},
        ],
        "note": "不要整句线性推拉；气泡中心上抬 0.05 避开字幕条。",
    }
    actual["en-mix"] = {
        "status": "done" if ep.get("video_exists") else "pending",
        "inputs": [{"label": "分段 + 音频", "value": f"{seg.get('count', 0)} 段 + {audio.get('count', 0)} 句"}],
        "outputs": [item("成片", video)],
        "params": [
            {"label": "视频", "value": "copy 分段 · 1920×1080 @30fps"},
            {"label": "音频", "value": "AAC 48kHz stereo 192k · +faststart · loudnorm -16/-1.5"},
        ],
        "note": "本系列是 48kHz 音频（主线是 44.1kHz）。",
    }
    inspect_en = inspect_video or {}
    actual["en-qa"] = {
        "status": "done" if ep.get("video_exists") and inspect_en.get("ok_english") else ("partial" if ep.get("video_exists") or ep.get("nas_archived") else "pending"),
        "inputs": [{"label": "成片", "value": _fmt_file(video)}],
        "outputs": [{"label": "抽帧核对", "value": "逐板块抽帧确认字幕 ↔ 气泡"}],
        "params": [
            {"label": "规格", "value": "1920×1080 · 30fps · h264 + AAC 48k stereo · +faststart"},
            {"label": "本机检查", "value": ("合规 ✓" if inspect_en.get("ok_english") else "；".join(inspect_en.get("issues") or []) or "成片不在本机")},
        ],
        "note": "替换句型、字幕遮挡、长句放大都要逐板块检查。",
    }
    return actual


# ---------------- 汇总 ----------------
def build_overview(force: bool = False) -> dict:
    episodes = scan_episodes()
    now = int(time.time())

    stats = {
        "episodes": len(episodes),
        "series": len({e["series_id"] for e in episodes}),
        "complete": sum(1 for e in episodes if e["status"] in ("complete", "recorded")),
        "draft": sum(1 for e in episodes if e["status"] == "draft"),
        "local_videos": sum(1 for e in episodes if e.get("video_exists")),
        "nas_archived": sum(1 for e in episodes if e.get("nas_archived")),
        "with_covers": sum(1 for e in episodes if e.get("cover_count")),
        "publish_docs": sum(sum(1 for d in e.get("docs") or [] if d.get("kind") == "publish") for e in episodes),
        "douyin": sum(1 for e in episodes if e.get("douyin_exists")),
        "total_duration": round(sum(e["duration"] or 0 for e in episodes), 1),
        "latest_update": max((e.get("updated_at") or "" for e in episodes), default=""),
        "generated_at": now,
    }

    series_list = []
    grouped: dict[str, list[dict]] = {}
    for ep in episodes:
        grouped.setdefault(ep["series_id"], []).append(ep)
    for s in SERIES + [series_meta("other")]:
        items = grouped.get(s["id"]) or []
        if not items and s["id"] == "other":
            continue
        series_list.append({
            "id": s["id"],
            "code": s.get("code", "S99"),
            "name": s["name"],
            "short": s.get("short", s["name"]),
            "description": s.get("description", ""),
            "color": s.get("color", "#64748b"),
            "pipeline_id": s.get("pipeline", "main"),
            "count": len(items),
            "complete": sum(1 for e in items if e["status"] in ("complete", "recorded")),
            "with_cover": sum(1 for e in items if e.get("cover_count")),
            "duration": round(sum(e["duration"] or 0 for e in items), 1),
            "latest_update": max((e.get("updated_at") or "" for e in items), default=""),
        })

    git = _git_info()
    compact = []
    for ep in episodes:
        anim = ep.get("animation") or {}
        compact.append({
            "id": ep["id"],
            "code": ep.get("code") or video_code_for(ep["id"], ep["series_id"]),
            "animation_rule_id": anim.get("rule_id"),
            "animation_summary": anim.get("summary"),
            "animation_key_scenes": anim.get("key_scene_count", 0),
            "animation_benchmark": bool(anim.get("is_benchmark")),
            "series_id": ep["series_id"],
            "series_name": ep["series_name"],
            "series_short": ep["series_short"],
            "series_color": ep["series_color"],
            "pipeline_id": ep["pipeline_id"],
            "ordinal_label": ep.get("ordinal_label", ""),
            "title": ep["title"],
            "subtitle": ep["subtitle"],
            "width": ep["width"],
            "height": ep["height"],
            "fps": ep["fps"],
            "theme": ep["theme"],
            "duration": ep["duration"],
            "scenes": ep["scenes"],
            "utterance_count": ep["utterance_count"],
            "chars": ep["chars"],
            "voice_summary": ep["voice_summary"],
            "status": ep["status"],
            "status_text": ep["status_text"],
            "updated_at": ep["updated_at"],
            "tags": ep["tags"],
            "bv": ep["bv"],
            "thumb_url": ep["thumb_url"],
            "cover_url": ep["cover_url"],
            "cover_count": ep["cover_count"],
            "doc_count": ep["doc_count"],
            "video_exists": ep["video_exists"],
            "douyin_exists": ep["douyin_exists"],
            "nas_archived": ep["nas_archived"],
        })

    return {
        "generated_at": now,
        "service": {
            "id": config.SERVICE_ID,
            "name": config.APP_NAME,
            "version": config.APP_VERSION,
            "repo": str(config.REPO_ROOT),
        },
        "repo": {
            "path": str(config.REPO_ROOT),
            "branch": git.get("branch"),
            "commit": git.get("commit"),
            "commit_subject": git.get("subject"),
            "commit_date": git.get("date"),
        },
        "stats": stats,
        "pipelines": PIPELINES,
        "series": series_list,
        "episodes": compact,
        "animation_guidelines": animations.guidelines(),
    }


def get_episode_detail(ep_id: str) -> dict | None:
    episodes = scan_episodes()
    for ep in episodes:
        if ep["id"] == ep_id:
            detail = dict(ep)
            detail["stage_actual"] = build_stage_actual(ep)
            # 清理内部大对象，只保留前端需要的字段
            detail.pop("inspect_douyin", None)
            return detail
    return None


def _git_info() -> dict:
    def run(args: list[str]) -> str | None:
        try:
            out = subprocess.run(
                ["git", "-C", str(config.REPO_ROOT)] + args,
                capture_output=True, text=True, timeout=4,
            )
            return out.stdout.strip() if out.returncode == 0 else None
        except Exception:  # noqa: BLE001
            return None

    return {
        "branch": run(["rev-parse", "--abbrev-ref", "HEAD"]),
        "commit": run(["rev-parse", "--short", "HEAD"]),
        "subject": run(["log", "-1", "--format=%s"]),
        "date": run(["log", "-1", "--format=%ad", "--date=short"]),
    }