# vibe-k12 管线台（studio/）

把整条视频制作管线用代码记录下来，并用「**本机 Web 页面 + PySide6 桌面窗口 + 系统托盘**」展示出来。
界面风格参照本机 TTS Gateway：FastAPI/uvicorn 本机服务 + QtWebEngine 桌面壳 + 托盘常驻 + 单实例。

## 它能做什么

- **左→右管线流程**：每个阶段是一张卡片，点开看 **输入 / 输出 / 参数 / 注意事项 / 命令 / 代码位置**。
- **分系列制作历史**：按 AlphaPi、二十四节气、Python、英语跟读、数学思维、科学实验分组，展示每期封面、时长、分辨率、**视频编号（如 `S02-dongzhi`）**、发布素材与 NAS 备份状态。
- **动画规范显性化**：独立「动画规范」区展示 10 条全局硬规则、36 个模板的设计要点与代码落点、分系列附加规则，以及**冬至（`S02-dongzhi` / `S02-dongzhi-dy`）动画标杆**；每期抽屉内展示本期 `<编号>-ANIM` 规则与逐屏动画设计（模板 / 要点 / 实现 / 标杆标记）。数据全部由 `studio/animations.py` 生成。
- **在管线中查看本期**：选中某一期时，各阶段会标出该期的真实参数与产物（绿色=已有，橙色=部分，灰色=缺失）。
- **本期详情抽屉**：关键文件、封面、发布文档 / BV 链接、NAS 归档文件；可在 Finder 中显示。
- **只读展示**：不触发出片、不修改仓库；「刷新数据」只重新扫描本地文件与 NAS。

## 启动

```bash
# 0) 首次安装界面依赖（只装在 vibe12 环境里）
~/miniconda3/envs/vibe12/bin/pip install -r requirements-studio.txt

# 1) 桌面窗口 + 系统托盘（默认，推荐）
~/miniconda3/envs/vibe12/bin/python -m studio
# 或双击仓库根目录的 run-studio.command

# 2) 只启动本机 Web 服务（自动在 8775–8779 里选空闲端口）
~/miniconda3/envs/vibe12/bin/python -m studio --server
# 等价：~/miniconda3/envs/vibe12/bin/python -m studio.runtime --server
# 指定端口：... --server --port 8776
# 找到地址：查看 ~/Library/Application Support/Vibe12 Studio/server.log
```

桌面端行为：

- 首次启动显示启动画面，自动拉起（或复用）本机服务；服务固定只监听 `127.0.0.1`。
- 关闭窗口 = 隐藏到系统托盘，服务继续运行；托盘菜单可「打开工作台 / 在浏览器中打开 / 复制网页地址 / 刷新数据 / 打开仓库目录 / 查看本机服务日志 / 退出并停止服务」。
- 再次双击启动器不会开第二个实例：通过 `QLocalServer` 唤起已有窗口。
- 数据目录默认 `~/Library/Application Support/Vibe12 Studio`，可用 `VIBE_STUDIO_DATA_DIR` 覆盖；日志在同目录 `server.log`。

## 界面怎么读

| 区域 | 说明 |
|---|---|
| 左侧系列栏 | 六个系列 + 各期数量；底部可刷新数据、打开仓库 |
| 管线面板 | 顶部切换「主线·自绘动画 / English·课本跟读」；横向滚动看全部阶段，卡片间有流动箭头 |
| 阶段详情 | 点任意阶段卡片：输入、输出、参数、注意事项、执行命令、源码位置 |
| 本期实际 | 点历史里的「在管线中查看本期」后，在阶段详情上方显示该期的真实文件与参数 |
| 历史网格 | 选中系列后按期展示封面、状态、时长、分辨率、屏数/句数、BV、抖音竖版、NAS 标签 |
| 动画规范 | 顶部动画标杆卡、全局动画规则、分系列附加规则、模板动画库（可折叠查看要点与实现） |
| 期详情抽屉 | 点期卡片打开：指标、**动态动画规则 + 逐屏动画设计**、9 阶段状态条、各阶段产物、关键文件、封面、发布文档、NAS 文件 |

## 代码结构

```
studio/
├── config.py       # 仓库根目录、数据目录、本机 host、端口候选（8775–8779）
├── pipelines.py    # ★ 管线唯一事实来源：阶段定义（输入/输出/参数/注意事项/命令）+ 系列定义与视频编号（code）
├── animations.py   # ★ 动画规则库：全局规则、模板动画要点/实现、每期动画档案、冬至标杆
├── catalog.py      # 扫描仓库与 NAS，生成每期档案、MP4 真实参数、stage_actual 映射
├── server.py       # FastAPI：单文件 UI + /api/overview 等接口 + /media 静态文件
├── runtime.py      # uvicorn 服务入口（python -m studio.runtime --server）
├── service.py      # 探测/启动/停止本机服务、选空闲端口、日志
├── desktop.py      # PySide6 桌面窗口 + 托盘 + 单实例 + 启动画面 + selftest/capture
├── __main__.py     # 默认桌面端；--server 转 runtime
└── ui/index.html   # 单文件 UI（无构建步骤，原生 HTML/CSS/JS）
```

`pipelines.py` 是改流程时唯一要动的地方：`PIPELINES["main"]`、`PIPELINES["english"]` 里每个阶段有 `id / name / summary / inputs / outputs / params / notes / commands / files`；`SERIES` 定义系列编号（`code`）、名称、顺序、配色、期 id 规则与 NAS 目录匹配规则。`video_code_for(ep_id)` 生成「系列编号 + 视频唯一 id」编号，`animations.py` 登记每期动画规则与模板设计要点。改完刷新页面即可。

