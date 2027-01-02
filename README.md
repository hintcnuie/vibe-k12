# vibe-k12 · K12 知识动画生产线

把「一份剧本」变成「一条逐帧渲染的知识动画」。画面不是视频模型生成的，而是
**Agent 写代码 → 无头浏览器按时间码渲染 → ffmpeg 合成**，所以字幕不会错字、
公式排版精准、改一个字重渲一段就行。

![preview](docs/preview.jpg)

示例成片：立冬（10 屏 / 78 秒 / 1080P30），分镜稿见 [docs/storyboard.md](docs/storyboard.md)。

## 安装

依赖：Python 3.10+、ffmpeg、Playwright 的 Chromium。

**环境约定（重要）**：本机装了 conda，每个项目单独建一个 conda 环境、在里面装依赖和跑脚本——**绝不往 conda `base` 里装包，也不要用系统 Python 直接装**。本项目固定用 conda 环境 `vibe12`（Python 3.12）：

```bash
conda create -n vibe12 python=3.12 -y        # 首次
conda activate vibe12
pip install -r requirements.txt
pip install -r requirements-studio.txt       # 管线台（桌面 + Web）需要
playwright install chromium                  # 已有浏览器可跳过
```

下文命令里的 `~/miniconda3/envs/vibe12/bin/python` 就是 `vibe12` 环境的 Python（等价于先 `conda activate vibe12` 再敲 `python`），不激活也能直接跑；工程里原先的 `.venv` 已废弃删除。

`render.py` 会自动在 `~/Library/Caches/ms-playwright` 下找 Chromium，
也可用环境变量 `VK12_CHROMIUM` 指定路径。

一台 Mac mini M4 上的实际版本、出片命令、渲染速度和出片实测记录，见 [`LOCAL-SETUP.md`](LOCAL-SETUP.md)。

## 成片编码兼容规范

### 故障现象与根因

**现象**：微信 / 豆包内嵌预览、部分播放器打开成片 MP4 提示"暂不支持查看"，或黑屏、无声。

实测排查定位到三类共性缺陷（画面轨本身往往正常，问题出在封装参数与音频）：

| 缺陷 | 实测结果 | 后果 |
|---|---|---|
| moov 在 mdat 之后（未 faststart） | box 顺序 `ftyp, free, mdat, moov`，索引在文件尾部 | 内嵌/网页播放器先读文件头解封装，找不到 moov 就解析失败，直接报不支持 |
| 音频非常规采样率 | AAC LC 24000 / 22050 Hz，未重采样 | 部分播放器不认，无声或打不开 |
| 全范围标签 `yuvj420p` / pc | 源帧全范围，输出只写 `-pix_fmt yuv420p` 仍可能保留 pc 范围标签 | QuickTime、部分浏览器黑屏或偏色 |

### 强制编码规范

交付 MP4 必须同时满足（`engine/build.py` 已按此写死）：

- 容器 MP4；视频 H.264 **High profile / level 4.0**，30fps
- 像素 **yuv420p**，`color_range tv`（有限范围）；禁止 `yuvj420p` / pc 标签
- 音频 **AAC LC，44100 Hz**，码率 ≥128k
- **moov 前置**（faststart），内嵌/网页可边下边播
- 分辨率按节目：横版 1920×1080，竖版 1080×1920 / 1080×1440

标准 ffmpeg 参数块：

```bash
ffmpeg -y \
  -framerate 30 -i frames/%05d.jpg \
  -i mix.wav \
  -c:v libx264 -profile:v high -level 4.0 \
  -pix_fmt yuv420p -color_range tv -crf 18 \
  -c:a aac -ar 44100 -ac 2 -b:a 192k \
  -movflags +faststart \
  out.mp4
```

三个不能省的参数：

- `-movflags +faststart`：省了 moov 就留在文件尾部，内嵌预览直接失败。
- `-ar 44100`：源配音是 24k / 22.05k 时必须重采样，不能直接打包。
- `-color_range tv`：配合 `-pix_fmt yuv420p`，防止全范围帧被打成 `yuvj420p` / pc 标签。

### 自检

```bash
python3 tools/check_video.py             # 检查 out/ 全部 mp4
python3 tools/check_video.py 某文件.mp4   # 检查指定文件
```

通过标准：`faststart: True`；视频 `h264 (High) ... yuv420p ... range=tv`；音频 `aac ... 44100 Hz`。任一项不达标，不得交付。

`check_video.py` 只读封装元数据，**读不出码流坏掉**。交付前再多跑一条全片解码，输出必须是 0 行：

```bash
ffmpeg -v error -i 某文件.mp4 -f null - 2>&1 | wc -l    # 必须 0
```

### 旧片批量修复

```bash
python3 tools/repair_mp4.py              # 按规范重编码 out/ 全部 mp4
```

### 已踩坑记录

1. **moov 后置**：不加 `+faststart`，微信 / 豆包内嵌预览提示"暂不支持查看"。
2. **`yuvj420p` 全范围标签**：必须加 `-color_range tv`，否则 QuickTime / 部分浏览器黑屏或偏色。
3. **非常规音频采样率**：24000 / 22050 Hz AAC 在部分播放器无声或打不开，统一重采样到 44100 Hz。
4. **编码前后都要验**：编码命令写对不等于封装合规；交付前跑 `tools/check_video.py` 留结果。
5. **聊天卡片缓存的是旧版成片**：参数修复后旧消息卡片不会自动更新，仍指向当时缓存的旧文件；必须重新发送当前合规的 MP4 附件，旧卡片打不开不代表新片有问题。
6. **重渲前先杀掉上一轮 ffmpeg**：`pkill -f "engine/build.py 某期.json"` 只杀 Python，ffmpeg 子进程可能还在往同一个 `out/<id>/<编号>.mp4` 里写，两路写同一文件 → 时长/体积看着正常，码流全是 `Invalid NAL unit size`。改稿重渲前先 `pkill -f "ffmpeg.*<id>"`，或直接删掉旧成片再开；出片后按上面那条解码自检确认 0 行。

## 目录

```
vibe-k12/
├── content/            # ★ 只改这里：每期一个 JSON
│   ├── lidong.json     # 立冬（语文/节气）
│   ├── lucheng.json    # 路程·时间·速度（横版 16:9，167s）
│   ├── sudu.json       # 路程·时间·速度（竖版 3:4，89.3s，课本 P79–P80）
│   ├── dong.json       # 「冬」字演变（竖版 3:4，69.7s，汉字/节气）
│   ├── xue.json       # 「雪」字演变（竖版 3:4，70.3s，汉字/冬天，含落雪与接雪化水动画）
│   ├── daxue.json     # 大雪节气 + 「兆」字演变（横版 16:9 · B站，97.4s，拓片贴图）
│   ├── jieqi.json     # 二十四节气的由来（横版 16:9 · B站，321.2s，16 屏；v2 加入圭表科普、3D 打印北京版圭表实物、北京真实影长刻度、Three.js 互动演示截帧动画与《太初历》时间轴；黄道圆盘 24 格动画，Index 童音 boy_hero；2027-01-02 v2 已更新 B 站 https://www.bilibili.com/video/BV19x1XzNEM7/）
│   ├── dianci.json    # 电磁铁与电磁起重机（横版 16:9 · B站，~224s，通电吸起/断电掉落演示 + 拼装步骤，Index 童音 boy_hero）
│   ├── dongzhi.json   # 冬至的故事（横版 16:9 · B站，219.9s，圆盘聚焦冬至 + 九九消寒图 81 瓣染色，Index 童音 boy_hero）
│   ├── keju-wugong.json # 贡生有五种，也是科举正途，你知道吗？——科举与五贡（S07 第 1 期 · 横版 16:9 · B站，22 屏，淡蓝科技风（无横线）/ 生员基础与生员三等两屏 / 生员注册·县学与太学 / 阶梯 / 举人（左宗棠像）+ 进士 + 科举功名金字塔 / 五贡组成图 / 贡生缘起 + 五贡演变时间轴 / 正途异途 + 古文来源栏 + 片尾资料来源屏，IndexTTS news_f 新闻主播女声 + 人声通透滤镜）
│   ├── dongzhi-dy.json # 冬至的故事抖音竖版（1080×1920 · 9:16，219.9s，复用原音原时间轴 + body.douyin 原生重排，发布清单 `docs/dongzhi-douyin-publish.md`）
│   ├── alphapi.json   # 给小学生介绍 AlphaPi，顺便普及一点单片机知识（横版 16:9 · B站，童趣主题，17 屏 63 句双人对话，girl_jie + boy_hero）
│   └── xiangyu.json    # 相遇问题（竖版 3:4，超出课本，练习用）
├── english/            # ★ 第二条生产线：课本跟读视频（课本页原图 + 镜头跟随 + 字幕条）
│   ├── README.md       # 系列规范：新做一期照这里抄
│   └── unit5-weather/  # 人教五上 Unit 5 Weather（横版 16:9，294s，59 句）
├── studio/             # 管线台：本机 Web + PySide6 桌面窗口 + 系统托盘，展示流程与分系列历史
├── covers/<id>/        # 各期封面（B 站 16:9 / 抖音 9:16 · 3:4）
├── assets/             # 剧本专属素材（拓片字形、封面插图），按 id 分目录
│   ├── daxue/          # 兆字金文/小篆/楷书拓片、封面角色插图
│   ├── dongzhi/        # 医圣张仲景像（含 @2x 放大版）、九字消寒图、梅花消寒图
│   └── alphapi/        # AlphaPi 主板正/背面实拍、单片机/两个小脑子/三个动作卡通插画（来自 alphapi-playground）
├── engine/
│   ├── build.py        # 主流程（配音→时间轴→渲染→混音→编码）
│   ├── tts_edge.py     # edge-tts 配音（在线合成，少年音）
│   ├── tts_index.py    # Index TTS 网关配音（克隆童声精品线）
│   ├── tts_kokoro.py   # Kokoro 离线配音（断网兜底）
│   ├── bgm.py          # 程序化配乐（五声音阶，零版权）
│   ├── render.py       # Playwright 逐帧截图
│   └── snap.py         # 任意时间点截图，用来快速查版式
├── templates/
│   ├── player.html     # 播放器：把时间轴变成 DOM
│   ├── icons.js        # 简笔画图标库（动物/人/飞机/声音/光/车，单色线稿）
│   ├── style.css       # 视觉系统：色板/字体/版式
│   └── scenes.js       # 场景模板库
├── tools/
│   ├── check_video.py  # 成片编码 / 封装自检（faststart、yuv420p/tv、44100Hz）
│   └── repair_mp4.py   # 旧片按规范批量合规重编码
├── out/<id>/           # 产物：mp4、mix.wav、frames、timeline.json、sheet.jpg
├── docs/
│   ├── scripts/           # 讲稿文字版（每期一个 JSON：画面文字+旁白+课本出处）
│   │   └── sudu.json
│   ├── lucheng-lesson.md  # 课本梳理 + 讲稿 + 易错点
│   ├── storyboard.md      # 立冬分镜
│   ├── alphapi-storyboard.md  # AlphaPi 分期分镜（17 屏，从 content/alphapi.json 生成）
│   └── keju-wugong-lessons.md # 科举第 1 期经验总结（内容边界、版式、制作流程、B 站发布）
└── requirements.txt    # 依赖清单（装在 conda 环境 vibe12 里，不用 .venv）
```

## 已有成片

