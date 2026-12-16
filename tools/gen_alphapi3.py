# 生成第三期剧本 content/alphapi3.json
# 依据：alpha-pi-one-s-port-report/kids-science/zero-for-beginners.md
#       二、第 2 课：按一下按钮，让板子说话（含三/四/五/六/七节的原理与教训）
# 台词规矩见 README「台词怎么写：停顿、语气、音色」：一句最多一个逗号、短句、行→杭
import json

def L(w, t, say=None, **kw):
    d = {"who": w, "text": t}
    if say:
        d["say"] = say
    d.update(kw)
    return d

CODE = [
    {"t": "import time"},
    {"t": "import controlBoard as cb"},
    {"t": "from basic import DataStruct"},
    {"t": ""},
    {"t": "hello = DataStruct(\"HELLO\").StringValue()"},
    {"t": "KEY_FILE = {\"A\": \"A.dat\", \"B\": \"B.dat\", \"C\": \"C.dat\"}"},
    {"t": ""},
    {"t": "cb.led_show_string_async(hello)"},
    {"t": "prev = [cb.keys[k].value() for k in (\"A\", \"B\", \"C\")]"},
    {"t": ""},
    {"t": "while True:"},
    {"t": "    time.sleep_ms(100)"},
    {"t": "    cur = [cb.keys[k].value() for k in (\"A\", \"B\", \"C\")]"},
    {"t": "    for i, k in enumerate((\"A\", \"B\", \"C\")):"},
    {"t": "        if cur[i] == 1 and prev[i] == 0:"},
    {"t": "            cb.play(KEY_FILE[k])"},
    {"t": "    prev = cur"}]

d = {"meta": {"id": "alphapi3",
  "title": "按一下按钮，它就说话：AlphaPi Zero 第 2 课",
  "subtitle": "写清单 → 送进 main.py → 重启它跑",
  "fps": 30, "width": 1920, "height": 1080, "theme": "kids",
  "lead_in": 0.8, "tail": 3.0, "subtitles": True,
  "speakers": {"girl": "妹妹", "boy": "哥哥"},
  "bgm_gain": 0.085, "bgm_seed": 47},
 "voices": {"girl": {"engine": "index", "name": "girl_ertong_mengmengbaobei", "speed": 1.0, "duration_factor": 1.0},
            "boy": {"engine": "index", "name": "boy_hero", "speed": 1.0, "duration_factor": 1.0}},
 "scenes": []}

S = d["scenes"]

# 0 封面
S.append({"template": "cover", "pad": 1.4, "lines": [
  L("girl", "这块板子会说话吗？"),
  L("boy", "会。你按它一下，它就知道该说什么。"),
  L("girl", "它怎么知道是我按的呀？"),
  L("boy", "因为它一直盯着那三个按键。")],
 "props": {"kicker": "vibe 知识 · 第三期 · 第 2 课",
  "title": "按一下按钮，它就说话",
  "sub": "AlphaPi Zero · 让它听见你",
  "seal": "声", "corner": "核桃 AlphaPi Zero · 第 2 课 · 按键发声",
  "art": "assets/images/08-alphapi-zero.png", "size": 56}})

# 1 今天谁上场
S.append({"template": "figure", "pad": 1.0, "lines": [
  L("girl", "今天要让哪几个零件干活呀？"),
  L("boy", "灯照旧滚字。按键开始听人。喇叭第一次开口。"),
  L("girl", "三个一起上，忙得过来吗？"),
  L("boy", "忙得过来。它们各干各的，谁也不耽误谁。")],
 "props": {"img": "assets/images/board-map.png", "kicker": "板面上的小队伍",
  "title": "眼睛、手指和嘴巴", "fs": 52,
  "lines": ["眼睛：点阵，照滚 HELLO", "手指：A、B、C，听门铃", "嘴巴：小喇叭，这次真出声"],
  "cap": "图：AlphaPi Zero 的板面布局（本项目插图）"}})

