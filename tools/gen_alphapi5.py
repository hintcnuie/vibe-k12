# 生成第五期剧本 content/alphapi5.json
# 依据：alpha-pi-one-s-port-report/kids-science/zero-for-beginners.md
#       九、第 4 课：给 Zero 刷上小智 AI（刷机前三件准备 / 网页刷机 / 配网激活 / 恢复 /
#       9.1 会照说明书做事的 AI 帮手 Skill），文档提交 a0c0851
# 台词规矩见 README「台词怎么写：停顿、语气、音色」：一句最多一个逗号、短句、数字/代号走 say
import json


def L(w, t, say=None, **kw):
    d = {"who": w, "text": t}
    if say:
        d["say"] = say
    d.update(kw)
    return d


d = {"meta": {"id": "alphapi5",
  "title": "给 Zero 刷上小智 AI：AlphaPi Zero 第 4 课",
  "short_title": "给 Zero 刷上小智 AI",
  "series": "AlphaPi Zero 第 4 课",
  "subtitle": "备份 → 刷机 → 配网激活 → 认识 Skill",
  "fps": 30, "width": 1920, "height": 1080, "theme": "kids",
  "lead_in": 0.8, "tail": 3.0, "subtitles": True,
  "speakers": {"girl": "妹妹", "boy": "哥哥"},
  "bgm_gain": 0.085, "bgm_seed": 61,
  "doc_ref": "`alpha-pi-one-s-port-report/kids-science/zero-for-beginners.md` 第九节「第 4 课：给 Zero 刷上小智 AI」与 9.1 节「AI 帮手（Skill）」（提交 `a0c0851`）",
  "dialogue_note": (
    "本期是第 4 课的**首版**，没有「相对已发布版本的改动」。全片照文档九节 + 9.1 节讲五件事：\n\n"
    "1. **刷机前三件准备**：认门牌号 `ls /dev/cu.usbmodemAlphaPi*`（`AlphaPi2` 才是 Zero，`ONES2` 是另一块板，先停手）；"
    "备份 `python -m esptool --port /dev/cu.usbmodemAlphaPi2 --chip esp32c3 read-flash 0x0 0x400000 zero_backup_20261220.bin`"
    "（同名会覆盖；报 `Failed to connect` 就拔线重插，Zero 不用按 BOOT）；一次只接一块板。第 4 屏 `flow` 列三件准备。\n"
    "2. **网页刷机**：仓库 `shj4588/AlphaPi-STEM-XIAOZHI` 的 `AlphaPi_Xiaozhi_Flasher_V2.4.16.html`（约 8MB，工具 + 固件都在里面，"
    "文件名须 `.html` 结尾，Chrome / Edge 双击打开 `file://`，首次打开要联网）；串口 `cu.usbmodemAlphaPi2`、波特率固定 **115200**、"
    "选**分文件烧录（推荐）**、点「开始烧录」看到「烧录完成」再拔线。第 8 屏 `flash` 画 4 块固件依次写入。\n"
    "3. **只能安全上下文**：`file://`、`http://localhost`、HTTPS 可以；普通远程 HTTP 不行（Web Serial 被禁用）；没有官方在线刷机网址。\n"
    "4. **刷完先验收 + 配网 + 激活**：串口出现 `=== AlphaPi_Xiaozhi V2.4.16 (ESP32-C3) ===` 才算刷对版本；板子热点 `AlphaPi-XZ-xxxx` 无密码 → "
    "手机 → 浏览器 `http://192.168.4.1/` → 填 **2.4GHz** Wi-Fi 保存重启（第 12 屏 `wifi` 四跳）；**旧号码不作数**：先在网页点"
    "「切换到官方服务器 / 获取激活码（重启生效）」→ 等约 15 秒重启联网拿**新**号码 → `xiaozhi.me` 控制台新建智能体 → 添加设备 → 填 6 位新号码；"
    "官网设备列表和板子两边都说「已激活」才算成功（网页说已激活但不出声，串口发 `a`，再发 `r`；本地服务器模式不用官方激活）。\n"
    "5. **恢复 + Skill**：`write-flash 0x0 zero_backup_20261220.bin` 整片写回（同名文件；会把第 1、2 课的 `main.py` 和声音卡片清空；One S 不能用这套，要用另外的 4in1）；"
    "9.1 节的 AI 帮手 Skill `alphapi-stem-xiaozhi-skill`：不是程序、不是固件，是给 AI 看的操作说明书，开头只跑只读预检 `preflight.py`，"
    "浏览器点「开始烧录」仍需本人点。\n\n"
    "本期新增 2 个 SVG 原生动画模板（README「SVG 原生动画（每期必做）」）：`flash`、`wifi`；`helpers` 新增 `book` / `chip` / `shield` 三个图标。\n\n"
    "2026-12-21 版更新（台词不变）：01 封面配图换成小智问答实拍合成图 `cover-art.png`（按住 C 键提问 + 亮起小表情回答）；"
    "第 18 屏由 `statement` 改为 `figure`，配 `qa-pair.png` 双实拍（IMG_8423 按 C 提问 / IMG_8426 亮表情回答）。"
  )},
 "voices": {"girl": {"engine": "index", "name": "girl_ertong_mengmengbaobei", "speed": 1.0, "duration_factor": 1.0},
            "boy": {"engine": "index", "name": "boy_hero", "speed": 1.0, "duration_factor": 1.0}},
 "scenes": []}