| 片子 | 内容 | 时长 | 脚本 |
|---|---|---|---|
| `out/lidong/S02-lidong.mp4` | 立冬（二十四节气） | 78.6s | `content/lidong.json` |
| `out/lucheng/S05-lucheng.mp4` | 路程·时间·速度（四上数学） | 167.3s | `content/lucheng.json` |
| `out/xiangyu/S05-xiangyu.mp4` | 相遇问题（超出课本，仅作练习；竖版 3:4 · 童趣主题） | 68.9s | `content/xiangyu.json` |
| `out/sudu/S05-sudu.mp4` | 路程·时间·速度（人教版四上 P79–P80 · 竖版 3:4 · 童趣主题 · 含竞走演示） | 89.3s | `content/sudu.json` |
| `out/dong/S02-dong.mp4` | 「冬」字演变（汉字/节气 · 竖版 3:4 · 童趣主题 · 楷体→甲骨→金文→小篆） | 69.7s | `content/dong.json` |
| `out/xue/S02-xue.mp4` | 「雪」字演变（汉字/冬天 · 竖版 3:4 · 童趣主题 · 落雪 + 接雪化水动画） | 70.3s | `content/xue.json` |
| `out/daxue/S02-daxue.mp4` | 大雪节气 + 《江雪》+ 瑞雪民俗 + 「兆」字演变（横版 16:9 · B站 · 拓片贴图 + 封面插图漂浮） | 97.4s | `content/daxue.json` |
| `out/jieqi/S02-jieqi.mp4` | 二十四节气的由来（横版 16:9 · B站 · **v2 圭表增补版** 16 屏 1394 字 321.2s · 在 v1 基础上新增：夏至/冬至正午影长、圭表=表+圭、3D 打印北京版圭表实物、北京真实刻度（夏至 23.64 / 秋分 66.90 / 冬至 159.36 mm）、Three.js 互动演示 360 帧动画（地球公转+24 节气+圭表影长，20fps 放 18s）、周公→《太初历》→一行→郭守敬三千年接力 · 保留黄道圆盘 24 格动画/节气分组/节气歌 · Index TTS 真人童音 boy_hero · 资料源 `guibiao-beijing-solar-terms`；2027-01-02 v2 已更新 B 站 https://www.bilibili.com/video/BV19x1XzNEM7/ · 封面 `covers/jieqi/cover-bili-16x9.png`） | 321.2s | `content/jieqi.json` |
| `out/dianci/S06-dianci.mp4` | 电磁铁与电磁起重机（横版 16:9 · B站 · 通电吸起/断电掉落演示 · 五步拼装流程 · Index TTS 真人童音 boy_hero） | ~224s | `content/dianci.json` |
| `english/unit5-weather/out/S04-unit5-weather.mp4` | 第五单元 Weather 课文跟读（人教五上 · 横版 16:9 · 课本页镜头跟随 + 英中字幕条 · Index 童音 · 语速 90%） | 294.2s | `english/unit5-weather/dialogue.json` |
| `out/dongzhi/S02-dongzhi.mp4` | 冬至的故事（横版 16:9 · B站 · 节气圆盘聚焦冬至（立春置顶/四季色块/冬至左上 315°）· 张仲景与娇耳汤 · 九九消寒图 81 瓣逐日染色 · Index TTS 真人童音 boy_hero；2026-12-21 重渲 · 封面 `covers/dongzhi/cover-dial.png`） | 219.9s | `content/dongzhi.json` |
| `out/dongzhi-dy/S02-dongzhi-dy.mp4` | 冬至的故事·抖音竖版（1080×1920 · 9:16 · `body.douyin` 原生重排：圆盘 760px / 对比卡竖排 / 美食 2×2 / 人物上图下文 / 九朵梅网格 + 下方安全区大字幕 · 复用横版原音轨，不重配 TTS · 封面 `covers/dongzhi/cover-douyin-9x16.png`、`cover-douyin-3x4.png` · 投稿清单 `docs/dongzhi-douyin-publish.md`） | 219.9s | `content/dongzhi-dy.json` |
| `out/alphapi/S01-alphapi-nosub.mp4`（带字幕 B站母版在 NAS，本地这张是 nosub 母版） | 给小学生介绍 AlphaPi，顺便普及一点单片机知识（B站标题；片内标题卡「给小学生介绍 AlphaPi」·横版 16:9 · B站 · 童趣主题 · 17 屏 63 句哥哥妹妹一问一答 · 流程图/加速度计演示 · girl_jie + boy_hero · 板子叫 AlphaPi Zero，念作「阿尔法派 zero」） | 327.9s | `content/alphapi.json` |
| `out/alphapi/douyin/S01-alphapi-douyin.mp4` | 同上的抖音竖版（1080×1920 · 9:16 · 上半卡片放横版画面 + 下半 84px 大字幕 · 同一配音同一时间轴 · `templates/player-v.html` 逐帧渲染） | 327.9s | `content/alphapi.json` |
| `out/alphapi2/S01-alphapi2.mp4` | 让 25 颗小灯说出 HELLO：AlphaPi Zero 第 1 课（第二期 · 横版 16:9 · B站 · 20 屏 84 句 · 点阵 = 一张格子图 / 滚字像小火车 / 九行 hello_only_c3.py 逐句拆 / 三步送进板子（插线·找门牌号·一条命令）/ WROTE 307 回执 / deploy_c3.py 四步（Ctrl-C 三连·raw paste·写 main.py·reset）/ 同步与异步 / 3.5 秒是试出来的 / 改一个字再送 / 三条排查 · girl_ertong_mengmengbaobei + boy_hero（第 2 版换女声、台词改成口语，第 3 版男声台词也口语化）· 沿用 `code` 模板，新增 `figure` 位图插画用法） | 378.6s | `content/alphapi2.json` |
| `out/alphapi2/douyin/S01-alphapi2-douyin.mp4` | 同上的抖音竖版（1080×1920 · 9:16 · 18 屏小标题 · 音轨取横版 S01-alphapi2.mp4 · 栏目名 `vibe-k12 · AlphaPi 第 1 课` · 投稿清单 `docs/alphapi2-douyin-publish.md`） | 378.6s | `content/alphapi2.json` |
| `out/alphapi3/S01-alphapi3.mp4` | 按一下按钮，它就说话：AlphaPi Zero 第 2 课（第三期 · 横版 16:9 · B站 · 22 屏 94 句 · 板子三件零件：灯照旧滚字 / 按一下按钮就能发出声音 / 喇叭第一次开口 · 九行 hello_only_c3.py → 十七行 hello_keys_c3.py（多出八行全在管按钮）· 配对表 A/B/C → A.dat/B.dat/C.dat · led_show_string_async 派活不站着等 · 每 0.1 秒拍一张按键照片，只认 0→1 的上升沿 · 门铃与三根手指 GPIO 10/1/3 · 声音卡片：TTS 念一声（音色 news_f）→ 24k/16bit WAV → 22050 格/8 位/46 字节标签，音量拉长 1.82 倍，C 收听两遍「西」中间停 0.15s · 送进还是那三步，只换文件名 · 真踩过的坑：循环里问小助手问多了板子睡着 → 改成直读 GPIO · 三件事同时发生 · v2 按文档 2.1 增补 4 屏：13 行 vs 63 行清单变长（`growth`）/ 这 3.5 秒怎么等（`tickclock`）/ 多了 3 个小帮手（`helpers`）/ 主循环四个站（`loopmap`）；并升级 `statement` 笔刷下划线、`flow` SVG 箭头+流动光点、`figure` 四角取景角标 · girl_ertong_mengmengbaobei + boy_hero） | 416.2s | `content/alphapi3.json` |
| `out/alphapi3/douyin/S01-alphapi3-douyin.mp4` | 同上的抖音竖版（1080×1920 · 9:16 · 22 屏小标题 · 音轨取横版 S01-alphapi3.mp4 · 栏目名 `vibe-k12 · AlphaPi 第 2 课` · 投稿清单 `docs/alphapi3-douyin-publish.md`） | 416.2s | `content/alphapi3.json` |
| `out/alphapi4/S01-alphapi4.mp4` | 三步做出迎宾小机器人：AlphaPi Zero 第 3 课（第四期 · 横版 16:9 · B站 · 25 屏 107 句 1951 字 · 两个新零件：红外人体感应模块插 P1 = 5 号脚 / RGB 彩灯板插 P2 = 4 号脚 · 三小步：红外眼睛每 0.2 秒读一次（预热十几秒·挥挥手）→ ShowRainbow 亮半秒 clear 灭半秒（板上 1–14 号 = 程序 0–13）→ 做声音卡片 welcome.dat，do_welcome 派活 + play_record_loop 打心跳 · 真坑：心跳循环里睡 150ms 声音会断断续续，改成心跳全速打、彩灯每 180ms 换一次，整段 2.6 秒 · 只认 0→1 上升沿 · 四道新 SVG 动画模板 `pinmap` / `irsense` / `rgbring` / `relay` · girl_ertong_mengmengbaobei + boy_hero） | 500.9s | `content/alphapi4.json` |
| `out/alphapi4/douyin/S01-alphapi4-douyin.mp4` | 同上的抖音竖版（1080×1920 · 9:16 · 25 屏小标题 · 音轨取横版 S01-alphapi4.mp4 · 栏目名 `vibe-k12 · AlphaPi 第 3 课` · 投稿清单 `docs/alphapi4-douyin-publish.md`） | 500.9s | `content/alphapi4.json` |
| `out/alphapi5/S01-alphapi5.mp4` | 给 Zero 刷上小智 AI：AlphaPi Zero 第 4 课（第五期 · 横版 16:9 · B站 · 26 屏 118 句 1945 字 · 刷机前三件准备 → 先认门牌号（AlphaPi2 vs ONES2）→ esptool 备份 read-flash → Failed to connect 查串口 → 网页刷机 `AlphaPi_Xiaozhi_Flasher_V2.4.16.html` 分文件烧录 → 串口看到 V2.4.16 → 配网四跳（热点 → 手机 → 192.168.4.1 → 家里 2.4GHz Wi-Fi）→ xiaozhi.me 绑定 6 位号码，旧号码不作数 → 按住 C 键说话 → write-flash 写回备份 → 给大人的五条小规矩 → 步骤太多请 AI 帮手 + Skill 是给 AI 的说明书（8 件事）· 新增两个 SVG 动画模板 `flash` / `wifi` · girl_ertong_mengmengbaobei + boy_hero · 2026-12-21 版：01 封面配图换小智问答实拍合成图 `cover-art.png`、第 18 屏改 `figure` 双实拍 `qa-pair.png`（台词不变）） | 513.4s | `content/alphapi5.json` |
| `out/alphapi5/douyin/S01-alphapi5-douyin.mp4` | 同上的抖音竖版（1080×1920 · 9:16 · 26 屏小标题 · 音轨取横版 S01-alphapi5.mp4 · 栏目名 `vibe-k12 · AlphaPi 第 4 课` · 投稿清单 `docs/alphapi5-douyin-publish.md`） | 513.4s | `content/alphapi5.json` |
| `out/alphapi6/S01-alphapi6.mp4` | 给小智 AI 接一座 NAS 媒体库：AlphaPi 第 6 期（横版 16:9 · B站 · 技术向单人口播 · 17 屏 44 句 827 字 · 架构：AlphaPi → NAS MyXiaoZhi_MediaServer :8100 → 曲库/书库 · 8bit/24kHz/单声道 PCM 实时转码 · compose 三处挂载 + `/api/health` + `/api/selftest` 36000 字节 · 地址区别：R1 `:8100` / AlphaPi `:8100/ap/play` · ffmpeg 抽 58 MKV + 44 MP4 音轨 → 102 MP3 · 72 歌手 / 98 专辑 + ID3 + 封面 · MKV 归 `/volume1/music_video` 留给 Jellyfin · Audio MediaServer :8765 六站做有声书（Kavita / Ollama qwen2.5:7b single slot / 转写稿 role·voice·speed·text / TTS 30 音色 / 24kHz 64k MP3 / 发布 `/volume1/web/audiobooks/<书名>/`）· 新增 3 个 SVG 动画模板 `arch` / `transcode` / `bookforge` · Edge TTS `zh-CN-YunyangNeural` rate +5% · 完整演讲稿 `docs/alphapi6-transcript.md`） | 179.2s | `content/alphapi6.json` |
| `out/keju-wugong/S07-keju-wugong.mp4` | 贡生有五种，也是科举正途，你知道吗？清代科举里的科甲与五贡（S07 科举与制度 第 1 期 · 横版 16:9 · B站 · 22 屏 64 句 1900 字 · 淡蓝科技风 `theme=tech`（四角光斑+圆点网格，无横向彩线）· 开宗明义直接讲五贡 · 生员拆两屏（基础 / 三等）· v5 新增生员注册屏（地方府/州/县学→学政岁科两试→五贡考选→贡生入国子监为太学生，重点辨析“贡生≠贡士”）· 科举阶梯上/下/科甲三态（引文提前；殿试页更正为“殿试本身不淘汰，但新贡士须先复试，不合格/试卷有弊/丁忧患病可能除名、罚停或错过殿试”）· 举人（1290 名/科、144480 人、不许捐纳、大挑截取、左宗棠肖像/94 人）+ 进士（112 科 26391 人、甲科授官、会试地域、三鼎甲 14/119）+ 科举功名金字塔（童生→生员→五贡→举人→进士→鼎甲，已去家族视角）· 五贡组成图 + 贡生缘起 + 五贡演变时间轴 + 细目表 · 正途/异途/天花板（“清朝重要职位”）· 凡古文画面下方常驻来源条 + 片尾独立资料来源屏（第 10 项张杰《清代科举家族》）· IndexTTS `news_f` 新闻主播女声 speed 1.06 + 通透度滤镜 · 剧本 `content/keju-wugong.json` · transcript `docs/keju-wugong-transcript.md` · 封面 `covers/keju-wugong/cover-bili-16x9.png`（五贡构成图）· v6 第 01 屏加五贡组成图、第 13 屏圆章改“贡‘士’于京师” · 已发 B 站 https://www.bilibili.com/video/BV1kx2NzXEoM/ （2026-12-29，投稿记录 `docs/keju-wugong-bili-publish.md`）） | 453.4s | `content/keju-wugong.json` |
| `out/python4/S03-python4.mp4` | 两行代码，就能打招呼：四年级 Python 第 1–2 课（横版 16:9 · B站 · 23 屏 92 句 1350 字 · 纯软件无实物 · C++ vs Python 对照（`#include <iostream>`/main/分号 vs 两行）· print 三个秘密 · 文字乘法 · input 拿回文字 → int 拆箱 · 变量不写类型 · 命名规矩 · f-string 自我介绍 · 打招呼机器人 · 第 1 课三句话卡 · 五个符号（`/` 得 3.5、`//` 得 3、`%` 取余、`**` 乘方）· 2.0 与奇偶 · 没有 i++ 只有 `+= 1` · 类型转换三兄弟（int(3.9)=3、int("3.5") 报错先 float）· 注释 · 猜数字计算器 + 时间换算器 · 小结卡 · 预告 if · girl_ertong_mengmengbaobei + boy_hero，`compare` 模板 items 不转义需手写 `&lt;`） | 374.7s | `content/python4.json` |
| `out/py34/S03-py34.mp4` | 会挑路，也会绕圈：四年级 Python 第 3–4 课（横版 16:9 · B站 · 23 屏 92 句 1255 字 · True/False 首字母大写 · 比较答真或假 · `=` 装箱 `==` 比较 · 连续比较三明治 · and/or/not 对照 · 冒号+四格缩进 · IndentationError 与 else 不带条件 · elif 五档 · while 三要素 · 死循环与 Ctrl+C · while True+break 密码锁 · continue 与更新顺序 · 密码是文字要带引号 · 倒计时火箭 · 累加器计数器 · break/continue 对照 · 折纸比珠峰 · girl_ertong_mengmengbaobei + boy_hero） | 360.0s | `content/py34.json` |
| `out/py56/S03-py56.mp4` | 它自己会数数：四年级 Python 第 5–6 课（横版 16:9 · B站 · 23 屏 92 句 1206 字 · while 自己数 / for 像发牌机 · range(5) 与包头不包尾 · C++ 三段式 vs 一个 range · 步长与倒序 · 终点要加一 · for 遍历字符串 · for/while 什么时候用谁 · 星星塔 · 1 加到 100 · 第 5 课四句话卡 · break 与 continue · 九九乘法表嵌套循环 · 内层 break 只跳内层 · 计数与标记两个罐子 · 幸运数字 · 鸡兔同笼 · 三个罐子对照 · 第 6 课四句话卡 · 预告列表 · 封面插图沿用 `assets/py56/images/py-art.png` → 剧本里写 `assets/images/py-art.png`，girl_ertong_mengmengbaobei + boy_hero） | 358.0s | `content/py56.json` |
| `out/py78/S03-py78.mp4` | 想装多少装多少：四年级 Python 第 7–8 课（横版 16:9 · B站 · 23 屏 96 句 1243 字 · 变量一格 vs 列表收纳箱 · C++ 定长数组 vs 橡皮筋列表 · 方括号与下标 · 负下标从后门进 · 越界 IndexError · append/insert/extend · remove 删值 / pop 叫号带礼物 / del / clear · for 遍历与 range(len()) · 大坑 `b = a` 不是复制（两把钥匙）· copy 与 `a[:]` · 第 7 课四句话卡 · in/not in/index/count · sort 原地排返回 None · sort/reverse · 切片含头不含尾与 `[::-1]` · 二维列表 `grid[1][2]` · 别边遍历边删（新建 kept）· 四个小助手 sum/max/min/len · 第 8 课四句话卡 · 预告 random · girl_ertong_mengmengbaobei + boy_hero） | 357.1s | `content/py78.json` |
| `out/py910/S03-py910.mp4` | 会摇骰子的售货机：四年级 Python 第 9–10 课（横版 16:9 · B站 · 23 屏 92 句 1239 字 · 程序不会碰运气 · C++ srand/rand vs Python random · import random 写最上面 · randint 两头都包 vs range 不包 · choice 抓阄 / shuffle 原地洗返回 None / sample 不重复抽 · 骰子大战 if-elif-else · 班级抽奖机 len 先数人数 · 电脑的拳头 choice 伏笔 · 第 9 课四句话卡 · 第 10 课钩子：同样活儿写三遍不如造售货机 · def 定义与调用/定义不执行调用才执行 · return 返回值可接可算 · print 是喇叭 return 是快递盒 · add_print→None vs add_return→8 · 局部变量 NameError · 默认参数与关键字参数 · triangle_area / is_even · calc 多分支 return 与除数为 0 拦截 · flow 函数三件事 def 配方/调用投币/return 出货 · 第 10 课四句话卡 · 预告石头剪刀布 · girl_ertong_mengmengbaobei + boy_hero） | 352.1s | `content/py910.json` |
| `out/py1112/S03-py1112.mp4` | 会猜拳，还会猜数：四年级 Python 第 11–12 课（横版 16:9 · B站 · 20 屏 80 句 985 字 · 结业作品：石头剪刀布 + 数字猜谜 · 需求先行 输入/处理/输出 · 版本1 单局 input+choice+if/elif/else · 平局先写 赢的三句用 or 连、反斜杠续行 · 版本2 while True + q 先 break + not in choices continue 重输 · 版本3 win/lose/draw 三计分板 · 调试固定电脑成石头、查 break · 升级三局两胜 `while win < 2 and lose < 2` · 第 11 课四句话卡 · 第 12 课 answer=randint(1,100) / int(input()) / count / 大了小了猜对了 / break · input 是文字 "10"<"9" 套 int · 标记变量 guessed=False→True · 版本2 count<7 限次 · 二分法 2^7=128 七次必中 · binary.py low/high 夹范围电脑猜 1–1000 · 开发方法 先跑通再一版版加 · 十二课本领清单表 6 行 · 第 12 课四句话卡 · 毕业 outro 下一站 turtle 与字典 · girl_ertong_mengmengbaobei + boy_hero） | 303.3s | `content/py1112.json` |

