#!/usr/bin/env bash
# 装 git 钩子：每次 commit 自动建 issue，并把 Refs #N 回填进提交信息。
# 用法：tools/install-hooks.sh     查看：cat .git/hooks/post-commit     卸载：rm .git/hooks/post-commit
set -euo pipefail
cd "$(dirname "$0")/.."

mkdir -p .git/hooks
cat > .git/hooks/post-commit <<'HOOK'
#!/usr/bin/env bash
# 一次提交 = 一个 issue（纪律见 README）。跳过：SKIP_ISSUE_HOOK=1 git commit ... 或提交信息带 [skip-issue]
[ -n "${SKIP_ISSUE_HOOK:-}" ] && exit 0
cd "$(git rev-parse --show-toplevel)" || exit 0

MSG=$(git log -1 --format=%B)
case "$MSG" in *"[skip-issue]"*) exit 0 ;; esac
LAST=$(printf '%s\n' "$MSG" | grep -v '^[[:space:]]*$' | tail -1)
case "$LAST" in "Refs #"*) exit 0 ;; esac
[ -x $HOME/miniconda3/envs/vibe12/bin/python ] || { echo "[issue-hook] 缺 vibe12 conda 环境，跳过"; exit 0; }

OUT=$(SKIP_ISSUE_HOOK=1 $HOME/miniconda3/envs/vibe12/bin/python tools/new_issue.py --from-commit HEAD 2>&1) || { echo "[issue-hook] 建 issue 失败：$OUT"; exit 0; }
NUM=$(printf '%s' "$OUT" | sed -E 's/^#([0-9]+).*/\1/')
[ -n "$NUM" ] || { echo "[issue-hook] 未拿到 issue 编号：$OUT"; exit 0; }

SKIP_ISSUE_HOOK=1 git commit --amend -q -m "$MSG" -m "Refs #$NUM" || { echo "[issue-hook] amend 失败：issue #$NUM 已建，未回填"; exit 0; }
printf "[issue-hook] issue #%s 已建并回填 Refs #%s, commit -> %s\n" "$NUM" "$NUM" "$(git log -1 --format=%h)"
HOOK
chmod +x .git/hooks/post-commit
echo "已安装 .git/hooks/post-commit"
