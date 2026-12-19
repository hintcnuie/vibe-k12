# 本机环境与实测性能（Mac mini M4）

一台机器（Mac16,10 / arm64 / macOS 15.7.4，工程目录 `/Users/think/Documents/dev/vibe-k12`）的实际配置、出片命令和性能数据，供换机或复现时对照。其他机器按 `README.md` 的"安装"章节装即可，具体版本可能有差异。

## 一、装好的东西

| 组件 | 版本 / 路径 | 说明 |
|---|---|---|
| 机器 | Mac16,10（Mac mini M4，arm64），macOS 15.7.4 | Apple Silicon，GPU 走 Metal |
| ffmpeg / ffprobe | 9.1（`/opt/homebrew/bin/ffmpeg`） | `brew install ffmpeg`，脚本里的 `ffmpeg` 直接命中 |
| Python | conda 环境 `vibe12`（`~/miniconda3/envs/vibe12/bin/python`，Python 3.12.16） | 项目专用 conda 环境；**不往 conda `base` 装包，不用 `.venv`**（原工程内 `.venv` 指向 sandbox Python 已断链，2026-12-20 删除） |
| 依赖库 | playwright 1.62.0、numpy 2.5.5、soundfile 0.14.0、edge-tts 7.4.2 | 来自 `requirements.txt`（装在 `vibe12` 环境） |
| Chromium | `~/Library/Caches/ms-playwright/chromium-1234` | `playwright install chromium`，`render.py` 会自动找到 |
| git / gh | git 系统自带、`gh` 已登录 hintcnuie | SSH 方式推送，`git@github.com` 已通 |

> 环境纪律：所有 Python 依赖只装在项目各自的 conda 环境里（`vibe12` / `alphapi` / `unlimited-svg` …），不装进 conda `base`，也不再用工程内 `.venv`。

## 二、日常出片命令

```bash
cd /Users/think/Documents/dev/vibe-k12

# 1) 先出 8 秒试片（快，用来校验版式和配音）
~/miniconda3/envs/vibe12/bin/python engine/build.py content/xiangyu.json --clip 8

# 2) 整片
~/miniconda3/envs/vibe12/bin/python engine/build.py content/xiangyu.json

# 3) 交付前自检（faststart / yuv420p-tv / AAC 44100Hz）
~/miniconda3/envs/vibe12/bin/python tools/check_video.py out/xiangyu/xiangyu.mp4
```

成片在 `out/<id>/<id>.mp4`，联系表 `out/<id>/sheet.jpg` 可快速肉眼验版式。

## 三、配音的两条路线

**A. 在线 edge-tts（默认，本机已验证可用）**
剧本里 `"engine": "edge"` 就走这条，需要联网打微软接口，无需其它服务。

**B. Index TTS 克隆童音（复用 Windows 那台的网关）**
剧本里 `"engine": "index"`。网关在 ROG 那台（`192.168.50.249:8080`），与本机同网段，链路已通。

```bash
# 探网关：返回 200 说明网关进程在
curl -s http://192.168.50.249:8080/health

# 单独试一句
~/miniconda3/envs/vibe12/bin/python engine/tts_index.py "测试一句" /tmp/t.wav --voice boy_hero
```

**实测（2026-12-10 打通）**：Windows 那台的 TTS Gateway 与 IndexTTS worker 都启动后，
Mac 侧无需任何本地配置：

```bash
$ curl -s http://192.168.50.249:8080/health      # 200
$ ~/miniconda3/envs/vibe12/bin/python engine/tts_index.py "测试" /tmp/t.wav --voice boy_hero
OK /tmp/t.wav  5.22s  250820 bytes
```

《电磁铁》整片 14 段童音（boy_hero）全部合成成功，总时长 200.6s。
若报 `503 [indextts] worker 不可达`，是 Windows 上 7860 的推理 worker 没起——
去那台跑 `C:\dev\tts-gateway` 的 start 脚本重启 Gateway；Mac 侧不用动。
网关彻底没开时应急把剧本 `engine` 临时改成 `edge`。IP 变了就 `export TTS_BASE=http://新IP:8080`。

## 四、渲染性能

- 逐帧渲染约 **36 fps**（1080×1440 / 1920×1080，jpg 帧，Chromium 无头 + Metal）
- 8 秒片（240 帧）渲染约 19 秒
- **整片实测**：《电磁铁与电磁起重机》224s / 6722 帧 → 全流程 **3.6 分钟**（含 14 段远程 Index TTS 配音 + 渲染 190s + 编码）
- 折算 1 分钟片约 1 分钟渲染，比 Intel 核显那台（2.9 fps）快一个数量级

## 五、完整出片实测记录

```bash
~/miniconda3/envs/vibe12/bin/python engine/build.py content/dianci.json
# 配音完成 200.6s → 时间轴 224.07s / 6722 帧 → 渲染 190s → 成片 224.1s / 13.1MB
# 自检：faststart True / h264 High yuv420p range=tv 1920x1080 / aac 44100Hz 2ch ✓
# 音频：mean -22.4 dB，max -1.0 dB（有声、不削波）
```

## 六、注意事项

- 帧图默认 jpg（`--fmt png` 可切无损，但慢约 3.5 倍）
- `out/` 已被 `.gitignore` 忽略，成片不进仓库
- 字体用 macOS 自带宋体/楷体/苹方，换机器要改 `templates/style.css`
- 首次渲染除 Chromium 外无额外依赖；升级 playwright 后要重跑 `playwright install chromium`