### NAS 归档（AlphaPi 系列）

成片与封面按「期」分目录存放在 `/Volumes/video/2026/单片机/` 下，不再平铺：

| 目录 | 放什么 |
| --- | --- |
| `第1期-从ESP32到AlphaPi/` | 横版（带字幕 B站母版）· 封面 · 抖音竖版 · 抖音封面 9:16 / 3:4 |
| `第2期-让25颗小灯说出HELLO/` | 横版 · 封面 · 头条版 · 头条封面 · 抖音竖版 · 抖音封面 9:16 / 3:4 |
| `第3期-按一下按钮它就说话/` | 横版 · 封面 · 抖音竖版 · 抖音封面 9:16 / 3:4（第三期没做头条版） |
| `第4期-三步做出迎宾小机器人/` | 横版 · 封面 · 头条版 · 头条封面 · 抖音竖版 · 抖音封面 9:16 / 3:4 |
| `第5期-给Zero刷上小智AI/` | 横版 · 封面 · 头条版 · 头条封面 · 抖音竖版 · 抖音封面 9:16 / 3:4 |
| `第6期-给小智AI接一座NAS媒体库/` | 横版 · B 站封面 · 头条封面（试点期未做抖音竖版） |

视频文件以 `<编号>-<中文标题>-<类型>.<ext>` 命名（封面仍沿用 `<中文标题>-<类型>.<ext>`）。备份顺序固定：先 `md5` 核对本地 `out/`、`covers/` 与 NAS 同名文件 → 覆盖同名文件 → 再删旧版，别让旧版本留在 NAS 上（第二、三期换过封面板子实拍，曾出现 NAS 里还是旧片的情况）。

### NAS 归档（二十四节气系列）

成片与封面按「期」分目录存放在 `/Volumes/video/2026/二十四节气/` 下（2026-12-22 整理，不再平铺），视频文件命名为 `<编号>-<中文标题>-<类型>.<ext>`（封面保持原名）：

| 目录 | 放什么 |
| --- | --- |
| `立冬-冬天的第一个节气/` | 横版 16:9 · B站封面（2026-12-22 补生成） |
| `大雪-瑞雪兆丰年/` | 横版 16:9 · B站封面 · 抖音竖版 9:16 · 抖音封面 9:16 / 3:4（封面 2026-12-22 补齐） |
| `冬至的故事/` | 横版 16:9 · B站圆盘封面 · 抖音竖版 9:16 · 抖音封面 9:16 / 3:4 |
| `二十四节气的由来/` | 横版 16:9 · B站圆盘封面 |
| `「冬」字的故事/` | 竖版 3:4 · 封面 3:4（封面 2026-12-22 补生成） |
| `「雪」字的故事/` | 竖版 3:4 · 封面 3:4（封面 2026-12-22 补生成） |
| `小寒-黄经285°有多冷/` | 横版 16:9 新首屏（整图冰蓝封面，2027-01-02 重渲染）· 头条横版（AAC 48kHz/192k 重封装）· 抖音竖版 9:16 · B站封面 16:9 / 4:3 · 头条封面 16:9（中心安全区）· 抖音封面 9:16 / 3:4（2027-01-02 归档，md5 已逐一核对） |

节气系列封面的本地留档在 `covers/{lidong,daxue,dongzhi,jieqi,dong,xue}/`，对照表与重生成命令见 `covers/README.md`。

### NAS 归档（科举系列）

| 目录 | 放什么 |
| --- | --- |
| `/Volumes/video/2026/科举/第1期-贡生有五种也是科举正途/` | 横版 16:9 成片 `S07-keju-wugong-贡生有五种也是科举正途.mp4` · B站封面（五贡构成图）· 头条封面 · 4:3 封面预览（2026-12-29 v6 改版归档，md5 已核对） |

## 跑一条片子

```bash
cd vibe-k12

# 整片
~/miniconda3/envs/vibe12/bin/python engine/build.py content/lidong.json

# 整片，帧用 JPEG 存（默认，比 PNG 快 3.5 倍，画质实测 PSNR 52.6dB）
~/miniconda3/envs/vibe12/bin/python engine/build.py content/lidong.json --fmt jpg

# 不请求独显（A/B 对比用）
~/miniconda3/envs/vibe12/bin/python engine/build.py content/lidong.json --no-dgpu

# 先渲 20 秒试片（改版式时用这个，别整片跑）
~/miniconda3/envs/vibe12/bin/python engine/build.py content/lidong.json --clip 20

# 只重渲画面（配音已生成过）
~/miniconda3/envs/vibe12/bin/python engine/build.py content/lidong.json --skip-tts

# 只看某几个时间点的版式
~/miniconda3/envs/vibe12/bin/python engine/snap.py out/lidong 12 30 46 63
```

产物在 `out/<id>/`：`<编号>.mp4`、`mix.wav`、`frames/`、`timeline.json`、`sheet.jpg`（联系表）。

## 换一期内容 = 换一个 JSON

新建 `content/xxx.json`，结构固定，**不用碰代码**：

```json
{
  "meta":  { "id": "xxx", "title": "...", "fps": 30,
             "width": 1920, "height": 1080,
             "lead_in": 0.8, "tail": 2.4, "bgm_gain": 0.085 },
  "voice": { "engine": "edge", "name": "zh-CN-YunxiaNeural",
             "rate": "+6%", "pitch": "+12Hz" },
  "scenes": [
    { "template": "cover",
      "narration": "旁白文本",
      "pad": 1.6,
      "props": { "title": "...", "sub": "..." } }
  ]
}
```

- `narration`：这一屏的旁白。**场景时长 = 旁白时长 + pad**，自动算时间轴，不用手调。
- `pad`：旁白说完后多停留几秒，给画面呼吸。
- 不写 `narration` 时用 `dur` 指定固定秒数。
- 换配音引擎：`"engine": "index"`（克隆童声，见下）或 `"engine": "kokoro"`，`name` 改成对应音色。
- **配图放哪**：剧本里写 `"art": "assets/images/board-front.jpg"` 只是网页里的相对路径，真正能把图带进 `out/` 的只有 `assets/<meta.id>/` 这一个目录（build 会整目录拷到 `out/<id>/assets/`）。所以图要放 `assets/alphapi2/images/board-front.jpg`；只放在 `assets/images/` 里，封面上那张图会**静默不显示**（不报错，最容易漏）。
- **图位（figure）里的 SVG 必须先进 `tools/raster_svg.py` 栅格成 PNG**：`figure` 是 `<img src>`，那种只有 `viewBox`、没写 `width/height` 的导出 SVG 被 `<img>` 引用时内在尺寸是 0，画面上只剩一张白纸、控制台不报错。栅格命令 `~/miniconda3/envs/vibe12/bin/python tools/raster_svg.py 输入.svg 输出.png 960 700`。
- **念法修正**：字幕显示英文/文件名，配音要换读法时给这一句加 `say`（如 `text: "读 main.py。"` + `say: "读 main 点 P Y。"`）。`--skip-tts` 会复用旧 wav，改了 `say` 必须先把那句的 `out/<id>/audio/seg_XX_lY.wav` 删掉再跑，否则读的还是老音。
- **多音字要拿同音字喂**：IndexTTS 按字默认读音，「九行代码」会把「行」读成 xíng。别在字幕上改字，给那句写 `say` 用同音字「杭」把 háng 送进去（`text: "清单就九行"` + `say: "清单就九杭"`），字幕照旧显示「行」。同理「重/长/觉」这类字也照这个办法。

## English 系列：课本跟读视频

主线是「Agent 画界面」，这套是**不画界面**：底片直接用课本页照片，只做镜头跟随 + 字幕条。
孩子认的是自己那页书，重绘反而让他们觉得陌生。完整规范见 [`english/README.md`](english/README.md)。

新做一期的硬性要点（踩过坑才定的，别改）：

1. **台词先补全**：课本替换句型只给一组范例，必须逐条展开（六城市 / 五列天气 / 四城看图问答 / 天气×活动四组），一句一条不漏。
2. **手写笔记不读不写**：铅笔字（Sun→Sunny、10/ten）不进内容，画面保留原图。
3. **底片 cover 裁切到 4K**，不用 contain 补白边。
4. **镜头 0.55 秒内到位后静止**（`SETTLE`），别整句线性推拉——那会让家长觉得"语音和画面对不上"。
5. **逐句对准气泡**：坐标是相对课本页的归一化 (x, y, z)；横跨半页的长句要把 z 降到 ~1.24，否则句子被切边。
6. **语速 90%**；句间 1.0s、替换段 1.35s、换节 1.8s、问句再 +0.5s（实测 1.2–2.0s）。
7. **字幕**：白底卡 + 说话人 pill + 英中双行；正文在中部的板块（明信片）字幕移到顶部。
8. **音色**：旁白与课文里的女孩统一 `girl_english_gentle`，普通男声 `man_english_nanshen`，其余男孩童声。
9. **交付前**：`loudnorm=I=-16:TP=-1.5`、逐板块抽帧核对、`+faststart`。

## 可用的场景模板

