# 二十四节气 · 小寒

- 成片：`out/xiaohan/S99-xiaohan.mp4`（1920×1080 · 30fps · H.264 High + AAC 44.1kHz 2ch · 289.30s = 4:49.3 · 20.3MB / 20,321,535B，faststart 合规，sha256 `d7b06357584e972119d508085597689579230829dfc5bec7e86cd07c55ef974d`）
- 剧本：`content/xiaohan.json`（由 `tools/gen_xiaohan.py` 生成，15 屏 / 1216 字 / IndexTTS `boy_hero` speed 1.0）
- 联系表：`out/xiaohan/sheet.jpg`；对话稿：`docs/xiaohan-dialogue.md`；B 站资料：`docs/xiaohan-bili.md`
- 封面：`covers/xiaohan/cover-bili-16x9.png`（1920×1080，16:9，冰蓝雪景配色 + 小寒三候/腊八粥动画风插画 `assets/xiaohan/images/cover-sanhou.png`）、`covers/xiaohan/preview-4x3.png`
- 资料源：用户提供的 9 张节气资料图（`assets/xiaohan/src/`）＋ 圭表资料 `/Users/think/Documents-Local/dev/guibiao-beijing-solar-terms`（`圭表与二十四节气-ThreeJS互动演示.html`，在线：https://www.zwchen.com/guibiao/ ）
- 发布状态：**已投稿，B 站审核中**（2027-01-02 11:54，BV1XcmTzrEAn：上传与 360P～1080P 转码完成，稿件审核中）
- GitHub issue：见本次提交末尾 `Refs #N`

## 15 屏结构

| # | 模板 | 内容 | 起点 / 时长 |
|---|---|---|---|
| 01 | `cover` | 封面「小寒」；小鹿捧腊八粥插图，旁白入题“一年里最冷的日子到了” | 0.80s / 11.0s |
| 02 | `statement` | 太阳黄经 285°、1 月 6 日前后；“小寒”是还没冷到极点 | 11.82s / 21.7s |
| 03 | `terms_circle` | 二十四节气圆盘：小寒是第 23 个节气、冬季第 5 个节气 | 33.50s / 13.8s |
| 04 | `guibiao_clip` | 小寒专属圭表 360 帧动画：λ 270°→285°，北京正午影长 153.68mm、太阳高度 27.5° | 47.29s / 22.4s |
| 05 | `bigchar` | 「寒」字拆解：宀（屋顶）＋ 草 ＋ 人 ＋ 冫（两点冰） | 69.72s / 15.9s |
| 06 | `glyph` | 「寒」金文：房舍、屋外结冰、屋里铺草 | 85.65s / 16.7s |
| 07 | `glyph` | 「寒」小篆演变 | 102.30s / 8.3s |
| 08 | `glyph` | 「寒」楷书，引申出贫寒、心寒、梅花香自苦寒来 | 110.62s / 20.1s |
| 09 | `quote` | 元稹《咏廿四气诗·小寒十二月节》全诗（竖排＋梅枝图） | 130.77s / 20.6s |
| 10 | `statement` | 诗意：小寒连大吕、春冬正月交；带出喜鹊垒巢、野鸡鸣叫物候 | 151.37s / 22.6s |
| 11 | `food` | 腊月小寒老习俗：腊祭、三九、储冰、腊八 | 174.01s / 24.6s |
| 12 | `food` | 腊八粥来历：佛、周、明、民；八样主料 | 198.57s / 23.7s |
| 13 | `food` | 各地腊八粥：北京、陕北、老南京、苏州 | 222.29s / 23.9s |
| 14 | `food` | 腊八粥好彩头：红枣花生、核桃、桂圆、栗子 | 246.22s / 20.2s |
| 15 | `card` | 小寒三件事小结：黄经 285°、北京影长 153.68mm、寒字结构 | 266.42s / 20.3s |

## 圭表动画与数据

- 新建 `tools/capture_xiaohan_guibiao.py`：用 Playwright 无头 Chromium 打开本地 `圭表与二十四节气-ThreeJS互动演示.html`，按 1600×900 隐藏工具栏 CSS 截 360 帧（12s / 30fps），前 65% 时间 λ 从 270° 线性走到 285°，后 35% 定格 285°，输出 `assets/xiaohan/clip/f_0000.webp … f_0359.webp`（约 23.6MB）。
- 数值来自互动页 λ=285° 实时读数：赤纬 −22.60°、直射南纬 22.60°、北京（φ=39.9042°N）正午太阳高度 27.50°；表高 80mm 时影长 153.68mm（朝北），夏至 23.64mm，约 6.5 倍；冬至 159.36mm。
- 小寒专属帧放在 `assets/xiaohan/clip/`，`engine/build.py` 会复制为 `out/xiaohan/assets/clip/`，`guibiao_clip` 模板直接读取。

## 模板与版式修正

- `templates/scenes.js`：`terms_circle` 根 class 改为 `tc tc-circle`，避免被后定义的实时转码模板同名 `.tc` 样式污染；`food` 模板支持 `tight` 标记。
- `templates/style.css`：追加 `.tc-circle` 作用域规则恢复圆盘布局与实线外环；新增 `.fd.tight .fd-note{transform:translateY(-26px)}` 用于第 12 屏长备注上移；补充 `guibiao_clip` 所需 `.gbclip` / `.gbc-*` 样式。
- 逐屏 `engine/snap.py` 复核：封面插图下移避免压字幕；第 12/13 屏卡片描述压成单行；第 15 屏第 2 条精简为“圭表影长：北京小寒 153.68 毫米”；第 12 屏八样主料备注上移，字幕不再贴边。

## 复核与复现

```bash
cd /Users/think/Documents/dev/vibe12
~/miniconda3/envs/vibe12/bin/python tools/gen_xiaohan.py
~/miniconda3/envs/vibe12/bin/python tools/capture_xiaohan_guibiao.py
~/miniconda3/envs/vibe12/bin/python engine/tts_review.py content/xiaohan.json
# 先确认 Mac Mini 的 TTS 网关健康：curl -s http://127.0.0.1:8080/health
TTS_BASE=http://127.0.0.1:8080 ~/miniconda3/envs/vibe12/bin/python engine/build.py content/xiaohan.json
~/miniconda3/envs/vibe12/bin/python tools/make_dialogue_md.py xiaohan
~/miniconda3/envs/vibe12/bin/python tools/check_video.py out/xiaohan/S99-xiaohan.mp4
```

校验结果：`tools/check_video.py` 通过（faststart True、H.264 High 1920×1080 30fps、AAC 44.1kHz 2ch）；总时长 289.30s（4:49）；`ffmpeg -v error -i ... -f null -` 完整解码无报错；配音全部来自 Mac Mini M4 本机 TTS Gateway（IndexTTS 2.5 MLX，`boy_hero`）。