# 2 今天的目标
S.append({"template": "statement", "pad": 1.1, "lines": [
  L("girl", "那今天要学会什么呀？"),
  L("boy", "按 A 说「诶」。按 B 说「比」。按 C 说两遍「西」。"),
  L("girl", "灯还会滚吗？"),
  L("boy", "照滚，一秒都不停。")],
 "props": {"lines": ["按一下，", "它就出声"], "foot": "A 诶　B 比　C 西——西，灯照滚不误"}})

# 3 多了两件事
S.append({"template": "statement", "pad": 1.1, "lines": [
  L("girl", "清单要改很多吗？"),
  L("boy", "骨架不动。只是多出来两件事。"),
  L("girl", "哪两件呀？"),
  L("boy", "一件是一遍遍看按钮。另一件是看见刚按下就放声音。")],
 "props": {"lines": ["还是三步，", "多了两件事"], "foot": "一遍遍看按钮 + 看见就放声音卡片"}})

# 4 十七行总览
S.append({"template": "code", "pad": 1.0, "lines": [
  L("boy", "清单从九杭变成十七杭。", say="清单从九杭变成十七杭。"),
  L("girl", "多了八杭呀？", say="多了八杭呀？"),
  L("boy", "多出来的都在管按钮。滚字那几杭一个字没动。",
    say="多出来的都在管按钮。滚字那几杭一个字没动。")],
 "props": {"file": "code/board/hello_keys_c3.py（课本里的简化版）", "tag": "Python",
  "lines": CODE, "note": "九行还是滚字，八行新的是管按钮", "fs": 27, "w": 1240}})

# 5 配对表
S.append({"template": "code", "pad": 1.0, "lines": [
  L("girl", "这三行是干嘛的呀？"),
  L("boy", "这张表叫配对表。A 键配 A 那张声音卡片。"),
  L("girl", "那下一杭呢？", say="那下一杭呢？"),
  L("boy", "它先把滚字的活派出去。派完就走，不站在那儿等。")],
 "props": {"file": "hello_keys_c3.py ① 卡片和滚字", "tag": "Python",
  "lines": [{"t": "hello = DataStruct(\"HELLO\").StringValue()"},
            {"t": "KEY_FILE = {\"A\": \"A.dat\", \"B\": \"B.dat\", \"C\": \"C.dat\"}", "hl": True},
            {"t": ""},
            {"t": "cb.led_show_string_async(hello)", "hl": True}],
  "note": "配对表：哪个键配哪张卡片；异步滚字：派出去就走", "fs": 34, "w": 1300}})

# 6 拍照片
S.append({"template": "code", "pad": 1.0, "lines": [
  L("girl", "后面这一杭好长呀。", say="后面这一杭好长呀。"),
  L("boy", "它先给三个按键拍一张照片。存起来，等会儿要比。"),
  L("girl", "拍照片干嘛呀？"),
  L("boy", "等会儿再拍一张。两下一比，就知道谁刚被按下。")],
 "props": {"file": "hello_keys_c3.py ② 拍照片、再拍照", "tag": "Python",
  "lines": [{"t": "prev = [cb.keys[k].value() for k in (\"A\", \"B\", \"C\")]", "hl": True},
            {"t": ""},
            {"t": "while True:"},
            {"t": "    time.sleep_ms(100)", "hl": True},
            {"t": "    cur = [cb.keys[k].value() for k in (\"A\", \"B\", \"C\")]", "hl": True}],
  "note": "prev 是刚才的照片，cur 是现在的照片，每 0.1 秒拍一张", "fs": 32, "w": 1300}})

# 7 上升沿
S.append({"template": "statement", "pad": 1.1, "lines": [
  L("girl", "两张照片比出什么了？"),
  L("boy", "只有从 0 变成 1 才算刚按下。这叫上升沿。"),
  L("girl", "那我按住不放呢？"),
  L("boy", "只响一下。它认的是刚那一下，不是你按了多久。")],
 "props": {"lines": ["从 0 变 1，", "才算刚按下"], "foot": "按住不放只响一次，跟门铃一样"}})