S = d["scenes"]


def scene(name, template, pad, lines, props):
    S.append({"name": name, "template": template, "pad": pad, "lines": lines, "props": props})


# 01 封面
scene("封面 · 给 Zero 刷上小智 AI", "cover", 1.4, [
    L("girl", "刷上小智以后，板子会说话？"),
    L("boy", "会呀。按住 C 键说句话。它就听，它就答。")],
    {"kicker": "vibe 知识 · 第五期 · 第 4 课",
     "title": "给 Zero 刷上小智 AI",
     "sub": "AlphaPi Zero · 换一本大书，住进一个小伙伴",
     "seal": "智", "corner": "核桃 AlphaPi Zero · 第 4 课 · 刷小智 AI",
     "art": "assets/images/cover-art.png", "size": 60})

# 02 换一本大书
scene("换一本大书：住进一个小伙伴", "statement", 1.1, [
    L("girl", "刷小智到底是干嘛呀？"),
    L("boy", "给板子换一本大书。换完，它就变成另一个小伙伴。")],
    {"lines": ["换一本大书，", "住进一个小伙伴"],
     "foot": "小智 AI 固件：按住 C 键说话，它能听、也能答"})

# 03 安全提醒
scene("安全提醒：动大系统，请大人陪你", "statement", 1.1, [
    L("girl", "这次要动哪里呀？"),
    L("boy", "要动板子的大系统。一定请大人一起操作。")],
    {"lines": ["动大系统，", "请大人陪你一起"],
     "foot": "任何「整片写入」之前：先备份，再让大人明确点头"})

# 04 刷机前三件准备
scene("刷机前，先做三件准备", "flow", 1.0, [
    L("girl", "刷机前要先做什么？"),
    L("boy", "先做三件准备。认门牌号，再备份旧系统。每次只接一块板子。"),
    L("girl", "为什么呀？"),
    L("boy", "两块板门牌号很像。接多了，容易认错板。")],
    {"head": "刷机前，先做三件准备", "dir": "lr", "nodes": [
        {"t": "① 认门牌号", "s": "ls 看电脑认出了哪块板\nAlphaPi2 才是 Zero"},
        {"t": "② 备份旧系统", "s": "拍一张 4 兆系统照片\n刷坏了还能还原"},
        {"t": "③ 只接一块板", "s": "桌面上只留 Zero\nOne S 先用另外的固件"}],
     "links": ["", ""], "note": "第 1 课建好的 alphapi 小房间，这一课直接用，不用重建"})

# 05 认门牌号
scene("先认门牌号：是不是 Zero", "code", 1.0, [
    L("girl", "门牌号怎么认呀？"),
    L("boy", "新开一个终端。先进 alphapi 小房间。"),
    L("girl", "然后敲什么？"),
    L("boy", "敲一行 ls。看电脑认出来的是哪块板。", say="敲一行 l s。看电脑认出来的是哪块板。"),
    L("girl", "认出来是什么样？"),
    L("boy", "看到 AlphaPi2 才是 Zero。看到 ONES2 就先停手。",
      say="看到 alpha pi 二才是 zero。看到 ones 二就先停手。")],
    {"file": "终端 · 先认门牌号", "tag": "bash",
     "lines": [
         {"t": "conda activate alphapi"},
         {"t": ""},
         {"t": "ls /dev/cu.usbmodemAlphaPi*", "hl": True}],
     "note": "看到 cu.usbmodemAlphaPi2 才是 Zero；看到 AlphaPi_ONES2 是另一块板，先停手", "fs": 32, "w": 1200})

