# 生成第四期剧本 content/alphapi4.json
# 依据：alpha-pi-one-s-port-report/kids-science/zero-for-beginners.md
#       八、第 3 课：三步做出一个"迎宾小机器人"（8.1 认 P1/P2 · 8.2 红外眼睛 ·
#       8.3 RGB 彩灯 · 8.4 合起来 · 8.5 两道小挑战），文档提交 a0c0851
# 台词规矩见 README「台词怎么写：停顿、语气、音色」：一句最多一个逗号、短句、数字/代号走 say
import json


def L(w, t, say=None, **kw):
    d = {"who": w, "text": t}
    if say:
        d["say"] = say
    d.update(kw)
    return d


d = {"meta": {"id": "alphapi4",
  "title": "三步做出一个迎宾小机器人：AlphaPi Zero 第 3 课",
  "short_title": "三步做出迎宾小机器人",
  "series": "AlphaPi Zero 第 3 课",
  "subtitle": "红外眼睛 → 彩灯闪烁 → 合起来迎宾",
  "fps": 30, "width": 1920, "height": 1080, "theme": "kids",
  "lead_in": 0.8, "tail": 3.0, "subtitles": True,
  "speakers": {"girl": "妹妹", "boy": "哥哥"},
  "bgm_gain": 0.085, "bgm_seed": 53,
  "doc_ref": "`alpha-pi-one-s-port-report/kids-science/zero-for-beginners.md` 第八节「第 3 课：三步做出一个迎宾小机器人」（提交 `a0c0851`）",
  "dialogue_note": (
    "本期是第 3 课的**首版**，没有「相对已发布版本的改动」。全片照文档八节讲三件事：\n\n"
    "1. **认插口**：P1 口 = 5 号脚（红外模块），P2 口 = 4 号脚（RGB 彩灯板）；固件对照表 "
    "`controlBoard.gpio = {1: 5, 2: 4}`。第 6 屏 `pinmap` 把这张表画成连线。\n"
    "2. **第 1 步 红外眼睛**（`ir_step1_c3.py`）：`IR_PIN = \"5\"`，每 0.2 秒读一次，0 = 没动静、1 = 有人动；"
    "刚插电要预热十几秒，看到人保持约 5 秒再回 0，站着不动可能没反应、要挥挥手。第 9 屏 `irsense` 用方波时间轴演示。\n"
    "3. **第 2 步 彩灯闪**（`ir_step2_c3.py`）：`InitNP` / `SetBrightness(\"60\")` / `clear()` / `ShowRainbow()`；"
    "程序里 0～13 对应板上 1～14；亮半秒灭半秒。第 13 屏 `rgbring` 演示 14 颗灯环。\n"
    "4. **第 3 步 合起来**（`ir_rgb_c3.py`）：`welcome.dat` 由 `make_voice.py \"你好呀，欢迎欢迎\" welcome --voice girl_jie --upload` 生成；"
    "`do_welcome()` 里屏幕、喇叭两下都派完就走（异步），再靠 `play_record_loop()` + `next(loop)` 打心跳送声音；"
    "**心跳里不能睡**（踩过的坑：睡 150 毫秒会导致声音断断续续），换灯只看 `ticks_diff(...) >= 180`；"
    "主循环每 0.1 秒读红外，只在 `cur == 1 and was == 0`（上升沿）那一下才喊 `do_welcome()`。第 19 屏 `relay` 演示三路同时 0→2.6 秒。\n"
    "5. **两道小挑战**：`IR_PIN` 改 `\"4\"` 读不到红外；`>= 180` 改 `>= 400` 灯变慢、声音不变。\n\n"
    "本期新增 4 个 SVG 原生动画模板（README「SVG 原生动画（每期必做）」）：`pinmap`、`irsense`、`rgbring`、`relay`。"
  )},
 "voices": {"girl": {"engine": "index", "name": "girl_ertong_mengmengbaobei", "speed": 1.0, "duration_factor": 1.0},
            "boy": {"engine": "index", "name": "boy_hero", "speed": 1.0, "duration_factor": 1.0}},
 "scenes": []}

