# 二十四节气 · 小寒

- 成片（横版）：`out/xiaohan/S99-xiaohan.mp4`（1920×1080 · 30fps · H.264 High + AAC 44.1kHz 2ch 192k · 289.30s = 4:49.3 · 19,900,622B / 19.0MB，faststart 合规，sha256 `61bcdaf693ef8a9302c3ffaad764e833c995f30b9a50b53942b0bde4df3621b9`，md5 `d187667b93624e4fc5b34349c51a42ad`）
- 成片（抖音竖版）：`out/xiaohan-dy/S99-xiaohan-dy.mp4`（1080×1920 · 30fps · 289.29s = 4:49 · H.264 High + AAC 44.1kHz 2ch 192k · 20,774,720B / 19.8MB · faststart · sha256 `3b27a09be5cce6b7d30d3f55e80ad4c8af085c14426f7b906357433daf8591e5`，md5 `94dcba7309e2e2fd87540ed621f45271`）
- 成片（头条封装）：`out/xiaohan/toutiao/S99-xiaohan-toutiao.mp4`（1920×1080 · H.264 copy + AAC 48kHz 2ch 192k · 289.30s · 19,908,549B，md5 `7e28f25816f41952383dda9c42ba9064`，sha256 `0f6a893539a9fc021e5ba0c2aa6f1089f9c34f679c32a0159a4728d1cd832279`）
- 剧本：`content/xiaohan.json`（横版，15 屏 / 1216 字 / IndexTTS `boy_hero` speed 1.0）；`content/xiaohan-dy.json`（抖音竖版，`id=xiaohan-dy`、1080×1920、`layout=douyin`、`base_id=xiaohan`，15 屏，复用同一套配音）
- 联系表：`out/xiaohan/sheet.jpg`；对话稿：`docs/xiaohan-dialogue.md`；B 站资料：`docs/xiaohan-bili.md`；抖音资料：`docs/xiaohan-douyin-publish.md`；头条资料：`docs/xiaohan-toutiao-publish.md`
- 封面：`covers/xiaohan/cover-bili-16x9.png`（1920×1080，16:9，1,236,412B，md5 `6fe7dc7ee7169a7fd46dc8701efb364f`，冰蓝雪景配色 + 小寒三候/腊八粥动画风插画）、`covers/xiaohan/preview-4x3.png`；抖音 9:16 `covers/xiaohan/cover-douyin-9x16.png`（1,637,627B，md5 `b2d953dcba97bf31df3fda40bb1ee24b`）、抖音 3:4 `covers/xiaohan/cover-douyin-3x4.png`（961,144B，md5 `f0ecfa0d72c0989e7226d30b3dbf5c10`）、头条 16:9 `covers/xiaohan/toutiao-16x9.png`（720,962B，md5 `1e3724646de0102ac4426a1aaf7d8fd6`）
- 首屏：横版与抖音竖版均为整图封面（`cover` 模板新增 `full` 分支与 `hideSub` 隐藏字幕）；横版用 `assets/xiaohan/images/cover-bili-16x9.png`，竖版用 `assets/xiaohan/images/cover-douyin-9x16.png`
- 资料源：用户提供的 9 张节气资料图（`assets/xiaohan/src/`）＋ 圭表资料 `/Users/think/Documents-Local/dev/guibiao-beijing-solar-terms`（`圭表与二十四节气-ThreeJS互动演示.html`，在线：https://www.zwchen.com/guibiao/ ）
- 发布状态：**B 站已投稿（旧首屏版，审核中）**（2027-01-02 11:54，BV1XcmTzrEAn：上传与 360P～1080P 转码完成，稿件审核中）；新首屏横版已重渲染，待人工审核后替换 B 站源文件
- GitHub issue：见本次提交末尾 `Refs #N`

## 15 屏结构

| # | 模板 | 内容 | 起点 / 时长 |
|---|---|---|---|
| 01 | `cover` | 首屏整图封面（横版 16:9 冰蓝封面 / 抖音竖版 9:16 封面），隐藏字幕；旁白入题“一年里最冷的日子到了” | 0.80s / 11.0s |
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