# 06 备份旧系统
scene("再备份：给板子拍一张系统照片", "code", 1.0, [
    L("girl", "备份要敲哪一行呀？"),
    L("boy", "请大人来敲。python 减 m esptool 开头。", say="请大人来敲。python 减 m esptool 开头。"),
    L("girl", "这行命令在干嘛？"),
    L("boy", "把板子里的东西存成文件。像拍一张系统照片。"),
    L("girl", "要注意什么？"),
    L("boy", "同名文件会被盖掉。先 ls 看一眼再存。", say="同名文件会被盖掉。先 l s 看一眼再存。")],
    {"file": "终端 · 备份旧系统（请大人执行）", "tag": "bash",
     "lines": [
         {"t": "python -m esptool --port /dev/cu.usbmodemAlphaPi2 --chip esp32c3 \\"},
         {"t": "  read-flash 0x0 0x400000 zero_backup_20261220.bin", "hl": True}],
     "note": "一张 4 兆的系统照片（0x0 到 0x400000）；文件名里的日期可换成当天，还原时要用同一个名字", "fs": 27, "w": 1560})

# 07 备份报错怎么办
scene("报 Failed to connect？先拔线再重插", "statement", 1.1, [
    L("girl", "备份报错了怎么办呀？"),
    L("boy", "报 Failed to connect 别慌。不是命令写错了。"),
    L("girl", "那是怎么回事？"),
    L("boy", "拔掉 USB 线等几秒。再插回去，重新敲一遍。")],
    {"lines": ["报 Failed to connect？", "先拔线，再重插"],
     "foot": "确认端口是 cu.usbmodemAlphaPi2，不是 tty…；Zero 不用按 BOOT 键"})

# 08 网页刷机（新模板 flash）
scene("网页刷机：一个 HTML 文件全搞定", "flash", 1.15, [
    L("girl", "刷机网页在哪里找呀？"),
    L("boy", "大人的仓库里。文件名叫 AlphaPi_Xiaozhi_Flasher。",
      say="大人的仓库里。文件名叫 alpha pi xiaozhi flasher。"),
    L("girl", "点开以后呢？"),
    L("boy", "点一下 Raw，另存到电脑。文件名要以 .html 结尾。",
      say="点一下 raw，另存到电脑。文件名要以点 h t m l 结尾。"),
    L("girl", "固件还要另外找吗？"),
    L("boy", "不用。这个文件有 8 兆。刷机工具和固件都在里面。",
      say="不用。这个文件有八兆。刷机工具和固件都在里面。")],
    {"head": "网页刷机：一个 HTML 文件全搞定",
     "html": {"name": ["AlphaPi_Xiaozhi_Flasher", "_V2.4.16.html"],
              "meta": "≈ 8 MB · 工具 + 固件都在里面",
              "bullets": ["Chrome / Edge 双击打开（file://）", "第一次打开要联网加载小工具"]},
     "blocks": ["第 1 块 引导程序", "第 2 块 分区表", "第 3 块 资源文件", "第 4 块 主程序"],
     "log": ["① 连接串口 cu.usbmodemAlphaPi2 … 115200", "② 选「分文件烧录（推荐）」→ 点「开始烧录」", "③ 烧录完成：Wi-Fi 与服务器设置会保留"],
     "done": "烧录完成",
     "foot": "串口出现 === AlphaPi_Xiaozhi V2.4.16 (ESP32-C3) === 才算刷对了版本"})

