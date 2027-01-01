# 二十四节气的由来 · v2（圭表增补版）

- 成片：`out/jieqi/S02-jieqi.mp4`（1920×1080 · 30fps · H.264 High + AAC 44.1kHz 2ch · 321.17s · 21.6MB，faststart 合规）
- 剧本：`content/jieqi.json`（由 `tools/gen_jieqi.py` 生成，16 屏 / 1394 字 / IndexTTS `boy_hero`）
- 联系表：`out/jieqi/sheet.jpg`；对话稿：`docs/jieqi-dialogue.md`
- 资料源：`/Users/think/Documents-Local/dev/guibiao-beijing-solar-terms`（git repo `hintcnuie/guibiao-beijing-solar-terms`）
  - `deliverables/一根竿子量出四季-圭表科普.md`
  - `deliverables/圭表与二十四节气-ThreeJS互动演示.html`（在线：https://www.zwchen.com/guibiao/ ）
  - `deliverables/圭表-北京刻度计算表.csv`
- v1 留档：`out/jieqi/archive/S02-jieqi-v1.mp4`（192.7s）、`out/jieqi/archive/audio-v1/`
- 发布状态：**已人工审核通过并更新 B 站**（2027-01-02）：[BV19x1XzNEM7](https://www.bilibili.com/video/BV19x1XzNEM7/)
- NAS 备份：`/Volumes/video/2026/二十四节气/二十四节气的由来/S02-jieqi-二十四节气的由来.mp4`（v2，sha256 `cf2607c526bf95d36e2c5bea4ec5a4a5f80f1a4ffb67dc4c32c499088e2a19a0`）；v1 留档同目录 `S02-jieqi-二十四节气的由来-v1.mp4`
- GitHub issue：[#56](https://github.com/hintcnuie/vibe-k12/issues/56)

## v1 → v2 改了什么

在保留 v1 的“长江黄河 → 水边生活 → 黄河流域 → 地球公转/黄道 → 360°÷24=15° → 节气圆盘 → 节气分组 → 节气歌”主线的基础上，插入 6 屏圭表内容，并把结尾卡片补上圭表要点：

| # | 模板 | 内容 | 起点 / 时长 |
|---|---|---|---|
| 01 | `cover` | 封面；旁白加入“一根竿子和一把尺子”引子 | 0.80s / 15.0s |
| 02 | `statement` | 长江 · 黄河，祖先傍水而居（v1） | 15.77s / 15.9s |
| 03 | `food` | 水边生活的好处：衣食住行（v1） | 31.72s / 22.4s |
| 04 | `statement` | 黄河流域，从劳作中总结出二十四节气（v1） | 54.10s / 18.5s |
| 05 | `statement` | **新增**：夏至正午影子最短、冬至正午影子最长 | 72.57s / 20.5s |
| 06 | `formula` | **新增**：圭表 = 表（竖直的竿）+ 圭（朝北的尺） | 93.07s / 19.6s |
| 07 | `figure` | **新增**：3D 打印北京版圭表实物（`assets/images/print-3d-clean.jpg`） | 112.70s / 19.2s |
| 08 | `guibiao_scale` | **新增**：等距刻度 vs 北京真实刻度（夏至 23.64 / 秋分 66.90 / 冬至 159.36 mm，H=80mm，φ=39.9°N） | 131.91s / 20.1s |
| 09 | `guibiao_clip` | **新增**：Three.js 互动演示 360 帧动画（地球公转 + 24 节气 + 右图圭表影长 + 底部影长曲线；360 帧按 20fps 放 18s，贴合 19.2s 旁白） | 152.05s / 19.2s |
| 10 | `statement` | 地球公转 · 黄道 · 360°（v1，旁白衔接圭表） | 171.26s / 15.9s |
| 11 | `statement` | 360° ÷ 24 = 15°，每 15° 一个节气（v1，旁白加入“古人用圭表定出冬至和夏至”） | 187.17s / 22.6s |
| 12 | `terms_circle` | 黄道二十四节气圆盘（v1） | 209.75s / 28.0s |
| 13 | `food` | 二十四节气的分组（v1） | 237.71s / 21.9s |
| 14 | `quote` | 节气歌（v1） | 259.65s / 11.7s |
| 15 | `timeline` | **新增**：三千年接力（周公测影 → **太初历** → 一行测影 → 郭守敬），高亮《太初历》首次把二十四节气写进历法 | 271.34s / 24.2s |
| 16 | `card` | 小结升级：圭表定义 + 24 节气 = 公转轨道 24 位置 + 节气歌 | 295.52s / 23.0s |

## 复用素材与实现

- 复用 `assets/guibiao/`：`images/print-3d-clean.jpg` 与 `clip/f_0000.webp … f_0359.webp`（360 帧）；在 `content/jieqi.json` 的 `meta.base_id = "guibiao"`，`engine/build.py` 会自动把 `assets/guibiao` 复制到 `out/jieqi/assets`。
- 模板复用 `templates/scenes.js` 已有 `formula` / `figure` / `guibiao_scale` / `guibiao_clip` / `timeline` / `card`，未改公共模板。
- 新增 `tools/gen_jieqi.py`，`content/jieqi.json` 可复现生成。
- 配音统一走 Mac Mini M4 的 TTS Gateway（`127.0.0.1:8080`，IndexTTS 2.5 MLX，`boy_hero` speed 1.0）；16 屏全部重配。`tts-review.md` 审核结果：0 句需复核。
- 结尾卡片在首版试渲时发现三条要点换行顶到字幕，已精简为单行文案并只重渲第 16 屏（795 帧）后重新编码；`sheet.jpg` 与成片已同步更新。

## 复核与复现

```bash
cd /Users/think/Documents/dev/vibe12
~/miniconda3/envs/vibe12/bin/python tools/gen_jieqi.py
~/miniconda3/envs/vibe12/bin/python engine/tts_review.py content/jieqi.json
# 先确认 Mac Mini 的 TTS 网关健康：curl -s http://127.0.0.1:8080/health
TTS_BASE=http://127.0.0.1:8080 ~/miniconda3/envs/vibe12/bin/python engine/build.py content/jieqi.json
~/miniconda3/envs/vibe12/bin/python tools/make_dialogue_md.py jieqi
~/miniconda3/envs/vibe12/bin/python tools/check_video.py out/jieqi/S02-jieqi.mp4
```

校验结果：`tools/check_video.py` 通过（`faststart: True`、H.264 High 1920×1080 30fps、AAC 44.1kHz 2ch）；总时长 321.17s（5:21），混音峰值 -1.0 dBFS。关键帧见 `docs/issues/jieqi-guibiao-v2/`。

## B 站更新与 NAS 归档（2027-01-02）

- 平台：哔哩哔哩 BV19x1XzNEM7（原 v1 2026-11-30 发布），在创作中心编辑页「更换视频」上传 v2，审核通过后更新。
- 标题：`不只是背节气歌：古人用圭表量出二十四节气，5 分钟讲清由来`
- 简介：841 字（v2 改动说明 + 资料链接 + 16 段章节时间 + 适合人群）
- 分区/标签/创作声明/封面：沿用原稿件（知识 / 二十四节气等 / 含AI生成内容 / 原圆盘封面）
- 更新后公开 API 校验：`code=0`、`state=0`、`duration=322`、标题与 841 字简介均已生效。
- NAS 归档：`/Volumes/video/2026/二十四节气/二十四节气的由来/S02-jieqi-二十四节气的由来.mp4`（v2，22MB，sha256 与本地成片一致）；旧版保留为同目录 `S02-jieqi-二十四节气的由来-v1.mp4`（12MB）。
