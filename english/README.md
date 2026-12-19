# English 系列 · 课本跟读视频

和 `content/*.json` 那条「自己画界面」的生产线并列的第二条线：**直接把课本页照片当底片，
只做镜头跟随 + 字幕条**，产出一条能跟着念的课文对话视频。

适用于人教版英语课本的 Let's talk / Look and say / Let's learn / Read and write / Read and answer 等板块。

## 为什么单开一条线

2026-12 做第五单元 Weather 时，先按主线做了「城市卡 + 聊天气泡 + 进度条」的自绘界面版，
孩子反馈**「界面改动有点多，看着陌生」**。课本页本身就有排版、气泡、插图、贴纸，
孩子认的是那一页，所以新系列一律：

- 底片 = 课本页原图（不做重绘、不做抠图重排）
- 动效只有两件事：镜头缓推到当前说话人/当前卡片，底部一条字幕条

## 系列结构

```
english/
├── README.md                    # 本文件：系列规范，做新一期照这里抄
└── unit5-weather/               # 人教版 五上 Unit 5 Weather（横版 16:9，294s，59 句）
    ├── dialogue.json            # 剧本：每句 sec/speaker/lang/en/zh/focus（+ 镜头坐标在 build_book.py）
    ├── overlay.html             # 字幕条模板（白底卡 + 说话人 pill + 英/中双行）
    ├── synth.py                 # 调 TTS Gateway 合成，写 build/audio/*.wav 与 audio.json
    ├── build_book.py            # 课本页母版 → 逐句 zoompan → 字幕叠加 → 拼音频出片
    ├── make.sh                  # 一键：synth.py → build_book.py
    ├── pages/                   # 课本页底片（2400px 宽 JPG；原始 HEIC 另存本机）
    ├── 对话稿.md                # 给家长/老师看的成稿：59 句表格 + 音色 + 句型清单
    └── build/  out/             # 中间产物与成片（.gitignore，不入库）
```

## 新做一期：照着这十条抄

### 1. 台词先"补全"，再谈排版

课本上替换句型只给一组范例，必须逐条展开成完整问答，**一句一条，不许漏**：

- Look and say 六城市 → 6 组「问天气 / 答天气」
- Let's learn 五城市 → 5 条完整句（含天气词 + 温度）
- 看图问答四城 → 4 组「Look at this photo. What's the weather like in X? / It's …」
- 天气 × 活动四组 → 4 条「On … days, we can …」

### 2. 手写笔记不进内容，但可以留在画面里

课本上的铅笔字（Sun→Sunny、10/ten、酷/温暖、"悉尼"）一律不读、不写进字幕；
画面既然是原图，笔记就自然还在——孩子看到的是自己的书。

### 3. 底片：课本页 → 4K 母版用 cover 裁切

```bash
ffmpeg -i pages/IMG_8083.jpg \
  -vf "scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160" master/8083.png
```

用 cover 不用 contain：contain 会在两侧补大白边，满屏感全丢。

### 4. 镜头：每句给一个页面归一化坐标

`build_book.py` 里按板块列坐标表（`CITY84` / `COL85` / `CITY86` / `ACT87` / `CALL_AT`），
坐标是**相对课本页**的 (x, y, z)，不是相对画布。要点：

- 同一句里 `focus` 决定看哪张卡，`speaker` 决定看谁
- **长句气泡单独放宽**：John 那句横跨半个页面，`z` 从 1.35 降到 1.24，否则句子会被切边
- 气泡坐标往上抬 0.05，避开底部字幕条

### 5. 镜头 0.55 秒内到位，然后静止（关键，别全程匀速推拉）

`SETTLE = 0.55`：位移在 0.55 秒内完成，之后整句不动。
早期版本用「整段时间线性插值」，一句话念完了镜头还在半路，看上去就是**语音和画面对不上**。

### 6. 语速 90%

`synth.py` 里 `speed = 0.90`。小学生跟读，0.94 还是嫌快。

### 7. 停顿：句间 1–2 秒，替换段更宽

| 场景 | 留白 |
|---|---|
| 普通句间 | 1.0s |
| 城市/图片/活动逐条替换段 | 1.35s |
| 换小节 | 1.8s |
| 问句之后（等孩子反应） | 再 +0.5s |

实测句间空档落在 1.2–2.0 秒。纯语音 ~232 秒的稿子，成片做到 294 秒。

### 8. 字幕条：白底卡 + 说话人 pill + 英中双行

- 英文 46px（长句 37px），中文 27px，说话人用小圆点标签
- 默认贴底；**明信片/正文在页面中部的板块把字幕移到顶部**（`overlay.html` 的 `body.top`），否则盖住正文
- 字幕条用 Playwright 渲成透明 PNG，再 overlay，不靠 ffmpeg 的 drawtext（避免中文字体坑）

### 9. 音色分工（TTS Gateway，192.168.50.249:8080）

| 角色 | 音色 |
|---|---|
| 中文旁白 | `girl_english_gentle` |
| 课文里的女孩 / 女声提问 | `girl_english_gentle`（只在对话里真有女孩时用） |
| 普通男声（爸爸等） | `man_english_nanshen` |
| 其他男孩角色 | `boy_sunny_nanhai` / `boy_linjia_nanhai` / `boy_excited_xingfen_nan` |

注意 `engine/tts_index.py` 里 lang 写死 ZH，本系列用 `synth.py` 直接 POST `/tts`（body 带
text/voice/speed/lang），响应头 `x-duration` 给实测秒数，输出 24000Hz 单声道，工程侧重采样 48k。

### 10. 交付前收尾三件

1. 响度统一：`loudnorm=I=-16:TP=-1.5`（网关原始音约 -21dB，偏小）
2. 抽帧核对：逐板块各取一帧，确认"当前字幕 ↔ 当前气泡/卡片"对得上
3. 出片规格：1920×1080 / 30fps / h264 + AAC 48k stereo / `+faststart`

## 一键复现

```bash
cd english/unit5-weather
./make.sh                 # 网关配音 + 渲染 + 出片 → out/unit5-weather.mp4

# 只验管线（不通网关也行，需已有 build/audio.json）
LIMIT=4 ~/miniconda3/envs/vibe12/bin/python build_book.py
```

依赖：conda 环境 `vibe12`（Playwright + Chromium，见根 README「安装」）、ffmpeg。

## 下一期待办

- 单元扩展：Unit 6 等新单元按同样结构建 `english/unitX-xxx/`
- 可选增强：手写笔记可加半透明遮罩（现在保留原图笔记）