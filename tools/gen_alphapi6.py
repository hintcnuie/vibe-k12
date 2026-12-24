#!/usr/bin/env python3
"""生成第六期剧本 content/alphapi6.json

主题：AlphaPi STEM 刷完小智 AI 之后，接入 NAS 本地媒体库
依据：docs/alphapi6-transcript.md
      /Users/think/Desktop-Local/12/会话总结_2026-12-24_部署与媒体库整理.md
      local-audiobook-mediaserver/README.md、MyXiaoZhi_MediaServer/README.md
台词规矩：一句最多一个逗号、短句；英文/代号/数字走 say。
本期为技术向单人口播（旁白 adult_male_narrator），不再用兄妹对话。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def L(t, say=None, **kw):
    d = {"who": "narr", "text": t}
    if say:
        d["say"] = say
    d.update(kw)
    return d


d = {"meta": {
    "id": "alphapi6",
    "title": "刷完小智 AI，我给它接了一座 NAS 媒体库：AlphaPi STEM 媒体中心",
    "short_title": "给小智 AI 接一座 NAS 媒体库",
    "series": "AlphaPi STEM 媒体中心",
    "subtitle": "MyXiaoZhi_MediaServer · 本地有声书 · 本地音乐",
    "fps": 30, "width": 1920, "height": 1080, "theme": "paper",
    "lead_in": 0.8, "tail": 3.0, "subtitles": True,
    "speakers": {"narr": ""},
    "bgm_gain": 0.075, "bgm_seed": 72,
    "doc_ref": "`会话总结_2026-12-24_部署与媒体库整理.md`；`local-audiobook-mediaserver/README.md`；`MyXiaoZhi_MediaServer/README.md` v1.7.71",
    "dialogue_note": (
        "本期是**AlphaPi STEM 媒体中心**首期，也是第一次做**技术向单人口播**（旁白 `zh-CN-YunyangNeural`，Edge TTS；不讲童话、不用兄妹对话）。"
        "主线是「刷完小智 AI 之后」：先把整条链路拆成 板子 → NAS 上的 MyXiaoZhi_MediaServer → 曲库/书库，再讲部署、本地音乐、"
        "本地有声书制作与发布，最后回到板子播放和续播。\n\n"
        "全片 17 屏 / 44 句，约 3 分钟（2:59）；完整长稿见 `docs/alphapi6-transcript.md`（含踩坑与数据库，视频只保留主线）。\n\n"
        "关键事实：\n\n"
        "1. **架构**：AlphaPi 不存媒体，只向 NAS 的 MyXiaoZhi_MediaServer（8100）发请求；R1 填 `http://<NAS IP>:8100`，"
        "AlphaPi 填 `http://<NAS IP>:8100/ap/play`；不要填 `127.0.0.1`。\n"
        "2. **转码**：小智板子拿 8bit / 24000Hz / 单声道 PCM，服务端用 ffmpeg 实时转码（`AP_TRANSCODE=auto`、`AP_RATE=24000`、"
        "`AP_BITS=8`、`AP_CH=1`，声音小可 `AP_GAIN_DB=3`）；R1 直出 MP3/M4A。\n"
        "3. **部署**：群晖 Docker Compose 一个容器，三处挂载 `/volume1/music:/music`、`/volume1/web/audiobooks:/audiobook`、"
        "`/volume1/docker/myxiazhi-mediaserver/files:/app/files`（运行数据，不能删）；体检 `/api/health` 与 `/api/ap/selftest`（转码 36000 字节）。\n"
        "4. **本地音乐**：Audio Station 不索引视频容器；用 ffmpeg 从 58 个 MKV + 44 个 MP4 抽音轨，得到 102 个 MP3（约 786MB，0 失败）；"
        "统一 `演唱者 - 歌名.mp3`，整理成 72 个歌手 / 98 张专辑目录并写 ID3 + 封面；MKV 另放 `/volume1/music_video` 留给 Jellyfin。\n"
        "5. **本地有声书**：Mac Mini 的 Audio MediaServer（8765）流水线：找书（NAS / Kavita）→ 本地 Ollama `qwen2.5:7b-instruct` 分析"
        "（single slot，llm 并发 1）→ 转写稿每行 `role/voice/speed/text` → TTS Gateway（30 音色，逐行试听、整章复用）→ 24kHz 单声道 64k MP3 "
        "→ 发布到 `/volume1/web/audiobooks/<书名>/`（metadata.json、desc.txt、reader.txt、cover、章节 MP3）→ MyXiaoZhi 挂载 `/audiobook`。\n"
        "6. **本期新增 3 个 SVG 原生动画模板**（`templates/scenes.js` + `templates/style.css`）：\n"
        "   - `arch`：左侧 AlphaPi / R1、中间 NAS MyXiaoZhi 服务、右侧在线音乐 / 本地音乐 / 有声书三个数据源，连接线描边生长、"
        "请求/音频双色数据包沿路径往返、服务端呼吸光环与机架 LED 循环闪烁；\n"
        "   - `transcode`：左侧 44.1k 原始波形被播放头扫亮，中间 ffmpeg 转码环持续旋转 + 三行规格逐项点亮，右侧 8bit 量化阶梯波形逐块跳动；\n"
        "   - `bookforge`：六段有声书生产线（找书 → 分析 → 转写稿 → 配音 → 章节 MP3 → 发布 NAS），轨道描边推进、数据包逐站传递、"
        "每站完成打勾，书页轻摆、声波竖线起伏、唱片旋转、上传箭头上下浮动。\n\n"
        "台词里 `MyXiaoZhi MediaServer`、`NAS`、`ffmpeg`、`PCM`、`Audio Station`、`Jellyfin`、`Ollama`、`qwen2.5 7b`、`TTS Gateway`、"
        "`/ap/play` 等全部另写 `say` 读法，字幕仍显示原文。"
    ),
}, "voices": {
    "narr": {"engine": "edge", "name": "zh-CN-YunyangNeural",
             "rate": "+5%", "pitch": "+0Hz"},
}, "scenes": []}

S = d["scenes"]


def scene(name, template, pad, lines, props):
    S.append({"name": name, "template": template, "pad": pad, "lines": lines, "props": props})


# 01 封面
scene("封面 · 给小智 AI 接一座 NAS 媒体库", "cover", 1.4, [
    L("上一期，我们把 AlphaPi 刷成了小智 AI。",
      say="上一期，我们把 alpha pi 刷成了小智 A I。"),
    L("这一期，我给它接一座 NAS 媒体库。",
      say="这一期，我给它接一座 N A S 媒体库。")],
    {"kicker": "VIBE · K12 · ALPHAPI 第 6 期",
     "title": "给小智 AI<br>接一座 NAS 媒体库",
     "sub": "本地有声书、音乐，一次接进小智",
     "seal": "媒", "corner": "AlphaPi STEM · 小智 AI · NAS 媒体库",
     "art": "assets/images/cover-art.png", "size": 82})

# 02 不只是聊天玩具
scene("刷完小智，它不只是聊天玩具", "statement", 1.1, [
    L("刷完小智，它不只是聊天玩具。"),
    L("连上局域网，它还能播有声书和音乐。")],
    {"lines": ["刷完小智 AI，", "它还能当播放器"],
     "foot": "同一块 AlphaPi STEM　·　同一个局域网　·　同一套 NAS 媒体服务"})

# 03 整体架构（新模板 arch）
scene("整体架构：板子只管问，NAS 负责答", "arch", 2.2, [
    L("先看整体架构。"),
    L("板子不存歌，也不存书。"),
    L("它只干一件事，向 NAS 上的媒体服务发请求。",
      say="它只干一件事，向 N A S 上的媒体服务发请求。")],
    {"head": "整体架构：板子只管问，NAS 负责答",
     "foot": "R1 和 AlphaPi 只是入口不同；真正的曲库、书库和转码都在 NAS 上"})

# 04 实时转码（新模板 transcode）
scene("MyXiaoZhi_MediaServer：在 NAS 上实时转码", "transcode", 2.4, [
    L("这个服务叫 MyXiaoZhi MediaServer。",
      say="这个服务叫 my xiao zhi media server。"),
    L("默认端口，8100。",
      say="默认端口，八千一百。"),
    L("它用 ffmpeg 实时转码，把 MP3 削成 PCM。",
      say="它用 F F M peg 实时转码，把 M P 三削成 P C M。"),
    L("板子的胃口是，8 位、24000 赫兹、单声道。",
      say="板子的胃口是，八位，两万四千赫兹，单声道。")],
    {"head": "MyXiaoZhi_MediaServer：在 NAS 上实时转码",
     "foot": "AP_TRANSCODE=auto · AP_RATE=24000 · AP_BITS=8 · AP_CH=1（声音小可加 AP_GAIN_DB=3）"})

# 05 部署 compose
scene("部署：一个 Docker 容器、三处挂载", "code", 1.0, [
    L("部署就是一个 Docker 容器。",
      say="部署就是一个 Docker 容器。"),
    L("挂载三处：音乐、有声书、运行数据。")],
    {"file": "群晖 · docker-compose.yml", "tag": "Docker",
     "lines": [
         {"t": "services:"},
         {"t": "  myxiazhi:"},
         {"t": "    image: hintcnuie/myxiazhi-mediaserver:1.7.71"},
         {"t": "    ports: [\"8100:8100\"]"},
         {"t": "    volumes:", "hl": True},
         {"t": "      - /volume1/music:/music", "hl": True},
         {"t": "      - /volume1/web/audiobooks:/audiobook", "hl": True},
         {"t": "      - /volume1/docker/myxiazhi-mediaserver/files:/app/files", "hl": True},
         {"t": "    environment:",
          "k": "c"},
         {"t": "      AP_TRANSCODE: auto    # 8bit / 24000Hz / mono"},
         {"t": "      AP_RATE: \"24000\"      # 板子专用 PCM 参数"},
         {"t": "      AP_BITS: \"8\""},
         {"t": "      AP_CH: \"1\""}],
     "note": "/app/files 存运行态与缓存，清理前先想清楚；只需本地音乐和有声书时，不用起 lxserver",
     "fs": 23, "w": 1510})

# 06 启动体检
scene("启动后：先跑两次体检", "flow", 2.0, [
    L("启动以后，先做两次体检。"),
    L("health 看服务，selftest 看转码。",
      say="health 看服务，self test 看转码。"),
    L("返回 36000 字节，链路就通了。",
      say="返回三万六千字节，链路就通了。")],
    {"head": "启动后：先跑两次体检", "dir": "lr", "nodes": [
        {"t": "① /api/health", "s": "服务有没有起来\n返回 ok 才算过"},
        {"t": "② /api/ap/selftest", "s": "服务端真跑一遍转码\n看返回字节数"},
        {"t": "③ 36000 字节", "s": "输入输出字节数一致\n板子播放链路就通"}],
     "links": ["", ""],
     "note": "都在 NAS 的 8100 端口上测；先别急着拿板子试"})

# 07 设备入口
scene("设备入口：R1 和 AlphaPi 地址不同", "table", 1.8, [
    L("地址千万别填 127.0.0.1。",
      say="地址千万别填，幺二七点零点零点一。"),
    L("那是板子自己，不是 NAS。",
      say="那是板子自己，不是 N A S。"),
    L("R1 填 8100，AlphaPi 填 /ap/play。",
      say="R 一 填八幺零零，alpha pi 填斜杠 a p 斜杠 play。")],
    {"title": "设备入口：R1 和 AlphaPi 地址不同",
     "cols": ["设备", "填什么地址", "音频路径"],
     "rows": [
         {"cells": ["R1 音箱", "http://&lt;NAS IP&gt;:8100", "直出 MP3 / M4A"]},
         {"cells": ["AlphaPi STEM", "http://&lt;NAS IP&gt;:8100/ap/play", "8bit · 24kHz · PCM"]}],
     "widths": [1.1, 2.5, 1.5], "width": 1420, "scale": 1.0,
     "note": "服务端实时转 8bit / 24kHz / 单声道 PCM；不要填 127.0.0.1（那是设备自己），填 NAS 的局域网 IP 如 192.168.50.60"})

# 08 ffmpeg 抽音轨
scene("本地音乐：从 MV 里抽音轨", "code", 1.0, [
    L("再讲本地音乐。"),
    L("视频里的歌，Audio Station 不索引。",
      say="视频里的歌，audio station 不索引。"),
    L("用 ffmpeg 把音轨抽出来。",
      say="用 F F M peg 把音轨抽出来。")],
    {"file": "终端 · 从 MV 里抽音轨", "tag": "bash",
     "lines": [
         {"t": "mkdir -p /volume1/music/mp3"},
         {"t": "for f in /volume1/music/*.{mkv,mp4}; do", "hl": True},
         {"t": "  ffmpeg -nostdin -y -i \"$f\" -vn -acodec libmp3lame -q:a 2 \\"},
         {"t": "    \"/volume1/music/mp3/$(basename \"${f%.*}\").mp3\" </dev/null", "hl": True},
         {"t": "done"}],
     "note": "-nostdin + </dev/null 防止循环抢输入；先建好输出目录。最后得到 102 个 MP3，约 786 MB，0 失败",
     "fs": 28, "w": 1500})

# 09 音乐库整理结果
scene("整理后的本地音乐库", "table", 1.6, [
    L("最后得到 102 首 MP3，零失败。",
      say="最后得到一百零二首 M P 三，零失败。"),
    L("再统一歌手、专辑、标签和封面。")],
    {"title": "整理后的本地音乐库",
     "cols": ["项目", "整理前", "整理后"],
     "rows": [
         {"cells": ["MP3 数量", "Audio Station 只认十几首", "102 首（约 786 MB）"], "hl": True},
         {"cells": ["目录结构", "散在 music 根目录", "72 位歌手 / 98 张专辑"]},
         {"cells": ["标签与封面", "缺 ID3、缺专辑图", "ID3 标签 + cover.jpg"]},
         {"cells": ["索引", "扫描不完整", "DSM 重建媒体索引后正常"]}],
     "widths": [0.95, 1.95, 2.3], "width": 1400, "scale": 1.0,
     "note": "原名里的上传者、KTV、修复版噪音全部清掉，统一成「演唱者 - 歌名.mp3」"})

# 10 音乐与 MV 分开
scene("音乐归音乐库，MV 留给 Jellyfin", "statement", 1.2, [
    L("MKV 别删，另放一个 music video 目录。",
      say="M K V 别删，另放一个 music video 目录。"),
    L("音乐给服务播，MV 留给 Jellyfin。",
      say="音乐给服务播，M V 留给 Jellyfin。")],
    {"lines": ["音乐归音乐库，", "MV 留给 Jellyfin"], "s2": 112,
     "foot": "本地音乐 /volume1/music　·　MV 库 /volume1/music_video（58 个 MKV，保留音轨与字幕流）"})

# 11 有声书流水线（新模板 bookforge）
scene("本地有声书：从一本书到板子能播", "bookforge", 4.4, [
    L("下面是重点，本地有声书。"),
    L("我在 Mac Mini 上，跑了一条有声书流水线。",
      say="我在 Mac mini 上，跑了一条有声书流水线。")],
    {"head": "本地有声书：从一本书到板子能播",
     "foot": "Audio MediaServer :8765 · Mac Mini M4 · 发布到 /volume1/web/audiobooks（容器内挂成 /audiobook）"})

# 12 转写稿四列
scene("转写稿：一行四列，角色和旁白分开", "code", 1.0, [
    L("转写稿一行四列：角色、音色、语速、文本。"),
    L("旁白和角色分开，配音才不会一锅粥。")],
    {"file": "staging/<书名>/chapter_03.transcript.json", "tag": "transcript",
     "lines": [
         {"t": "{"},
         {"t": "  \"role\":  \"旁白\",   \"voice\": \"adult_male_narrator\", \"speed\": 1.0,", "hl": True},
         {"t": "  \"text\":  \"那一年，咸阳城外的雪下得很大。\""},
         {"t": "},"},
         {"t": "{"},
         {"t": "  \"role\":  \"项少龙\", \"voice\": \"boy_hero\",            \"speed\": 1.05,", "hl": True},
         {"t": "  \"text\":  \"别慌，先看清路再走。\""},
         {"t": "}"}],
     "note": "转写稿由本地 LLM 生成，可逐行改字、换音色、调语速；生成后角色表会同步到规则页做配音映射",
     "fs": 28, "w": 1520})

# 13 本地 LLM 分析
scene("本地 LLM：人物、情节、转写稿", "flow", 2.0, [
    L("分析用本地 Ollama，模型是 qwen2.5 7b。",
      say="分析用本地 Ollama，模型是 qwen 二点五七 b。"),
    L("它只有一个推理槽，并发开一就够了。")],
    {"head": "本地 LLM：人物、情节、转写稿", "dir": "lr", "nodes": [
        {"t": "① 读章节", "s": "Ollama · qwen2.5:7b\nnum_ctx 12288"},
        {"t": "② 抽人物 / 情节", "s": "性别 · 年龄段 · 性格\n按书累积角色表"},
        {"t": "③ 生成转写稿", "s": "对白 / 旁白分行\n每一行都可人工改"}],
     "links": ["", ""],
     "note": "Mac Mini M4 16GB 实测 single slot：llm 车道并发 1，tts 车道独立排队，界面不卡"})

# 14 配音与输出规格
scene("本地配音：逐行生成，整章合并", "table", 1.5, [
    L("配音走本地 TTS Gateway，有三十个音色。",
      say="配音走本地 T T S gateway，有三十个音色。"),
    L("逐行生成，整章复用。",
      say="逐行生成，整章复用。"),
    L("最后合并成 24k 单声道 MP3。",
      say="最后合并成二十四 k 单声道 M P 三。")],
    {"title": "本地配音：逐行生成，整章合并",
     "cols": ["环节", "做法", "规格 / 参数"],
     "rows": [
         {"cells": ["规则映射", "role → voice", "旁白 / 少年 / 老年等 30 个音色"]},
         {"cells": ["单行试听", "点「生成音频」", "segments/chapter_x/line_00001.mp3"], "hl": True},
         {"cells": ["整章合成", "复用未改行，补齐缺失", "24kHz · 单声道 · 64k MP3"], "hl": True},
         {"cells": ["发布", "章节 + 元数据 + 封面", "/volume1/web/audiobooks/<书名>/"]}],
     "widths": [0.9, 1.85, 2.6], "width": 1420, "scale": 1.0,
     "note": "TTS Gateway 默认 127.0.0.1:8080（也可指到局域网主机）；llm 与 tts 两个后台队列分开，各并发 1"})

# 15 发布目录
scene("发布到 NAS：/volume1/web/audiobooks/<书名>/", "code", 1.0, [
    L("最后点发布到 NAS。"),
    L("把音频、信息和封面写进 audiobooks。",
      say="把音频、信息和封面写进 audio books。")],
    {"file": "NAS Web 目录 · /volume1/web/audiobooks/<书名>/", "tag": "publish",
     "lines": [
         {"t": "<书名>/"},
         {"t": "├── metadata.json      # 标题 / 作者 / 已发布章节 / 累计 start-end", "hl": True},
         {"t": "├── desc.txt           # 简介"},
         {"t": "├── reader.txt         # 朗读者"},
         {"t": "├── cover.jpg          # 封面"},
         {"t": "└── chapter_0001.mp3   # 24kHz · 单声道 · 64k", "hl": True}],
     "note": "Audiobookshelf 只读挂载同一个目录（:13378）；MyXiaoZhi 容器把它挂成 /audiobook",
     "fs": 29, "w": 1500})

# 16 板子看到并播放
scene("发布完成：板子怎么看到这本书", "flow", 2.2, [
    L("MyXiaoZhi 把它挂成 audiobook 目录。",
      say="my xiao zhi 把它挂成 audio book 目录。"),
    L("板子打开列表，就能看到这本书。"),
    L("R1 和 AlphaPi 都能播，进度还能续上。",
      say="R 一 和 alpha pi 都能播，进度还能续上。")],
    {"head": "发布完成：板子怎么看到这本书", "dir": "lr", "nodes": [
        {"t": "① 发布目录", "s": "/volume1/web/audiobooks\nmetadata.json + 章节 MP3"},
        {"t": "② 挂载进容器", "s": "/audiobook\nMyXiaoZhi 扫描书库"},
        {"t": "③ 板子播放", "s": "R1 / AlphaPi 列表可见\n多设备续播进度"}],
     "links": ["", ""],
     "note": "AlphaPi 播放时走 /ap/play 实时转 8bit PCM；R1 直接拉 MP3"})

# 17 结尾
scene("结尾 · 它才真的有了耳朵", "outro", 2.4, [
    L("AlphaPi 刷上小智，只是换了个大脑。",
      say="alpha pi 刷上小智，只是换了个大脑。"),
    L("接上媒体库，它才真的有了耳朵。"),
    L("下一期，我们把 MKV 交给 Jellyfin。",
      say="下一期，我们把 M K V 交给 Jellyfin。"),
    L("好，这一期就到这里。")],
    {"lines": ["刷上小智，只是换了个大脑", "接上媒体库，它才真的有了耳朵", "下期见"],
     "tag": "媒"})


def validate():
    errs = []
    for i, sc in enumerate(d["scenes"], 1):
        tpl = sc["template"]
        if tpl not in ("cover", "statement", "arch", "transcode", "code", "flow",
                       "table", "bookforge", "outro"):
            errs.append(f"{i:02d} 未知模板 {tpl}")
        for j, ln in enumerate(sc["lines"]):
            if ln["who"] not in d["voices"]:
                errs.append(f"{i:02d}-{j} who 未定义：{ln['who']}")
            txt = ln["text"]
            if txt.count("，") > 1:
                errs.append(f"{i:02d}-{j} 逗号超过 1 个：{txt}")
            if len(txt) > 30:
                errs.append(f"{i:02d}-{j} 句子过长({len(txt)})：{txt}")
        if not sc["lines"]:
            errs.append(f"{i:02d} 无台词")
    if errs:
        raise SystemExit("\n".join(errs))


validate()
out = ROOT / "content" / "alphapi6.json"
out.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
n_sc = len(d["scenes"])
n_ln = sum(len(s["lines"]) for s in d["scenes"])
n_ch = sum(len(l["text"]) for s in d["scenes"] for l in s["lines"])
print(f"已写出 {out}")
print(f"scenes={n_sc} lines={n_ln} chars={n_ch}")
for i, sc in enumerate(d["scenes"], 1):
    print(f"  {i:02d} {sc['template']:<10} {len(sc['lines'])}句  {sc['name']}")