## 数据是怎么来的

- **剧本**：`content/<id>.json`、`english/<slug>/dialogue.json`
- **成片**：`out/<id>/*.mp4`（用 ffprobe 读时长、分辨率、视频/音频编码、采样率、faststart）
- **封面**：`covers/<id>/`（`-dy` 后缀优先 9:16，其余优先 B 站 16:9）
- **文档 / 发布记录**：`docs/` 里与期 id、标题、BV 号匹配的 markdown
- **NAS 归档**：`/Volumes/video/2026/<系列目录>/<期目录>/`；NAS 未挂载时对应标签会显示为未归档，挂载后点「刷新数据」

## HTTP 接口（只监听 127.0.0.1）

| 方法 | 路径 | 用途 |
|---|---|---|
| GET | `/` | 管线台页面（`?desktop=1` 时隐藏 Web 自带 header） |
| GET | `/api/health` | 健康检查，返回 `service: vibe12-studio` |
| GET | `/api/overview` | 管线 + 系列 + 全部期摘要 + `animation_guidelines`（规则/模板/标杆，缓存 8 秒） |
| POST | `/api/refresh` | 清缓存并重新扫描 |
| GET | `/api/episode/{id}` | 单期详情（含视频编号、`animation` 逐屏档案、stage_actual、文件、封面、文档、NAS） |
| GET | `/media/{path}` | 仓库内图片/文件预览 |
| POST | `/api/open` | 在 Finder 中显示仓库或 NAS 路径 |
| POST | `/api/open-url` | 用系统默认浏览器打开外部链接 |

## 打包成 macOS App / DMG

```bash
# 在 vibe12 环境里执行；首次需要 pyinstaller（requirements-studio.txt 已包含）
~/miniconda3/envs/vibe12/bin/python tools/build_studio_dmg.py
```

产物：

- `dist/vibe-k12 管线台.app`：自包含 Python + FastAPI + PySide6 的桌面应用，不需要启动 conda。
- `dist/vibe-k12-studio-1.0.0-arm64.dmg`：打开后把 `vibe-k12 管线台.app` 拖到 `Applications` 即可安装。

打包说明：

- 构建脚本会自动用管线台 Logo 生成 `.icns`，补全 `Info.plist`（版本、文稿目录 / NAS 网络卷用途说明），做 ad-hoc 签名，并校验 DMG。
- 打包后 `sys.executable` 是 `.app` 内可执行文件；桌面端会用 `同可执行文件 --server` 拉起内置服务，不再依赖 `-m studio.runtime`。
- 打包后的仓库定位顺序：`VIBE_STUDIO_ROOT` → 数据目录下 `repo.txt` → `~/Documents/dev/vibe12` → `~/Documents/dev/*`。
  仓库搬家后在 `~/Library/Application Support/Vibe12 Studio/repo.txt` 写入新路径即可。
- 首次双击会请求访问「文稿」文件夹（读 vibe-k12 仓库）和 NAS 网络卷（读归档目录），点允许即可；未点允许前页面会停在加载状态。
- NAS 根目录默认 `/Volumes/video/2026`，可用 `VIBE_STUDIO_NAS_ROOT` 临时覆盖（只影响展示，不改动 NAS）。
- 本包是 ad-hoc 签名、未做 Apple 公证；本机直接打开正常，拷给别的 Mac 时如被 Gatekeeper 拦截，右键 → 打开。

## 自检与截图

```bash
# 页面自检：输出 SELFTEST_OK / SELFTEST_TRAY
~/miniconda3/envs/vibe12/bin/python -m studio.desktop --selftest --no-splash

# 桌面窗口截图（Retina 2x）
~/miniconda3/envs/vibe12/bin/python -m studio.desktop --capture /tmp/studio.png --no-splash
```

## 已知说明

- 端口默认从 **8775** 开始找：本机 `8765` 被 `audiobook-mediaserver` 占用，不要再用 8765 作为候选。
- `studio/` 只负责「看」和「追溯」，不会代替 `engine/build.py` 出片；要新增真实产物识别，在 `catalog.py` 对应函数里补映射即可。
- macOS 下 QtWebEngine 启动日志里的 `GPUInfo not initialized`、`IMKCFRunLoopWakeUpReliable` 是无害提示。
## 数据库连接配置

侧栏底部「数据库」卡片用于填写 NAS 上 MariaDB（库 `vibe_k12`、账号 `vibe_k12_app`）的连接信息，详见 `db/README.md`：

- 界面配置：侧栏「配置连接」→ 填 Host / Port / Database / User / Password →「测试连接」→「保存」。
- 存储位置：`~/Library/Application Support/Vibe12 Studio/db.json`（仅当前用户可读，接口只返回 `password_set`，永不回显密码）。
- 环境变量覆盖：`VIBE_K12_DB_HOST`、`VIBE_K12_DB_PORT`、`VIBE_K12_DB_NAME`、`VIBE_K12_DB_USER`、`VIBE_K12_DB_PASSWORD`；也可用 `VIBE_K12_DB_CONFIG` 指定配置文件路径。
- 接口：`GET /api/db/config`、`POST /api/db/config`、`POST /api/db/test`、`GET /api/db/status?probe=1`。
- 依赖：`PyMySQL`（已列入 `requirements-studio.txt`，装在 `vibe12` conda 环境，打包时一并进入 DMG）。