S = d["scenes"]


def scene(name, template, pad, lines, props):
    S.append({"name": name, "template": template, "pad": pad, "lines": lines, "props": props})


# 01 封面
scene("封面 · 三步做出迎宾小机器人", "cover", 1.4, [
    L("girl", "这块板子会迎客吗？"),
    L("boy", "会呀。有人走过来，它又滚字又说话。还会一闪一闪亮灯。")],
    {"kicker": "vibe 知识 · 第四期 · 第 3 课",
     "title": "三步做出迎宾小机器人",
     "sub": "AlphaPi Zero · 给它添一双红外眼睛",
     "seal": "迎", "corner": "核桃 AlphaPi Zero · 第 3 课 · 迎宾机器人",
     "art": "assets/images/08-alphapi-zero.png", "size": 56})

# 02 今天的目标
scene("今天的目标：有人来，它就欢迎", "statement", 1.1, [
    L("girl", "今天要做出什么呀？"),
    L("boy", "做一个迎宾小机器人。有人走到跟前，它就欢迎。"),
    L("boy", "屏幕滚出 Welcome。喇叭说你好呀欢迎欢迎。彩灯一闪一闪。",
      say="屏幕滚出 welcome。喇叭说你好呀欢迎欢迎。彩灯一闪一闪。")],
    {"lines": ["有人走过来，", "它就欢迎你"],
     "foot": "滚出 Welcome · 说「你好呀，欢迎欢迎」· 彩灯一闪一闪"})

# 03 新零件 ① 红外模块
scene("新零件 ①：红外眼睛", "figure", 1.0, [
    L("girl", "咦，桌上怎么多了两样东西？"),
    L("boy", "这是两样新零件。先看这个黑色半球。它叫红外模块。"),
    L("girl", "它是板子的什么呀？"),
    L("boy", "像一双眼睛。专门感觉有没有热乎乎的身体在动。")],
    {"img": "assets/images/16-alphapi-infrared-module.jpg", "kicker": "新零件 ①",
     "title": "红外眼睛", "fs": 78,
     "lines": ["背面印着 INFRARED", "黑色半球是它的眼睛", "插在 P1 口"],
     "cap": "图：AlphaPi 红外人体感应模块（黑色半球朝外）"})

# 04 新零件 ② RGB 彩灯板
scene("新零件 ②：RGB 彩灯板", "figure", 1.0, [
    L("girl", "那另一块呢？一圈小灯好漂亮。"),
    L("boy", "这叫 RGB 彩灯板。十四颗小灯围成一个圈。"),
    L("girl", "灯上还印着数字呢。"),
    L("boy", "对。板上印的是 1 到 14。这个数字等会儿很关键。",
      say="对。板上印的是一到十四。这个数字等会儿很关键。")],
    {"img": "assets/images/18-alphapi-rgb-board.jpg", "kicker": "新零件 ②",
     "title": "RGB 彩灯板", "fs": 64,
     "lines": ["14 颗小灯围成一圈", "板上印着编号 1～14", "插在 P2 口"],
     "cap": "图：AlphaPi RGB 彩灯板（14 颗彩灯）"})

# 05 分三小步
scene("今天分三小步走", "flow", 1.0, [
    L("girl", "一下子做这么多，我记不住怎么办？"),
    L("boy", "别怕。分三小步走。先学会用红外眼睛。"),
    L("girl", "第二步呢？"),
    L("boy", "让彩灯有规律地闪。第三步把两样合起来。")],
    {"head": "今天分三小步走", "dir": "lr", "nodes": [
        {"t": "第 1 步", "s": "红外眼睛\n选好端口，读 0 / 1"},
        {"t": "第 2 步", "s": "彩灯会闪\n亮半秒，灭半秒"},
        {"t": "第 3 步", "s": "合起来迎宾\n写字 + 说话 + 闪灯"}],
     "links": ["", ""], "note": "一步一步往上走，每一步都能单独跑起来看效果"})

