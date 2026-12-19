# 封面成品（入库留档）

`out/` 被 gitignore，成片和封面不入库；但封面是发布跟进材料，需要能被 issue / 文档直接引用，所以单独存一份。

| 文件 | 说明 |
|---|---|
| `dongzhi/cover-dial.png` | 《冬至》圆盘版，1920×1080，对应标题「把一年切成 24 块披萨」 |
| `dongzhi/cover-plum.png` | 《冬至》梅花版（九九消寒图），1920×1080 |
| `dongzhi/preview-4x3-dial.png` | 圆盘版的 4:3 裁切预览（B 站列表缩略图效果） |
| `dongzhi/preview-4x3-plum.png` | 梅花版的 4:3 裁切预览 |
| `alphapi/cover-alphapi.png` | 《从 ESP32 到 AlphaPi》封面，1920×1080，真板实拍 + 大标题「从 ESP32 到 AlphaPi」 |
| `alphapi/preview-4x3.png` | 该封面的 4:3 裁切预览（B 站列表缩略图效果） |

重生成：`~/miniconda3/envs/vibe12/bin/python tools/make_cover.py`（改脚本里的 `html_a` / `html_b` 换文案）；AlphaPi 期用 `tools/make_cover_alphapi.py`。
裁切自检：`ffmpeg -i cover.png -vf crop=1440:1080:240:0 preview.png`。

封面必须遵守 README 的「封面安全区」规则：文字与主图形只放居中 1440 宽内，圆盘节气顺序与成片 `terms_circle` 一致（春分在正上，冬至在正左）。