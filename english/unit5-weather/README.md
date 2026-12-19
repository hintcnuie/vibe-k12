# 第五单元 Weather · 跟读对话视频

人教版 PEP 英语 五年级上册 Unit 5 Weather。6 张课本照片 → 59 句完整对话 → 294 秒跟读视频。

- 成片：`out/unit5-weather.mp4`（1920×1080 / 30fps / H.264 + AAC / 4 分 54 秒 / `+faststart`，不入库，本机另行留存）
- 对话稿：`对话稿.md`（59 句表 + 音色 + 句型清单 + 六城市与明日天气数据）
- 系列规范：见上层 [`english/README.md`](../README.md)

## 板块与句数

| 板块 | 课本页 | 句数 | 镜头做法 |
|---|---|---|---|
| 片头旁白 | IMG_8083 | 2 | 整页轻推 |
| Let's talk | IMG_8083 | 7 | 按 7 个气泡逐个对准（`CALL_AT`），长句放宽到 z=1.24 |
| Look and say | IMG_8084 | 12 | 六城市卡（北京/伦敦/多伦多/悉尼/新加坡/莫斯科） |
| Let's learn | IMG_8085 | 10 | 五列城市天气（z=1.85） |
| 看图问答 | IMG_8086 | 8 | 四城（哈尔滨/桂林/武汉/广州） |
| 天气 × 活动 | IMG_8087 | 8 | 四张活动图（sunny/cloudy/rainy/snowy） |
| 明信片 | IMG_8088 | 6 | 近整页，**字幕移到顶部**避免盖正文 |
| 读后问答 | IMG_8088 | 4 | 同上 |
| 片尾旁白 | IMG_8088 | 2 | 整页 |

## 复现

```bash
cd english/unit5-weather
./make.sh                      # 网关配音 → 渲染 → 出片
LIMIT=4 ~/miniconda3/envs/vibe12/bin/python build_book.py   # 只验管线，不出整片
```

`make.sh` 里两步：`synth.py`（POST 到 TTS Gateway，写 `build/audio/*.wav` 与 `build/audio.json`）→
`build_book.py`（课本页母版 → 逐句 zoompan → 字幕 PNG overlay → 拼音频）。

## 素材

`pages/IMG_8083–8088.jpg` 是从原始 HEIC 转出的 2400px 宽 JPG（原始 3021×2473 HEIC 在本机
`Desktop-Local/12/English/`）。要重出时若换用更高分辨率原图，直接覆盖 `pages/` 同名文件即可。

## 关键参数（改节奏时只动这几个）

| 参数 | 位置 | 现值 |
|---|---|---|
| 语速 | `synth.py` | 0.90 |
| 镜头到位时长 | `build_book.py` `SETTLE` | 0.55s |
| 句间 / 替换段 / 换节留白 | `GAP_IN` / `GAP_CITY` / `GAP_SEC` | 1.0 / 1.35 / 1.8s |
| 问句额外留白 | `PAUSE_Q` | 0.5s |
| 各板块缩放 | `SEC_ZOOM` | 1.02–1.85 |
| 坐标表 | `CITY84` `COL85` `CITY86` `ACT87` `CALL_AT` | 页面归一化 (x, y[, z]) |