# 8 门铃与手指
S.append({"template": "figure", "pad": 1.0, "lines": [
  L("girl", "0 和 1 到底是什么意思呀？"),
  L("boy", "没按是 0。按下去是 1。跟家里的门铃一个道理。"),
  L("girl", "它怎么知道是哪个键按的？"),
  L("boy", "三根线各接大脑一根手指。A 走十号。B 走一号。C 走三号。")],
 "props": {"img": "assets/images/press-to-sound.png", "kicker": "从按钮到声音",
  "title": "门铃、手指和嘴巴", "fs": 50,
  "lines": ["没按读到 0，按下读到 1", "A 十号手指　B 一号　C 三号", "一秒问十次：有人按吗"],
  "cap": "图：按下 A 之后，信号怎么一路走到喇叭（本项目插图）"}})

# 9 声音卡片
S.append({"template": "figure", "pad": 1.0, "lines": [
  L("girl", "声音卡片是谁做的呀？"),
  L("boy", "请了一位播音老师，就是电脑上的发音服务。"),
  L("girl", "老师念完就好了吗？"),
  L("boy", "念完给一个大盒子。板子不认这个盒子，还得倒进小瓶子。")],
 "props": {"img": "assets/images/sound-recipe.png", "kicker": "声音卡片",
  "title": "把声音装进小瓶子", "fs": 50,
  "lines": ["老师念一声：A", "大盒子 WAV 倒进小瓶子 .dat", "22050 格、8 位、46 字节标签"],
  "cap": "图：把老师念的声音装进板子认识的小瓶子（本项目插图）"}})

# 10 三道工序
S.append({"template": "table", "pad": 1.0, "lines": [
  L("girl", "倒进小瓶子要改什么呀？"),
  L("boy", "三件事。每秒 22050 格。每一格只记八位数字。",
    say="三件事。每秒两万两千零五十格。每一格只记八位数字。"),
  L("girl", "还有呢？"),
  L("boy", "前面再贴一张 46 字节的小标签。", say="前面再贴一张四十六字节的小标签。"),
  L("girl", "那声音太小怎么办？"),
  L("boy", "把每个数字离中间的距离拉长 1.82 倍。声音就变响了。",
    say="把每个数字离中间的距离拉长一点八二倍。声音就变响了。")],
 "props": {"title": "声音卡片的三道工序", "cols": ["改什么", "改成什么样"], "rows": [
  {"cells": ["每秒多少格", "22050 格，单声道"]},
  {"cells": ["每格记几位", "8 位，安静时是数字 128"]},
  {"cells": ["前面贴什么", "46 字节的小标签，说明格式"], "hl": True},
  {"cells": ["声音太轻", "离 128 的距离拉长 1.82 倍"]}],
  "note": "C 卡片的「西」念两遍，中间空 0.15 秒", "widths": [1.0, 2.2]}})

# 11 部署
S.append({"template": "code", "pad": 1.0, "lines": [
  L("girl", "怎么把清单送进去呀？"),
  L("boy", "还是那三步。插线。认门牌号。敲命令。"),
  L("girl", "命令要改吗？"),
  L("boy", "只把文件名换成 hello_keys_c3.py。")],
 "props": {"file": "终端（Mac 叫终端，Windows 叫命令提示符）", "tag": "bash", "lines": [
  {"t": "ls /dev/cu.usbmodemAlphaPi*"},
  {"t": ""},
  {"t": "conda activate alphapi"},
  {"t": "python code/host/deploy_c3.py code/board/hello_keys_c3.py", "hl": True}],
  "note": "和第 1 课一模一样，只换了文件名", "fs": 30}})

