# 《给小智 AI 接一座 NAS 媒体库》AlphaPi STEM 媒体中心 · 对话稿

> 成片的逐屏台词，供 review 用。
> 源文件：`content/alphapi6.json`（由 `tools/gen_alphapi6.py` 生成）；改台词请改生成脚本，别只手改 JSON。
> 配音：narr = `zh-CN-YunyangNeural`（Edge TTS，rate +5%）。
> 文档依据：`会话总结_2026-12-24_部署与媒体库整理.md`；`local-audiobook-mediaserver/README.md`；`MyXiaoZhi_MediaServer/README.md` v1.7.71。

## 说明

本期是**AlphaPi STEM 媒体中心**首期，也是第一次做**技术向单人口播**（旁白 `zh-CN-YunyangNeural`，Edge TTS；不讲童话、不用兄妹对话）。主线是「刷完小智 AI 之后」：先把整条链路拆成 板子 → NAS 上的 MyXiaoZhi_MediaServer → 曲库/书库，再讲部署、本地音乐、本地有声书制作与发布，最后回到板子播放和续播。

全片 17 屏 / 44 句，约 3 分钟（2:59）；完整长稿见 `docs/alphapi6-transcript.md`（含踩坑与数据库，视频只保留主线）。

关键事实：

1. **架构**：AlphaPi 不存媒体，只向 NAS 的 MyXiaoZhi_MediaServer（8100）发请求；R1 填 `http://<NAS IP>:8100`，AlphaPi 填 `http://<NAS IP>:8100/ap/play`；不要填 `127.0.0.1`。
2. **转码**：小智板子拿 8bit / 24000Hz / 单声道 PCM，服务端用 ffmpeg 实时转码（`AP_TRANSCODE=auto`、`AP_RATE=24000`、`AP_BITS=8`、`AP_CH=1`，声音小可 `AP_GAIN_DB=3`）；R1 直出 MP3/M4A。
3. **部署**：群晖 Docker Compose 一个容器，三处挂载 `/volume1/music:/music`、`/volume1/web/audiobooks:/audiobook`、`/volume1/docker/myxiazhi-mediaserver/files:/app/files`（运行数据，不能删）；体检 `/api/health` 与 `/api/ap/selftest`（转码 36000 字节）。
4. **本地音乐**：Audio Station 不索引视频容器；用 ffmpeg 从 58 个 MKV + 44 个 MP4 抽音轨，得到 102 个 MP3（约 786MB，0 失败）；统一 `演唱者 - 歌名.mp3`，整理成 72 个歌手 / 98 张专辑目录并写 ID3 + 封面；MKV 另放 `/volume1/music_video` 留给 Jellyfin。
5. **本地有声书**：Mac Mini 的 Audio MediaServer（8765）流水线：找书（NAS / Kavita）→ 本地 Ollama `qwen2.5:7b-instruct` 分析（single slot，llm 并发 1）→ 转写稿每行 `role/voice/speed/text` → TTS Gateway（30 音色，逐行试听、整章复用）→ 24kHz 单声道 64k MP3 → 发布到 `/volume1/web/audiobooks/<书名>/`（metadata.json、desc.txt、reader.txt、cover、章节 MP3）→ MyXiaoZhi 挂载 `/audiobook`。
6. **本期新增 3 个 SVG 原生动画模板**（`templates/scenes.js` + `templates/style.css`）：
   - `arch`：左侧 AlphaPi / R1、中间 NAS MyXiaoZhi 服务、右侧在线音乐 / 本地音乐 / 有声书三个数据源，连接线描边生长、请求/音频双色数据包沿路径往返、服务端呼吸光环与机架 LED 循环闪烁；
   - `transcode`：左侧 44.1k 原始波形被播放头扫亮，中间 ffmpeg 转码环持续旋转 + 三行规格逐项点亮，右侧 8bit 量化阶梯波形逐块跳动；
   - `bookforge`：六段有声书生产线（找书 → 分析 → 转写稿 → 配音 → 章节 MP3 → 发布 NAS），轨道描边推进、数据包逐站传递、每站完成打勾，书页轻摆、声波竖线起伏、唱片旋转、上传箭头上下浮动。

台词里 `MyXiaoZhi MediaServer`、`NAS`、`ffmpeg`、`PCM`、`Audio Station`、`Jellyfin`、`Ollama`、`qwen2.5 7b`、`TTS Gateway`、`/ap/play` 等全部另写 `say` 读法，字幕仍显示原文。

## 全片统计

- 屏数：17
- 句数：44
- 字数：827
- 说话人：旁白 44 句
- 成片时长：179.2 秒（2:59.17）

## 逐屏对话

### 01｜封面 · 给小智 AI 接一座 NAS 媒体库
`cover` · 2 句 · 9.2s

- **旁白**：上一期，我们把 AlphaPi 刷成了小智 AI。（念：上一期，我们把 alpha pi 刷成了小智 A I。）
- **旁白**：这一期，我给它接一座 NAS 媒体库。（念：这一期，我给它接一座 N A S 媒体库。）

### 02｜刷完小智，它不只是聊天玩具
`statement` · 2 句 · 7.1s

- **旁白**：刷完小智，它不只是聊天玩具。
- **旁白**：连上局域网，它还能播有声书和音乐。

### 03｜整体架构：板子只管问，NAS 负责答
`arch` · 3 句 · 10.3s

