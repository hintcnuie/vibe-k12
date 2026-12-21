# 封面成品（入库留档）

`out/` 被 gitignore，成片和封面不入库；但封面是发布跟进材料，需要能被 issue / 文档直接引用，所以单独存一份。

## 二十四节气系列

| 文件 | 说明 |
|---|---|
| `jieqi/cover-bili-16x9.png` | 《二十四节气的由来》B 站封面，1920×1080，圆盘新版（立春置顶、四季色块、立春红圈） |
| `jieqi/preview-4x3.png` | 该封面的 4:3 裁切预览（B 站列表缩略图效果） |
| `dongzhi/cover-dial.png` | 《冬至》B 站圆盘版，1920×1080，2026-12-22 按新圆盘规范重生成 |
| `dongzhi/preview-4x3-dial.png` | 圆盘版的 4:3 裁切预览（B 站列表缩略图效果） |
| `dongzhi/cover-douyin-9x16.png` | 《冬至大如年》抖音竖版封面，1080×1920（新圆盘，2026-12-22 重生成） |
| `dongzhi/cover-douyin-3x4.png` | 《冬至大如年》抖音竖版封面，1080×1440（新圆盘，2026-12-22 重生成） |
| `dongzhi/cover-plum.png` | 《冬至》梅花版（九九消寒图），1920×1080（不含圆盘，沿用旧档） |
| `dongzhi/preview-4x3-plum.png` | 梅花版的 4:3 裁切预览 |
| `lidong/cover-bili-16x9.png` | 《立冬》B 站封面，1920×1080，纸感主题 + 四季圈「冬」高亮（2026-12-22 补生成） |
| `lidong/preview-4x3.png` | 该封面的 4:3 裁切预览 |
| `daxue/cover-bili-16x9.png` | 《大雪·瑞雪兆丰年》B 站封面，1920×1080，kids 主题 + 小熊滑雪插画（2026-12-22 补生成） |
| `daxue/preview-4x3.png` | 该封面的 4:3 裁切预览 |
| `daxue/cover-douyin-9x16.png` | 《大雪·瑞雪兆丰年》抖音竖版封面，1080×1920（2026-12-22 补生成） |
| `daxue/cover-douyin-3x4.png` | 《大雪·瑞雪兆丰年》抖音封面 3:4，1080×1440（2026-12-22 补生成） |
| `dong/cover-3x4.png` | 《「冬」字的故事》封面，1080×1440，楷体大字 + 字形演变标签（2026-12-22 补生成） |
| `xue/cover-3x4.png` | 《「雪」字的故事》封面，1080×1440，楷体大字 + 雪花点缀（2026-12-22 补生成） |

## 其他系列

| 文件 | 说明 |
|---|---|
| `alphapi/cover-alphapi.png` | 《从 ESP32 到 AlphaPi》封面，1920×1080，真板实拍 + 大标题「从 ESP32 到 AlphaPi」 |
| `alphapi/preview-4x3.png` | 该封面的 4:3 裁切预览（B 站列表缩略图效果） |

重生成：

- 节气 B 站横版（《冬至》+《二十四节气的由来》）：`~/miniconda3/envs/vibe12/bin/python tools/make_cover.py`（文案在 `html_dongzhi` / `html_jieqi`，并自动输出 4:3 预览）
- 节气抖音竖版（《冬至大如年》）：`~/miniconda3/envs/vibe12/bin/python tools/make_cover_dongzhi_dy.py`
- 节气补齐封面（《立冬》《大雪》《「冬」字的故事》《「雪」字的故事》）：`~/miniconda3/envs/vibe12/bin/python tools/make_cover_solar.py`
- AlphaPi 期：`tools/make_cover_alphapi.py`。
- 裁切自检：`ffmpeg -i cover.png -vf crop=1440:1080:240:0 preview.png`（`make_cover.py` 已自动生成）。

封面必须遵守 README 的「封面安全区」规则：文字与主图形只放居中 1440 宽内。圆盘节气顺序与成片 `terms_circle` 一致：**从立春起、立春在正上方顺时针排 24 格（四立落在 12/3/6/9 点），春绿 / 夏粉 / 秋橙 / 冬蓝四色分区，二分二至标红，冬至落在 index 21 = 315° 左上**。旧文案「春分在正上，冬至在正左」已作废。

## NAS 归档（2026-12-22 起按期分目录）

根目录：`/Volumes/video/2026/二十四节气/`。每期一个子目录，文件名仍沿用 `<中文标题>-<类型>.<ext>`：

| NAS 文件 | 对应本地封面 / 成片 |
|---|---|
| `立冬-冬天的第一个节气/立冬-冬天的第一个节气-封面.png` | `covers/lidong/cover-bili-16x9.png` |
| `大雪-瑞雪兆丰年/大雪-瑞雪兆丰年-封面.png` | `covers/daxue/cover-bili-16x9.png` |
| `大雪-瑞雪兆丰年/大雪-瑞雪兆丰年-抖音封面-9x16.png` | `covers/daxue/cover-douyin-9x16.png` |
| `大雪-瑞雪兆丰年/大雪-瑞雪兆丰年-抖音封面-3x4.png` | `covers/daxue/cover-douyin-3x4.png` |
| `冬至的故事/冬至是一年里白天最短的一天，可古人偏偏说它最值得庆祝-封面.png` | `covers/dongzhi/cover-dial.png` |
| `冬至的故事/冬至大如年-抖音封面-9x16.png` | `covers/dongzhi/cover-douyin-9x16.png` |
| `冬至的故事/冬至大如年-抖音封面-3x4.png` | `covers/dongzhi/cover-douyin-3x4.png` |
| `二十四节气的由来/二十四节气的由来-封面.png` | `covers/jieqi/cover-bili-16x9.png` |
| `「冬」字的故事/「冬」字的故事-封面.png` | `covers/dong/cover-3x4.png` |
| `「雪」字的故事/「雪」字的故事-封面.png` | `covers/xue/cover-3x4.png` |