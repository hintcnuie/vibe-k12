#!/bin/zsh
# vibe-k12 管线台启动器：默认打开桌面窗口 + 系统托盘；加 --server 只起本机 Web 服务。
set -e
cd "$(dirname "$0")"

PY="$HOME/miniconda3/envs/vibe12/bin/python"
if [[ ! -x "$PY" ]]; then
  echo "找不到 vibe12 环境：$PY"
  echo "请先按 README 创建 conda 环境：conda create -n vibe12 python=3.12 -y"
  exit 1
fi

if [[ "${1:-}" == "--server" ]]; then
  shift
  exec "$PY" -m studio.runtime --server "$@"
fi

exec "$PY" -m studio.desktop "$@"