"""vibe-k12 视频制作管线定义（单一事实来源）。

界面上的横向 pipe flow 不是写死在 HTML 里的，而是从这里生成：
每个 stage 记录「做什么 / 输入 / 输出 / 参数 / 注意事项 / 命令 / 代码位置」。
以后流程改了，改这个文件即可，Web 页面与桌面端同步生效。
"""
from __future__ import annotations


def kv(label: str, value: str) -> dict:
    return {"label": label, "value": value}


def stage(
    id: str,
    step: int,
    title: str,
    icon: str,
    tone: str,
    summary: str,
    inputs: list[dict],
    outputs: list[dict],
    params: list[dict],
    notes: list[str],
    commands: list[str] | None = None,
    files: list[str] | None = None,
) -> dict:
    return {
        "id": id,
        "step": step,
        "title": title,
        "icon": icon,
        "tone": tone,
        "summary": summary,
        "inputs": inputs,
        "outputs": outputs,
        "params": params,
        "notes": notes,
        "commands": commands or [],
        "files": files or [],
    }


PIPELINES: dict[str, dict] = {
    "main": {
        "id": "main",
        "name": "主线 · 自绘动画",
        "short": "自绘动画",
        "subtitle": "一份剧本 JSON → 配音 → 时间轴 → 逐帧渲染 → 成片 / 封面 / 发布",
        "badge": "content/*.json",
        "stages": [
            stage(
                "script", 1, "选题 · 剧本分镜", "script", "blue",
                "把讲稿拆成一屏一句，定模板、旁白、时长和配音角色。",
                [
                    kv("选题与资料", "讲稿 / 课本页 / 参考文章（如 AlphaPi 原文、Python 课程讲义）"),
                    kv("画面模板", "templates/scenes.js：cover / terms_circle / code / flow / figure …"),
                    kv("视觉规范", "一屏两个焦点、每期至少 1 个 SVG 原生动画、底部 200px 字幕安全区"),
                ],
                [
                    kv("剧本 JSON", "content/<id>.json：meta + voice/voices + scenes[]"),
                    kv("辅助稿", "docs/<id>-storyboard.md / <id>-dialogue.md（可选）"),
                ],
                [
                    kv("meta", "id · title · width×height · fps=30 · theme(kids/paper) · base_id"),
                    kv("节奏", "lead_in=0.8s · tail=2.2s · pad=1.4s · 单屏最短 2.6s"),
                    kv("混音预设", "bgm_gain=0.085 · voice_gain_db=+3dB · peak_target=0.89 · bgm_seed=11"),
                    kv("旁白", "narration / lines[{who,text,say,gap}] / dur（无旁白固定时长）"),
                    kv("念法修正", "say：字幕显示 text，TTS 只读 say（多音字 / 英文 / 数字）"),
                ],
                [
                    "场景时长 = 旁白时长 + pad；不写 narration 时用 dur 指定固定秒数，自动算时间轴。",
                    "替换句型 / 问答要逐条补全，一句一屏；宁可多一屏也不要挤。",
                    "模板 update(local, dur) 必须是纯函数：不读 Date.now、不用 rAF / CSS keyframes。",
                    "配图只认 assets/<meta.id>/（或 base_id）；写到 assets/images/ 会静默不显示。",
                ],
                commands=["~/miniconda3/envs/vibe12/bin/python engine/build.py content/<id>.json --clip 8"],
                files=["content/<id>.json", "templates/scenes.js", "README.md"],
            ),
            stage(
                "assets", 2, "素材 · 模板", "layers", "sky",
                "准备本期的图片、拓片、图标与播放页，构建时整目录复制到 out。",
                [
                    kv("专属素材", "assets/<id>/…（PNG/JPG/SVG；封面插图、拓片、实拍照片）"),
                    kv("通用模板", "templates/player.html · style.css · scenes.js · icons.js"),
                    kv("主题", "theme-kids / theme-paper；竖版由 width/height 自动切 body.portrait"),
                ],
                [
                    kv("素材副本", "out/<id>/assets/（build 自动 copy）"),
                    kv("播放页副本", "out/<id>/player.html · style.css · scenes.js · icons.js"),
                ],
                [
                    kv("分辨率", "横版 1920×1080 · 竖版 3:4 1080×1440 · 抖音 9:16 1080×1920"),
                    kv("SVG 栅格化", "tools/raster_svg.py 输入.svg 输出.png 960 700（figure 用）"),
                    kv("图标", "templates/icons.js：100×100 viewBox、stroke 3.2、currentColor"),
                    kv("竖版规范", "player-v.html + body.portrait；外框用 .vcard，别抢 .card/.label/.cap/.foot"),
                ],
                [
                    "只有 viewBox 没有 width/height 的 SVG 被 <img> 引用时内在尺寸为 0 → 先栅格成 PNG。",
                    "竖版外框类名别和模板根节点重名；曾把 card 小结屏裁成 1080×608。",
                    "动效优先 SVG + transform/opacity/clip-path；不用 filter: blur/glow。",
                    "同一屏图标 ≤ 6 个、单个 ≤ 画面高度 8%，全片只用一套线性风格。",
                ],
                files=["templates/style.css", "templates/scenes.js", "templates/icons.js", "tools/raster_svg.py"],
            ),
            stage(
                "tts", 3, "配音合成", "mic", "purple",
                "逐屏把旁白 / 对白合成音频，统一重采样到工程采样率 44.1kHz。",
                [
                    kv("文本", "scenes[].narration / lines[] / say（优先 say）"),
                    kv("音色配置", "voice{engine,name,rate,pitch} 或 voices{who→cfg}"),
                    kv("TTS 服务", "edge-tts 在线 / Index TTS 网关（默认 192.168.50.249:8080）/ Kokoro 离线"),
                ],
                [
                    kv("音频分段", "out/<id>/audio/seg_XX.wav（单人）或 seg_XX_lY.wav（对话）"),
                    kv("输出格式", "44.1kHz · 单声道 · PCM s16le；Index 原始 24kHz 由 ffmpeg 重采样"),
                ],
                [
                    kv("edge", "name=zh-CN-YunxiaNeural · rate=+6%/+12% · pitch=+12Hz/+18Hz"),
                    kv("index", "TTS_BASE · name=boy_hero/girl_jie… · speed=1.0 · duration_factor=1.0 · emotion"),
                    kv("多音色对话", "逐句合成，gap 默认 0.32s，拼接成一段对白；VOICE_LEAD=0.15s"),
                    kv("超时", "TTS 请求 300s，失败重试 2 次（4xx 不重试）"),
                ],
                [
                    "Index 网关只出 24kHz WAV → build.py 内 ffmpeg 统一重采样到 44100Hz 单声道。",
                    "--skip-tts 复用旧 wav；修改 say 后必须删 out/<id>/audio/seg_XX*.wav 再重跑。",
                    "网关 503 先查 worker 7860；Mac 连不上查 Windows 防火墙 / 网络类别，漂 IP 用 TTS_BASE。",
                    "多音字用同音字写 say：字幕不改字，只改读法（行 → 杭）。",
                ],
                commands=[
                    "curl -s http://192.168.50.249:8080/health",
                    "~/miniconda3/envs/vibe12/bin/python engine/build.py content/<id>.json --skip-render",
                ],
                files=["engine/tts_edge.py", "engine/tts_index.py", "engine/tts_kokoro.py"],
            ),
            stage(
                "timeline", 4, "时间轴 · 混音", "timeline", "teal",
                "根据配音时长生成场景时间轴，拼接人声与五声音阶 BGM，限幅到目标峰值。",
                [
                    kv("音频与剧本", "audio/seg_*.wav + scenes[] + meta 节奏参数"),
                    kv("配乐", "engine/bgm.py 程序化生成（D 宫五声音阶，零版权）"),
                ],
                [
                    kv("时间轴", "out/<id>/timeline.json + timeline.js"),
                    kv("混音母带", "out/<id>/mix.wav（44.1kHz 立体声）"),
                ],
                [
                    kv("场景", "start · dur=max(audio_dur+pad, 2.6s) · audio_dur · lines[].start/dur"),
                    kv("BGM", "seed=bgm_seed(11) · bpm=62 · base=D3 · 淡入淡出 1.2s · gain=bgm_gain(0.085)"),
                    kv("人声", "相对场景起点延后 VOICE_LEAD=0.15s；整体 voice_gain_db=+3dB"),
                    kv("限幅", "peak_target=0.89（留 ~1dB 给 AAC），超限整体等比缩放"),
                ],
                [
                    "时间轴先于渲染生成，是 player.html 与成片帧共用的唯一时间源。",
                    "旧 ffmpeg 可能还在写同一个 mp4：改稿重渲前先 pkill -f 'ffmpeg.*<id>'。",
                    "--skip-render 在混音后停下，适合只改配音 / 文案时预演。",
                ],
                files=["engine/build.py", "engine/bgm.py"],
            ),
            stage(
                "render", 5, "逐帧渲染", "film", "orange",
                "Playwright 驱动无头 Chromium，按时间码逐帧截图，更新模板即可改变整片。",
                [
                    kv("播放页", "out/<id>/player.html + timeline.js + assets/"),
                    kv("Chromium", "~/Library/Caches/ms-playwright（或 VK12_CHROMIUM 指定）"),
                ],
                [
                    kv("帧序列", "out/<id>/frames/f_00000.jpg …（默认 jpg q95，30fps）"),
                ],
                [
                    kv("viewport", "meta.width × meta.height · device_scale_factor=1"),
                    kv("驱动方式", "headless Chromium；等待 window.__READY__；每帧调用 window.renderFrame(t)"),
                    kv("启动参数", "--no-sandbox --disable-dev-shm-usage --font-render-hinting=none --force-color-profile=srgb --force_high_performance_gpu"),
                    kv("帧格式", "--fmt jpg（默认，快 3.5×，PSNR 52.6dB）/ png（无损归档）"),
                    kv("试片", "--clip N 只渲前 N 秒；--no-dgpu 关闭独显请求"),
                ],
                [
                    "每帧 t=i/fps；模板 update 必须由时间唯一确定，才能任意跳帧 / 断点续渲。",
                    "M4 实测约 36fps；《电磁铁》224s / 6722 帧渲染约 190s。",
                    "build 每次会清空本目录旧帧再渲染；别同时跑两路 build。",
                ],
                commands=["~/miniconda3/envs/vibe12/bin/python engine/snap.py out/<id> 12 30 46 63"],
                files=["engine/render.py", "templates/player.html"],
            ),
            stage(
                "encode", 6, "成片编码", "encode", "indigo",
                "ffmpeg 把帧序列 + mix.wav 封装成平台兼容的 MP4，同时生成联系表。",
                [
                    kv("帧 + 音轨", "out/<id>/frames/f_%05d.jpg + out/<id>/mix.wav"),
                ],
                [
                    kv("成片", "out/<id>/<编号>.mp4"),
                    kv("联系表", "out/<id>/sheet.jpg（4×3 缩略拼图）"),
                ],
                [
                    kv("视频", "libx264 · preset medium · crf 18 · High@4.0 · 30fps · yuv420p · color_range tv"),
                    kv("音频", "AAC LC · 44100Hz · stereo · 192k"),
                    kv("封装", "-movflags +faststart（moov 前置）"),
                    kv("画幅", "1920×1080 / 1080×1440 / 1080×1920"),
                ],
                [
                    "三件事不能省：+faststart、-ar 44100、-color_range tv；否则微信 / 豆包内嵌预览失败或无声。",
                    "--clip 输出 -t clip 秒；竖版由 build_douyin.py 另行编码 crf 19 / 128k / 1080×1920。",
                    "重编码前确认没有上一轮 ffmpeg 在写同一个文件。",
                ],
                commands=["~/miniconda3/envs/vibe12/bin/python engine/build.py content/<id>.json"],
                files=["engine/build.py", "tools/build_douyin.py"],
            ),
            stage(
                "qa", 7, "质检", "check", "green",
                "检查封装与码流，抽帧核对版式；任一项不达标不得交付。",
                [kv("成片", "out/<id>/<编号>.mp4 + timeline.json + sheet.jpg")],
                [
                    kv("自检结果", "faststart / 编码 / 采样率 / 全片解码 0 错误"),
                    kv("抽帧截图", "docs/issues/<id>/… 或 engine/snap.py 临时抽帧"),
                ],
                [
                    kv("封装检查", "tools/check_video.py：faststart True · h264 High · yuv420p · range=tv · AAC 44100Hz"),
                    kv("全片解码", "ffmpeg -v error -i <mp4> -f null - 2>&1 | wc -l → 必须 0"),
                    kv("抽帧", "engine/snap.py out/<id> <t1> <t2> …；联系表 12 格"),
                    kv("视觉验收", "360px 手机尺寸自检；字幕安全区；动画起 / 中 / 末三帧不同"),
                ],
                [
                    "check_video 只读封装元数据，读不出码流坏；必须再跑全片解码 0 行。",
                    "旧片批量合规重编码：tools/repair_mp4.py；抽帧图存 docs/issues 便于回看。",
                    "改稿重渲后检查尾帧 / 字幕和联系表，避免只验第一帧。",
                ],
                commands=[
                    "~/miniconda3/envs/vibe12/bin/python tools/check_video.py out/<id>/<编号>.mp4",
                    "ffmpeg -v error -i out/<id>/<编号>.mp4 -f null - 2>&1 | wc -l",
                ],
                files=["tools/check_video.py", "engine/snap.py"],
            ),
            stage(
                "packaging", 8, "封面 · 多版本", "cover", "pink",
                "按安全区生成横版 / 竖版封面；需要时派生抖音 9:16 竖版与头条版。",
                [
                    kv("成片与素材", "成片、主视觉、本期主题 / 文案、竖版配置 EPISODES"),
                    kv("发布目标", "B站 16:9 / 抖音 9:16 / 3:4 / 头条 16:9"),
                ],
                [
                    kv("封面", "covers/<id>/：cover-bili-16x9.png · preview-4x3.png · cover-douyin-9x16.png · cover-douyin-3x4.png · toutiao-16x9.png"),
                    kv("抖音竖版", "out/<id>/douyin/<编号>-douyin.mp4（1080×1920）"),
                ],
                [
                    kv("B站封面", "1920×1080；文字与主体在居中 1440px 安全区；另出 4:3 裁切预览"),
                    kv("抖音封面", "9:16 1080×1920 / 3:4 1080×1440；大字幕、系列栏目名"),
                    kv("竖版配置", "tools/build_douyin.py EPISODES[slug]：top + labels（条数=场景数）"),
                    kv("竖版编码", "1080×1920 · 30fps · crf 19 · AAC 44.1k 128k · +faststart；音轨复用横版"),
                ],
                [
                    "封面用 Playwright 渲 HTML 截图：tools/make_cover*.py；改文案 / 主题后重跑。",
                    "节气圆盘规范：立春置顶、四立落 12/3/6/9 点、春绿夏粉秋橙冬蓝、冬至 index 21=315°。",
                    "竖版不是横版裁切：player-v.html 原生重排，顶部栏目名 + 每屏小标题 + 下方安全区大字幕。",
                ],
                commands=[
                    "~/miniconda3/envs/vibe12/bin/python tools/make_cover_alphapi5.py",
                    "~/miniconda3/envs/vibe12/bin/python tools/build_douyin.py alphapi5",
                ],
                files=["tools/make_cover.py", "tools/make_cover_solar.py", "tools/build_douyin.py", "templates/player-v.html"],
            ),
            stage(
                "publish", 9, "发布 · 归档", "send", "slate",
                "写发布清单、上传平台，并把成片 / 封面按期归档到 NAS，留 git / issue 记录。",
                [
                    kv("交付物", "成片 mp4 + 封面 + 标题 / 简介 / 标签 / 章节 + 发布时间"),
                    kv("归档规则", "NAS /Volumes/video/2026/<系列>/<期目录>/"),
                ],
                [
                    kv("平台稿件", "B站 BV 号 / 抖音发布 / 头条版"),
                    kv("发布清单", "docs/<id>-bili-publish.md · docs/<id>-douyin-publish.md"),
                    kv("NAS 归档", "<中文标题>-<类型>.<ext> + 封面；每期一个子目录"),
                    kv("留痕", "git commit + GitHub issue（post-commit hook 自动建）"),
                ],
                [
                    kv("B站", "分区 科技数码 / 计算机技术 · 自制 · 9 个标签 · 合集 · 简介 ≤2000 字 · 16:9 封面"),
                    kv("抖音 / 头条", "抖音 9:16 1080×1920；头条 16:9 中心 1080×608 安全区"),
                    kv("NAS 命名", "<中文标题>-<类型>.<ext>；同名覆盖前先 md5 核对"),
                    kv("上传", "本机直连，不要走代理；B站更新要重新上传成片并确认新封面 / 新 cid"),
                ],
                [
                    "发布前核对封面 4:3 裁切预览；B站标题 / 简介 / 标签从发布清单原文粘贴。",
                    "上传 B站 / 抖音不要挂代理；旧片更新后公开页抽帧确认，别只看投稿页。",
                    "NAS 备份顺序：md5 核对本地 → 覆盖同名 → 再删旧版；按每期目录，别平铺。",
                ],
                commands=[
                    "~/miniconda3/envs/vibe12/bin/python tools/check_video.py out/<id>/<编号>.mp4",
                    'git add … && git commit -m "feat(<id>): …"',
                ],
                files=["docs/<id>-bili-publish.md", "docs/<id>-douyin-publish.md", "tools/commit-with-issue.sh"],
            ),
        ],
    },
    "english": {
        "id": "english",
        "name": "English · 课本跟读",
        "short": "英语跟读",
        "subtitle": "课本页照片 → TTS Gateway 逐句配音 → 字幕条 → zoompan 镜头 → MP4",
        "badge": "english/*/dialogue.json",
        "stages": [
            stage(
                "en-script", 1, "对话稿 · 课本页", "book", "blue",
                "先把课本替换句型补全成完整对话，再准备 2400px 宽的课本页底片。",
                [
                    kv("课本原图", "pages/IMG_*.jpg（2400px 宽 JPG）"),
                    kv("对话稿", "dialogue.json：title / voices / lines[{sec,speaker,lang,en,zh,focus}]"),
                ],
                [
                    kv("对话稿", "english/<unit>/dialogue.json + 对话稿.md"),
                    kv("底片", "english/<unit>/pages/"),
                ],
                [
                    kv("句子", "六城市 / 五城市 / 四城 / 活动四组都要逐条展开，一句一条"),
                    kv("语速", "0.90（小学生跟读）"),
                    kv("字幕", "英 46px（长句 37px）/ 中 27px；说话人 pill + 双行"),
                ],
                [
                    "手写铅笔字（Sun→Sunny、10/ten）不读、不写进字幕，但保留在画面里。",
                    "底片 = 课本页原图，不重绘、不抠图重排；孩子认的是自己那页书。",
                ],
                files=["english/README.md", "english/<unit>/dialogue.json"],
            ),
            stage(
                "en-tts", 2, "逐句配音", "mic", "purple",
                "调用 TTS Gateway，按说话人音色逐句合成，写入 build/audio。",
                [
                    kv("文本", "lines[].en / zh"),
                    kv("角色音色", "voices：girl_english_gentle / boy_sunny_nanhai / man_english_nanshen …"),
                    kv("服务", "TTS_GW，默认 http://192.168.50.249:8080/tts"),
                ],
                [
                    kv("逐句音频", "build/audio/000.wav …（24kHz 单声道）"),
                    kv("清单", "build/audio.json（i / wav / dur / voice / text）"),
                ],
                [
                    kv("请求", "POST /tts {text, voice, speed, lang}"),
                    kv("速度", "speed = 0.90"),
                    kv("重试", "每句最多 3 次，timeout 180s"),
                ],
                [
                    "本系列不用 engine/tts_index.py（它把 lang 写死 ZH）；synth.py 直接 POST /tts。",
                    "网关输出 24kHz，后面拼接时由 ffmpeg 统一重采样到 48k 立体声。",
                ],
                commands=["cd english/<unit> && ./make.sh"],
                files=["english/<unit>/synth.py"],
            ),
            stage(
                "en-caption", 3, "字幕条 · 母版", "layers", "sky",
                "课本页 cover 裁到 4K 母版；用 Playwright 把字幕条渲成透明 PNG。",
                [
                    kv("母版", "pages/*.jpg → build/master/*.png（3840×2160 cover 裁切）"),
                    kv("字幕模板", "overlay.html + dialogue.json"),
                ],
                [
                    kv("母版", "build/master/8083–8088.png"),
                    kv("字幕 PNG", "build/ovl/000–058.png（透明底）"),
                ],
                [
                    kv("画布", "3840×2160；再 zoompan 到 1920×1080 @30fps"),
                    kv("字幕位置", "默认贴底；postcard / qa 板块移到顶部，避免盖正文"),
                    kv("渲染", "Playwright 1920×1080，screenshot omit_background=True"),
                ],
                [
                    "不用 ffmpeg drawtext（中文字体坑多）；字幕先渲成透明 PNG 再 overlay。",
                    "cover 裁切不补白边；contain 会留下大白边，满屏感全丢。",
                ],
                files=["english/<unit>/overlay.html", "english/<unit>/build_book.py"],
            ),
            stage(
                "en-shot", 4, "镜头 · 分段", "film", "orange",
                "每句一段：0.55 秒内推到当前气泡 / 卡片，之后保持静止，叠加字幕并编码。",
                [
                    kv("母版 + 字幕", "build/master + build/ovl + build/audio.json"),
                    kv("坐标表", "CITY84 / COL85 / CITY86 / ACT87 / CALL_AT（页面归一化 x,y,z）"),
                ],
                [
                    kv("分段视频", "build/seg_book/NNN.mp4"),
                    kv("拼接列表", "build/seg_book.txt"),
                ],
                [
                    kv("镜头", "SETTLE=0.55s 到位后静止；FPS=30"),
                    kv("留白", "句间 1.0s · 换卡 1.35s · 换节 1.8s · 问句再 +0.5s"),
                    kv("缩放", "SEC_ZOOM 1.02–1.85；长句气泡 CALL_AT 单独降到 z=1.24"),
                ],
                [
                    "别整句线性推拉：语音念完了镜头还在半路，会显得音画对不上。",
                    "气泡中心上抬 0.05，避开底部字幕条；长句气泡单独放宽。",
                ],
                files=["english/<unit>/build_book.py"],
            ),
            stage(
                "en-mix", 5, "拼接 · 响度", "encode", "indigo",
                "按 gap_after 补齐句间静音，拼出完整音轨，再接画面输出成片。",
                [
                    kv("画面", "build/seg_book/*.mp4"),
                    kv("声音", "build/audio/*.wav + 静音段"),
                ],
                [
                    kv("完整音轨", "build/voice_gw.wav"),
                    kv("成片", "english/<unit>/out/<编号>.mp4"),
                ],
                [
                    kv("视频", "copy 分段视频 · 1920×1080 · 30fps"),
                    kv("音频", "AAC 48kHz stereo 192k · -shortest"),
                    kv("封装", "+faststart"),
                    kv("响度", "交付前 loudnorm=I=-16:TP=-1.5"),
                ],
                [
                    "问句结尾额外多留 0.5 秒，等孩子反应再进下一句。",
                    "本系列音频规格是 48kHz（主线是 44.1kHz），验收时别拿错标准。",
                ],
                commands=["cd english/<unit> && ./make.sh"],
                files=["english/<unit>/make.sh", "english/<unit>/build_book.py"],
            ),
            stage(
                "en-qa", 6, "质检 · 交付", "check", "green",
                "逐板块抽帧核对字幕与气泡，再按课本跟读的发布规范交付。",
                [kv("成片", "english/<unit>/out/<编号>.mp4 + 对话稿.md")],
                [
                    kv("抽帧", "每个板块至少 1 帧，确认字幕 ↔ 当前气泡 / 卡片"),
                    kv("发布物料", "标题 / 简介 / 封面（按平台要求）"),
                ],
                [
                    kv("规格", "1920×1080 / 30fps / h264 + AAC 48k stereo / +faststart"),
                    kv("响度", "loudnorm=I=-16:TP=-1.5"),
                    kv("验收", "手机尺寸可读、字幕不挡正文、镜头不切边"),
                ],
                [
                    "课本替换句型必须逐条检查，最容易漏句子。",
                    "明信片 / 读后问答字幕在顶部；其他板块贴底。",
                ],
                files=["english/README.md", "english/<unit>/README.md"],
            ),
        ],
    },
}