# 06 插口对照（新模板 pinmap）
scene("先认一认 P1 和 P2", "pinmap", 1.1, [
    L("girl", "等等。程序里写的 5 和 4 是什么呀？"),
    L("boy", "是板子大脑上的脚。P1 插口接 5 号脚。P2 插口接 4 号脚。",
      say="是板子大脑上的脚。p 一插口接五号脚。p 二插口接四号脚。"),
    L("girl", "那我怎么记得住呀？"),
    L("boy", "记住这张对照表。红外用 5，彩灯用 4。",
      say="记住这张对照表。红外用五，彩灯用四。")],
    {"head": "先认一认 P1 和 P2", "board": "Alpha Pi Zero",
     "rows": [
         {"port": "P1", "gpio": "5 号脚", "mod": "红外模块", "code": 'IR_PIN = "5"'},
         {"port": "P2", "gpio": "4 号脚", "mod": "RGB 彩灯板", "code": 'RGB_PIN = "4"'}],
     "foot": "固件里的对照表 controlBoard.gpio = {1: 5, 2: 4} → P1 接 5 号脚，P2 接 4 号脚"})

# 07 第 1 步 代码 ①
scene("第 1 步 · 借工具、选端口", "code", 1.0, [
    L("girl", "第 1 步要写什么呀？"),
    L("boy", "先借两个工具箱。一个管时间，一个叫感觉工具箱。"),
    L("girl", "感觉工具箱管什么？"),
    L("boy", "红外归它管。然后单独写一行，选好端口。"),
    L("girl", "就是那一杭 IR_PIN 吗？", say="就是那一杭 ir pin 吗？"),
    L("boy", "对。填上 \"5\"。P1 口就是 5 号脚。", say="对。填上五。p 一口就是五号脚。")],
    {"file": "ir_step1_c3.py ① 借工具、选端口", "tag": "Python",
     "lines": [
         {"t": "import time"},
         {"t": "import sensor"},
         {"t": "from basic import DataStruct"},
         {"t": ""},
         {"t": 'IR_PIN = "5"        # ← 选好端口：P1 口就是 5 号脚', "hl": True}],
     "note": "把它单独写成一个名字：想换口，只改这一处", "fs": 32, "w": 1400})

# 08 第 1 步 代码 ②
scene("第 1 步 · 读一次，打出来", "code", 1.0, [
    L("girl", "下面这一段呢？"),
    L("boy", "一直循环。读一次红外，把结果打在电脑上。"),
    L("girl", "歇 0.2 秒是干嘛的？", say="歇零点二秒是干嘛的？"),
    L("boy", "问一次歇一下。每 0.2 秒问一次，一直问下去。",
      say="问一次歇一下。每零点二秒问一次，一直问下去。")],
    {"file": "ir_step1_c3.py ② 读一次，打出来", "tag": "Python",
     "lines": [
         {"t": "while True:"},
         {"t": "    v = sensor.read_infrared_sensor(DataStruct(IR_PIN))", "hl": True},
         {"t": "    print(v)                 # 打在电脑上看"},
         {"t": "    time.sleep_ms(200)       # 歇 0.2 秒，再读一次", "hl": True}],
     "note": "0 = 没动静，1 = 有人动；每 0.2 秒问一次", "fs": 30, "w": 1400})

# 09 红外读数时间轴（新模板 irsense）
scene("挥挥手：读数从 0 跳到 1", "irsense", 1.15, [
    L("girl", "跑起来会看到什么呀？"),
    L("boy", "模块上的小灯会亮。电脑上一直打印 0。",
      say="模块上的小灯会亮。电脑上一直打印零。"),
    L("girl", "我挥手了呢？"),
    L("boy", "数字马上变成 1。过几秒，又自己回到 0。",
      say="数字马上变成一。过几秒，又自己回到零。"),
    L("girl", "为什么我站着不动它没反应？"),
    L("boy", "它感觉的是热乎乎的身体在动。所以要挥挥手。")],
    {"head": "在黑色半球前挥挥手，读数怎么变？", "total": 10, "hi": [1.5, 6.5],
     "chips": ["刚插上电：先安静十几秒「预热」", "站着不动可能没反应：要挥挥手", "看到人保持「1」约 5 秒，再回到 0"],
     "foot": "人在动 → 红外读数从 0 跳到 1；过了一会儿，它自己回到 0"})

