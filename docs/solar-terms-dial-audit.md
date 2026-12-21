# 二十四节气系列 · 圆盘画面排查与修复记录（2026-12-21）

## 结论

全系列逐一排查后，只有 **3 支视频** 真正使用了 `terms_circle` 圆盘，其他节气片不含这张“披萨图”：

| 视频 | 平台/画幅 | 是否含圆盘 | 排查结果 | 处理 |
| --- | --- | --- | --- | --- |
| 二十四节气的由来（`jieqi`） | B站横版 16:9 | 是 | 旧画面：春分置顶顺时针、四等分线 1.1px 且晚淡入、十二等分线 1.3px；横竖中线与切披萨线粗细不一致 | 已重渲并覆盖 NAS |
| 冬至的故事（`dongzhi`） | B站横版 16:9 | 是 | 同上，且冬至落在正左 270°（参考图应为立春置顶、冬至左上 315°） | 已重渲并覆盖 NAS |
| 冬至大如年（`dongzhi-dy`） | 抖音竖版 9:16 | 是 | 已在 v4 修复：立春置顶、四季色块、四等分与十二等分统一 1.6px | 无需再改 |
| 大雪 / 大雪·瑞雪兆丰年（抖音竖版） | B站横版 / 抖音竖版 | 否 | 无 `terms_circle` 画面，不涉及圆盘 | 不改 |
| 立冬 | B站横版 16:9 | 否 | 无 `terms_circle` 画面 | 不改 |
| 「冬」字的故事 | 竖版 3:4 | 否 | 无 `terms_circle` 画面 | 不改 |
| 「雪」字的故事 | 竖版 3:4 | 否 | 无 `terms_circle` 画面 | 不改 |

## 统一修法

1. **顺序与起点**：`terms_circle` 改为从立春起顺时针排 24 格，立春/立夏/立秋/立冬落在 12/3/6/9 点，春分/夏至/秋分/冬至分别在 45°/135°/225°/315°，与通行《二十四节气时间表》一致。
2. **四季色块**：24 块披萨按春绿 / 夏粉 / 秋橙 / 冬蓝填色；《节气的由来》因为旁白在“边画线边分份”，用 `quarterFill: true` 只铺四个 90° 象限，等 12/24 等分线一条条画出来，不提前漏出 24 道白缝。
3. **横竖中线粗细**：`.tc-diam .tc-spoke` 与 `.tc-m12 .tc-spoke` 统一为 `var(--ink-2)` / 1.6px，且 `.tc-diam` 开场 0.12–0.5s 快速显出；四等分截图与最终 24 格截图中横线、竖线、切披萨线同为 1.6px。
4. **细线防断**：`.tc-spoke` 保持 ≥1.35px / 28% alpha 并显式 `stroke-dasharray:none`，避免放大压缩后断续成虚线。

## 新版成片实测

| 视频 | 画幅 | 时长 | 体积 | 总码率 | md5 | 留痕抽帧 |
| --- | --- | --- | --- | --- | --- | --- |
| 二十四节气的由来（新版） | 1920×1080 / 30fps | 192.67s | 12,630,753B | 524kbps | `0fe12c7e883ae98eee464be284760ccf` | `docs/issues/solar-dial-fix/jieqi-113s.jpg`、`jieqi-128s.jpg` |
| 冬至的故事·横版（新版） | 1920×1080 / 30fps | 219.95s | 15,878,087B | 578kbps | `846abcd6a84b00fa29d868a1001e364d` | `docs/issues/solar-dial-fix/dongzhi-32s.jpg`、`dongzhi-38s.jpg` |

旧版归档校验值（覆盖前）：

- 二十四节气的由来：192.45s / 12,141,003B / md5 `e1f11eed2e77dccbfc00dd8ee72de812`
- 冬至的故事·横版：219.95s / 14,730,850B / md5 `bc0e5fe11f9ec584ff4935e3848d631b`

## 复现与更新方法

```bash
cd /Users/think/Documents/dev/vibe12
# 横版冬至：复用旧工程 20 段配音，不重配 TTS
mkdir -p out/dongzhi/audio
cp /Users/think/Documents/dev/vibe-k12/out/dongzhi/audio/seg_*.wav out/dongzhi/audio/
~/miniconda3/envs/vibe12/bin/python engine/build.py content/dongzhi.json --skip-tts

# 二十四节气的由来：旧分段配音未留在工程内，用本机 TTS 重新合成 boy_hero
TTS_BASE=http://127.0.0.1:8080 ~/miniconda3/envs/vibe12/bin/python engine/build.py content/jieqi.json --skip-render
rm -rf out/jieqi/frames out/jieqi/snaps
~/miniconda3/envs/vibe12/bin/python engine/build.py content/jieqi.json --skip-tts
```

> 注意：重渲前必须删 `out/<id>/frames`，否则 build 会复用已渲旧帧；`jieqi` 重配后时间轴由 192.45s 变为 192.67s（同音色 `boy_hero`，只差 0.22s），平台替换时以新文件为准。

## 封面同步重生成（2026-12-22）

旧封面仍按「春分置顶、冬至正左 270°、带 0/90/180/270 刻度」绘制，与修复后的成片圆盘矛盾，已全部重做：