# 09 网页里点哪几下
scene("网页里点哪几下、选什么", "table", 1.0, [
    L("girl", "网页打开了，点哪里呀？"),
    L("boy", "先点连接串口。选带 AlphaPi2 的那一个。", say="先点连接串口。选带 alpha pi 二的那一个。"),
    L("girl", "波特率要改吗？"),
    L("boy", "不用改。固定 115200，调高了板子会卡死。",
      say="不用改。固定十一万五千二百，调高了板子会卡死。"),
    L("girl", "选分文件还是完整固件？"),
    L("boy", "选分文件烧录。它会保留 Wi-Fi 和服务器设置。")],
    {"title": "网页里点哪几下、选什么", "cols": ["在网页里点", "怎么做"], "rows": [
        {"cells": ["① 连接串口", "选 cu.usbmodemAlphaPi2"]},
        {"cells": ["② 波特率", "固定 115200，别调高"], "hl": True},
        {"cells": ["③ 烧录模式", "分文件烧录（推荐）"]},
        {"cells": ["④ 开始烧录", "看到「烧录完成」再拔线"]}],
     "note": "只用 115200：实测 921600 会把板子写到没反应，只能拔插 USB 才醒", "widths": [1.0, 2.0]})

# 10 只认安全地址
scene("刷机网页只认安全地址", "statement", 1.1, [
    L("girl", "能发给同学一个网址，直接在线刷吗？"),
    L("boy", "没有官方在线网址。只能存到电脑上打开。"),
    L("girl", "双击打开就行吗？"),
    L("boy", "对。本地打开就行。localhost 和 HTTPS 也可以。普通 HTTP 不行。")],
    {"lines": ["只认安全地址：", "file:// · localhost · HTTPS"], "s2": 108,
     "foot": "普通 HTTP 网页会被浏览器禁用串口，点了没反应；固件本来就在 HTML 里"})

# 11 刷完先看一眼
scene("刷完先看一眼：串口的版本号", "code", 1.0, [
    L("girl", "刷完了，怎么看对不对？"),
    L("boy", "看串口。出现 AlphaPi_Xiaozhi 才算刷对版本。",
      say="看串口。出现 alpha pi xiaozhi 才算刷对版本。"),
    L("girl", "那现在能说话吗？"),
    L("boy", "还不行。要按住 C 键。而且得先配网、激活。"),
    L("girl", "还要这么麻烦呀？"),
    L("boy", "别急。还有两件事。告诉它 Wi-Fi，再去报到。",
      say="别急。还有两件事。告诉它 wifi，再去报到。")],
    {"file": "串口 · 刷完先看一眼", "tag": "串口", "fs": 30, "w": 1400,
     "lines": [
         {"t": "=== AlphaPi_Xiaozhi V2.4.16 (ESP32-C3) ===", "hl": True}],
     "note": "版本号 V2.4.16 对上就算刷对；这时按 C 没反应，是因为还没配网、没激活"})

# 12 配网四跳（新模板 wifi）
scene("告诉它 Wi-Fi：热点 → 手机 → 浏览器 → 家里的网", "wifi", 1.15, [
    L("girl", "怎么告诉它 Wi-Fi 呀？", say="怎么告诉它 wifi 呀？"),
    L("boy", "新板子会开一个热点。名字像 AlphaPi-XZ-xxxx。",
      say="新板子会开一个热点。名字像 alpha pi x z 四个叉。"),
    L("girl", "手机连上以后呢？"),
    L("boy", "打开浏览器，输 192.168.4.1。", say="打开浏览器，输一九二点一六八点四点一。"),
    L("girl", "然后填什么？"),
    L("boy", "填家里 2.4G 的 Wi-Fi 名和密码。保存重启。",
      say="填家里二点四 g 的 wifi 名和密码。保存重启。")],
    {"head": "告诉它 Wi-Fi：热点 → 手机 → 浏览器 → 家里的网",
     "nodes": [
         {"icon": "board", "t": "① 板子的热点", "s": "AlphaPi-XZ-xxxx\n没有密码"},
         {"icon": "phone", "t": "② 手机连上", "s": "电脑别切过去\n会断网"},
         {"icon": "browser", "t": "③ 浏览器", "s": "http://192.168.4.1/\n填 2.4GHz 名称和密码"},
         {"icon": "wifi", "t": "④ 保存并重启", "s": "等十几秒\n就连上家里的网"}],
     "chips": ["电脑别切到板子热点", "只填 2.4GHz 的 Wi-Fi"],
     "foot": "更省事：板子连上家里 Wi-Fi 后，电脑打开 http://<板子的IP>/ 就是同一个网页"})

