#!/usr/bin/env bash
# 装 git 钩子：每次 commit 自动建 issue，并把 Refs #N 回填进提交信息。
# 用法：tools/install-hooks.sh        卸载：rm .git/hooks/post-commit
set -euo pipefail
cd "$(dirname "$0")/.."

mkdir -p .git/hooks
cat > .git/hooks/post-commit <<'HOOK'
#!/usr/bin/env bash
# 一次提交 = 一个 issue（纪律见 README）。跳过：SKIP_ISSUE_HOOK=1 git commit ...
[ -n "${SKIP_ISSUE_HOOK:-}" ] && exit 0
cd "$(git rev-parse --show-toplevel)" || exit 0
MSG=$(git log -1 --format=%B)
case "$MSG" in *"[skip-issue]"*) exit 0 ;; esac
LAST=$(printf '%s\n' "$MSG" | grep -v '^[[:space:]]*$' | tail -1)
case "$LAST" in "Refs #"*) exit 0 ;; esac
[ -x .venv/bin/python ] || { echo "⚠️ 缺 .venv，跳过 issue 创建"; exit 0; }

OUT=$(SKIP_ISSUE_HOOK=1 .venv/bin/python tools/new_issue.py --from-commit HEAD 2>&1) || { echo "⚠️ 建 issue 失败：$OUT"; exit 0; }
NUM=$(printf '%s' "$OUT" | sed -E 's/^#([0-9]+).*/\1/')
[ -n "$NUM" ] || { echo "⚠️ 未拿到 issue 编号：$OUT"; exit 0; }

TMP=$(mktemp)
printf '%s\n\nRefs #%s\n' "$MSG" "$NUM" > "$TMP"
SKIP_ISSUE_HOOK=1 git commit --amend --no-edit -q -F "$TMP"
rm -f "$TMP"
echo "📌 已建 issue #$NUM 并回填 Refs #$NUM（$(git log -1 --format=%h)）"
HOOK
chmod +x .git/hooks/post-commit
echo "已安装 .git/hooks/post-commit"
