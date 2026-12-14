#!/usr/bin/env bash
# 提交 + 建 issue + 回填 Refs #N：一条命令走完「提交纪律」。
#   tools/commit-with-issue.sh "feat(scope): 做了什么"
#   tools/commit-with-issue.sh -F /tmp/msg.md          # 长提交信息走文件
# 截图：先把图片放进 docs/issues/<期-功能>/ 再一起提交，issue 正文会按 raw URL 自动引用。
set -euo pipefail
cd "$(dirname "$0")/.."

if [ $# -lt 1 ]; then
  echo "用法：tools/commit-with-issue.sh \"提交信息\"   或   tools/commit-with-issue.sh -F 消息文件" >&2
  exit 1
fi

if [ "$1" = "-F" ]; then
  [ -f "${2:-}" ] || { echo "找不到消息文件：${2:-}" >&2; exit 1; }
  MSG_FILE=$2
  BODY=$(cat "$MSG_FILE")
else
  MSG_FILE=""
  BODY=$1
fi

git add -A
if [ -n "$MSG_FILE" ]; then
  SKIP_ISSUE_HOOK=1 git commit -q -F "$MSG_FILE"
else
  SKIP_ISSUE_HOOK=1 git commit -q -m "$BODY"
fi

OUT=$(SKIP_ISSUE_HOOK=1 .venv/bin/python tools/new_issue.py --from-commit HEAD)
NUM=$(printf '%s' "$OUT" | sed -E 's/^#([0-9]+).*/\1/')
URL=$(printf '%s' "$OUT" | grep -o 'https://[^ ]*' | head -1)
echo "已建 issue #$NUM：$URL"

TMP=$(mktemp)
printf '%s\n\nRefs #%s\n' "$BODY" "$NUM" > "$TMP"
SKIP_ISSUE_HOOK=1 git commit --amend --no-edit -q -F "$TMP"
rm -f "$TMP"

echo "提交已回填引用：$(git log -1 --oneline)"
echo "补写 issue 正文：gh issue edit $NUM -R hintcnuie/vibe-k12 --body-file <文件>"