# 13 领号码去报到
scene("领一个 6 位号码，去官网报到", "statement", 1.1, [
    L("girl", "连上网就能说话了吗？"),
    L("boy", "还差一步。去领一个 6 位号码，再去官网报到。",
      say="还差一步。去领一个六位号码，再去官网报到。"),
    L("girl", "号码是谁给的呀？"),
    L("boy", "官方服务器发的。网页会显示六位激活码。",
      say="官方服务器发的。网页会显示六位激活码。")],
    {"lines": ["领一个 6 位号码，", "去 xiaozhi.me 报到"],
     "foot": "串口也会打印：[OTA] 需要激活！激活码: xxxxxx"})

# 14 旧号码不作数
scene("大坑：旧号码不作数", "statement", 1.1, [
    L("girl", "那我直接把号码输进官网？"),
    L("boy", "先别急。刚刷完的号码，可能是旧的。"),
    L("girl", "旧号码会怎样？"),
    L("boy", "官网会说验证码无效。白跑一趟，不怪电脑。"),
    L("girl", "那怎么拿到新号码？"),
    L("boy", "先点切换到官方服务器。重启之后才有新号码。")],
    {"lines": ["旧号码不作数：", "先切官方模式，再重启"],
     "foot": "没切官方模式、没重启联网实查之前，网页上那个激活码不能拿去官网填"})

# 15 正确顺序
scene("正确顺序：切换 → 等 15 秒 → 新号码 → 绑定", "flow", 1.05, [
    L("girl", "正确的顺序是什么呀？"),
    L("boy", "第一步，点切换到官方服务器。板子会自动重启。"),
    L("girl", "然后呢？"),
    L("boy", "等十五秒。看网页或串口上的新号码。"),
    L("girl", "拿到新号码以后呢？"),
    L("boy", "大人打开 xiaozhi.me。新建智能体，再添加设备。",
      say="大人打开 xiaozhi 点 me。新建智能体，再添加设备。"),
    L("girl", "填什么呢？"),
    L("boy", "填 6 位新号码。点添加设备，等它绑好。",
      say="填六位新号码。点添加设备，等它绑好。")],
    {"head": "正确顺序：切换 → 等 15 秒 → 看新号码 → 官网绑定", "dir": "lr", "nodes": [
        {"t": "① 切官方模式", "s": "点「切换到官方服务器」\n重启生效"},
        {"t": "② 等约 15 秒", "s": "重启后联网\n重新要一个号"},
        {"t": "③ 看新号码", "s": "网页或串口\n号码可能变了"},
        {"t": "④ 官网绑定", "s": "xiaozhi.me 控制台\n填 6 位新号码"}],
     "links": ["", "", ""], "note": "控制台 → 新建智能体 → 添加设备 → 输入 6 位数字 → 添加设备"})

# 16 两边都激活才算成功
scene("两边都说已激活，才算真的成功", "statement", 1.1, [
    L("girl", "怎样才算刷成功呀？"),
    L("boy", "网页说已激活还不够。官网设备列表也要有它。"),
    L("girl", "如果一边有一边没有呢？"),
    L("boy", "串口发个 a 再发 r。让它重新问一次服务器。")],
    {"lines": ["两边都说已激活，", "才算真的成功"],
     "foot": "网页说已激活却不出声：串口发 a / r 再核对；本地服务器模式不用官方激活"})

# 17 给大人的五条小规矩
scene("给大人的五条小规矩", "card", 1.6, [
    L("boy", "这一课规矩多。给大人也留五条。"),
    L("girl", "快说说。"),
    L("boy", "先备份，再让大人点头。只用 115200。",
      say="先备份，再让大人点头。只用十一万五千二百。"),
    L("boy", "别切电脑 Wi-Fi。旧号码不作数。备份别外传。",
      say="别切电脑 wifi。旧号码不作数。备份别外传。")],
    {"title": "给大人的五条小规矩", "items": [
        "先备份、写之前点头：整片写入前先拍系统照片，大人说「可以」",
        "只用 115200：调高会写挂板子，只能拔插 USB 才醒",
        "别把电脑 Wi-Fi 切到板子热点：那个热点没有外网",
        "旧号码不作数：没切官方模式重启实查，激活码不能拿去官网",
        "保护隐私：备份里可能有明文 Wi-Fi 密码，别发群里"],
     "foot": "贴在桌角也行：刷机是大人的事，孩子在旁边看、帮忙按 C 键"})