- **旁白**：先看整体架构。
- **旁白**：板子不存歌，也不存书。
- **旁白**：它只干一件事，向 NAS 上的媒体服务发请求。（念：它只干一件事，向 N A S 上的媒体服务发请求。）

### 04｜MyXiaoZhi_MediaServer：在 NAS 上实时转码
`transcode` · 4 句 · 17.1s

- **旁白**：这个服务叫 MyXiaoZhi MediaServer。（念：这个服务叫 my xiao zhi media server。）
- **旁白**：默认端口，8100。（念：默认端口，八千一百。）
- **旁白**：它用 ffmpeg 实时转码，把 MP3 削成 PCM。（念：它用 F F M peg 实时转码，把 M P 三削成 P C M。）
- **旁白**：板子的胃口是，8 位、24000 赫兹、单声道。（念：板子的胃口是，八位，两万四千赫兹，单声道。）

### 05｜部署：一个 Docker 容器、三处挂载
`code` · 2 句 · 7.1s

- **旁白**：部署就是一个 Docker 容器。
- **旁白**：挂载三处：音乐、有声书、运行数据。

### 06｜启动后：先跑两次体检
`flow` · 3 句 · 10.7s

- **旁白**：启动以后，先做两次体检。
- **旁白**：health 看服务，selftest 看转码。（念：health 看服务，self test 看转码。）
- **旁白**：返回 36000 字节，链路就通了。（念：返回三万六千字节，链路就通了。）

### 07｜设备入口：R1 和 AlphaPi 地址不同
`table` · 3 句 · 13.4s

- **旁白**：地址千万别填 127.0.0.1。（念：地址千万别填，幺二七点零点零点一。）
- **旁白**：那是板子自己，不是 NAS。（念：那是板子自己，不是 N A S。）
- **旁白**：R1 填 8100，AlphaPi 填 /ap/play。（念：R 一 填八幺零零，alpha pi 填斜杠 a p 斜杠 play。）

### 08｜本地音乐：从 MV 里抽音轨
`code` · 3 句 · 9.0s

- **旁白**：再讲本地音乐。
- **旁白**：视频里的歌，Audio Station 不索引。（念：视频里的歌，audio station 不索引。）
- **旁白**：用 ffmpeg 把音轨抽出来。（念：用 F F M peg 把音轨抽出来。）

### 09｜整理后的本地音乐库
`table` · 2 句 · 8.6s

- **旁白**：最后得到 102 首 MP3，零失败。（念：最后得到一百零二首 M P 三，零失败。）
- **旁白**：再统一歌手、专辑、标签和封面。

### 10｜音乐归音乐库，MV 留给 Jellyfin
`statement` · 2 句 · 8.2s

- **旁白**：MKV 别删，另放一个 music video 目录。（念：M K V 别删，另放一个 music video 目录。）
- **旁白**：音乐给服务播，MV 留给 Jellyfin。（念：音乐给服务播，M V 留给 Jellyfin。）

### 11｜本地有声书：从一本书到板子能播
`bookforge` · 2 句 · 10.7s

- **旁白**：下面是重点，本地有声书。
- **旁白**：我在 Mac Mini 上，跑了一条有声书流水线。（念：我在 Mac mini 上，跑了一条有声书流水线。）

### 12｜转写稿：一行四列，角色和旁白分开
`code` · 2 句 · 9.1s

- **旁白**：转写稿一行四列：角色、音色、语速、文本。
- **旁白**：旁白和角色分开，配音才不会一锅粥。

### 13｜本地 LLM：人物、情节、转写稿
`flow` · 2 句 · 9.4s

- **旁白**：分析用本地 Ollama，模型是 qwen2.5 7b。（念：分析用本地 Ollama，模型是 qwen 二点五七 b。）
- **旁白**：它只有一个推理槽，并发开一就够了。

### 14｜本地配音：逐行生成，整章合并
`table` · 3 句 · 11.6s

- **旁白**：配音走本地 TTS Gateway，有三十个音色。（念：配音走本地 T T S gateway，有三十个音色。）
- **旁白**：逐行生成，整章复用。
- **旁白**：最后合并成 24k 单声道 MP3。（念：最后合并成二十四 k 单声道 M P 三。）

### 15｜发布到 NAS：/volume1/web/audiobooks/<书名>/
`code` · 2 句 · 7.2s

- **旁白**：最后点发布到 NAS。
- **旁白**：把音频、信息和封面写进 audiobooks。（念：把音频、信息和封面写进 audio books。）

### 16｜发布完成：板子怎么看到这本书
`flow` · 3 句 · 12.2s

- **旁白**：MyXiaoZhi 把它挂成 audiobook 目录。（念：my xiao zhi 把它挂成 audio book 目录。）
- **旁白**：板子打开列表，就能看到这本书。
- **旁白**：R1 和 AlphaPi 都能播，进度还能续上。（念：R 一 和 alpha pi 都能播，进度还能续上。）

### 17｜结尾 · 它才真的有了耳朵
`outro` · 4 句 · 14.7s

- **旁白**：AlphaPi 刷上小智，只是换了个大脑。（念：alpha pi 刷上小智，只是换了个大脑。）
- **旁白**：接上媒体库，它才真的有了耳朵。
- **旁白**：下一期，我们把 MKV 交给 Jellyfin。（念：下一期，我们把 M K V 交给 Jellyfin。）
- **旁白**：好，这一期就到这里。
