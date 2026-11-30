#!/usr/bin/env python3
"""Index TTS 网关配音（Windows 本机自建网关，IndexTTS 2.5 克隆音色）

网关只出 24kHz 单声道 16-bit WAV；本模块把音频字节落盘，再由 build.py
统一 ffmpeg 重采样到工程 44.1kHz。脚本零第三方依赖（标准库 urllib）。

环境变量：
  TTS_BASE   网关地址，默认 http://192.168.50.249:8080。
             IP 由 DHCP 分配会漂移：漂移后改这个环境变量，或在路由器里
             给网关主机做静态 IP 绑定。

剧本 voice 块示例：

  "voice": { "engine": "index", "name": "news_f",
             "speed": 1.0, "duration_factor": 1.0 }

可用音色（网关 /voices 为准）：

| 音色 | 用途 |
|---|---|
| boy_hero | 真人小男孩·正义感强，短句有力（男主首选） |
| hero_boy | 早期合成种子，音色偏电（对比用） |
| girl_real | 真人小女孩·语气稳（女主） |
| girl_jie | 真人小孩姐·更俏、语速偏快 |
| news_f | 新闻主播女声·播报腔（科普旁白） |
| villain_m | 低沉男声·纪录片旁白（反派） |

注意：网关不支持 edge 那套 `rate` / `pitch`；快慢调 `speed`（0.5~2.0），
拉长停顿调 `duration_factor`（>1 变慢），情绪用 `emotion` 传 8 维向量。
`mock_tone` 是测试音，成片不要用。
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE = os.environ.get("TTS_BASE", "http://192.168.50.249:8080").rstrip("/")
TIMEOUT = 300          # 长句 + 单卡 GPU 串行排队，超时别设 10 秒以下
DEFAULT_VOICE = "news_f"

VOICES = (
    "boy_hero", "hero_boy", "girl_real",
    "girl_jie", "news_f", "villain_m", "mock_tone",
)


def _post(payload: dict, retries: int = 2) -> tuple[bytes, dict]:
    req = urllib.request.Request(
        BASE + "/tts",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    last: Exception | None = None
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                body = resp.read()
                headers = {k.lower(): v for k, v in resp.headers.items()}
                return body, headers
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")
            # 4xx 是调用方问题（音色不存在 / 参数越界），重试没有意义
            if 400 <= exc.code < 500:
                raise RuntimeError(f"TTS {exc.code}: {detail}") from exc
            last = RuntimeError(f"TTS {exc.code}: {detail}")
        except Exception as exc:      # 连接被拒、超时、worker 重启
            last = exc
        if attempt < retries:
            time.sleep(2 + attempt * 3)
    raise RuntimeError(f"TTS 请求失败（{BASE}）：{last}")


def synth(text: str, out: str | Path, voice: str = DEFAULT_VOICE,
          speed: float = 1.0, duration_factor: float = 1.0,
          emotion: dict | None = None, retries: int = 2) -> tuple[Path, float]:
    """合成一句，把网关返回的 WAV 字节写到 out。

    返回 (out 路径, 实测时长秒，来自响应头 X-Duration)。
    采样率/声道由 build.py 的 ffmpeg 步骤统一对齐到 44.1kHz 单声道。
    """
    payload: dict = {
        "text": text,
        "voice": voice,
        "speed": round(float(speed), 3),
        "duration_factor": round(float(duration_factor), 3),
        "lang": "ZH",
    }
    if emotion:
        payload["emotion"] = emotion

    body, headers = _post(payload, retries=retries)
    path = Path(out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(body)
    return path, float(headers.get("x-duration", 0.0))


def health() -> dict:
    with urllib.request.urlopen(BASE + "/health", timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Index TTS 网关命令行自检")
    ap.add_argument("text")
    ap.add_argument("out", help="输出 wav 路径")
    ap.add_argument("--voice", default=DEFAULT_VOICE, choices=VOICES)
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--duration-factor", type=float, default=1.0)
    a = ap.parse_args(argv)

    path, dur = synth(a.text, a.out, voice=a.voice,
                      speed=a.speed, duration_factor=a.duration_factor)
    print(f"OK {path}  {dur:.2f}s  {os.path.getsize(path)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