# 12 那个教训
S.append({"template": "statement", "pad": 1.1, "lines": [
  L("girl", "做这个有没有踩过坑呀？"),
  L("boy", "踩过。一开始它每做完一件事，就去问小助手按钮怎样。"),
  L("girl", "问多了会怎么样？"),
  L("boy", "小助手累到不吭声。整块板子像睡着了一样。"),
  L("girl", "那后来怎么办的？"),
  L("boy", "改成大脑自己去摸门铃的电线。三根线本来就直连它身上。")],
 "props": {"lines": ["问人不如", "自己去摸线"], "foot": "小助手只管滚灯和发声，按键归大脑自己读"}})

# 13 五步串起来
S.append({"template": "flow", "pad": 1.0, "lines": [
  L("girl", "那我按下去以后，到底按什么顺序发生呀？"),
  L("boy", "上电先读清单。然后每 0.1 秒看一眼按钮。"),
  L("girl", "我按 A 的那一下呢？"),
  L("boy", "它发现从 0 变 1。就把 A 那张卡片递给小助手。"),
  L("girl", "然后喇叭就出声了？"),
  L("boy", "出声了。说一声「诶」。这时候灯还在滚。")],
 "props": {"head": "按一下按钮，事情这样发生", "dir": "lr", "nodes": [
  {"t": "上电读清单", "s": "先让 HELLO\n滚起来"},
  {"t": "每 0.1 秒看键", "s": "有人按吗\n有人按吗"},
  {"t": "发现刚按下", "s": "从 0 变 1\n才算数"},
  {"t": "递卡片给喇叭", "s": "A.dat 放出来\n听见「诶」"}],
  "links": ["", "", ""], "note": "全程灯都在滚，发声不用等滚完"}})

# 14 流程图
S.append({"template": "figure", "pad": 1.0, "lines": [
  L("girl", "这张图好多框呀。"),
  L("boy", "只看左边那一条就行。先上电。再读清单。然后进循环。"),
  L("girl", "它怎么一心二用的？"),
  L("boy", "大脑只做判断。滚灯和发声都交给小助手下手。")],
 "props": {"img": "assets/images/program-flowchart.png", "kicker": "程序怎么跑",
  "title": "一张图看完", "fs": 46,
  "lines": ["上电 → 读清单 → 进循环", "判断放在大脑，动手交给小助手", "每轮结束都回到开头"],
  "cap": "图：程序在 AlphaPi Zero 里的运行流程图（本项目插图）"}})

# 15 三件事
S.append({"template": "statement", "pad": 1.1, "lines": [
  L("girl", "所以它同时在做几件事呀？"),
  L("boy", "三件。眼睛在写字。手指在听门铃。嘴巴在说话。"),
  L("girl", "一件都没耽误？"),
  L("boy", "一件都没耽误。")],
 "props": {"lines": ["眼睛写字，", "手指听铃，嘴说话"], "foot": "三件事同时发生，谁也不等谁"}})

# 16 小结
S.append({"template": "card", "pad": 1.6, "lines": [
  L("boy", "今天这块板子多了三样本事。"),
  L("girl", "哪三样呀？"),
  L("boy", "会听按键。会认上升沿。会从小瓶子里取声音。")],
 "props": {"title": "第 2 课 · 口袋里装进了什么", "items": [
  "上升沿：从 0 变 1 才算刚按下",
  "声音卡片：22050 格、8 位、46 字节标签",
  "0.1 秒查一次，一秒问十遍",
  "问人不如自己摸线，别把小助手累趴"],
  "foot": "课后小任务：把 C 卡片换成你自己的名字"}})

# 17 结尾
S.append({"template": "outro", "pad": 1.5, "lines": [
  L("girl", "那下一课呢？"),
  L("boy", "下一课给它装上小智 AI。它就不只会念字母了。")],
 "props": {"lines": ["写清单 → 送进 main.py → 重启", "骨架不变，只换清单", "下一课：装上小智 AI"],
  "tag": "声"}})

(open("content/alphapi3.json", "w", encoding="utf-8")
 .write(json.dumps(d, ensure_ascii=False, indent=2) + "\n"))
print("scenes", len(S), "lines", sum(len(x["lines"]) for x in S),
      "chars", sum(len(l["text"]) for x in S for l in x["lines"]))
