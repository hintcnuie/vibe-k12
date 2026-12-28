#!/usr/bin/env python3
"""把剧本 JSON 导出成逐屏对话稿 docs/<slug>-dialogue.md（review 用）。

用法：~/miniconda3/envs/vibe12/bin/python tools/make_dialogue_md.py <slug>
读：content/<slug>.json（每屏的 name 作小标题）；若 out/<slug>/timeline.json 已存在，顺带写每屏时长与总时长。
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def fmt_sec(s: float) -> str:
    s = float(s)
    return f"{int(s // 60)}:{s % 60:05.2f}"


def main(slug: str) -> None:
    cfg = json.loads((ROOT / "content" / f"{slug}.json").read_text(encoding="utf-8"))
    meta, scenes = cfg["meta"], cfg["scenes"]
    sp = meta.get("speakers") or {"girl": "妹妹", "boy": "哥哥"}
    tl = None
    tlp = ROOT / "out" / slug / "timeline.json"
    if tlp.exists():
        tl = json.loads(tlp.read_text(encoding="utf-8"))

    n_lines = sum(len(s.get("lines") or []) for s in scenes)
    n_chars = sum(len(l["text"]) for s in scenes for l in (s.get("lines") or []))
    by_who = {"girl": 0, "boy": 0}
    for s in scenes:
        for l in s.get("lines") or []:
            by_who[l["who"]] = by_who.get(l["who"], 0) + 1

    out = []
    out.append(f"# 《{meta.get('short_title') or meta['title']}》{meta.get('series', '')} · 对话稿\n")
    out.append(f"> 成片的逐屏台词，供 review 用。")
    out.append(f"> 源文件：`content/{slug}.json`（由 `tools/gen_{slug}.py` 生成）；改台词请改生成脚本，别只手改 JSON。")
    v = cfg.get("voices") or {}
    parts = []
    for who, label in sp.items():
        vv = v.get(who) or {}
        if not vv:
            continue
        eng = {"edge": "Edge TTS", "indextts": "Index TTS", "index": "IndexTTS Gateway", "qwen": "Qwen TTS"}.get(vv.get("engine"), vv.get("engine") or "")
        extra = []
        if vv.get("rate"):
            extra.append(f"rate {vv['rate']}")
        if vv.get("speed") is not None:
            extra.append(f"speed {vv['speed']}")
        parts.append(f"{label or who} = `{vv.get('name', '')}`（{eng}{('，' + '，'.join(extra)) if extra else ''}）")
    if parts:
        out.append("> 配音：" + "；".join(parts) + "。")
    if meta.get("doc_ref"):
        out.append(f"> 文档依据：{meta['doc_ref']}。")
    out.append("")
    if meta.get("dialogue_note"):
        out.append("## 说明\n")
        out.append(meta["dialogue_note"].strip())
        out.append("")
    out.append("## 全片统计\n")
    out.append(f"- 屏数：{len(scenes)}")
    out.append(f"- 句数：{n_lines}")
    out.append(f"- 字数：{n_chars}")
    def label(k):
        return sp.get(k) or ("旁白" if k == "narr" else k)
    used = [f"{label(k)} {n} 句" for k, n in by_who.items() if n]
    if used:
        out.append("- 说话人：" + " / ".join(used))
    if tl:
        out.append(f"- 成片时长：{tl['total']:.1f} 秒（{fmt_sec(tl['total'])}）")
    out.append("")
    out.append("## 逐屏对话\n")
    for i, s in enumerate(scenes, 1):
        name = s.get("name") or s["template"]
        dur = ""
        if tl and i - 1 < len(tl["scenes"]):
            dur = f" · {tl['scenes'][i - 1]['dur']:.1f}s"
        out.append(f"### {i:02d}｜{name}")
        out.append(f"`{s['template']}` · {len(s.get('lines') or [])} 句{dur}\n")
        for l in s.get("lines") or []:
            who = sp.get(l["who"]) or ("旁白" if l["who"] == "narr" else l["who"])
            say = (l.get("say") or "").strip()
            note = f"（念：{say}）" if say and say != l["text"] else ""
            out.append(f"- **{who}**：{l['text']}{note}")
        out.append("")
    dst = ROOT / "docs" / f"{slug}-dialogue.md"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text("\n".join(out).rstrip() + "\n", encoding="utf-8")
    print(dst, "屏", len(scenes), "句", n_lines, "字", n_chars, "时长", (tl or {}).get("total"))


if __name__ == "__main__":
    main(sys.argv[1])