# 10 反编译看看它为什么知道
scene("拆开看看：选端口就是选脚", "code", 1.0, [
    L("girl", "它凭什么知道有没有人呀？"),
    L("boy", "我们拆开看过板上的程序。这个函数特别朴素。"),
    L("girl", "朴素是什么意思呀？"),
    L("boy", "把 5 号脚设成输入。再读一下它是高还是低。",
      say="把五号脚设成输入。再读一下它是高还是低。")],
    {"file": "板上的 sensor.mpy（反编译出来是这样）", "tag": "Python",
     "lines": [
         {"t": "def read_infrared_sensor(pin_port_d):"},
         {"t": "    pin = Pin(DataStruct(pin_port_d).IntValue(), Pin.IN)", "hl": True},
         {"t": "    return pin.value()", "hl": True}],
     "note": "选端口 = 告诉它去读哪根「手指」；读回来就是 0 或 1", "fs": 28, "w": 1440})

# 11 第 2 步 代码 ①
scene("第 2 步 · 认彩灯、定亮度", "code", 1.0, [
    L("girl", "第 2 步，怎么让彩灯闪起来？"),
    L("boy", "先把彩灯板插到 P2。再请来彩灯的工具箱 actuator。",
      say="先把彩灯板插到 p 二。再请来彩灯的工具箱 actuator。"),
    L("girl", "新加的这几杭在干嘛？"),
    L("boy", "先认一认 P2 上的十四颗灯。再定好亮度。",
      say="先认一认 p 二上的十四颗灯。再定好亮度。")],
    {"file": "ir_step2_c3.py ① 认彩灯、定亮度", "tag": "Python",
     "lines": [
         {"t": "import time"},
         {"t": "import sensor"},
         {"t": "import actuator"},
         {"t": "from basic import DataStruct"},
         {"t": ""},
         {"t": 'IR_PIN = "5"        # P1 口：红外模块'},
         {"t": 'RGB_PIN = "4"       # P2 口：RGB 彩灯板', "hl": True},
         {"t": ""},
         {"t": "actuator.InitNP(DataStruct(RGB_PIN))        # 认一认 14 颗彩灯", "hl": True},
         {"t": 'actuator.SetBrightness(DataStruct("60"))    # 亮度 0～100', "hl": True}],
     "note": "NP 就是一排串起来的彩灯；亮度填 60，0 最暗、100 最亮", "fs": 27, "w": 1460})

# 12 第 2 步 代码 ②
scene("第 2 步 · 灭灯，然后一闪一闪", "code", 1.0, [
    L("girl", "clear 是干嘛的？"),
    L("boy", "把十四颗灯全部熄灭。程序里从 0 数，板子上从 1 数。",
      say="把十四颗灯全部熄灭。程序里从零数，板子上从一开始数。"),
    L("girl", "那怎么让它们闪？"),
    L("boy", "亮一整圈彩虹。等半秒。全灭。再等半秒。"),
    L("boy", "亮半秒，灭半秒。固定节奏重复，就很有规律。")],
    {"file": "ir_step2_c3.py ② 灭灯，然后一闪一闪", "tag": "Python",
     "lines": [
         {"t": "def clear():"},
         {"t": "    # 把 14 颗灯全部熄灭（程序里 0～13，对应板上的 1～14 号）"},
         {"t": "    for i in range(14):"},
         {"t": "        actuator.setPixelColor(DataStruct(str(i)), DataStruct(0))"},
         {"t": ""},
         {"t": "while True:"},
         {"t": "    v = sensor.read_infrared_sensor(DataStruct(IR_PIN))"},
         {"t": "    print(v)"},
         {"t": "    actuator.ShowRainbow()      # 新加：亮起一整圈彩虹", "hl": True},
         {"t": "    time.sleep_ms(500)          # 等半秒"},
         {"t": "    clear()                     # 新加：全部熄灭", "hl": True},
         {"t": "    time.sleep_ms(500)          # 再等半秒"}],
     "note": "亮半秒 → 灭了 → 再亮半秒：像心跳一样，固定节奏重复", "fs": 23, "w": 1500})