| template | 画面 | 主要 props |
|---|---|---|
| `cover` | 封面大标题 + 印章（可选 `size` 覆盖字号，长标题防换行）；`art` 挂右侧插图，带轻微上下漂浮 | `kicker` `title` `sub` `seal` `corner` `size` `art` |
| `seasons_pie` | 大圆切成四块披萨扇形，逐块旋转生长，末块描红弧 | `head` `items[{t,s}]` `active` |
| `seasons` | 四个圆环并列（早期版，保留兼容） | `items[{t,s}]` `active` |
| `terms_circle` | 黄道圆盘：圆环 → 十字四分 → 12 月辐条 → 24 节气辐条逐条生长，24 个节气名按黄经落位，二分二至（春分/夏至/秋分/冬至）描红；`focus` 指到某个节气时，那一块扇形从圆心长出来并呼吸，标签放大描红加光环，其余节气压暗 | `head` `focus` |
| `statement` | 两行大字陈述 + SVG 笔刷下划线（`stroke-dashoffset` 描出来）+ 脚注；`theme-kids` 额外显示几枚缓慢浮动的小圆点装饰。`s2` 可单独调第二行字号（默认 150px；长英文串如 `file:// · localhost · HTTPS` 用 108 防左右溢出） | `lines[]` `foot` `s2` |
| `bigchar` | 超大单字 + 拼音 + 释义 + 对照条目 | `char` `pinyin` `gloss` `pairs[{k,v}]` |
| `quote` | 竖排引文 + 出处；`lines[]` 每列为一句（≤7 字防自动折列），`font` 可覆盖竖排字号；`mode:"h"` 改横排童谣体（长句子、多行歌词用它，避免竖排顶到装饰线） | `lines[]` `source` `font` `mode` |
| `compare` | 左右两栏对比 | `left{title,items[]}` `right{...}` |
| `timeline` | 横轴四节点，可高亮 | `points[]` `active` `badge` `fact` |
| `ritual` | 左标题 + 右三步流程 | `title` `steps[{n,t}]` |
| `food` | 圆角卡片（3~5 张），字符或图标 + 名称 + 说明；`items[].icon` 挂简笔画 | `title` `items[{e|icon,n,d}]` `note` |
| `table` | 成绩表：表头 + 数据行，可高亮；`rows[].icon` 给首列挂简笔画。`widths`（如 `[0.8,1.0,1.5]`）调列宽，`scale`（如 `0.82`）+ `width` 整体缩放，5 行以上的密表用它压到字幕线以上 | `title` `cols[]` `rows[{cells[],hl,icon}]` `note` `widths` `scale` `width` |
| `formula` | 三词公式，逐块落下，每项带释义 | `a` `b` `c` `op` `ca` `cb` `cc` `note` |
| `motion` | 路面 + 小车匀速行驶 + 时间/路程/速度实时读数 | `v` `path` `tMax` `unitT` `unitD` `title` `note` |
| `ratio` | 关系三角：路程在顶，速度×时间在下，三个变形公式 | `top` `left` `right` `formulas[]` `note` |
| `race` | 竞走演示（竖版专用）：三条跑道 + 顶部 0–280 米距离尺 + 小人头顶实时米数 | `title` `len` `tMax` `lanes[{icon,name,t,d,color}]` `note` |
| `meet` | 相遇演示（竖版专用）：两人相向匀速前进 + 合走进度条 + 相遇闪光 | `title` `len` `v1` `v2` `n1` `n2` `sumText` |
| `glyph` | 字形演变：朝代标签 + 白卡内字形 + 注释条目；线稿收在 `GLYPHS` 表，也可用 `img` 挂真实拓片/字形图（横版左图右注，竖版上下排布） | `era` `img` 或 `glyph`(`kaishu`/`jiagu`/`jinwen`/`xiaozhuan`/`xuejiagu`/`xuejinwen`/`xuexiaozhuan`/`zhaoxiaozhuan`) `char` `pinyin` `tone` `notes[]` `snow` `anim`(`catch`/`crack`) |
| `card` | 结尾知识卡（定格收藏）：序号条目 + 脚注 | `title` `items[]` `foot` |
| `magnet` | 电磁铁演示：电池 + 开关 + 线圈铁芯，前半段通电吸起回形针、后半段断电掉落，状态徽章随时间切换 | `title` |
| `figure` | 附件原图展示位：左图（白衬纸 + 投影 + 极慢推近 + 四角 SVG 取景角标逐段描出）右文（小题 + 大标题 + 圆点条目 + 图注），给文物/画像/拓片这类"必须用真图"的素材 | `img` `kicker` `title` `lines[]` `cap` `wide` |
| `plum` | 九九消寒图动画：九朵梅 × 九瓣 = 81 瓣，按天数一瓣一瓣染红（右下角可挂原图对照），同时跑「第 N 天」计数与进度条 | `head` `note` `done` `ref` |
| `outro` | 结尾三行 + 落款印章 | `lines[]` `tag` |
| `flow` | 流程图：一串节点带箭头逐段长出（`dir:"td"` 改纵向），箭头是 SVG 路径（线 + 箭头描边生长，画完沿线跑一颗小红点），可挂简笔画图标与脚注 | `head` `dir` `nodes[{t,s,icon}]` `links[]` `note` |
| `tilt` | 加速度计演示：板子按场景时间分四段（平放 → 摇 → 倾斜 → 翻面），右侧 x/y/z/合量实时数字，合量越界变红 | `title` `note` |
| `code` | 代码卡片：文件条（三色圆点 + 文件名 + 语言标签）+ 行号 + 等宽代码；`lines[].k` 给行上色（`c` 注释灰、`k` 关键字蓝），`lines[].hl` 该行从第 70px 起擦入一条黄色高亮条（避开行号）。`fs` 调字号（10 行用 33、5 行用 40），`w` 调卡片宽（默认 1320） | `file` `tag` `lines[{t,k,hl}]` `note` `fs` `w` |
| `growth` | 两份文件行数对比：左右白卡，13 行 vs 63 行代码条用 SVG 直线逐行描边长出（旧 13 行浅蓝灰、新增 50 行主题蓝），行数计数滚动，右侧括号描出三组标注，建完后一道柔光扫过新增区 | `head` `left{tag,file,rows,stat,note}` `right{tag,file,rows,base,stat,note}` `extra[]` `foot` |
| `tickclock` | 两条时间轴对比「怎么等」：上道一条大弧线睡到底 + zzz 上飘 + 闹钟响；下道 35 格刻度（每 0.1 秒）被播放头循环扫亮、实时毫秒/次数读数，到 3500 毫秒提示「喊滚一圈」 | `head` `lane1{tag,title,code,bubble,end}` `lane2{tag,title,code,end}` `chips[]` `foot` |
| `helpers` | 三个「小帮手」并排卡：序号徽章 + 内联 SVG 线稿图标逐笔描边画出（哨子 / 相机 / 图书卡，`pathLength=1` + `stroke-dashoffset`），随后三卡按节奏轮播高亮 | `head` `sub` `cards[{n,name,icon,what,like}]` `foot` |
| `loopmap` | 主循环「跑道」：体育场形环形轨道，流动虚线绕圈，一颗小圆点沿路径循环奔跑，靠近哪个站点哪站就高亮 | `head` `stations[{t,s}] ×4` `foot` |
| `pinmap` | 插口对照（第四期）：左边板子 P1/P2 两个插口 → 中间脚号小胶囊 → 右边模块卡；SVG 连线 `pathLength=1` 描边生长 + 流光圆点沿线跑，模块卡依次弹入，红外半球发波纹、彩灯板跑马 | `head` `board` `rows[{port,gpio,mod,code}]` `foot` |
| `irsense` | 红外读数时间轴（第四期）：`0 → 1 → 0` 方波按播放头进度描出，播放头线/点推进，半球波纹只在读数为 1 时发射，右侧 `v = 0/1` 气泡翻牌 | `head` `total` `hi` `chips[]` `foot` |
| `rgbring` | 14 颗彩灯环（第四期）：14 颗 LED 环绕 1 秒周期逐颗点亮，中心文字在 `ShowRainbow()` / `clear()` 间切换，右侧节奏条被 `clipPath` 推进 | `head` `onText` `offText` `foot` |
| `relay` | 一次欢迎的「接力赛」（第四期）：屏幕/喇叭/彩灯三路 0→2.6 秒同时跑；走马灯 `x` 平移滚出 Welcome（滚到窗口正中停）、声波竖线随播放头起伏、彩灯每 180ms 翻转、方波 `clipPath` 画亮 | `head` `dur` `flip` `lanes[{t,s,note}]` `foot` |
| `flash` | 网页刷机（第五期）：左侧 HTML 文件卡，右侧 4 块固件（引导程序/分区表/资源文件/主程序）依次写入，进度条 `width` 推进，烧录日志逐行出现，对勾描边 + 完成圈脉冲 | `head` `html{name,meta,bullets}` `blocks[]` `log[]` `done` `foot` |
| `wifi` | 配网四跳（第五期）：热点 → 手机 → 浏览器 192.168.4.1 → 家里 Wi-Fi；三道弧线描边生长 + 数据包圆点沿线跑（`getPointAtLength`），到站节点高亮，热点雷达圈 `r/opacity` 循环 | `head` `nodes[{icon,t,s}]` `chips[]` `foot` |
| `arch` | 板子 → NAS 架构（第六期）：AlphaPi / R1 与在线音乐 / 本地音乐 / 有声书分列两侧，服务端呼吸 + 双圈光环 + 机架 LED 闪烁，五条路径描边生长，橙/青数据包往返跑 | `head` `foot` |
| `transcode` | 服务端实时转码（第六期）：播放头扫亮 44.1k 波形 → ffmpeg 双环旋转 + 三行规格点亮 → 8 台阶量化 PCM 波形，数据方块在面板间穿梭 | `head` `foot` |
| `bookforge` | 有声书六站生产线（第六期）：找书 → 分析 → 转写稿 → 配音 → 章节 MP3 → 发布 NAS，轨道推进 + 数据包接力 + 当前站放大 + 完成打勾 + 图标小动作 | `head` `foot` |
| `shengyuan_base` | 生员＝科举基础（S07）：左侧四层小阶梯（生员红框高亮）+ 上升路径/光点；右侧定义卡 + “最低一层 / 往上考的起点 / 五贡从这里选”三张要点卡错峰翻入、轮转高亮 | `head` `foot` |
| `shengyuan` | 生员三等（S07）：顶部定义卡“附学生 → 增广生 → 廪膳生”，三张分支卡按附（初入学）→ 增（增额）→ 廪（食廪）从左到右排，分支描边依次生长后轮转高亮 | `head` `foot` |
| `exam_ladder` | 科举阶梯三态（S07）：童试→生员（首块标题“生员”，标最低一层）→乡试→举人→会试→贡士→殿试→进士；`focus=lower/upper/kejia` 分段点亮，kejia 态举人/进士描红呼吸 + 科甲公式卡 + 五贡侧梯 | `head` `foot` `focus` |
| `wugong_hub` | 五贡组成图（S07）：中央“五贡·正途出身”印章 + 恩/拔/副/岁/优五卡绕心翻入、轮转高亮，底部虚线框“例贡（捐纳）不算五贡” | `head` `foot` |
| `gongyuan` | 贡生缘起（S07）：地方府州县学 → “贡”字圆章 → 国子监（入监读书 / 就职任教 / 继续应考），底部“最早：岁贡”红卡；箭头描边、圆章呼吸 | `head` `foot` |
| `wugong_timeline` | 五贡演变时间轴（S07）：岁→恩→拔→副→优五节点，每卡分“来历 / 作用”，节点与卡片错峰出现后按序轮转高亮，底部《清史稿》原文卡 | `head` `foot` |
| `juren` | 举人（S07 v4，v5 加左宗棠像）：三列卡片（规模 1290/144480 / 科甲身份、不许捐纳 / 出路壅滞、大挑截取、左宗棠 94 人），右卡右上角嵌入 `assets/images/zuo-zongtang.png` 并配“左宗棠·举人出身”，数字滚动 + 进度条 + 徽章弹入 + 胶囊轮转 + 肖像淡入 | `head` `foot` |
| `jinshi` | 进士（S07 v5）：四格数据条（112 科 / 26391 人 / ≈100% 出仕 / 300+ 鼎甲）+ 三卡（甲科授官 / 会试地域·分省取中 / 三鼎甲与翰林 14/119），数字滚动、要点轮转；原家族样本卡已去掉 | `head` `foot` |
| `keju_pyramid` | 科举功名金字塔（S07 v5，替代原 family_pyramid）：六层 SVG（童生→生员→五贡→举人→进士→鼎甲），自底向上落位 + 右侧三卡滑入 + 逐层白边轮转高亮，左侧“越往上，人越少”虚线箭头；已去掉家族/族人视角 | `head` `foot` |
| `school_system` | 生员注册与五贡选拔（S07 v5）：三栏 SVG（地方府/州/县学 → 五贡考选→贡生 → 国子监太学），底部橙色辨析框“贡生 ≠ 贡士”；生员色目胶囊、五贡印章卡依次弹出，箭头描线推进 | `head` `foot` |
| `wugong_table` | 五贡细目表（S07）：5 行 × 4 列，按讲述顺序 岁→恩→副→拔→优 逐行高亮，拔贡/优贡红色强调 | `head` `cols[]` `rows[{cells,hot,star}]` `order[]` `foot` |
| `zheng_tu` | 正途/异途分流 + 天花板（S07）：`focus=both` 分流图，`focus=ceiling` 锁扣落下拦停五贡上行，天花板内嵌《清史稿》原文 | `head` `focus` `foot` |
| `record_board` | 榜、录、碑档案板（S07 v4；v5 起按用户要求从成片删除，模板保留备用）：乡试录 / 会试录 / 登科录·题名录 / 朱卷四卡落位，右侧进士题名碑刻字逐行显现 | `head` `foot` |
| `references` | 片尾资料来源屏（S07）：两栏十项古籍与论文铺满版面，逐项错峰上浮，右上角“考”印章，底部核对说明 | `kicker` `title` `seal` `left_title` `right_title` `left[]` `right[]` `foot` |


**史料来源栏（`cite`）**：剧本场景顶层加 `"cite": "出处"`，`engine/build.py` 会把它写进时间轴；`templates/player.html` 在画面下方、字幕上方常驻显示`.cite-bar`（`· 资料来源｜…`），竖版 `player-v.html` 同步支持。凡画面出现古文引文、正史制度条文、论文统计数字，一律挂 `cite`；片尾另用 `references` 模板做独立“资料来源”屏，不能只靠口头致谢。

要加新模板：在 `templates/scenes.js` 里加一个函数，返回 `{el, update(local,dur)}`，
并在 `style.css` 加样式。**update 必须是纯函数**——给定时间 t 画面状态唯一确定，
否则就不能任意跳帧、不能断点续渲。

## 竖版（小红书 3:4）与童趣主题

一条片子要出竖版，**只改 `meta`，不动模板**：

```json
"meta": { "theme": "kids", "width": 1080, "height": 1440 }
```

- `player.html` 读 `meta`：`theme` → `body.theme-kids`（亮色板），`height > width` → `body.portrait`。
- 所有竖版差异都写在 `style.css` 末尾的 `body.portrait ...` 覆盖里：字号放大、`compare` 改竖排两卡、`formula` 改上下两行、`ratio` 放大画布，横版数值一律不动。
- **坑**：`scenes.js` 在 player 注入 class 之前就已执行，模板里判断方向必须用 `isPortrait()`（调用时再读 class），不能在模块顶层存常量。
- **坑**：`player-v.html` 的内联 `<style>` 在 `style.css` 之后生效，舞台外框类名若和模板根类名重名会直接盖掉模板样式。原先把外框叫 `.card`，把 `card` 小结模板的根节点盖成了 1080×608 的裁切框（竖版小结屏左侧被切）——已改名 `.vcard`；以后竖版外框别用 `.card / .label / .cap / .foot`。
- 模板硬编码 1920×1080 坐标系的（`motion`、`meet`）在 1080 宽画幅下会溢出；`meet` 已按 1080×1440 重写，`motion` 目前仍是横版专用。

童趣主题色板（`theme-kids`）：天空蓝底 `#EDF7FF` + 四角暖黄/薄荷/天蓝/珊瑚色光斑 + 圆点网格；
墨色 `#123A5A`、珊瑚 `#FF5B5B`、薄荷 `#16C79A`、天蓝 `#2E8BF0`、暖黄 `#FFC53D`。
原来的土黄纸感（`paper`）只留给节气/古诗类，K12 数学、儿童向内容一律用 `kids`。
淡蓝科技风主题（`theme-tech`，S07 科举期）：沿用节气系列的淡蓝天空底 `#F5FBFF → #E3F2FF → #DBF4F0`，左上暖黄、右上薄荷、左下天蓝、右下淡紫光斑 + 44px 圆点网格。v3 已去掉此前过直过硬的横向彩线（`#stage` 只留四角光斑与底色渐变）；科举模板卡片改冷白底、蓝调描边，来源条改冷白半透明底。`meta.theme=tech` 时由 `player.html` 自动挂 `body.theme-tech`；封面 `tools/make_cover_keju_wugong.py` 用同款底色与五贡构成图。

## 直观性原则（写内容的第一条，优先于文采）

K12 片子最常见的败笔是"文字很多、图形很少"：念起来都对，孩子记不住。
写任何一期内容前，先按下面七条自检：

1. **名词即图形**。出现动物、车、飞机、声音、光这类可以画出来的名词，名字旁边必须有简笔画，不能只有字。
   图标统一放 `templates/icons.js`（100×100 视口、stroke 3.2、`currentColor` 上色，外部 CSS 决定颜色）。
2. **关系即运动**。只要讲"路程 / 时间 / 速度 / 快慢"这类量，就必须让物体**在一条表示路程的线（跑道、公路上）上真的走一遍**，
   数字跟着位置变，而不是只写公式。参考 `race` 模板：三条跑道 + 顶部距离尺 + 小人头顶实时米数。
3. **图形先于文字**。一屏先让画面动起来，字幕、脚注只做解释；主要信息不超过 3 行。
4. **一屏两个焦点上限**。一个运动主体群 + 一块读数；再多就拆屏，宁可多一屏也不要挤。
5. **风格统一**。线稿图标，不用 emoji 当主体、不用照片；同一屏的图标粗细与颜色数量一致（<=2 个强调色）。
6. **手机尺寸自检**。把画面缩到 360px 宽看：如果只看图形说不出这一屏在讲什么，这一屏就不合格。
7. **每期必须做 SVG 原生动画（硬性，2026-12-21 定）**。入场弹出、淡入淡出不算动画；**每一期至少要有 1 个（建议 2–4 个）"由时间驱动、画面状态真的会变"的 SVG 原生图形动作**——描边生长、属性插值、沿线奔跑、循环点亮、渐变推近都算。第三期 v2 把 `growth` / `tickclock` / `helpers` / `loopmap` 四个 SVG 动画屏加上去之后，观众反馈"画面不单调了、播放效果明显变好"（issue #27 / #29）。**整期只有静态卡片堆叠、或者只有淡入上浮的片子，不再算合格交付**。具体写法见下面「SVG 原生动画（每期必做）」和「视觉设计规范 → 4. 可纳入的 7 种动效」。
   落地办法：写剧本时先给每期挑 2–4 个"必须动起来"的知识点，各自配一个原生 SVG 动画模板（或把现有模板的静态图升级成 SVG 动画），再写其他屏。

配套写法：
- 表格类场景直接在 `content/*.json` 里写 `rows[].icon = "rabbit" / "squirrel" / "monkey" / "walker" / "plane" / "sound" / "light" / "van" / "car" / "clock" / "snowman" / "tanghulu" / "fire" / "porridge" / "skate" / "fisherman"`，首列会自动挂图。
- 运动类场景用 `race`（多主体同场竞赛）或 `motion` / `meet`（单主体沿路移动）；时间一律随时间线性推进，别用缓入缓出，否则"匀速"会被画成变速。
- 字形类场景用 `glyph`；古文字形优先用 `img` 挂裁剪好的真实拓片（放 `assets/<id>/`，构建时自动拷进 `out/<id>/assets/`），SVG 线稿只用于示意性拆解；`snow:true` 开背景落雪，`anim:"catch"` 开"雪花落手 → 融水滴落"，`anim:"crack"` 开龟甲裂纹逐条生长。动画位置必须由 local 时间的纯函数算出，保证可任意跳帧重渲。

## 视觉设计规范（本机实测结论）

这一节是「画面怎么做才不单调」的结论汇总，全部在 Intel Mac + 无头 Chromium 上实测过。
新脚本可以直接照这套方案出分镜，不用再重新试错。

### 1. 三层表现策略

| 层 | 用什么 | 覆盖范围 | 性能成本 |
|---|---|---|---|
| **L1 基础层** | SVG 图形 + `transform/opacity/clip-path` | 90% 的画面 | 几乎为 0 |
| **L2 图标层** | 内联 SVG 图标（Lucide/Tabler/Phosphor） | 条目点缀、类别符号 | 0（内联，不装 npm） |
| **L3 3D 层** | Three.js，单 canvas、局部区域 | 仅"必须有空间感"的 1–2 个镜头 | 帧率 −20%~30% |

原则：**能用 L1 解决就不要上 L3**。这套片子的信息密度靠排版和运动过程，不靠立体感。

### 2. 图标与 emoji：能用，但只当点缀

