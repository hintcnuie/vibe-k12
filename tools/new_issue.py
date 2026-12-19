#!/usr/bin/env python3
"""一次提交 = 一个 issue：把功能、上下文、要点、后续和截图写进 issue，方便事后 review。

纪律见 README「提交纪律：一次提交配一个 issue」。两种用法：

    # 1) 推荐：提交时就带上 issue（自动回填 Refs #N 到提交信息）
    tools/commit-with-issue.sh "feat(scope): 做了什么"

    # 2) 已经提交过了，补一个 issue
    ~/miniconda3/envs/vibe12/bin/python tools/new_issue.py --from-commit e8240f4 --body-file /tmp/x.md

    # 3) 只看会生成什么，不真建
    ~/miniconda3/envs/vibe12/bin/python tools/new_issue.py --from-commit HEAD --dry-run

正文结构（缺省按提交信息自动铺骨架，作者补 4 段人话）：
    这篇 issue 是什么 / 功能点 / 上下文（为什么这么做）/ 重点（reviewer 看这里）/ 后续
    + 变更清单（git diff stat）+ 截图（提交里的图片，按 raw URL 引用）
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "hintcnuie/vibe-k12"
BRANCH = "main"
IMG_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".mp4"}


def sh(cmd: str, check: bool = True) -> str:
    r = subprocess.run(cmd, shell=True, cwd=ROOT, capture_output=True, text=True)
    if check and r.returncode != 0:
        sys.exit(f"命令失败：{cmd}\n{r.stderr.strip()}")
    return r.stdout.strip()


def commit_meta(rev: str) -> dict:
    sha = sh(f"git rev-parse --short {rev}")
    subject = sh(f"git log -1 --format=%s {rev}")
    body = sh(f"git log -1 --format=%b {rev}")
    stat = sh(f'git show --stat --format= {rev}')
    files = [ln.split("\t")[-1] for ln in sh(f'git show --name-status --format= {rev}').splitlines() if ln.strip()]
    return dict(sha=sha, subject=subject, body=body, stat=stat, files=files)


def raw_url(path: str) -> str:
    return f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/" + urllib.parse.quote(path)


def auto_images(meta: dict) -> list[str]:
    imgs = [f for f in meta["files"] if Path(f).suffix.lower() in IMG_EXT]
    slug_dir = re.sub(r"[^a-z0-9]+", "-", meta["subject"].lower()).strip("-")[:32]
    fallback = sorted(p for p in (ROOT / "docs/issues").glob(f"*{slug_dir}*/*") if p.suffix.lower() in IMG_EXT) if slug_dir else []
    return imgs or [str(p.relative_to(ROOT)) for p in fallback]


def skeleton(meta: dict) -> str:
    bullets = [ln.strip()[1:].strip() for ln in meta["body"].splitlines() if ln.strip().startswith(("-", "*"))]
    feats = "\n".join(f"- {b}" for b in bullets) or f"- {meta['subject']}"
    return f"""## 这篇 issue 是什么

{TODO("一句话说清：这条改动解决了什么问题、给谁用。")}

## 功能点

{feats}

## 上下文（为什么这么做）

{TODO("触发需求的原话/缺陷现象/上一版为什么不够，写 2–5 行即可。")}

## 重点（reviewer 看这里）

{TODO("1–3 条：最容易看漏的取舍、踩过的坑、不符合直觉的地方。")}

## 后续

- [ ] （待补）还没做的事；没有就写「无」并说明为什么。
"""


def TODO(text: str) -> str:
    return f"> **TODO（提交者补写）**：{text}"


def build_body(meta: dict, extra: str | None, imgs_arg: str = "") -> str:
    head = extra.strip() if extra else skeleton(meta)
    imgs = [p.strip() for p in imgs_arg.split(",") if p.strip()] or auto_images(meta)
    shot = "\n".join(f"![{Path(p).stem}]({raw_url(p)})" for p in imgs) if imgs else "_本条改动无画面产出；若涉及界面/成片，请把截图放进 `docs/issues/<issue 名>/` 并在提交里带上。_"
    diff = meta["stat"].strip() or "(无文件变化)"
    return f"""{head}

## 变更清单

<details><summary>提交 `{meta['sha']}` · {len(meta['files'])} 个文件</summary>

```
{diff}
```
</details>

## 截图 / 产物

{shot}

---

提交 `{meta['sha']}`｜分支 `{BRANCH}`｜自动生成的骨架 + 提交者补写，review 时优先看「重点」与「后续」。
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--from-commit", default="HEAD", help="用哪条提交生成（默认 HEAD）")
    ap.add_argument("--title", help="issue 标题（默认取提交首行）")
    ap.add_argument("--body-file", help="补充正文的 markdown 文件（覆盖自动骨架）")
    ap.add_argument("--labels", default="", help="逗号分隔的标签")
    ap.add_argument("--images", default="", help="逗号分隔的图片路径（默认取提交里的图片）")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--print-only", action="store_true", help="只打印正文，不建 issue")
    args = ap.parse_args()

    meta = commit_meta(args.from_commit)
    title = args.title or meta["subject"]
    extra = Path(args.body_file).read_text(encoding="utf-8") if args.body_file else None
    body = build_body(meta, extra, args.images)

    if args.dry_run or args.print_only:
        print(body)
        return

    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
        f.write(body)
        tmp = f.name
    cmd = f'gh issue create -R {REPO} --title {shquote(title)} --body-file {shquote(tmp)}'
    if args.labels:
        cmd += f" --label {shquote(args.labels)}"
    url = sh(cmd)
    num = url.rstrip("/").split("/")[-1]
    print(f"#{num} {url}")


def shquote(s: str) -> str:
    return "'" + s.replace("'", "'\\''") + "'"


if __name__ == "__main__":
    main()