# 13 彩灯灯环（新模板 rgbring）
scene("亮半秒，灭半秒：14 颗彩灯一闪一闪", "rgbring", 1.15, [
    L("girl", "那个彩灯板上，真的有十四颗灯吗？"),
    L("boy", "有。亮的时候是一整圈彩虹。灭的时候一颗都不剩。"),
    L("girl", "为什么程序里写的是 0 到 13 呀？", say="为什么程序里写的是零到十三呀？"),
    L("boy", "程序从 0 开始数。板上印的 1 号，就是程序里的 0 号。",
      say="程序从零开始数。板上印的一号，就是程序里的零号。")],
    {"head": "亮半秒，灭半秒：14 颗彩灯一闪一闪",
     "onText": "ShowRainbow()", "offText": "clear()",
     "foot": "固定节奏重复，就叫有规律地闪烁 —— 像心跳：咚—停—咚—停"})

# 14 做声音卡片
scene("第 3 步 · 先做一张声音卡片", "code", 1.0, [
    L("girl", "第 3 步要合起来了。先要准备什么？"),
    L("boy", "先做一张声音卡片。上面录一句你好呀欢迎欢迎。"),
    L("girl", "用哪句命令做呀？"),
    L("boy", "让老师念一遍。用 girl_jie 的音色。再上传到板子里。",
      say="让老师念一遍。用 girl jie 的音色。再上传到板子里。")],
    {"file": "终端 · 做声音卡片", "tag": "bash",
     "lines": [
         {"t": 'python tools/make_voice.py "你好呀，欢迎欢迎" welcome --voice girl_jie --upload', "hl": True}],
     "note": "合成 → 转成板子认识的小瓶子（22050Hz / 8 位 / 46 字节标签）→ 传到板子上：板子里叫 welcome.dat", "fs": 25, "w": 1500})

# 15 第 3 步 代码 ①
scene("第 3 步 · 开头多了 welcome", "code", 1.0, [
    L("girl", "第 3 步的程序，开头变了什么？"),
    L("boy", "多了两样。请来控制板，再多一句 welcome。"),
    L("girl", "welcome 是干嘛的？"),
    L("boy", "就是屏幕上要滚的七个字母。clear 还是老样子。"),
    L("boy", "下面才是今天的重头戏。")],
    {"file": "ir_rgb_c3.py ① 开头：认灯、认字、清空", "tag": "Python",
     "lines": [
         {"t": "import time"},
         {"t": "import sensor"},
         {"t": "import actuator"},
         {"t": "import controlBoard as cb"},
         {"t": "from basic import DataStruct"},
         {"t": ""},
         {"t": 'IR_PIN = "5"        # P1 口：红外模块'},
         {"t": 'RGB_PIN = "4"       # P2 口：RGB 彩灯板'},
         {"t": ""},
         {"t": "actuator.InitNP(DataStruct(RGB_PIN))"},
         {"t": 'actuator.SetBrightness(DataStruct("60"))'},
         {"t": 'welcome = DataStruct("Welcome").StringValue()', "hl": True},
         {"t": ""},
         {"t": ""},
         {"t": "def clear():"},
         {"t": "    for i in range(14):"},
         {"t": "        actuator.setPixelColor(DataStruct(str(i)), DataStruct(0))"}],
     "note": "welcome：把要滚的字先打包好；clear：14 颗灯全灭（和第 2 步一样）", "fs": 24, "w": 1460})