实测：`🍂 ❄️ 🌱 ☀️ 🐿️ 🧣` 六个 emoji 在无头 Chromium 里**全部彩色正常渲染**，
`document.fonts.check('90px "Apple Color Emoji"')` 返回 true，没有 fallback 成黑白方块。

但有四条硬限制，决定了它只能做配角：

1. **是彩色位图字体，不是矢量**——超过 ~120px 明显发虚，细节丢失。
2. **跨平台不一致**——Apple / Segoe / Noto 三套字形，别人 clone 仓库复现会变样（成片栅格化后不影响观众）。
3. **语义漂移**——同一 emoji 在不同系统、不同年代设计会变，不适合承担图解功能。
4. **授权模糊**——作为字体渲染进视频一般无碍，但把图形当素材分发有风险。

**更推荐：内联 SVG 图标集。**

| 库 | 授权 | 风格 | 适合 |
|---|---|---|---|
| **Lucide** | ISC | 线性 1.5px | 最百搭，可做描边生长 |
| **Tabler** | MIT | 线性 2px | 略厚重，小屏清晰 |
| **Phosphor** | MIT | 线性/填充/双色 | 需要"填充版"时用 |

用法：把用到的十几个 SVG 直接内联进模板，`currentColor` 跟随主题色，不引入依赖。

**红线**：单屏图标 ≤ 6 个；单个 ≤ 画面高度 8%（约 86px）；全片只用一套线性风格，不混用。

### 3. Three.js：可行，但要克制

实测无头环境的 WebGL 能力：

```
webgl: true
renderer: ANGLE (Intel, ANGLE Metal Renderer: Intel(R) UHD Graphics 630)
```

是 **ANGLE Metal 硬件加速**，不是 SwiftShader 软件渲染，所以 Three.js 能在这个截图管线里跑。

四条必须遵守的约束：

1. **禁用 `requestAnimationFrame`**——必须由 `update(local)` 手动调 `renderer.render()`，
   并设 `preserveDrawingBuffer: true`，否则截图会拿到上一帧或空白。
2. **依赖变重**——`three` 打包约 1.2MB，会破坏「零依赖克隆即跑」。
3. **确定性下降**——不同 GPU/驱动浮点差异导致逐帧不完全一致，影响可复现，不影响成片。
4. **只做局部**——canvas 建议 960×540 再放大显示，且全片占比 ≤ 10%。

什么时候值得开 3D：地球倾斜 23.5° 绕日、立体几何展开、镜头在场景里推移。
其余 2D 图解一律走 L1，矢量更锐利、渲染更便宜。

### 4. 可纳入的 7 种动效

| # | 动效 | 实现 | 适合的知识类型 | 成本 |
|---|---|---|---|---|
| 1 | **扇形/环形分块揭示** | SVG path + `stroke-dashoffset` 或逐块弹出 | 四季、占比、进度 | 极低 |
| 2 | **路径描边生长** | `stroke-dashoffset` 100%→0 | 迁徙路线、传播路径、轨迹 | 极低 |
| 3 | **数字滚动计数器** | 由 `f(t)` 算数值 | 225°、11月7日、年代 | 极低 |
| 4 | **遮罩擦除转场** | `clip-path` | 换屏、揭开引文 | 极低 |
| 5 | **图形形变 morph** | SVG path 插值 | 芽→叶→果 的演变 | 中 |
| 6 | **沿曲线运动** | `offset-path` + `offset-distance` | 飘落的叶子、飞行轨迹 | 低 |
| 7 | **卡片翻转** | `rotateY` + `backface-visibility` | 正反面对比、谜底揭晓 | 低 |

前四种能把现在的「淡入 + 上浮」升级成「有因果的运动」，优先用。

**注意**：`filter: blur/glow` 这类逐帧重算的滤镜比 3D 还贵，现有模板刻意没用；
`transform/opacity/clip-path` 是合成层操作，几乎免费。

#### SVG 原生动画（每期必做，第三期 v2 定，新模板照此办）

**为什么写进规范**：第三期 v2 在 `statement` / `flow` / `figure` 上升级、并新增 `growth` / `tickclock` / `helpers` / `loopmap` 四屏纯 SVG 动画后，观众反馈画面不再单调、播放效果明显变好（issue #27、#29）。从第四期起，**每一期至少 1 个（建议 2–4 个）SVG 原生动画屏**，不再接受整期静态卡片堆叠。

**四条原则（与 SVG 动画通用做法一致）**

1. **一份参数化 SVG 模板**：一屏一个模板函数 `(props) => {el, update(local, dur)}`，只把"会动的量"（进度、位置、半径、颜色、透明度）做成 `update` 里的参数，图形本体是固定 `viewBox` 的 SVG。
2. **描边生长用 `pathLength="1"`**：SVG 属性 `pathLength="1"` + CSS `stroke-dasharray: 1`，`update` 里写 `path.style.strokeDashoffset = 1 - q`（`q` 是 0→1 的缓动量）。`path` / `line` / `circle` / `rect` / `polyline` 都适用，这是"线条自己画出来"的通用写法。
3. **位移 / 脉冲改 SVG 属性**：`d`（路径变形）、`cx`/`cy`/`r`（点、圆、脉冲环）、`x`/`y`/`x1`/`x2`/`y1`/`y2`（直线、文字滑动）都在 `update` 里用 `setAttribute` 直接改，浏览器每帧重绘，不需要 CSS 动画。
4. **循环用 `frac(t/周期)`，透明度 / 推近用 CSS `style.opacity` + `transform`**：`frac(t / 周期)` 取小数部分，保证任意 `local` 得到同一画面；`transform: scale/translate` 做推近、浮现，`el.style.opacity` 做淡入淡出（**不要**把 `opacity` 写进 CSS 再用 `setAttribute`——CSS 会盖掉属性，这个是第三期 v2 踩过的坑）。

**硬规矩**

- `update(local, dur)` 必须是**纯函数**：不读 `Date.now()`、不用 `requestAnimationFrame`、不用 CSS `@keyframes` / `transition`——否则 Playwright 任意跳帧、断点续渲全部失效。
- 频率红线：循环动画周期 ≥ 0.3s（每秒 ≤ 3 次），别做频闪（光敏风险 + 平台审核）。
- 只动 `stroke-dashoffset` / SVG 属性 / `transform` / `opacity`，**不用 `filter: blur/glow`**（逐帧重算，比 3D 还贵）。
- 动效要服务知识点：每个动画对应一句"看得见的因果"（清单怎么变长、时间怎么等、图标怎么画出来、主循环怎么转），不为动而动。

**已落地的参考实现**（都在 `templates/scenes.js`，新模板照着抄）

| 模板 / 屏 | SVG 动画手法 | 动的量 |
|---|---|---|
| `growth` | `pathLength=1` + `stroke-dashoffset` 逐行描边长出；数字计数器；描出括号；建完后循环扫光（`frac`） | 行条、计数器、扫描光带 |
| `tickclock` | 时间轴描边生长；刻度逐格点亮（改 `y1/y2` 高度做弹一下）；播放头改 `x`/`cx`；到点脉冲环改 `r`+`opacity`；`zzz` 循环上飘 | 刻度、播放头、脉冲、z 字 |
| `helpers` | 内联线稿图标（哨子/相机/图书卡）`pathLength=1` 描边画出，再轻微呼吸缩放；卡片轮播高亮 | 图标描边、图标缩放、卡片高亮 |
| `loopmap` | 体育场形环路描边生长 + 虚线流动（`stroke-dashoffset` 负偏移）+ 小圆点沿路径跑（分段参数方程算 `cx/cy`）；靠近哪站哪站高亮 | 轨道、流动虚线、圆点、站点 |
| `statement` | 笔刷下划线 `path` 描出来；`theme-kids` 下几枚小圆点按 `sin/cos` 慢飘、半径呼吸 | 下划线、装饰圆点 |
| `flow` | 箭头改成内联 SVG 路径描边生长；箭头上沿线跑一颗小红点 | 箭头、小红点 |
| `figure` | 四角取景角标 SVG 折线逐段描出；图片极慢推近 | 角标、推近 |
| `pinmap` | 连线 `pathLength=1` + `stroke-dashoffset` 描边生长，流光圆点沿 `getPointAtLength` 跑；模块卡弹入；半球波纹 `r/opacity` 脉冲；彩灯 `fill-opacity` 相位错开跑马 | 连线、流光点、波纹、彩灯 |
| `irsense` | 方波分段按播放头进度描出；播放头改 `x/y`；`v` 气泡翻牌；半球波纹周期 0.9s（≥0.3s 不频闪） | 方波、播放头、气泡、波纹 |
| `rgbring` | 14 颗 LED 按 1.0s 周期逐颗改 `r` + `fill-opacity`；中心文字切换；节奏条 `clipPath` 宽度推进 | 彩灯、中心文字、节奏条 |
| `relay` | 走马灯 `x` 平移（`clipPath` 窗口裁切）；42 根声波竖线 `y1/y2` 随播放头起伏；彩灯 180ms 翻转；方波 `clipPath` 画亮 | 走马灯、声波、彩灯、方波 |
| `flash` | 进度条 `rect` 的 `width` 属性；4 块固件 `fill-opacity` 依次亮；对勾 `pathLength` 描边；完成圈 `r/opacity` 脉冲 | 进度条、固件块、对勾、完成圈 |
| `wifi` | 弧线 `pathLength=1` 描边生长；数据包圆点沿 `getPointAtLength` 跑；到站节点 class 高亮；雷达圈 `r/opacity` 循环 | 弧线、数据包、节点高亮、雷达圈 |

**新模板自检**：`snap.py` 在动画起点 / 中段 / 末尾各抽一帧，三帧画面必须真的不一样（不是只有透明度变化）；再确认 `local` 跳回同一时刻画面能复原。

### 5. 性能预算与双显卡实测

本机是 2019 款 16″ MacBook Pro，双显卡（**AMD Radeon Pro 5300M 4GB 独显** + Intel UHD 630 核显）。
实测结论：**Chromium 默认走核显；`--force_high_performance_gpu` 能把它切到独显，但对本项目只值 4%**，
真正的瓶颈是 PNG 无损编码，不是 GPU。

同一段 5 秒、150 帧、1920×1080、完全相同的页面：

| 配置 | ms/帧 | fps | 相对 |
|---|---|---|---|
| 核显 + PNG | 356 | 2.8 | 基准 |
| 独显 + PNG | 341 | 2.9 | +4% |
| 核显 + JPEG q95 | 97 | 10.3 | **3.7×** |
| 独显 + JPEG q95 | 96 | 10.4 | **3.7×** |
| 独显 + JPEG q100 | 114 | 8.7 | 3.1× |

- **GPU 不是瓶颈**：核显→独显在 PNG 与 JPEG 两种抓帧下都只差 1~4ms，说明这一帧的成本在合成与编码，不在光栅化。
- **换掉 PNG 才是关键**：PNG 无压缩编码每帧多花约 250ms。整片实测 **2359 帧：PNG 814 秒 → JPEG 188 秒（4.3×）**。
- **画质够用**：同一帧 PNG vs JPEG(q95) 的 PSNR 是 **52.6 dB**（q100 为 58.8 dB），文字边缘放大对比肉眼无差；
  后续还有 H.264 CRF 18 的二次压缩，JPEG q95 的损失被淹没。所以 `--fmt jpg` 现在就是**默认**。
- **什么时候独显才有用**：加 Three.js / 大画布 / 多层混合的镜头才可能拉开差距，纯 DOM 排版场景没必要为它折腾。
- 开关已内置：`render.py` 的 `high_perf=True`（`build.py` 默认开），关掉用 `--no-dgpu`。
  想确认当前实际用哪张卡：`chrome://gpu` 或 `page.evaluate` 读 `WEBGL_debug_renderer_info`——本项目实测返回 `ANGLE (AMD, Radeon Pro 5300M ...)`。
- `sudo` 类系统级切换（`pmset gpuswitch`）在本机需要密码且**对 Chromium 无效**，别走那条路。

其他开销基线（150 帧小样）：

| 场景 | 实测 | 说明 |
|---|---|---|
| 简单页面纯 DOM | 155ms/帧 | 开销在排版与文字抗锯齿 |
| WebGL 简单场景 | 140ms/帧 | 截图成本与 DOM 几乎一致 |
| + SVG 动效（扇形/描边生长） | 基本不变 | 安全，可随意叠加 |
| + Three.js 简单场景 | −20%~30% | 单个镜头可接受 |
| + 阴影/后处理/大纹理 | < 1 fps | 78 秒片会变 40 分钟，避免 |

结论：**瓶颈是抓帧与编码，不是 3D 能力**；先换帧格式，再考虑复杂度。

### 6. 面向 3–5 年级的红线

- **每屏一个主运动**，最多再配 2~3 个次运动。5 个以上元素同时动会看不过来。
- **不要频闪**：每秒 3 次以上的明暗闪烁有光敏性癫痫风险，平台审核也敏感。
- **缓动统一 `easeOutCubic`**；只有"物质生长"类动作（扇形长出、柱状拔高）允许 ≤10% 的极轻回弹
  （`eBack`，见 `scenes.js`），别用 bounce/elastic 那种大果冻感——在知识片里显廉价。
- **入场 0.6–0.8s，退场 0.3s**，驻留时间 ≥ 旁白时长。
- 字号优先级：屏幕大字 ≥ 64px，说明文字 ≥ 28px，字幕 28px。

### 7. 拿到新脚本 → 分镜稿的套用流程

1. **拆句**：按语义断句，**一句一屏**，每句 ≤ 22 字（超过就拆）。
2. **判形状**：看这一句的"信息形状"，查下表选模板。
3. **定主运动**：每屏只挑一种，从第 4 节里选。
4. **写 JSON**：`narration` 写口语短句，`props` 填屏幕大字；`pad` 给 1.4–1.8 秒。
5. **验收三级**：`snap.py` 抽查单帧 → `--clip 20` 试片 → 整片。

| 信息形状 | 模板 | 主运动 |
|---|---|---|
| 总—分（四类/四季/四段） | `seasons_pie` | 四块扇形依次生长 + 末块红弧高亮（已实现） |
| 单字/概念溯源 | `bigchar` | 竖切揭示（已实现） |
| 一句古文/原文 | `quote` | 逐列自上而下（已实现） |
| 两组对立 | `compare` | 中线生长 + 条目交错（已实现） |
| 时间/序列 | `timeline` | 轴线生长 + 节点依次弹出 + 红色游标走位（已实现） |
| 流程/步骤 | `ritual` | 步骤依次滑入（已实现） |
| 品类/清单 | `food` | 卡片弹入（已实现） |
| 因果链 | 待加 `flow` | 箭头描边生长 |
| 地理/路径 | 待加 `map` | 路径描边生长 |
| 数量对比 | 待加 `bars` | 柱状生长 + 计数器 |

### 8. 新增模板的实现约定

在 `templates/scenes.js` 加一个函数，返回 `{ el, update(local, dur) }`，`style.css` 加样式。必须满足：

- `update` 是**纯函数**：同一 `local` 必出同一画面，不读 `Date.now()`、不用 rAF。
- 只动 `transform / opacity / clip-path`，不用 `filter: blur`。
- 不依赖外部字体与网络资源，图标内联。
- 尺寸用 `vw/vh` 百分比或绝对 px 都可以，但**底部 200px 是字幕安全区**。
- **凡是要表达"匀速/比例"的运动模板，时间轴必须线性**（`update(l, dur)` 里用 `p(l, s, d)` 而不是 `eo`），
  缓动会把匀速画成变速，数值和位移就对不上了。`motion` 模板即按此实现：`d = v × t`，位置由 `d` 反算。