# 系列配置：决定「制作历史」如何分组、排序与显示；以后新增一期只需改 content/ 或 english/。
SERIES: list[dict] = [
    {
        "id": "alphapi",
        "code": "S01",
        "name": "AlphaPi 单片机",
        "short": "单片机",
        "description": "AlphaPi STEM 项目课：从认识开发板、点灯、按键到迎宾小机器人、刷小智 AI 与接 NAS 媒体库。",
        "color": "#2b6ef0",
        "pipeline": "main",
        "order": ["alphapi", "alphapi2", "alphapi3", "alphapi4", "alphapi5", "alphapi6"],
        "ordinal_labels": ["第 1 期", "第 2 期", "第 3 期", "第 4 期", "第 5 期", "第 6 期"],
        "nas_dir": "单片机",
        "nas_match": {
            "alphapi": "第1期",
            "alphapi2": "第2期",
            "alphapi3": "第3期",
            "alphapi4": "第4期",
            "alphapi5": "第5期",
            "alphapi6": "第6期",
        },
    },
    {
        "id": "solar",
        "code": "S02",
        "name": "二十四节气",
        "short": "节气",
        "description": "立冬、大雪、冬至与节气圆盘，以及「冬」「雪」两个汉字的故事。",
        "color": "#16a085",
        "pipeline": "main",
        "order": ["lidong", "daxue", "jieqi", "dongzhi", "dongzhi-dy", "dong", "xue"],
        "ordinal_labels": ["立冬", "大雪", "节气由来", "冬至", "冬至 · 抖音", "冬字", "雪字"],
        "nas_dir": "二十四节气",
        "nas_match": {
            "lidong": "立冬-",
            "daxue": "大雪-",
            "jieqi": "二十四节气的由来",
            "dongzhi": "冬至的故事",
            "dongzhi-dy": "冬至的故事",
            "dong": "「冬」字的故事",
            "xue": "「雪」字的故事",
        },
    },
    {
        "id": "python",
        "code": "S03",
        "name": "四年级 Python",
        "short": "Python",
        "description": "从 C++ 转学 Python：两课一支，覆盖 print / input / 循环 / 列表 / random / 函数。",
        "color": "#7b5cf0",
        "pipeline": "main",
        "order": ["python4", "py34", "py56", "py78", "py910", "py1112"],
        "ordinal_labels": ["第 1–2 课", "第 3–4 课", "第 5–6 课", "第 7–8 课", "第 9–10 课", "第 11–12 课"],
        "nas_dir": "python",
        "nas_match": {
            "python4": "Python第1-2课",
            "py34": "Python第3-4课",
            "py56": "Python第5-6课",
            "py78": "Python第7-8课",
            "py910": "Python第9-10课",
            "py1112": "Python第11-12课",
        },
    },
    {
        "id": "english",
        "code": "S04",
        "name": "英语 · 课本跟读",
        "short": "英语",
        "description": "人教版五年级上册 Unit 5 Weather：课本页原图 + 镜头跟随 + 英中字幕条。",
        "color": "#e67e22",
        "pipeline": "english",
        "order": ["unit5-weather"],
        "ordinal_labels": ["Unit 5"],
        "nas_dir": "英语",
        "nas_match": {"unit5-weather": "Unit 5 Weather"},
    },
    {
        "id": "math",
        "code": "S05",
        "name": "数学思维",
        "short": "数学",
        "description": "路程 · 时间 · 速度与相遇问题：横版讲知识，竖版做练习。",
        "color": "#0ea5e9",
        "pipeline": "main",
        "order": ["lucheng", "sudu", "xiangyu"],
        "ordinal_labels": ["横版", "竖版 3:4", "相遇问题"],
        "nas_dir": "数学",
        "nas_match": {
            "lucheng": "路程时间速度-横版",
            "sudu": "路程时间速度-竖版",
            "xiangyu": "相遇问题",
        },
    },
    {
        "id": "science",
        "code": "S06",
        "name": "科学实验",
        "short": "科学",
        "description": "电磁铁与电磁起重机：通电吸起、断电掉落，五步拼装流程。",
        "color": "#d946ef",
        "pipeline": "main",
        "order": ["dianci"],
        "ordinal_labels": ["电磁铁"],
        "nas_dir": "科学",
        "nas_match": {"dianci": "电磁铁"},
    },
    {
        "id": "keju",
        "code": "S07",
        "name": "科举与制度",
        "short": "科举",
        "description": "清代科举里的「科甲」与「五贡」：科举阶梯、五贡组成与细目、正途异途与清要天花板；古文引文常驻来源栏，片尾独立资料来源屏。",
        "color": "#a93226",
        "pipeline": "main",
        "order": ["keju-wugong"],
        "ordinal_labels": ["第 1 期"],
        "nas_dir": "科举",
        "nas_match": {"keju-wugong": "第1期"},
    },
]