# 16 第 3 步 代码 ②
scene("do_welcome：两边派活，一边打心跳", "code", 1.0, [
    L("girl", "重头戏来啦。do_welcome 里写了什么？", say="重头戏来啦。do welcome 里写了什么？"),
    L("boy", "先让屏幕滚字。再让喇叭放声音。这两下派完就走。"),
    L("girl", "派完就走，那声音怎么送出去？"),
    L("boy", "要靠打心跳。play_record_loop 把声音切成一小段一小段。",
      say="要靠打心跳。play record loop 把声音切成一小段一小段。"),
    L("girl", "next 就是打一下心跳？"),
    L("boy", "对。每打一下，就送出去一小段声音。")],
    {"file": "ir_rgb_c3.py ② do_welcome：两边派活，顺手打心跳", "tag": "Python",
     "lines": [
         {"t": "def do_welcome():"},
         {"t": '    """把三件欢迎的事打包在一起做一遍。"""'},
         {"t": "    cb.led_show_string_async(welcome)          # ① 屏幕滚出 Welcome", "hl": True},
         {"t": '    cb.playAsync(DataStruct("welcome.dat"))    # ② 喇叭说「你好呀，欢迎欢迎」', "hl": True},
         {"t": '    loop = cb.play_record_loop()               #    给小助手"打心跳"，声音才送得出去', "hl": True},
         {"t": "    last = time.ticks_ms()                     #    记住上一次换灯的时刻"},
         {"t": "    on = False"},
         {"t": "    i = 0"},
         {"t": "    while i < 2000:                           # ③ 声音说多久，彩灯就闪多久"},
         {"t": "        try:"},
         {"t": "            next(loop)                        # 全速送出一小段声音（千万不能在这儿睡）", "hl": True},
         {"t": "        except StopIteration:                 # 声音送完了，停下来"},
         {"t": "            break"}],
     "note": "led_show_string_async 和 playAsync 都是派完就走；play_record_loop + next 才是送声音的心跳", "fs": 22, "w": 1560})

# 17 心跳不能睡
scene("心跳为什么不能睡", "statement", 1.15, [
    L("girl", "打心跳的时候，为什么不能睡一下呀？"),
    L("boy", "声音是一小段一小段送的。睡着了就送不动。"),
    L("boy", "我们真踩过这个坑。每打两下就睡 150 毫秒。结果声音被拉长，断断续续。",
      say="我们真踩过这个坑。每打两下就睡一百五十毫秒。结果声音被拉长，断断续续。"),
    L("girl", "后来怎么改的？"),
    L("boy", "改成看时钟。到点才换灯，心跳一刻不停。声音就顺了。")],
    {"lines": ["心跳不能睡，", "换灯看时钟"],
     "foot": "改成「时钟到点才换灯、心跳一刻不停」后，声音就顺了：实测整段 2.6 秒，和直接播放一样快"})

# 18 第 3 步 代码 ③
scene("到点换灯，主循环看门", "code", 1.0, [
    L("girl", "那灯是怎么跟着闪的呀？"),
    L("boy", "每打一下心跳，顺便看一眼时钟。离上次换灯够 180 毫秒了，就翻一下。",
      say="每打一下心跳，顺便看一眼时钟。离上次换灯够一百八十毫秒了，就翻一下。"),
    L("girl", "翻一下是什么意思？"),
    L("boy", "亮着就熄灭。灭着就亮起彩虹。"),
    L("girl", "那主循环那边呢？"),
    L("boy", "每 0.1 秒读一次红外。只在从 0 变 1 那一下，才喊 do_welcome。",
      say="每零点一秒读一次红外。只在从零变一那一下，才喊 do welcome。")],
    {"file": "ir_rgb_c3.py ③ 到点换灯 + 主循环看门", "tag": "Python",
     "lines": [
         {"t": "        now = time.ticks_ms()"},
         {"t": "        if time.ticks_diff(now, last) >= 180: # 到点才换灯，不挡住心跳", "hl": True},
         {"t": "            last = now"},
         {"t": "            on = not on"},
         {"t": "            if on:"},
         {"t": "                actuator.ShowRainbow()         # 亮：一整圈彩虹"},
         {"t": "            else:"},
         {"t": "                clear()                        # 灭"},
         {"t": "        i += 1"},
         {"t": "    clear()"},
         {"t": ""},
         {"t": ""},
         {"t": "clear()        # 开机先把灯全部关掉"},
         {"t": "was = 0        # 上一次看到的状态：0=没人"},
         {"t": ""},
         {"t": "while True:"},
         {"t": "    cur = sensor.read_infrared_sensor(DataStruct(IR_PIN))"},
         {"t": "    if cur == 1 and was == 0:    # 刚刚有人来（上升沿）", "hl": True},
         {"t": "        do_welcome()"},
         {"t": "    was = cur"},
         {"t": "    time.sleep_ms(100)           # 歇 0.1 秒，再看一次"}],
     "note": "换灯只「看一眼时钟」；主循环只认 0 → 1 那一下（上升沿）", "fs": 21, "w": 1520})