- 数值实时变化的模板（`motion` 的读数），数字用 `toFixed` 收敛，避免亚像素抖动。
- `figure` 模板右栏（kicker / 标题 / 要点）宽度固定，**标题 ≤ 7 个汉字、要点 ≤ 10 个字符**；超了会自动折行压到下一行，
  和插图或字幕抢空间。放不下就压缩要点，别靠调 `fs`（`fs 50 → 42 → 38 → 36` 折行位置几乎不动，那是栏宽限制，不是字号限制）。
  `fs` 只用于两档：正常 42–50，密集要点 36–38。

## 配音

### 主力：edge-tts（本机生成，合成走微软在线接口）

| 角色 | 音色 | 参数 |
|---|---|---|
| 主讲少年 | `zh-CN-YunxiaNeural` | `--rate=+12% --pitch=+18Hz` |
| 女同学 | `zh-CN-XiaoyiNeural` | `--rate=+8% --pitch=+10Hz` |
| 成年女声 | `zh-CN-XiaoxiaoNeural` | 默认 |
| 低沉男声 | `zh-CN-YunjianNeural` | `--pitch=-8Hz` |

注意：免费端点**没有童声** `zh-CN-XiaoshuangNeural`（Azure 付费专属）。

### 精品线：Index TTS（本机自建网关，克隆童声）

TTS 能力由 Windows 主机上的 `tts-gateway`（IndexTTS 2.5，CUDA）以 **HTTP 服务**形式提供：
网关本机进程和局域网内其他设备 / 其他服务，都通过同一个 HTTP 端口调用，调用方无需装模型或第三方依赖。

**服务地址**

| 访问位置 | 地址 | 说明 |
|---|---|---|
| 网关本机 | `http://127.0.0.1:8080` | 在跑网关的机器上直连（Windows 主机，或 Mac 上装的 TTS Gateway.app） |
| 局域网 | `http://192.168.50.249:8080` | 同网段任何设备 / 服务可调；监听 `0.0.0.0`，防火墙已放行 TCP 8080 |

开工前先健康检查：`curl http://192.168.50.249:8080/health`，返回 `"ok": true` 即可。
IP 由 DHCP 分配会漂移（曾从 `.246` 漂到 `.249`）：漂移后改调用方的 `TTS_BASE` 环境变量，或在路由器给网关主机做静态保留。

**HTTP 端点**

| 端点 | 方法 | 用途 |
|---|---|---|
| `/health` | GET | 各引擎可用性、device、运行时长 |
| `/voices` | GET | 音色清单（引擎 + 说明） |
| `/tts` | POST | 合成一句，返回 24kHz 单声道 16-bit WAV；响应头 `X-Engine / X-Voice / X-Duration / X-Cached` |
| `/v1/audio/speech` | POST | OpenAI 兼容接口（`response_format` 只认 `wav` / `pcm16`） |
| `/ui` | GET | 浏览器试听页 |

**Mac 连不上局域网 8080 时（2026-12 实测）**

Windows 主机 Wi-Fi 网络类别若是「公用(Public)」，防火墙默认**拦掉一切入站**：
Mac 上表现为 `ping` 不通、`curl` 直接 connection refused（错误码 7），
但网关本身在 Windows 本机 `http://127.0.0.1:8080` 完全正常。
三个修法任选（都需要管理员权限，选一个即可，不必三个都做）：

1. 把网络切到「专用」：`设置 → 网络和 Internet → Wi-Fi → 当前网络属性 → 专用网络`；
2. 放行端口：`New-NetFirewallRule -DisplayName "tts-gateway 8080" -Direction Inbound -Protocol TCP -LocalPort 8080 -Action Allow -Profile Private,Domain`；
3. 免权限兜底（本机合成、再把成品音频搬过去）：在 Windows 上按剧本逐句 POST `/tts` 存 `seg_NN.wav`，
   `ffmpeg -ac 1 -ar 44100` 重采样（网关只出 24kHz，工程要求 44.1kHz —— `--skip-tts` 不会帮你转，会直接报采样率不一致），
   丢进 `out/<id>/audio/`，Mac 端 `build.py ... --skip-tts` 只渲画面。

**Mac 本机网关（2026-12 起）**

Mac mini M4 上也装了同一套 `TTS Gateway.app`（IndexTTS 2.5 · mlx int8 · Apple Silicon Metal），
地址同样是 `http://127.0.0.1:8080`，22 个音色（含 `girl_ertong_mengmengbaobei`）。没有 Windows 主机在手时：

```bash
curl http://127.0.0.1:8080/health          # "ok": true, engines.indextts.loaded
TTS_BASE=http://127.0.0.1:8080 ~/miniconda3/envs/vibe12/bin/python engine/build.py content/alphapi.json
```

**坑**：`engine/tts_index.py` 的默认 `BASE` 指向局域网 `192.168.50.249:8080`（Windows 主机）。
Windows 主机关着，或换了网段的 Mac 上跑片，不带 `TTS_BASE` 会卡在重试里空转，
日志只停在「配音(...)」一行不动。先 `curl 127.0.0.1:8080/health`，再决定指向哪个。
本机网关比 Windows 独显慢（实测 RTF≈4：6.6s 音频要 26s 合成），百句级片子光配音就半小时，
跑片请放后台（`nohup ... &`，再用 `tail -f build.log` 看进度）。

### 多音色对话（一屏多人说话）

默认一屏只有一句旁白（`voice` + `text`）。要一问一答，屏里写 `lines[]`，剧本顶层写 `voices` 映射：

```json
"voices": { "girl": "girl_jie", "boy": "boy_hero" },
"speakers": { "girl": "妹妹", "boy": "哥哥" },
"scenes": [{
  "template": "figure", "duration": 0,
  "lines": [
    { "who": "girl", "text": "哥哥，这块小板子是什么呀？" },
    { "who": "boy",  "text": "这是 AlphaPi，一块会听话的小板子。", "gap": 1.2 }
  ]
}]
```

- `who` 对应 `voices` 的键；`gap` 是这句**后面**的留白（秒，默认 0.9）。
- `duration: 0` 按音频长度自动撑开；一屏时长 = 所有句子 + 所有 gap。
- build 逐句合成 `seg_XX_lJ.wav`，再拼接成 `seg_XX.wav`；时间轴每屏多一条 `lines`（`start`/`dur`/`who`/`text`）。
- `player.html` 见到 `lines` 就把字幕切成「当前正在说的那一句」，前缀说话人名，女孩 `#C0407A`、男孩 `#17496B` 着色。
- `who` 没有对应音色会直接报错，不会悄悄退回默认音色。
- **发音纠偏用 `say`**：`say` 只给 TTS 读，字幕仍显示 `text`。遇到 TTS 念不清的词（如 `AlphaPi` 会被念成字母串），
  写 `"text": "这是 AlphaPi Zero…", "say": "这是阿尔法派零…"`，画面照旧、耳朵听到中文读音。旁白屏同理写顶层 `say`。

```json
{ "who": "boy", "text": "这是 AlphaPi Zero，一块会说话的小板子。",
                 "say":  "这是阿尔法派零，一块会说话的小板子。" }
```

样例：`content/alphapi.json`（17 屏 / 63 句，妹妹 + 哥哥）。

**直接调 HTTP（任何语言、任何服务都能用）**

```bash
curl -X POST http://192.168.50.249:8080/tts \
  -H "Content-Type: application/json" \
  -d '{"text":"哇！你看那边，石头上真的有光！","voice":"boy_hero","speed":1.0}' \
  --output line.wav
```

```python
# 标准库 urllib，零第三方依赖；本机调用把 BASE 换成 http://127.0.0.1:8080
import json, urllib.request

BASE = "http://192.168.50.249:8080"
req = urllib.request.Request(
    BASE + "/tts",
    data=json.dumps({"text": "大雪是二十四节气中的第二十一个节气",
                     "voice": "news_f"}).encode("utf-8"),
    headers={"Content-Type": "application/json"})
wav = urllib.request.urlopen(req, timeout=300).read()
open("line.wav", "wb").write(wav)
```

工程内已封装好这条通道：`engine/tts_index.py`。剧本 `voice` 块这样选音色：

```json
"voice": { "engine": "index", "name": "news_f",
           "speed": 1.0, "duration_factor": 1.0 }
```

| 音色 | 用途 |
|---|---|
| `boy_hero` | 真人小男孩·正义感强，短句有力（男主首选） |
| `hero_boy` | 早期合成种子，音色偏电（对比用） |
| `girl_real` | 真人小女孩·语气稳（早期女主） |
| `girl_jie` | 真人小孩姐·更俏、语速偏快；**用长句 + 多个逗号时会明显卡顿，第二期起不再做女主** |
| `girl_ertong_mengmengbaobei` | 真人小女孩·软糯童声，短句衔接自然（**第二期起女主首选**） |
| `news_f` | 新闻主播女声·播报腔（科普旁白，默认） |
| `villain_m` | 低沉男声·纪录片旁白（反派） |

参数与注意：

- `speed`：语速倍率，0.5~2.0；`duration_factor`：时长因子，>1 变慢（对不齐时长时用）。
- `fx`（可选）：ffmpeg 音频滤镜链，只在转成 44.1kHz WAV 时作用一次，不改变时长。示例：`highpass=f=70,equalizer=f=280:t=q:w=1.0:g=-1.5,equalizer=f=1000:t=q:w=0.9:g=1.0,equalizer=f=3200:t=q:w=1.0:g=1.5,treble=g=1.0:f=6500,acompressor=threshold=-20dB:ratio=2.2:attack=5:release=90:makeup=1.5dB,alimiter=limit=0.95`（S07 科举期用的女声通透链：减 280Hz 浑浊、提 1k/3.2k 咬字与 6.5k 空气感）。`adult_male_narrator` 实测频谱质心仅约 260Hz、1–8kHz 能量不足 1%，明显发闷，科普旁白优先用 `news_f` 或加滤镜。
- 网关**不支持** edge 那套 `rate` / `pitch`；情绪走 `emotion` 字段（8 维向量，见网关 README）。
- 网关出 24kHz 单声道 16-bit WAV，`build.py` 统一重采样到工程 44.1kHz 单声道，混音管线无需改动。
- 网关地址用环境变量 `TTS_BASE` 覆盖（本机 / 局域网切换、IP 漂移时改这个）。
- 单卡 GPU 串行排队，长句合成 3~8 秒；接口超时上限设的 300 秒，断连会自动重试 2 次。
- `mock_tone` 是测试音，成片不要选。

命令行自检：

```bash
~/miniconda3/envs/vibe12/bin/python engine/tts_index.py "大雪是二十四节气中的第二十一个节气" out.wav --voice news_f
```

### 台词怎么写：停顿、语气、音色（第二期 v3/v4 定下的规矩）

第二期《让 25 颗小灯说出 HELLO》连改三版配音才顺耳，问题全在**台词文本**，不在引擎——
同一个音色，句子写对了就顺，写歪了就是「一顿一顿」。写下一期台词直接照这十条来。

**A. 逗号就是停顿时长，能少就少（卡顿的头号元凶）**

1. **一句一个意思，逗号最多一个。** TTS 在每个逗号处都真停一下；一句话里塞三个逗号，
   听感就是断成三四截。意思多了，用句号断，不要一逗到底。
   - ✗ `脸上二十五颗灯，下面 A、B、C 三个按键，角落一个小喇叭，中间那颗芯片是大脑。`
   - ✓ `脸上是二十五颗小灯。底下三个按键，叫 A、B、C。角落里还有个小喇叭。中间那颗芯片就是它的大脑。`
2. **并列项别用顿号硬串。** 顿号会让每个词之间都留一个小缝，连着四五个就成了机械音。
   加一句引导语，把顿号包进一个整体：
   - ✗ `那是点阵，五乘五，可以点亮`
   - ✓ `那是能点亮的小灯，横着五个竖着五个，一共二十五颗`（口语里不念「五乘五」，念「横着五个竖着五个」）
3. **英文/代号挪到句首，或单独成句。** 中文句子中间夹 `main.py`、`led_show_string`、`DataStruct` 时，
   TTS 在切换处必停半拍，还容易念成字母串。
   - ✗ `cb 是工具箱，led_show_string 是让小灯显示一串字，括号里放刚才那个包裹。`
   - ✓ `cb 是工具箱。led_show_string 是让小灯显示一串字。括号里放刚才那个包裹。`
4. **一句 8–20 字最稳。** 超过 25 字几乎必卡；短句多、句号多，听感反而干脆（代价是总时长变长，见下）。

**B. 像小孩说话，不像念课文**

5. **孩子提问用孩子的句型。** 收尾落在「呀 / 吗 / 干嘛 / 呢」，不要书面倒装。
   - ✗ `这块板子，脸上，怎么有小灯？`
   - ✓ `这块板子上面怎么有这么多灯呀？`
6. **不用书面连接词。** 「因此 / 综上所述 / 由此可见」换成「所以 / 这样」；一句话只说一件事。
7. **男女声同一套标准。** 女声改顺了不算完——第二期 v4 又把 43 句男声逐句重写了一遍，
   因为「男声本来就短」是错觉，逗号堆叠一样卡。固定两个音色：女 `girl_ertong_mengmengbaobei`、男 `boy_hero`。

**C. 念不对的词：字幕照原样，`say` 喂同音字**

8. 多音字和代号一律走 `say`（字幕仍显示 `text`，见上节）。第二期实测要处理的：

   | 原文 | `say` 怎么写 | 原因 |
   |---|---|---|
   | `九行` / `一行一行` / `中间那行` | `九杭` / `一杭一杭` / `中间那杭` | 「行」被念成 xíng |
   | `MicroPython` | `麦克罗 Python` | 逐字母拼读 |
   | `DataStruct` | `Data Struct` | 连读成一团 |
   | `led_show_string` | `led show string` | 下划线不发音、被吞 |
   | `Ctrl-C` | `Ctrl C` | 连字符被读成「减」 |
   | `main.py` | `main 点 P Y` | `.py` 被读成「皮歪」 |
   | `WROTE 307` | `WROTE 三百零七` | 数字被逐位读 |

9. **改台词 / 换音色 / 删屏之后必须整批重配。** 缓存文件叫 `seg_XX_lY.wav`，
   屏或句子的序号一动，`--skip-tts` 会拿旧 wav 配新台词——音画全错位、还不报错。
   只要动过结构，先 `rm -rf out/<id>/audio` 再跑。
10. **抽听三处再交付**：开场第一句、最长的一句、英文最多的一句。判定标准只有一条——
    听着像「一口气说完」的短句，而不是「被逗号切成四段」。

**这一轮的真实代价（写新稿时先估）**：v2 六分二十六 → 口语化拆句后 6:45 → 6:50，
为压回来删了两屏才回到 6:19。**口语化与时长是反比**，每把一句拆成两句，大约多 1.4 秒（本期实测：76 句音频共 355.1s，平均一句 4.67s，最长 10.18s，
加上句间 0.9s 留白正好 378.6s）。写完 transcript 先按「句数 × 5 秒（含留白）」估时长，超了就删屏，别指望 TTS 提语速——
语速一提，童声的那种「小孩在说话」的劲儿就没了。

### 兜底：Kokoro-82M（完全离线）

装在 `~/tts/kokoro/`（`kokoro-v1.0.onnx` 310MB + `voices-v1.0.bin` 27MB + 独立 venv），
中文必须先经 `misaki[zh]`（ZHG2P）注音——它的中文音色就是按这套音素训练的，
直接喂文本会报 `language "zh" is not supported by the espeak backend`。

