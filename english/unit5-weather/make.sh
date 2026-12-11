#!/bin/zsh
# 一键出片：TTS Gateway 童声配音 → 课本页镜头推进 + 字幕 → 合成 MP4
set -e
PY=/Users/think/Documents/dev/vibe-k12/.venv/bin/python
cd "$(dirname "$0")"
$PY synth.py        # 调 192.168.50.249:8080 网关，音色见 dialogue.json
$PY build_book.py   # 生成字幕条 + zoompan 镜头 + 拼接音轨
echo "done → ../out/unit5-weather.mp4"