# 19 一次欢迎的接力赛（新模板 relay）
scene("一次欢迎的接力赛：三路同时出发", "relay", 1.15, [
    L("girl", "所以有人一来，到底会发生什么呀？"),
    L("boy", "大脑喊一声 do_welcome。三路一起出发。", say="大脑喊一声 do welcome。三路一起出发。"),
    L("girl", "哪三路呀？"),
    L("boy", "屏幕滚出 Welcome。喇叭说你好呀欢迎欢迎。彩灯一闪一闪。",
      say="屏幕滚出 welcome。喇叭说你好呀欢迎欢迎。彩灯一闪一闪。"),
    L("girl", "它们排队吗？"),
    L("boy", "不排队。同时开始，同时结束。声音说完，灯也全灭。")],
    {"head": "一次「欢迎」的接力赛：三路同时出发", "dur": 2.6, "flip": 0.18,
     "lanes": [
         {"t": "① 屏幕", "s": "led_show_string_async", "note": "滚出 Welcome"},
         {"t": "② 喇叭", "s": "play_record_loop + next", "note": "你好呀，欢迎欢迎"},
         {"t": "③ 彩灯", "s": "ticks_diff ≥ 180 毫秒", "note": "彩虹 / 全灭 交替"}],
     "foot": "同时开始 · 同时结束：声音送完，灯也全灭，恢复站岗（实测约 2.6 秒）"})

# 20 上升沿
scene("只认从 0 变 1 那一下", "statement", 1.1, [
    L("girl", "那我一直站在它面前呢？"),
    L("boy", "它不会一直欢迎。只在从 0 变 1 那一下才触发。",
      say="它不会一直欢迎。只在从零变一那一下才触发。"),
    L("girl", "就是第 2 课学的上升沿？"),
    L("boy", "对。人站着不动，它只说一遍。")],
    {"lines": ["从 0 变 1，", "只欢迎一次"],
     "foot": "跟按按钮认「刚按下」是同一个道理：上升沿（cur == 1 and was == 0）"})

# 21 原文插图
scene("一张图看完：三步走和接力赛", "figure", 1.0, [
    L("girl", "这张图好丰富呀。"),
    L("boy", "上半张是今天的三小步。下半张是一次欢迎的接力赛。")],
    {"img": "assets/images/ir-rgb.png", "kicker": "一图看完第 3 课",
     "title": "三步走和接力赛", "fs": 46, "wide": True,
     "lines": ["上半张：第 1 步 → 第 2 步 → 第 3 步", "下半张：一次「欢迎」的五个瞬间", "小提示：预热十几秒，保持约 5 秒"],
     "cap": "图：三步做出迎宾小机器人 + 一次欢迎的接力赛（原文插图 ir-rgb.svg）"})