中文音色 8 个：`zf_xiaobei` `zf_xiaoni` `zf_xiaoxiao` `zf_xiaoyi`
`zm_yunjian` `zm_yunxi` `zm_yunxia` `zm_yunyang`（都是成人声线）。

```bash
~/tts/kokoro/.venv/bin/python engine/tts_kokoro.py --list
~/tts/kokoro/.venv/bin/python engine/tts_kokoro.py --text "测试" --voice zf_xiaobei --out t.wav
```

实测（Intel Mac，CPU）：5.16 秒音频约 6 秒算完（含 3 秒模型加载），≈1 倍实时。
童声化：`ffmpeg -i in.wav -af "rubberband=pitch=1.12" out.wav`

## 配图素材：本地 SVG 矢量化服务

做片子需要插图（教材图标、零件示意、纹样/印章、位图重绘成可编辑矢量）时，可调本机自建的
SVG 服务，把位图转成可改色、可描边动画的 SVG。服务代码与部署说明在独立仓库
[`hintcnuie/unlimited-svg`](https://github.com/hintcnuie/unlimited-svg)，与本生产线解耦：
需要时先在那台 Windows ROG 上把服务起起来。

| 项 | 值 |
|---|---|
| 本机地址 | `http://127.0.0.1:8081`（局域网 `http://192.168.50.249:8081`） |
| 接口 | `POST /api/svg`，表单字段 `image=<图片>`，或直接提交图片字节（`Content-Type: image/*`） |
| 引擎 | `engine=tracer`（VTracer 确定性描边，CPU、快、忠实轮廓）／`engine=ai`（Unlimited-SVG 生成式，GPU，可分层/语义重绘） |
| 返回 | 默认 SVG 文本；`?format=json` 返回 `{ok, svg, raw, warnings, options}` |

选型：

- **黑白线稿 / 剪影 / 印章 / 对称卷草纹样** → 用 `tracer`，沿像素轮廓描边、不臆造形状，是教材插图首选。
- **彩色插画、需要分层 / 改色 / 文字重绘** → 用 `ai`，产出后人工质检；复杂对称纹样 AI 容易丢半边或笔画粘连。

```python
# 标准库 urllib，零第三方依赖；本机 BASE 用 http://127.0.0.1:8081
import json, urllib.request

BASE = "http://192.168.50.249:8081"

def raster_to_svg(image_bytes: bytes, engine: str = "tracer") -> str:
    boundary = "----vk12svg"
    body = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"engine\"\r\n\r\n{engine}\r\n"
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"in.png\"\r\n"
        f"Content-Type: image/png\r\n\r\n"
    ).encode() + image_bytes + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(
        BASE + "/api/svg?format=json", data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    data = json.loads(urllib.request.urlopen(req, timeout=180).read())
    return data["svg"]
```

产物落 `assets/<期号>/`，在模板里当贴图或 `<svg>` 内联引用；单色线稿可并入 `templates/icons.js` 风格库。

注意：

- `ai` 引擎有 180 秒看门狗，超时会熔断，熔断后需重启该服务；`tracer` 不经该 CUDA 上下文，仍可用。
- 服务跑在 ROG 笔记本上，换机器 / IP 漂移时改 BASE；`tracer` 完全离线，`ai` 权重也在本地。

## 平台发布规范（抖音 / 小红书 / B 站）

同一条片子投三个平台，要求完全不同。**下面这张表是生成内容前的检查依据**，不是发完再补。

本期 AlphaPi 已经按平台拆好了两份可照着填的清单：横版 B 站见 `docs/alphapi-bili-publish.md`，竖版抖音见 `docs/alphapi-douyin-publish.md`。第二至五期抖音竖版（成片 `out/alphapi2/douyin/S01-alphapi2-douyin.mp4`、`out/alphapi3/douyin/S01-alphapi3-douyin.mp4`、`out/alphapi4/douyin/S01-alphapi4-douyin.mp4`、`out/alphapi5/douyin/S01-alphapi5-douyin.mp4` + 竖版封面）的清单见 `docs/alphapi2-douyin-publish.md`、`docs/alphapi3-douyin-publish.md`、`docs/alphapi4-douyin-publish.md`、`docs/alphapi5-douyin-publish.md`；第四、五期的横版 B 站清单见 `docs/alphapi4-bili-publish.md`、`docs/alphapi5-bili-publish.md`。节气《冬至的故事》抖音竖版清单见 `docs/dongzhi-douyin-publish.md`。

| 维度 | 抖音 | 小红书 | B 站 |
|---|---|---|---|
| 分发逻辑 | 推荐流，完播率定生死 | 搜索 + 封面点击 + 收藏 | 搜索 + 知识区推荐，吃深度 |
| 视频比例 | 9:16 竖版最好；16:9 可发但占位小 | **3:4（1080×1440）**最好 | 16:9 横版，现有成片直接用 |
| 时长 | **60–90s**（2:47 偏长） | 60–90s；图文笔记权重更高 | 2:47 可留，**3–5 分钟更好** |
| 标题 | 口语 + 反常识，≤20 字，埋“四年级数学” | ≤20 字，**必须埋搜索词**；封面标题与笔记标题分开 | 25–30 字，反差 / 直给 / 制作向 |
| 封面 | 竖版大字 ≤6 字 | **3:4 竖版**，大字 + 副标题 | 16:9，大字 + 分区角标 |
| 开头 | **3 秒内给结论** | 3 秒内戳痛点（“娃会背公式却不会用”） | 5 秒内抛问题（“谁先到？”） |
| 结尾引导 | “完整版在主页” | “**存下来，下次还能用**”（指向收藏） | “三连 + 下期预告” |
| 必备配套件 | 切片 + 合集 | **图文笔记 + 可截图知识卡** | 章节 + CC 字幕 + 专栏长文 |
| 主角人设 | 家长（提分焦虑） | 妈妈（辅导场景） | 学生 / 成年人自己 |

### 三个平台的具体打法

**抖音**
1. 主发 60–90s 切片：把“两种比法都能用 → 两样都不同就比不了 → 80 对 70”压成 1 分钟，结尾“完整版在主页”。
2. 完整版放合集吃长尾。
3. 开头 3 秒先给结论（“速度不是公式，是 1 分钟走多远”），别用封面大字开场。
4. 封面大字 ≤6 字。

**小红书**
1. **先图文、后视频**：图文权重高于视频，且这套画面天生适合截图。
2. 图文 = 1 张 3:4 封面 + 6 张知识卡（成绩表 / 两种比法 / 80 vs 70 / 公式 / 三角图 / 易错点），正文 300 字。
3. 视频结尾定格 3 秒“三角图 + 三句口诀”知识卡，这是收藏钩子。
4. 字号整体放大：手机上 27px 的注释看不清，正文级文字 ≥32px。
5. 看数据决定是否做视频：**收藏率高 = 选题成立**。

**B 站**
1. 画面基本不用动，主要是**加内容**：加一屏单位换算（60 千米/时 = 1 千米/分），复用 `motion` 改两个参数即可。
2. 开头换成“问题”（松鼠 4 分 280 米 vs 小兔 3 分 240 米，谁快？），别用封面淡入。
3. 结尾改成“下一期：相遇问题”，靠系列养订阅。
4. 章节切成 4 段（比不了 / 先归一 / 速度是什么 / 三个量的关系），时间点从 `timeline.json` 导。
5. 旁白已在时间轴里，可直接导 SRT 挂 CC 字幕（B 站搜索会吃字幕文本）。
6. 投**知识区 → 校园学习**，声明“自制”。

### 封面安全区：B 站缩略图会按 4:3 裁切（2026-12 实测）

**现象**：16:9 封面在站内列表里被切成 4:3，左右各掉 240px（1920 → 中间 1440 可见）。把大字铺到左边距、圆盘推到右边，缩略图里就只剩半个字、半圈标签。

**规则（写封面时先定这条，再谈排版）**：
1. 文字与主图形一律放进**居中 1440×1080 安全区**（x 240–1680）；渐变、网点、纹理可以满幅，反正被裁掉也不影响信息。
2. 主标题字高别靠宽度撑，靠**字号**撑：缩略图缩到 ~320px 宽时，标题两个字仍要一眼可读（实测 210–240px 字号合适）。
3. 圆形/图表类主体自己画，别拿成片整帧当底图 —— 整帧截图既有字幕、又有接缝，还必然被裁。
4. 图内文案不超过 4 条信息：主标题 + 一句副标题 + 一个标签，其他都算噪音。

**做法与自检**：`tools/make_cover.py` 用 HTML + Playwright 排 1920×1080，`.safe` 容器写死安全区；出图后必须过两道检查：

```bash
~/miniconda3/envs/vibe12/bin/python tools/make_cover.py                       # → out/<slug>/cover-*.png
ffmpeg -i out/dongzhi/cover-dial.png -vf crop=1440:1080:240:0 /tmp/c43.png   # 模拟 4:3 裁切
ffmpeg -i /tmp/c43.png -vf scale=520:-1 /tmp/c43s.png                        # 模拟站内缩略图
```

**一致性**：封面上出现的图形要和成片同构。圆盘节气名从**立春**起、立春在正上方顺时针排 24 格（四立落在 12/3/6/9 点，春绿/夏粉/秋橙/冬蓝四色分区），冬至落在 index 21 = **315° 左上**（`templates/scenes.js` 的 `terms_circle` 与 `tools/make_cover_dongzhi_dy.py` 同步这么排）；封面若另起一套顺序，观众会发现视频里"冬至"的位置和图不一样。

### 三个平台通用的红线（不随平台变）

1. **必须主动勾选“含有 AI 生成内容”标签**。现在发布是必选环节，不选发不出；主动声明不影响分发，被检测出未声明才会打“疑似 AI”警示。
2. **不卖 K12 学科类课程**（数学思维、奥数、速算都算学科类）；不挂学科类小程序，挂教育类小程序的直播间必须真人教学。
3. 不写“提分 / 包会 / 名师”，视频内不出现微信、二维码、群号（导流本身违规）。
4. 不用“最 / 第一 / 百分百”这类极限词，也不用编造“90% 孩子”这类数据。

### 横版 16:9 → 竖版 9:16：`player-v.html` 方案（本机唯一可行路）

本机 ffmpeg 9.1 **没有 `ass`/`subtitles` filter**（`Unknown filter 'ass'`），`delogo` 盖掉横版小字幕又会留竖条纹，所以竖版不能后期合成，只能**另写一个竖版播放页逐帧渲染**：

- `templates/player-v.html`：画布 1080×1920；`.card`（y 180/高 608）里放 `#stage` 1920×1080，用 `transform:scale(.5625)` 等比缩，不变形也不裁切；`.label` 每屏中文小标题；`.cap` 当前这句台词（top 958 / 宽 880 / 84px，按字数 62→84 自动缩字号，`who` 妹妹粉 `#C0407A`、哥哥蓝 `#17496B`）；`.foot` 底部一行固定说明。顶部栏目名 `.top`、`.foot` 与 `LABELS` 都从 `dyconfig.js` 的 `window.__DY_CFG__` 读（没有就回落第一期内置文案）。
- `tools/build_douyin.py`：按 slug 运行，拷 `player-v.html`/`style.css`/`scenes.js`/`icons.js`/`timeline.js` 到 `out/<slug>/dy/`，写本期 `dyconfig.js`（`EPISODES[slug]` 里的 `top` + 每屏小标题，条数必须等于 timeline 场景数，不等直接报错），`dy/assets` 软链到 `out/<slug>/assets`，`render_frames(1080,1920,fmt="jpg")` 渲帧，再用 ffmpeg **只取横版的音轨**编竖版（`scale=out_range=tv` + `-crf 19` + yuv420p，否则 jpg 进 x264 会出 `yuvj420p` 全范围）。
- 音轨来源优先 `out/<slug>/<编号>-nosub.mp4`（横版无字幕母版，`meta.subtitles=false` 出片后改名），**没有 nosub 母版时自动退回 `out/<slug>/<编号>.mp4`**（`alphapi2`/`alphapi3` 就是这样，竖版自带大字幕，横版小字幕缩在卡片里不影响），所以竖版不用重配 TTS。
- 跑法：`~/miniconda3/envs/vibe12/bin/python tools/build_douyin.py [slug] [clip]`（`slug` 缺省 `alphapi`；带一个数字参数 = 只渲前 N 秒做 QA）。整片 11357 帧约 7 分钟渲染 + 2.5 分钟编码。

```
# 1) 出横版无字幕母版（可选；配音已缓存，几乎瞬时）
#    content/<slug>.json 临时把 meta.subtitles 设为 false → build → mv out/<slug>/<编号>.mp4 out/<slug>/<编号>-nosub.mp4
# 2) 出竖版（每期先在 build_douyin.py 的 EPISODES 里补 top 与 LABELS）
~/miniconda3/envs/vibe12/bin/python tools/build_douyin.py alphapi2
~/miniconda3/envs/vibe12/bin/python tools/build_douyin.py alphapi3
~/miniconda3/envs/vibe12/bin/python tools/build_douyin.py alphapi4
~/miniconda3/envs/vibe12/bin/python tools/build_douyin.py alphapi5
# 3) 出抖音封面（9:16 与 3:4；封面文案/图片在 make_cover_douyin.py 的 EPISODES 里，可带 slug 只出某期）
~/miniconda3/envs/vibe12/bin/python tools/make_cover_douyin.py alphapi2 alphapi3 alphapi4 alphapi5
```

### 节气/单旁白片：原生 9:16 重排（`body.douyin`）

> 节气系列圆盘排查（2026-12-21）：`jieqi`、`dongzhi` 横版与 `dongzhi-dy` 均已统一为立春置顶 + 四季色块 + 横竖中线 1.6px；其余大雪/立冬/冬/雪几期不含圆盘。详见 `docs/solar-terms-dial-audit.md`。

AlphaPi 对话片用 `player-v.html` 把 16:9 舞台缩进上卡片；节气/单旁白片画面本身信息密度低，更适合**原生 1080×1920 重排**（参考大雪竖版做法，冬至落地）：

- `content/dongzhi-dy.json`：复制原剧本，只改 `meta`：`id: dongzhi-dy`、`width: 1080`、`height: 1920`、`layout: "douyin"`、`base_id: "dongzhi"`（复用 `assets/dongzhi/`，不重复拷素材）。`player.html` 会把 `meta.layout` 打到 `<body>` 上。
- 配音不重做：把原横版的 `out/dongzhi/audio/seg_*.wav` 拷到 `out/dongzhi-dy/audio/`，跑 `~/miniconda3/envs/vibe12/bin/python engine/build.py content/dongzhi-dy.json --skip-tts`，时间轴与横版逐帧一致（219.95s）。
- 竖版排法全写在 `templates/style.css` 末尾 `body.douyin ...`：`#stage` 只占上方 1560px，下方留字幕安全区（顶部 y≈1584、左右各 56px、38px 白底圆角胶囊、最多 2 行）；`terms_circle` 圆盘 760px、`compare` 两张卡竖排、`food` 2×2 卡、`fg` 上图下文、`plum` 九朵梅网格在上 + 计数器与说明在下、`q-body.h` 加宽到 920px 防折行。
- 圆盘顺序与线条规范：`terms_circle` 必须从**立春**起顺时针排 24 格（立春/立夏/立秋/立冬落 12/3/6/9 点，春绿 / 夏粉 / 秋橙 / 冬蓝四色 24 块披萨），不要再用“春分置顶”的旧画法（观众会按参考图对照出四季错位）；四等分线 `.tc-diam` 与十二等分线 `.tc-m12` 同为 `var(--ink-2)` / 1.6px，四等分线开场 0.12–0.5s 同步显出；24 等分细线 `.tc-spoke` 保持 ≥ 1.35px / 28% alpha 并显式 `stroke-dasharray:none`（2026-12-21 冬至竖版 v4 修复）。
- 封面脚本 `tools/make_cover_dongzhi_dy.py`（1080×1920 与 1080×1440，圆盘与九九消寒图主视觉，底部 380px 不放关键信息）；出片后跑 `~/miniconda3/envs/vibe12/bin/python tools/make_cover_dongzhi_dy.py`。

### 改版式的工作量（重要）

所有模板按 **1920×1080 绝对坐标**排版，**不是裁切就能变竖版**：

- **B 站**：零改动，现有 `out/<id>/<编号>.mp4` 直接用。
- **抖音 9:16**：需要竖版版式（重排模板）。
- **小红书 3:4**：同样需要重排；**折中方案是先只做 3:4 竖版封面 + 横屏视频**，成本最低、先把点击率拉起来。

## 提交纪律：一次提交配一个 issue

**规则（写死在流程里，不是建议）**：每完成一个功能点就提交一次，**同一次提交必须在仓库里留下一个 issue**。
issue 不是 changelog，是给下次 review 的人看的：为什么改、改了什么、哪里最容易看漏、还剩什么没做、画面长什么样。

正文固定五段，缺哪段都算没写完：

| 段落 | 写什么 | 常见错误 |
|---|---|---|
| 这篇 issue 是什么 | 一句话：解决了什么问题、给谁用 | 抄提交标题，等于没写 |
| 功能点 | 用户能感知的变化，一条一行 | 把 `git diff` 的文件列表当功能点 |
| 上下文 | 触发需求的原话、缺陷现象、上一版为什么不够 | 只写「优化」「调整」 |
| 重点（reviewer 看这里） | 1–3 条取舍/踩坑/反直觉处 | 写成「无」，其实有 |
| 后续 | 还没做的、故意不做的及原因 | 空着 |

另外两件硬要求：

1. **截图必须进仓库**，放 `docs/issues/<期-功能>/`，随功能提交一起带上；issue 正文用 raw URL 引用（`tools/new_issue.py` 自动生成）。成片类改动至少给 1 张关键帧或封面，UI 类改动给前后对比。
2. **提交信息末尾带 `Refs #N`**，issue 与 commit 双向可查。

**工具（已装好，正常 commit 就自动走）**：

```bash
tools/install-hooks.sh                  # 一次性：装 post-commit 钩子（当前仓库已装）
tools/commit-with-issue.sh "feat(scope): 做了什么"   # 不装钩子时的替代：提交→建 issue→回填 Refs #N
~/miniconda3/envs/vibe12/bin/python tools/new_issue.py --from-commit e8240f4 --body-file /tmp/x.md   # 给历史提交补 issue
~/miniconda3/envs/vibe12/bin/python tools/new_issue.py --from-commit HEAD --print-only              # 只看会生成什么
```

钩子会自动建 issue 并回填 `Refs #N`，正文先铺骨架（带 TODO 标记），提交者再用 `gh issue edit <N> --body-file <文件>` 补实。

> 踩过的坑：`git commit --amend --no-edit -m "..."` 里的 `--no-edit` 会盖掉 `-m`，amend 出来还是原消息、`Refs` 永远落不了盘。必须写成 `git commit --amend -q -m "$MSG" -m "Refs #$NUM"`（两个 `-m` 分两段，不加 `--no-edit`）。
纯错别字/格式化这类不产生行为的提交可以 `SKIP_ISSUE_HOOK=1 git commit ...` 跳过，但当天要在相关 issue 里留一句。

## 视频编号规范（2026-12 起强制）

**视频编号 = 系列编号 + `-` + 视频唯一 id**，例如 `S02-dongzhi`、`S01-alphapi5`、`S04-unit5-weather`。编号是每个视频的稳定主键，用于本地目录、NAS 归档、发布物料、数据库与跨期引用。

| 系列编号 | 系列 | 内容 id 示例 | 视频编号示例 |
| --- | --- | --- | --- |
| `S01` | AlphaPi 单片机 | `alphapi` … `alphapi6` | `S01-alphapi` … `S01-alphapi6` |
| `S02` | 二十四节气 | `lidong` / `dongzhi` / `dongzhi-dy` / `jieqi` … | `S02-lidong` / `S02-dongzhi` / `S02-dongzhi-dy` |
| `S03` | 四年级 Python | `python4` / `py34` … `py1112` | `S03-python4` / `S03-py34` … |
| `S04` | 英语 · 课本跟读 | `unit5-weather` | `S04-unit5-weather` |
| `S05` | 数学思维 | `lucheng` / `sudu` / `xiangyu` | `S05-lucheng` / `S05-sudu` / `S05-xiangyu` |
| `S06` | 科学实验 | `dianci` | `S06-dianci` |
| `S07` | 科举与制度 | `keju-wugong` | `S07-keju-wugong` |

- **唯一性**：`studio/pipelines.py` 的 `SERIES[].code` + `order` 是唯一数据源；`video_code_for(ep_id)` 生成编号，`studio/catalog.py` 与 `engine/build.py`、`tools/build_douyin.py`、`english/unit5-weather/build_book.py` 全部按编号读写文件。
- **派生文件不另发编号**：同一主视频的无字幕母版 / 抖音竖版 / 头条版只加用途后缀：`<编号>-nosub.mp4`、`<编号>-douyin.mp4`、`<编号>-toutiao.mp4`；封面、剧本、文档仍按内容 id 存放（如 `covers/dongzhi/`、`content/dongzhi.json`）。
- **独立内容 id 单独编号**：`content/dongzhi-dy.json` 是独立竖版内容，编号 `S02-dongzhi-dy`；`content/dongzhi.json` 横版为 `S02-dongzhi`。
- **文件命名**：
  - 本地成片：`out/<内容 id>/<编号>.mp4`（旧命名 `out/<id>/<id>.mp4` 已改名，不再新建）。
  - NAS 归档：`/Volumes/video/2026/<系列目录>/…/<编号>-<原中文标题>.mp4`（如 `S02-dongzhi-冬至是一年里白天最短的一天….mp4`、`S02-dongzhi-dy-冬至大如年-抖音竖版.mp4`）；同目录其它文件不强制改名。
- **历史文件改名（已完成，不重渲）**：`tools/rename_with_codes.py` 先预演、加 `--apply` 执行；本轮已把本地 `out/` 20 个 MP4 与 NAS 归档 30 个 MP4 全部加上编号前缀，原文件内容未动。
- **新增视频**：先在 `SERIES` 的 `order` 里分配唯一 id（同系列不可重复），出片脚本会自动生成 `<编号>` 文件名；NAS 归档时沿用 `<编号>-<标题>.mp4`。
- **未纳入系列的历史目录**（NAS 的 `学习方法`、5 个 AI 编程目录、`劝学`）暂不编号；未来若要入库，先分配新系列编号（如 `S08`）。
- **数据库**：`videos.video_code` 有唯一约束与 `LIKE 'S__-%'` 校验；完整 schema、种子与独立账号脚本见 `db/README.md`。

## 动画规范与冬至标杆（程序内显性记录）

动画不再是模板里的隐式代码：全部规则、设计要点、代码落点与每期逐屏档案集中在 **`studio/animations.py`**，由管线台（Web / 桌面 / DMG）的「动画规范」页与每期抽屉「动态动画规则」直接展示；数据库 `animation_rules` / `animation_templates` / `series_animation_rules` / `video_animation_profiles` 与之同步（`tools/gen_db_seed.py` 生成）。

- **全局 10 条硬规则（AR-01…AR-10）**：纯函数 `update(local, dur)`、统一入场节奏、每期至少 1 个 SVG 原生动画、运动学匀速不许缓动、循环 sin/frac（≥0.3s 不频闪）、长过程按整屏时长归一化、圆盘几何/线宽一致、竖版原生重排与 200px 字幕安全区、性能与配色红线、以冬至为动画标杆。
- **模板动画库（39 个模板）**：`cover / statement / terms_circle / compare / quote / food / figure / plum / card / code / flow / table / formula / motion / ratio / race / meet / glyph / magnet / ritual / timeline / bigchar / seasons_pie / growth / tickclock / helpers / loopmap / pinmap / irsense / rgbring / relay / flash / wifi / arch / transcode / bookforge / tilt / outro / seasons`，每条记录设计要点、实现函数与关键变量；新增模板若未登记，管线台会显示「未登记模板」。
- **逐期规则**：每期自动生成 `<编号>-ANIM`（如 `S02-dongzhi-ANIM`），列出本期必须遵守的规则（通用 + 分系列附加）与每一屏的模板、标签、设计要点、实现位置及标杆标记；`S04-unit5-weather` 记录镜头跟随 / 字幕条 / 停顿节奏三套动画系统。
- **冬至 = 动画标杆**：`S02-dongzhi` 与 `S02-dongzhi-dy` 20 屏全部标记为标杆，重点三处：
  1. 第 4 屏 `terms_circle`：立春置顶 24 格披萨，4.5s 聚焦冬至扇形（`eBack` 长出 + `.84+.16*sin((l-F0)*2.2)` 呼吸 + 光环 `sin((l-F0)*3.0)`，其余 23 格压暗 50%）；四等分/十二等分线统一 `var(--ink-2)` 1.6px。
  2. 第 14 / 18 屏 `figure`：人物/文物先落位，再全程慢推 `scale(1+.012*ei(.6,12))`，四角取景角标逐段描出。
  3. 第 19 屏 `plum`：9 朵梅 × 9 瓣 = 81 瓣，`S0=1.2s`、`span=max(2.2,dur-1.6)`，按整屏时长归一化逐瓣染色，并同步「第 N 天」、进度条与九朵标签。
- 后续新片必须先在 `studio/animations.py` / 管线台登记动画规则与逐屏设计，再出片；改 `templates/scenes.js` 任一主动画时同步更新这里，并在 issue 附起点/中段/末尾抽帧。

## 数据库（MariaDB 10.11）

- `db/01_schema.sql`：建库 `vibe_k12`（`utf8mb4_unicode_ci`）及 `series` / `videos` / `video_assets` / `animation_rules` / `animation_templates` / `series_animation_rules` / `video_animation_profiles` / `video_publications` / `schema_meta` 9 张表。
- `db/02_seed.sql`：由 `tools/gen_db_seed.py` 生成，包含 6 个系列、23 期视频与编号、资产清单、36 个模板动画、每期动画档案与已知 BV。
- `db/03_user.sql`：独立应用账号 `vibe_k12_app`（`localhost` + `%`，仅 SELECT/INSERT/UPDATE/DELETE）；执行前把 `CHANGE_ME_BEFORE_EXECUTE` 换成强密码。
- 执行顺序、验证 SQL 与连接参数见 **`db/README.md`**；所有 SQL 幂等，可重复导入。
- 应用接入：管线台侧栏底部「数据库」卡片可直接配置 Host / Port / Database / User / Password 并测试连接（也可用 `VIBE_K12_DB_*` 环境变量覆盖），详见 `db/README.md` 与 `studio/README.md`。

## 管线台（studio/：Web + 桌面 + 系统托盘）

把整条制作流程「用代码记录」下来：`studio/pipelines.py` 定义阶段与系列，`studio/catalog.py` 扫描真实产物，`studio/server.py` 提供本机页面，`studio/desktop.py` 用 PySide6 把页面装进桌面窗口并常驻托盘（风格参照 TTS Gateway）。界面用从左到右的 pipe flow 展示每个阶段的**输入 / 输出 / 参数 / 注意事项 / 命令**，并按系列展示全部制作历史。

| 入口 | 命令 |
|---|---|
| 桌面窗口 + 托盘（推荐） | `~/miniconda3/envs/vibe12/bin/python -m studio`，或双击 `run-studio.command` |
| 仅本机 Web | `~/miniconda3/envs/vibe12/bin/python -m studio --server`（自动在 8775–8779 选端口） |
| 自检 / 截图 | `python -m studio.desktop --selftest --no-splash` / `--capture /tmp/studio.png --no-splash` |
| 打包 DMG | `~/miniconda3/envs/vibe12/bin/python tools/build_studio_dmg.py` → `dist/vibe-k12-studio-1.0.0-arm64.dmg`（拖动安装） |

首次使用先在 `vibe12` 环境里 `pip install -r requirements-studio.txt`。端口、数据目录、接口、界面说明、打包细节与扩展方式见 [`studio/README.md`](studio/README.md)。

## 已知约束

- **无独显的 Intel Mac**：逐帧截图约 2.9 fps，1 分钟片 ≈ 9 分钟渲染；4 分钟片 ≈ 35 分钟。用 `--clip` 先试。
  WebGL 可用（ANGLE Metal 走集显），但复杂 3D 场景会掉到 1~2 fps。
- Playwright 版本需与已缓存的 Chromium 匹配；`render.py` 会自动扫描 `~/Library/Caches/ms-playwright` 找可执行文件，也可用环境变量 `VK12_CHROMIUM` 指定。
- 字体依赖 macOS 自带：宋体 `Songti SC`、楷体 `Kaiti SC`、黑体 `PingFang SC`。换平台要改 `style.css` 的 `--serif/--sans/--kai`。
- 字幕安全区：底部 200px 留给旁白字幕，其他元素不要压进这个区。

## 附录：技术栈名词解释（小白向）

开头那句"Agent 写代码 → 无头浏览器按时间码渲染 → ffmpeg 合成"，意思是：**程序按剧本把每一帧画面用浏览器画出来，再把帧图和配音拼成一个 MP4 视频**。

| 词语 | 大白话 |
|---|---|
| 逐帧 | 视频像翻小人书，由一叠静止图片快速翻动组成；逐帧就是一帧一帧做画面，而不是直接生成一段动态视频 |
| Agent | 在这里指自动写页面 / 动画代码的程序；剧本 JSON 进来，它生成对应的网页和动画逻辑 |
| Playwright / 无头浏览器 | 一个能被代码自动操控的浏览器，"无头"就是不弹出窗口、在后台跑；用来把网页画面逐张截图 |
| 时间码 / 时间轴 | 每句旁白、每个画面在第几秒出现的对照表，渲染时按时间码一帧帧取画面 |
| 渲染 | 把当前时间点的网页画面截成一张帧图片 |
| ffmpeg | 音视频处理的"万能剪刀手"，把一叠帧图加上配音，压缩打包成 MP4 |
| 编码出 MP4 | 把帧图和音频压缩、封装成标准 MP4 文件，这个打包压缩过程叫"编码" |
| TTS 配音 | 文字转语音（Text To Speech），把旁白文本合成录音 |

整体流程：

```
剧本 JSON → Agent 生成页面/动画 → Playwright 按时间码逐帧截图 → 帧图 + 配音交给 ffmpeg → 打包压缩成 MP4
```

打个比方：就像做翻页动画，每页按剧本画好（浏览器逐帧渲染），最后装订成册并配上录音（ffmpeg 合成），快速翻动就成了一段小视频。

**和 AI 生成视频的区别**：不靠模型直接吐一段动态视频，而是程序算好每一帧长什么样；画面可控、字幕不会错字，改一句话只要重画对应那几帧。代价是要逐帧出图，不像 AI 视频那样一句话生成。