def pipeline_for_series(series_id: str | None) -> str:
    for s in SERIES:
        if s["id"] == series_id:
            return str(s.get("pipeline") or "main")
    return "main"


def series_meta(series_id: str | None) -> dict:
    for s in SERIES:
        if s["id"] == series_id:
            return s
    return {
        "id": series_id or "other",
        "code": "S99",
        "name": "未分组",
        "short": "其他",
        "description": "仓库里尚未归入系列的内容。",
        "color": "#64748b",
        "pipeline": "main",
        "order": [],
        "ordinal_labels": [],
        "nas_dir": "",
        "nas_match": {},
    }

# ---------------- 视频编号（系列编号 + 视频唯一 id） ----------------
def series_code_for(series_id: str | None) -> str:
    """返回系列编号（S01…）；未登记系列归 S99，不参与正式发布编号。"""
    return str(series_meta(series_id).get("code") or "S99")


def video_code_for(ep_id: str, series_id: str | None = None) -> str:
    """视频编号 = 系列编号 + '-' + 视频唯一 id，例如 S02-dongzhi / S01-alphapi5。

    同一主视频的派生文件只加用途后缀（-nosub / -douyin / -toutiao），不另发编号；
    独立内容 id（例如 content/dongzhi-dy.json）按唯一 id 单独编号。
    """
    if series_id is None:
        for s in SERIES:
            if ep_id in (s.get("order") or []):
                series_id = s["id"]
                break
    return f"{series_code_for(series_id)}-{ep_id}"