# 22 部署三行命令
scene("怎么跑：一步一条命令", "code", 1.0, [
    L("girl", "那怎么跑到板子上呀？"),
    L("boy", "还是老三步。插线，认门牌号。再敲一行命令。"),
    L("girl", "命令要写三个吗？"),
    L("boy", "一步一条命令。第 1 步送 step1。第 2 步送 step2。第 3 步送 ir_rgb。",
      say="一步一条命令。第一步送 step one。第二步送 step two。第三步送 ir r g b。")],
    {"file": "终端（Mac 叫终端，Windows 叫命令提示符）", "tag": "bash", "lines": [
        {"t": "conda activate alphapi"},
        {"t": ""},
        {"t": "# 第 1 步：先只玩红外眼睛"},
        {"t": "python code/host/deploy_c3.py code/board/ir_step1_c3.py"},
        {"t": ""},
        {"t": "# 第 2 步：加上彩灯"},
        {"t": "python code/host/deploy_c3.py code/board/ir_step2_c3.py"},
        {"t": ""},
        {"t": "# 第 3 步：合起来迎宾"},
        {"t": "python code/host/deploy_c3.py code/board/ir_rgb_c3.py", "hl": True}],
     "note": "三步分开跑：每跑一步，都能单独看到效果", "fs": 24, "w": 1480})

# 23 两道小挑战
scene("再试两道小挑战", "table", 1.0, [
    L("girl", "课后面还有两道小挑战？"),
    L("boy", "有。第一道，把 IR_PIN 改成 \"4\"。挥手时数字还会变吗？",
      say="有。第一道，把 ir pin 改成四。挥手时数字还会变吗？"),
    L("girl", "我猜不会。端口选错了嘛。"),
    L("boy", "对，读不到红外了。第二道，把 180 改成 400。",
      say="对，读不到红外了。第二道，把一百八十改成四百。"),
    L("girl", "灯会变慢还是变快？"),
    L("boy", "灯变慢了。声音不变。因为心跳全速跑，换灯只是看一眼时钟。")],
    {"title": "再试两道小挑战", "cols": ["改什么", "会怎样"], "rows": [
        {"cells": ['IR_PIN 改成 "4"', "端口选错，读不到红外"]},
        {"cells": [">= 180 改成 >= 400", "彩灯闪得更慢，声音不变"], "hl": True}],
     "note": "因为心跳全速跑，换灯只是顺手看一眼时钟", "widths": [1.35, 1.85]})

# 24 小结
scene("第 3 课 · 口袋里装进了什么", "card", 1.6, [
    L("boy", "第 3 课，板子又多了几样本事？"),
    L("girl", "会认端口。会读红外。会点十四颗彩灯。"),
    L("boy", "还会把三件事打包。心跳全速打，换灯看时钟。")],
    {"title": "第 3 课 · 口袋里装进了什么", "items": [
        "会认端口：P1 是 5 号脚，P2 是 4 号脚",
        "会读红外：0 没动静、1 有人动，要挥挥手",
        "会点彩灯：14 颗一圈彩虹，亮半秒灭半秒",
        "会打包：do_welcome 让屏幕、喇叭、彩灯一起出发",
        "心跳全速打，换灯看时钟：声音才顺"],
     "foot": "课后小任务：把 ShowRainbow() 换成只点亮 1 号灯试试"})

# 25 结尾
scene("下一课：给 Zero 刷上小智 AI", "outro", 1.5, [
    L("girl", "那下一课呢？"),
    L("boy", "下一课更厉害。给 Zero 换一本大书。刷上小智 AI。",
      say="下一课更厉害。给 zero 换一本大书。刷上小智 AI。")],
    {"lines": ["分三小步：红外 → 彩灯 → 合起来", "心跳全速打，换灯看时钟", "下一课：给 Zero 刷上小智 AI"],
     "tag": "迎"})

(open("content/alphapi4.json", "w", encoding="utf-8")
 .write(json.dumps(d, ensure_ascii=False, indent=2) + "\n"))
print("scenes", len(S), "lines", sum(len(x["lines"]) for x in S),
      "chars", sum(len(l["text"]) for x in S for l in x["lines"]))