# 18 按住 C 键说话
scene("按住 C 键，说句话试试", "figure", 1.2, [
    L("girl", "终于可以试了吗？"),
    L("boy", "对。按住 C 键说话。松开，听它回答。"),
    L("girl", "板子没换，怎么就变了？"),
    L("boy", "同样的硬件，换一份程序。就变成小伙伴了。")],
    {"img": "assets/images/qa-pair.png", "kicker": "小智 AI · 板子实拍",
     "title": "按住 C 键说话", "fs": 68,
     "lines": ["按住 C 键，说句话试试", "松开，听它回答"],
     "cap": "同样的硬件，换一份程序，就变成另一个「小伙伴」"})

# 19 恢复原样
scene("想换回去？把系统照片贴回去", "code", 1.0, [
    L("girl", "那我想换回原来的程序呢？"),
    L("boy", "请大人把刚才的系统照片贴回去。"),
    L("girl", "命令怎么写？"),
    L("boy", "还是 esptool。把读换成写，写回同一个文件名。",
      say="还是 esptool。把读换成写，写回同一个文件名。"),
    L("girl", "换了以后要注意啥？"),
    L("boy", "整片写回会清空。第 1、2 课的代码要重推。")],
    {"file": "终端 · 恢复原来的程序（请大人执行）", "tag": "bash", "fs": 24, "w": 1540,
     "lines": [
         {"t": "ls /dev/cu.usbmodemAlphaPi*     # 先再确认一次门牌号"},
         {"t": ""},
         {"t": "python -m esptool --port /dev/cu.usbmodemAlphaPi2 --chip esp32c3 \\"},
         {"t": "  write-flash 0x0 zero_backup_20261220.bin", "hl": True}],
     "note": "文件名换成你备份时实际用的那个；整片恢复会把 main.py 和声音卡片清空；One S 要用另外的 4in1 固件"})

# 20 步骤太多，请 AI 帮手
scene("步骤这么多，请 AI 帮手记", "statement", 1.1, [
    L("girl", "步骤这么多，我记不住怎么办？"),
    L("boy", "可以交给 AI 帮手。它照一本小册子一步一步做。"),
    L("girl", "小册子叫什么呀？"),
    L("boy", "叫 Skill。就是给 AI 的一本操作说明书。")],
    {"lines": ["步骤太多，", "请 AI 照着说明书做"],
     "foot": "这门课的小册子：alphapi-stem-xiaozhi-skill（专管 Zero / STEM 刷小智 AI）"})

# 21 Skill 是什么（helpers）
scene("Skill 是给 AI 的操作说明书", "helpers", 1.15, [
    L("girl", "Skill 是装进板子的程序吗？"),
    L("boy", "不是。它不住在板子里。是电脑上给 AI 看的说明。"),
    L("girl", "那怎么用呀？"),
    L("boy", "跟豆包说一句话。请用这个 skill，帮我把板子刷成小智。",
      say="跟豆包说一句话。请用这个 skill，帮我把板子刷成小智。"),
    L("girl", "它会偷偷把板子刷掉吗？"),
    L("boy", "不会。关键一步会停下来问。烧录还得本人点。")],
    {"head": "Skill：给 AI 的一本「操作说明书」", "sub": "这门课的小册子叫 alphapi-stem-xiaozhi-skill",
     "cards": [
         {"n": "非", "name": "程序 / 固件", "icon": "chip",
          "what": "它不装进板子，也不改板子", "like": "只是放在电脑上给 AI 看的一份说明"},
         {"n": "是", "name": "操作说明书", "icon": "book",
          "what": "写下这块板子的特别规矩和排错办法", "like": "像菜谱：一行一行跟着做，不容易漏"},
         {"n": "本", "name": "小册子", "icon": "shield",
          "what": "alphapi-stem-xiaozhi-skill，专管 Zero 刷小智", "like": "说一句话，它就翻开小册子按顺序做"}],
     "foot": "板子里是什么，要等你真的点了「开始烧录」才会变"})

