#!/usr/bin/env python3
"""主流程：剧本 JSON → 配音 → 时间轴 → 逐帧渲染 → 混音 → MP4

  ~/miniconda3/envs/vibe12/bin/python engine/build.py content/lidong.json
  ~/miniconda3/envs/vibe12/bin/python engine/build.py content/lidong.json --clip 25      # 先渲前 25 秒试片
  ~/miniconda3/envs/vibe12/bin/python engine/build.py content/lidong.json --skip-tts     # 只重渲画面
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
sys.path.insert(0, str(ROOT))
from studio.pipelines import video_code_for  # noqa: E402
import tts_edge      # noqa: E402
import tts_index     # noqa: E402
import bgm           # noqa: E402
import render        # noqa: E402

SR = 44100
VOICE_LEAD = 0.15     # 每段旁白相对场景起点延后一点，避免卡在转场


def run(cmd):
    subprocess.run(cmd, check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def dur_of(p):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout
    return float(out.strip())


def synth(text, dst_wav, voice_cfg):
    mp3 = dst_wav.with_suffix(".mp3")
    eng = voice_cfg.get("engine", "edge")
    if eng == "edge":
        tts_edge.synth(text, str(mp3),
                       voice_cfg.get("name", tts_edge.DEFAULT_VOICE),
                       voice_cfg.get("rate", "+0%"),
                       voice_cfg.get("pitch", "+0Hz"))
    elif eng == "kokoro":
        py = os.path.expanduser("~/tts/kokoro/.venv/bin/python")
        run([py, str(ROOT / "engine" / "tts_kokoro.py"),
             "--text", text, "--out", str(mp3),
             "--voice", voice_cfg.get("name", "zf_xiaobei"),
             "--speed", str(voice_cfg.get("speed", 1.0))])
    elif eng == "index":
        tts_index.synth(
            text, str(mp3),
            voice=voice_cfg.get("name", tts_index.DEFAULT_VOICE),
            speed=voice_cfg.get("speed", 1.0),
            duration_factor=voice_cfg.get("duration_factor", 1.0),
            emotion=voice_cfg.get("emotion"))
    else:
        raise SystemExit(f"未知配音引擎：{eng}")
    conv = ["ffmpeg", "-y", "-v", "error", "-i", str(mp3)]
    fx = (voice_cfg.get("fx") or "").strip()
    if fx:
        conv += ["-af", fx]
    conv += ["-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", str(dst_wav)]
    run(conv)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("content")
    ap.add_argument("--fps", type=int)
    ap.add_argument("--skip-tts", action="store_true")
    ap.add_argument("--skip-render", action="store_true")
    ap.add_argument("--clip", type=float, help="只渲染前 N 秒")
    ap.add_argument("--no-dgpu", action="store_true",
                    help="不请求独显（默认会请求高性能 GPU）")
    ap.add_argument("--fmt", choices=["png", "jpg"], default="jpg",
                    help="帧格式；jpg 默认（快 3.5 倍，本机实测 PSNR 52.6dB），"
                         "要无损归档用 --fmt png")
    a = ap.parse_args()

    cfg = json.loads(Path(a.content).read_text(encoding="utf-8"))
    meta = cfg["meta"]
    scenes = cfg["scenes"]
    fps = a.fps or meta.get("fps", 30)
    W, H = meta.get("width", 1920), meta.get("height", 1080)
    lead = meta.get("lead_in", 0.8)
    tail = meta.get("tail", 2.2)

    out = ROOT / "out" / meta["id"]
    audio_dir = out / "audio"
    frames_dir = out / "frames"
    audio_dir.mkdir(parents=True, exist_ok=True)
    frames_dir.mkdir(parents=True, exist_ok=True)

    t_start = time.time()
    print(f"■ 项目：{meta['title']}  场景 {len(scenes)} 个")

    # ---------- 1. 配音 ----------
    wavs, dur, ltim = [], [], []
    voices = cfg.get("voices") or {}          # 多音色对话：who -> voice_cfg
    for i, sc in enumerate(scenes):
        narr = (sc.get("narration") or "").strip()
        wav = audio_dir / f"seg_{i:02d}.wav"
        lines = sc.get("lines") or []
        if lines:
            # ---- 多音色对话：逐句合成，按 gap 拼接成一段对白 ----
            parts, lt, cursor = [], [], 0.0
            for j, ln in enumerate(lines):
                text = (ln.get("text") or "").strip()
                if not text:
                    continue
                gap = float(ln.get("gap", 0.32))
                # say：只用于配音的读法（字幕仍显示 text），用来修发音
                say = (ln.get("say") or "").strip() or text
                lw = audio_dir / f"seg_{i:02d}_l{j}.wav"
                vcfg = voices.get(ln.get("who")) or cfg.get("voice")
                if not vcfg:
                    raise SystemExit(f"第 {i} 屏第 {j} 句缺少音色（who={ln.get('who')}）")
                if a.skip_tts and lw.exists():
                    print(f"  [{i:02d}] 复用配音({ln.get('who', '')}) {text[:18]}…")
                else:
                    print(f"  [{i:02d}] 配音({ln.get('who', '')}) {text[:18]}…")
                    synth(say, lw, vcfg)
                data, sr = sf.read(lw, dtype="float32", always_2d=False)
                if sr != SR:
                    raise SystemExit(f"采样率不一致：{lw} {sr}")
                if parts:
                    cursor += gap
                lt.append({"who": ln.get("who", ""), "text": text,
                           "start": round(VOICE_LEAD + cursor, 3),
                           "dur": round(len(data) / SR, 3)})
                parts.append(data)
                cursor += len(data) / SR
            audio = (np.concatenate(parts).astype(np.float32)
                     if parts else np.zeros(SR // 2, dtype=np.float32))
            sf.write(wav, audio, SR)
            wavs.append(wav)
            dur.append(len(audio) / SR)
            ltim.append(lt)
            continue
        if not narr:
            wavs.append(None)
            dur.append(float(sc.get("dur", 3.0)))
            ltim.append(None)
            continue
        say = (sc.get("say") or "").strip() or narr
        if a.skip_tts and wav.exists():
            print(f"  [{i:02d}] 复用配音 {narr[:18]}…")
        else:
            print(f"  [{i:02d}] 配音 {narr[:18]}…")
            synth(say, wav, cfg["voice"])
        wavs.append(wav)
        dur.append(dur_of(wav))
        ltim.append(None)
    print(f"  配音完成，总时长 {sum(dur):.1f}s")


    # ---------- 2. 时间轴 ----------
    entries, t = [], lead
    for i, sc in enumerate(scenes):
        pad = float(sc.get("pad", 1.4))
        d = max(dur[i] + pad, 2.6)
        narr = sc.get("narration") or ""
        if not narr and ltim[i]:
            narr = " ".join(x["text"] for x in ltim[i])
        entries.append({
            "index": i,
            "name": sc.get("name") or "",
            "template": sc["template"],
            "props": sc.get("props", {}),
            "narration": narr,
            "cite": sc.get("cite") or "",
            "lines": ltim[i],          # 多音色对话的逐句时间（相对场景起点）
            "start": round(t, 3),
            "dur": round(d, 3),
            "audio_dur": round(dur[i], 3),
            "audio": str(wavs[i]) if wavs[i] else None,
        })
        t += d
    total = round(t + tail, 3)

    tl = {"meta": {**meta,
                   "subtitles": meta.get("subtitles", True),
                   "fps": fps, "width": W, "height": H},
          "total": total, "scenes": entries}
    (out / "timeline.json").write_text(json.dumps(tl, ensure_ascii=False, indent=2),
                                       encoding="utf-8")
    (out / "timeline.js").write_text(
        "window.__TIMELINE__ = " + json.dumps(tl, ensure_ascii=False) + ";\n",
        encoding="utf-8")
    for f in ("player.html", "style.css", "scenes.js", "icons.js"):
        shutil.copy2(ROOT / "templates" / f, out / f)
    # 剧本专属素材（拓片字形、封面插图等），相对路径 assets/<id>/...
    assets_src = ROOT / "assets" / meta["id"]
    if not assets_src.is_dir() and meta.get("base_id"):
        assets_src = ROOT / "assets" / meta["base_id"]
    if assets_src.is_dir():
        shutil.copytree(assets_src, out / "assets", dirs_exist_ok=True)
    print(f"■ 时间轴：{total:.2f}s（{int(round(total * fps))} 帧）")

    # ---------- 3. 混音 ----------
    n = int(total * SR) + SR // 2
    voice = np.zeros(n, dtype=np.float32)
    for e in entries:
        if not e["audio"]:
            continue
        data, sr = sf.read(e["audio"], dtype="float32", always_2d=False)
        if sr != SR:
            raise SystemExit(f"采样率不一致：{e['audio']} {sr}")
        i0 = int((e["start"] + VOICE_LEAD) * SR)
        m = min(len(data), n - i0)
        if m > 0:
            voice[i0:i0 + m] += data[:m]

    music, _ = bgm.make(total, seed=int(meta.get("bgm_seed", 11)))
    st = np.stack([voice, voice], axis=1)
    gain = float(meta.get("bgm_gain", 0.085))
    k = min(len(st), len(music))
    st[:k] += music[:k] * gain

    # 整体增益：教室音箱/手机外放偏小，默认 +3dB
    db = float(meta.get("voice_gain_db", 3.0))
    if db:
        st *= 10 ** (db / 20.0)

    peak = float(np.abs(st).max())
    target = float(meta.get("peak_target", 0.89))   # 留 1dB 余量给 AAC
    if peak > target:
        st *= target / peak
        peak = target
    sf.write(out / "mix.wav", st.astype(np.float32), SR)
    print(f"■ 混音完成：peak {20 * np.log10(max(peak, 1e-6)):.1f} dBFS")

    # ---------- 4. 渲染 ----------
    if not a.skip_render:
        print("■ 逐帧渲染中（可中断后重跑，已渲帧会保留）…")
        for f in frames_dir.glob("f_*.*"):
            f.unlink()
        nframes = render.render_frames(
            str(out / "player.html"), str(frames_dir), total, fps, W, H,
            clip=a.clip, high_perf=not a.no_dgpu, fmt=a.fmt)
        print(f"■ 渲染完成：{nframes} 帧，用时 {time.time() - t_start:.0f}s")
    else:
        nframes = len(list(frames_dir.glob("f_*.*")))

    # ---------- 5. 编码 ----------
    if nframes == 0:
        print("\n⚠ 没有帧可编码（可能用了 --skip-render），已停在混音步骤。")
        return
    ext = "jpg" if a.fmt == "jpg" else "png"
    video_code = video_code_for(str(meta["id"]))
    dst = out / f"{video_code}.mp4"
    dur_out = min(total, a.clip) if a.clip else total
    run(["ffmpeg", "-y", "-v", "error",
         "-framerate", str(fps), "-i", str(frames_dir / f"f_%05d.{ext}"),
         "-i", str(out / "mix.wav"),
         "-t", f"{dur_out:.2f}",
         "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-profile:v", "high", "-level", "4.0",
         "-vf", "format=yuv420p", "-color_range", "tv", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "192k",
         "-movflags", "+faststart", str(dst)])

    # ---------- 6. 联系表（自检用） ----------
    sheet = out / "sheet.jpg"
    try:
        step = max(1, nframes // 12)
        run(["ffmpeg", "-y", "-v", "error", "-i", str(frames_dir / f"f_%05d.{ext}"),
             "-vf", f"select='not(mod(n\\,{step}))',scale=480:-2,"
                    "tile=4x3:padding=8:margin=8:color=white",
             "-frames:v", "1", str(sheet)])
    except subprocess.CalledProcessError:
        pass

    size_mb = dst.stat().st_size / 1024 / 1024
    print(f"\n✔ 成片：{dst}  {dur_out:.1f}s  {size_mb:.1f}MB")
    if sheet.exists():
        print(f"✔ 联系表：{sheet}")
    print(f"✔ 用时 {(time.time() - t_start) / 60:.1f} 分钟")


if __name__ == "__main__":
    main()