| 封面 | 本地文件 | 规格 / 校验 | NAS 归档 |
| --- | --- | --- | --- |
| 《二十四节气的由来》B 站封面 | `covers/jieqi/cover-bili-16x9.png`（4:3 预览 `covers/jieqi/preview-4x3.png`） | 1920×1080 / md5 `1daf4de4f7e1113ba56003f5f485ab5f` | `/Volumes/video/2026/二十四节气/二十四节气的由来/二十四节气的由来-封面.png` |
| 《冬至》B 站封面（圆盘版） | `covers/dongzhi/cover-dial.png`（4:3 预览 `covers/dongzhi/preview-4x3-dial.png`） | 1920×1080 / md5 `b75a4f99581b503d5832bd736b8584e2` | `/Volumes/video/2026/二十四节气/冬至的故事/冬至是一年里白天最短的一天，可古人偏偏说它最值得庆祝-封面.png` |
| 《冬至大如年》抖音封面 9:16 | `covers/dongzhi/cover-douyin-9x16.png` | 1080×1920 / md5 `90b1f5bdf847bc5f7c1eae16d84ccc60` | `/Volumes/video/2026/二十四节气/冬至的故事/冬至大如年-抖音封面-9x16.png`（已校验一致） |
| 《冬至大如年》抖音封面 3:4 | `covers/dongzhi/cover-douyin-3x4.png` | 1080×1440 / md5 `732f35293e37845a1f37395467bb4466` | `/Volumes/video/2026/二十四节气/冬至的故事/冬至大如年-抖音封面-3x4.png`（已校验一致） |

- `tools/make_cover.py` 已重写：ROOT 改为本仓库，圆盘改新规范（立春置顶、四季色块、二分二至红字、四立等粗线，冬至 index 21 = 315° 左上），一次生成《冬至》与《二十四节气的由来》两张 B 站封面及 4:3 预览；文案/版式见 `html_dongzhi` / `html_jieqi`。
- 抖音竖版封面用 `tools/make_cover_dongzhi_dy.py` 重跑，输出与上次一致。
- `covers/README.md` 已更新文件清单、重生成命令、新圆盘规范与 NAS 归档对照。B 站两期旧封面（冬至 `6307b5e4…`、节气由来 `34fba28a…`）由新版替换；冬至 BV1ogCsz9EM1 公开接口已确认新封面 `9081898f…`。

## NAS 目录整理（2026-12-22）

`/Volumes/video/2026/二十四节气/` 由平铺改为按「期」一个子目录（与 `/Volumes/video/2026/单片机/第N期-…/` 同一归档习惯），原有 8 支视频 + 4 张旧封面全部移动，移动前后 md5 逐一核对一致：

```text
/Volumes/video/2026/二十四节气/
├── 立冬-冬天的第一个节气/
│   ├── 立冬-冬天的第一个节气.mp4
│   └── 立冬-冬天的第一个节气-封面.png            # 2026-12-22 补生成 1920×1080（covers/lidong/cover-bili-16x9.png）
├── 大雪-瑞雪兆丰年/
│   ├── 大雪-瑞雪兆丰年.mp4
│   ├── 大雪-瑞雪兆丰年-封面.png                  # 2026-12-22 补生成 1920×1080（covers/daxue/cover-bili-16x9.png）
│   ├── 大雪-瑞雪兆丰年-抖音竖版.mp4
│   ├── 大雪-瑞雪兆丰年-抖音封面-9x16.png         # 2026-12-22 补生成 1080×1920（covers/daxue/cover-douyin-9x16.png）
│   └── 大雪-瑞雪兆丰年-抖音封面-3x4.png          # 2026-12-22 补生成 1080×1440（covers/daxue/cover-douyin-3x4.png）
├── 冬至的故事/
│   ├── 冬至是一年里白天最短的一天，可古人偏偏说它最值得庆祝.mp4
│   ├── 冬至是一年里白天最短的一天，可古人偏偏说它最值得庆祝-封面.png
│   ├── 冬至大如年-抖音竖版.mp4
│   ├── 冬至大如年-抖音封面-9x16.png
│   └── 冬至大如年-抖音封面-3x4.png
├── 二十四节气的由来/
│   ├── 二十四节气的由来.mp4
│   └── 二十四节气的由来-封面.png
├── 「冬」字的故事/
│   ├── 「冬」字的故事.mp4
│   └── 「冬」字的故事-封面.png                   # 2026-12-22 补生成 1080×1440（covers/dong/cover-3x4.png）
└── 「雪」字的故事/
    ├── 「雪」字的故事.mp4
    └── 「雪」字的故事-封面.png                   # 2026-12-22 补生成 1080×1440（covers/xue/cover-3x4.png）
```

- 缺失封面统一用 `tools/make_cover_solar.py` 生成：立冬用纸感主题 + 四季圈「冬」高亮；大雪用 kids 主题 + `assets/daxue/cover-bear.png`（含 B 站 16:9、抖音 9:16 / 3:4）；「冬」「雪」用 kids 主题楷体大字 3:4 封面。
- 移动前视频 md5：大雪横版 `2ebf415f…`、大雪抖音 `f5111e35…`、立冬 `f10ca64a…`、节气由来 `0fe12c7e…`、冬至横版 `846abcd6…`、冬至抖音 `297abc38…`、冬字 `98df00ae…`、雪字 `eaafcbce…`；移动后全部一致。
- 文档同步：`README.md` 增加「NAS 归档（二十四节气系列）」目录表；`docs/dongzhi-douyin-publish.md` 的横版路径改为 `二十四节气/冬至的故事/…`；`covers/README.md` 增加补齐封面清单与 NAS 对照。