# 22 AI 照 Skill 做的 8 件事（上）
scene("AI 照着说明书做的 8 件事（上）", "table", 1.0, [
    L("girl", "它会按什么顺序做呀？"),
    L("boy", "先看是不是 Zero。不是，就立刻停手。"),
    L("girl", "然后呢？"),
    L("boy", "查数据线，再查门牌号。然后提醒先备份。"),
    L("girl", "备份完呢？"),
    L("boy", "告诉你打开哪个网页。刷机前再确认一次。")],
    {"title": "AI 照着说明书做的 8 件事（1/2）", "cols": ["它做什么", "你会看到什么"], "rows": [
        {"cells": ["先看是不是 Zero", "三键 + 点阵；是 One S 就立刻停手"]},
        {"cells": ["查线、查门牌号", "出现 cu.usbmodemAlphaPi2 才往下走"]},
        {"cells": ["先备份", "提醒同名会盖掉，拍一张 4MB 系统照片"]},
        {"cells": ["找刷机网页", "告诉你打开哪个 HTML，固件就在里面"]}],
     "note": "开头只做一个「看一眼」的预检 preflight.py，不会动板子", "widths": [1.2, 2.05]})

# 23 AI 照 Skill 做的 8 件事（下）
scene("AI 照着说明书做的 8 件事（下）", "table", 1.0, [
    L("girl", "后面四件事呢？"),
    L("boy", "浏览器刷机。告诉你选哪个串口，波特率 115200。",
      say="浏览器刷机。告诉你选哪个串口，波特率十一万五千二百。"),
    L("boy", "然后配网激活。用 2.4GHz，先切官方拿新号码。",
      say="然后配网激活。用二点四 g，先切官方拿新号码。"),
    L("girl", "最后呢？"),
    L("boy", "验收。按住 C 试听。想换回去，就照备份写回。")],
    {"title": "AI 照着说明书做的 8 件事（2/2）", "cols": ["它做什么", "你会看到什么"], "rows": [
        {"cells": ["浏览器刷机", "选串口、波特率 115200，开始前再确认"]},
        {"cells": ["配网激活", "2.4GHz；切官方重启拿新号，再去绑定"]},
        {"cells": ["验收", "让你按住 C 键试听"]},
        {"cells": ["恢复", "说一声帮我恢复，就照备份写回"]}],
     "note": "浏览器里点「开始烧录」那一下，通常还是要你或大人亲自点", "widths": [1.0, 2.0]})

# 24 不是让板子变聪明
scene("不是让板子变聪明，是让帮手更靠谱", "statement", 1.1, [
    L("girl", "所以 Skill 让板子变聪明了吗？"),
    L("boy", "没有。它没让板子变聪明。是让帮我们干活的 AI 更靠谱。")],
    {"lines": ["不是让板子变聪明，", "是让帮手更靠谱"],
     "foot": "像实验步骤单：不替你按按钮，但每一遍都按同样的顺序做，不容易漏"})

# 25 第 4 课小结
scene("第 4 课 · 口袋里装进了什么", "card", 1.6, [
    L("boy", "第 4 课，口袋里又装进了什么？"),
    L("girl", "换过一本大书。会备份，会刷机。还会配网激活。"),
    L("boy", "还认识了一本 Skill。它让 AI 照着说明书做事。")],
    {"title": "第 4 课 · 口袋里装进了什么", "items": [
        "会准备：认门牌号、备份系统照片、一次只接一块板",
        "会刷机：file:// 打开 HTML，串口 115200，分文件烧录",
        "会配网：板子热点 → 浏览器 192.168.4.1 → 填 2.4GHz Wi-Fi",
        "会激活：先切官方模式重启，用新号码去 xiaozhi.me 绑定",
        "会恢复：write-flash 写回备份；One S 不能混刷这套固件"],
     "foot": "按住 C 键说句话：同样的硬件，换一份程序就是另一个小伙伴"})

# 26 结尾
scene("下一站：自己也来试一试", "outro", 1.5, [
    L("girl", "那以后还能做什么呀？"),
    L("boy", "步骤再多，就写一本小册子。让 AI 照着做。")],
    {"lines": ["会备份，会刷机，会配网激活", "还会给 AI 写一本操作说明书", "下一站：自己也来试一试"],
     "tag": "智"})

(open("content/alphapi5.json", "w", encoding="utf-8")
 .write(json.dumps(d, ensure_ascii=False, indent=2) + "\n"))
print("scenes", len(S), "lines", sum(len(x["lines"]) for x in S),
      "chars", sum(len(l["text"]) for x in S for l in x["lines"]))