- `templates/scenes.js`：`terms_circle` 根 class 改为 `tc tc-circle`，避免被后定义的实时转码模板同名 `.tc` 样式污染；`food` 模板支持 `tight` 标记；`cover` 模板新增 `p_.full` 分支，首屏只渲染整图 `<img class="cv-full">`。
- `templates/style.css`：追加 `.tc-circle` 作用域规则恢复圆盘布局与实线外环；新增 `.fd.tight .fd-note{transform:translateY(-26px)}` 用于第 12 屏长备注上移；补充 `guibiao_clip` 所需 `.gbclip` / `.gbc-*` 样式；新增 `.cover.full` 整图封面规则；`body.douyin` 下为 `.cover.full` 铺满 1080×1920、`.gbc-frame` 缩到 1000×562 并居中。
- `templates/player.html`：字幕渲染支持 `scene.props.hideSub`，首屏整图封面时隐藏底部字幕，避免与封面自带文字重叠。
- `tools/gen_xiaohan.py`：横版首屏 props 改为 `{"full":"assets/images/cover-bili-16x9.png","hideSub":True}`；同时生成 `content/xiaohan-dy.json`（竖版 1080×1920，首屏 9:16 整图，引文屏去掉梅枝插图）。
- `tools/make_cover_xiaohan.py`：生成 B 站封面后同步复制到 `assets/xiaohan/images/cover-bili-16x9.png`。
- `tools/make_cover_xiaohan_platforms.py`（新增）：复用 `cover-sanhou.png` 与冰蓝雪景配色，生成抖音 9:16 / 3:4 与头条 16:9 封面，并把 9:16 复制到 `assets/xiaohan/images/cover-douyin-9x16.png`。
- 逐屏抽帧复核：横版首屏整图显示正确且无字幕；竖版首屏用 `position:fixed` 铺满 1920 高，顶部「小寒」与底部标签完整；竖版第 4 屏圭表帧盒与说明完整落在 1080 宽内；其余竖版屏排版正常。

## 复核与复现

```bash
cd /Users/think/Documents/dev/vibe12
~/miniconda3/envs/vibe12/bin/python tools/gen_xiaohan.py
~/miniconda3/envs/vibe12/bin/python tools/make_cover_xiaohan.py
~/miniconda3/envs/vibe12/bin/python tools/make_cover_xiaohan_platforms.py
~/miniconda3/envs/vibe12/bin/python tools/capture_xiaohan_guibiao.py
~/miniconda3/envs/vibe12/bin/python engine/tts_review.py content/xiaohan.json
# 先确认 Mac Mini 的 TTS 网关健康：curl -s http://127.0.0.1:8080/health
# 横版（配音已完成时可加 --skip-tts）
TTS_BASE=http://127.0.0.1:8080 ~/miniconda3/envs/vibe12/bin/python engine/build.py content/xiaohan.json --skip-tts
# 抖音竖版：复用横版 seg_00..14.wav（先复制到 out/xiaohan-dy/audio/）
~/miniconda3/envs/vibe12/bin/python engine/build.py content/xiaohan-dy.json --skip-tts
# 头条封装：视频流直接复制，音频转 48kHz 192k
ffmpeg -i out/xiaohan/S99-xiaohan.mp4 -c:v copy -c:a aac -b:a 192k -ar 48000 -ac 2 \
  -movflags +faststart -y out/xiaohan/toutiao/S99-xiaohan-toutiao.mp4
~/miniconda3/envs/vibe12/bin/python tools/make_dialogue_md.py xiaohan
~/miniconda3/envs/vibe12/bin/python tools/check_video.py out/xiaohan/S99-xiaohan.mp4
```

校验结果：横版 `tools/check_video.py` 通过（faststart True、H.264 High 1920×1080 30fps、AAC 44.1kHz 2ch）；总时长 289.30s（4:49）；`ffmpeg -v error -i ... -f null -` 完整解码无报错；配音全部来自 Mac Mini M4 本机 TTS Gateway（IndexTTS 2.5 MLX，`boy_hero`）。竖版与头条版均通过完整解码；`check_video.py` 的 44.1kHz 规则只针对 B 站，头条版 48kHz 按平台要求不套用该规则。
