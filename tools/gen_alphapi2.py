# 生成第二期剧本 content/alphapi2.json
import json

def L(w, t, say=None, **kw):
    d = {"who": w, "text": t}
    if say:
        d["say"] = say
    d.update(kw)
    return d

d = {"meta": {"id": "alphapi2",
  "title": "用代码跑通 AlphaPi：从写一行字到板子自己动",
  "subtitle": "同一块小板子，第二课",
  "fps": 30, "width": 1920, "height": 1080, "theme": "kids",
  "lead_in": 0.8, "tail": 3.0, "subtitles": True,
  "speakers": {"girl": "妹妹", "boy": "哥哥"},
  "bgm_gain": 0.085, "bgm_seed": 31},
 "voices": {"girl": {"engine": "index", "name": "girl_jie", "speed": 1.0, "duration_factor": 1.0},
            "boy": {"engine": "index", "name": "boy_hero", "speed": 1.0, "duration_factor": 1.0}},
 "scenes": []}

S = d["scenes"]

S.append({"template": "cover", "pad": 1.4, "lines": [
  L("girl", "上一期认识了这块板子，这一期讲什么？"),
  L("boy", "讲怎么让它听话：你写代码，送进去，它自己跑。"),
  L("girl", "我写的字，它真能看懂？")],
 "props": {"kicker": "vibe 知识 · 第二期 · 代码怎么跑起来",
  "title": "用代码跑通 AlphaPi", "sub": "写几行字，让它自己动起来",
  "seal": "码", "corner": "核桃 AlphaPi Zero · 第二课 · 上板说明书",
  "art": "assets/images/board-front.jpg", "size": 62}})

S.append({"template": "flow", "pad": 1.0, "lines": [
  L("boy", "上一期讲的是板子里有什么，这一期讲它怎么听话。"),
  L("girl", "听话？它又不会看我脸色。"),
  L("boy", "它会看代码。你写几行字、送进去，它就照着做。"),
  L("girl", "那要几步？"),
  L("boy", "四步：你写、工具送、板子存、开机自己跑。")],
 "props": {"head": "让它跑起来，一共四步", "dir": "lr", "nodes": [
  {"icon": "light", "t": "你写代码", "s": "在电脑上写\n几行 Python"},
  {"icon": "van", "t": "alp.py 送过去", "s": "慢慢发\n发完核对"},
  {"t": "存进板子", "s": "放进 4 MB\n的「书包」"},
  {"icon": "clock", "t": "开机自己跑", "s": "通电就\n从头执行"}],
  "links": ["", "", ""], "note": "和寄快递一样：写、寄、签收、拆开用"}})

S.append({"template": "compare", "pad": 1.1, "lines": [
  L("girl", "我听说单片机要用 C 语言？"),
  L("boy", "传统的要。写完还得在电脑上翻译成机器码，再烧进芯片。"),
  L("girl", "翻错了呢？"),
  L("boy", "一个分号写错，整段都不给过。这块板子装的是 MicroPython，存进去它自己读。",
    say="一个分号写错，整段都不给过。这块板子装的是麦克罗 Python，存进去它自己读。"),
  L("boy", "代价是慢一点、内存紧一点，我们这点活够用。")],
 "props": {
  "left": {"title": "用 C 的单片机", "items": ["要装编译器", "先在电脑上翻译成机器码", "一个分号写错就不过"]},
  "right": {"title": "这块板子：MicroPython", "items": ["板子自己读代码，不用编译", "存一个 .py 就能跑", "改一行，重跑一次"]}}})

S.append({"template": "table", "pad": 1.0, "lines": [
  L("girl", "代码存哪儿？"),
  L("boy", "4 兆闪存里划了一块当书包，断电也不丢。"),
  L("girl", "书包里都装什么？"),
  L("boy", "四样：你写的代码、核桃打包的工具箱、语音片段，还有一张通行证。")],
 "props": {"title": "板子里的书包：四样东西", "cols": ["文件", "例子", "是什么"], "rows": [
  {"cells": [".py", "boot.py / main.py / demo01.py", "你写的代码，能读能改"]},
  {"cells": [".mpy", "controlBoard.mpy", "打包好的工具箱，看不见里面"]},
  {"cells": [".dat", "hello.dat", "一段语音，其实就是 WAV"]},
  {"cells": ["testok", "38 字节", "通行证，删了开不了机"], "hl": True}],
  "note": "1 个字节大约等于 1 个字母；4 MB 能装几千页作文", "widths": [0.7, 1.6, 1.4]}})

S.append({"template": "flow", "pad": 1.0, "lines": [
  L("boy", "一通电，它按固定顺序读书。"),
  L("girl", "第一本是什么？"),
  L("boy", "boot.py，先查通行证；没有就报错，停在那儿不动。"),
  L("girl", "有呢？"),
  L("boy", "读 main.py。main.py 只干一件事——点名。")],
 "props": {"head": "开机的顺序：查证件 → 点名 → 干活", "dir": "lr", "nodes": [
  {"icon": "clock", "t": "上电", "s": "插 USB-C\n或按开关"},
  {"t": "boot.py", "s": "查 testok\n不在就停下"},
  {"t": "main.py", "s": "只干一件事\n点名"},
  {"t": "你的程序", "s": "被点到名\n开始干活"}],
  "links": ["", "", ""], "note": "想换开机先跑谁，只需要改 main.py 那一行"}})

S.append({"template": "code", "pad": 1.1, "lines": [
  L("girl", "那想换开机跑什么，改哪儿？"),
  L("boy", "就改 main.py 这两行。出厂版是喊核桃的原厂程序。"),
  L("girl", "换成我的呢？"),
  L("boy", "把第二行换成 import demo01，开机就跑你的。")],
 "props": {"file": "main.py（板子的开机第一句）", "tag": "Python",
  "lines": [{"t": "import ht_main", "k": "k"}, {"t": "ht_main.start()"},
            {"t": ""},
            {"t": "# 换成自己的程序：", "k": "c"},
            {"t": "import demo01", "hl": True}],
  "note": "一行 main.py，决定开机先跑谁", "fs": 40, "w": 1080}})

S.append({"template": "statement", "pad": 1.0, "lines": [
  L("girl", "那要是只想试一句呢？"),
  L("boy", "连上板子，会看到一个大于号提示符。"),
  L("girl", "那是干什么的？"),
  L("boy", "它在说：我在听，你说一句我算一句。不用改文件，也不用重启。")],
 "props": {"lines": ["你敲一句，", "它算一句"], "foot": "这叫 REPL，调代码时特别好用"}})

S.append({"template": "flow", "pad": 1.0, "lines": [
  L("girl", "alp.py 是个软件？"),
  L("boy", "是我们自己写的一个小工具，专门替你跟板子说话。"),
  L("girl", "为什么要它替我说？"),
  L("boy", "那根线比看起来麻烦：一次灌太多，板子会听漏，甚至死机。"),
  L("boy", "所以它慢慢发、发完核对，再把结果抄回来。")],
 "props": {"head": "alp.py：你和板子中间的翻译官", "dir": "lr", "nodes": [
  {"t": "先喊停", "s": "连发 3 个 Ctrl-C\n打断出厂程序"},
  {"t": "再说一段", "s": "Ctrl-E 进粘贴模式\n整段倒进去"},
  {"t": "最后抄回来", "s": "把回声读回来\n确认真的执行了"}],
  "links": ["", ""], "note": "那条内部通道只跑到 115200，灌太快就丢字节"}})

S.append({"template": "table", "pad": 1.0, "lines": [
  L("girl", "它凭什么慢慢发就靠谱？"),
  L("boy", "它定了两条规矩：一条防丢字节，一条防写空。"),
  L("girl", "写空？"),
  L("boy", "有一次显示上传成功，板子上那个文件是 0 字节——文件在，里面是空的。")],
 "props": {"title": "alp.py 的两条规矩", "cols": ["规矩", "怎么做的", "为什么"], "rows": [
  {"cells": ["每次只发 32 个字节", "发一块，停 12 毫秒", "像排队过小门，一个都不掉"]},
  {"cells": ["写完必须读回来核对", "比字节数 + 校验和", "就是那次 0 字节的坑，逼出来的"], "hl": True}],
  "note": "跨设备的写操作，没有校验的「成功」，就是没成功", "widths": [1.2, 1.1, 1.3]}})

S.append({"template": "table", "pad": 1.0, "lines": [
  L("girl", "那我平时用哪几条？"),
  L("boy", "五条够用了：看、跑、存、重启、直接聊。")],
 "props": {"title": "你能用的五条命令", "cols": ["命令", "意思"], "rows": [
  {"cells": ["alp.py ls", "看看板子的书包里有什么"]},
  {"cells": ["alp.py run 文件", "让板子跑一次这个程序"]},
  {"cells": ["alp.py put 文件", "把这个程序存进板子"], "hl": True},
  {"cells": ["alp.py reset", "让板子重新开机"]},
  {"cells": ["alp.py repl", "直接进交互，说一句算一句"]}],
  "note": "run 是电脑带着玩；put 是存进书包，拔了线也能跑", "widths": [1.1, 2.0]}})

S.append({"template": "compare", "pad": 1.0, "lines": [
  L("girl", "代码在板子里怎么执行，跟电脑一样吗？"),
  L("boy", "不一样。电脑程序跑完就结束，板子上的程序一圈一圈转。"),
  L("girl", "转多久？"),
  L("boy", "转到断电为止。这就叫主循环。")],
 "props": {
  "left": {"title": "电脑里的程序", "items": ["跑完就结束", "等你点它", "窗口一关就停"]},
  "right": {"title": "板子里的程序", "items": ["一圈一圈不停转", "通电就开始", "一直转到断电"]}}})

S.append({"template": "code", "pad": 1.0, "lines": [
  L("girl", "第一个例子是什么？"),
  L("boy", "01_hello：点阵滚出 HI、HELLO，再闪一圈彩虹。"),
  L("girl", "字是怎么滚的？"),
  L("boy", "showString 给一个生成器，next 一次滚一格，滚一格打一次心跳。")],
 "props": {"file": "demos/01_hello.py", "tag": "Python", "lines": [
  {"t": "# 01 打招呼：点阵滚字 + 幻彩灯"},
  {"t": ""},
  {"t": "def scroll(text):"},
  {"t": "    gen = controlBoard.showString(DataStruct(text))"},
  {"t": "    while True:"},
  {"t": "        try: next(gen)"},
  {"t": "        except StopIteration: return"},
  {"t": "        controlBoard.Update()   # 打一次心跳", "hl": True},
  {"t": ""},
  {"t": "words = ['HI', 'HELLO', '3-2', 'NICE']   # 改这里", "hl": True}],
  "note": "滚一格字、打一次心跳，屏幕和声音才跟得上", "fs": 33}})

S.append({"template": "compare", "pad": 1.0, "lines": [
  L("girl", "为什么要打心跳？"),
  L("boy", "屏幕和喇叭都归协处理器管，你得不停问一句：现在什么状态？"),
  L("girl", "不问呢？"),
  L("boy", "它就停在那儿，字滚一半不动了。问太密也不行，一秒两百次以上会失联。")],
 "props": {
  "left": {"title": "不打心跳", "items": ["屏幕停在半格", "语音播一半就卡", "队列一堵，连话都不回"]},
  "right": {"title": "每格打一次心跳", "items": ["字一格一格往前滚", "声音和画面同步", "一秒最多问两百次"]}}})

S.append({"template": "code", "pad": 1.0, "lines": [
  L("girl", "第二个例子呢？"),
  L("boy", "03_doorbell，门铃：手在板子前面一挥，它就响。"),
  L("girl", "它怎么知道有人来了？"),
  L("boy", "板子前面有个红外传感器，被挡住就返回 1。")],
 "props": {"file": "demos/03_doorbell.py", "tag": "Python", "lines": [
  {"t": "while time.ticks_diff(end, time.ticks_ms()) > 0:"},
  {"t": "    controlBoard.Update()"},
  {"t": "    if sensor.read_infrared_sensor(DataStruct('4')) == 1:", "hl": True},
  {"t": "        controlBoard.play('msg.dat')"},
  {"t": "        scroll('HELLO')"},
  {"t": "        scroll('WELCOME')"},
  {"t": "        tick(1500)   # 冷却，别连着响", "hl": True}],
  "note": "被挡住就返回 1：先播声音、再滚字，然后等一会儿", "fs": 33}})

S.append({"template": "flow", "pad": 1.0, "lines": [
  L("boy", "一次挥手，发生四件事。"),
  L("girl", "这么快？"),
  L("boy", "它一秒问一百多次，你手还没抬完，它已经问了好几遍。")],
 "props": {"head": "挥一次手，板子做了什么", "dir": "lr", "nodes": [
  {"t": "手一挥", "s": "挡住红外"},
  {"t": "读到 1", "s": "有人来了"},
  {"icon": "sound", "t": "响 + 滚字", "s": "播 msg.dat\n滚 HELLO"},
  {"icon": "clock", "t": "冷却 1.5 秒", "s": "别连着响\n第二遍"}],
  "links": ["", "", ""], "note": "判断只有一句话：等于 1 就做，不等于就继续等"}})

S.append({"template": "food", "pad": 1.0, "lines": [
  L("girl", "那我能自己改吗？"),
  L("boy", "能，就改三个地方：文字、语音、节奏。"),
  L("girl", "改坏了呢？"),
  L("boy", "再 put 一次盖回去就行，板子不会被写坏。")],
 "props": {"title": "你可以自己改的三处", "items": [
  {"e": "🔤", "n": "文字", "d": "words 里的词，换成你想说的话"},
  {"e": "🔊", "n": "语音", "d": "play('msg.dat') 换成别的 .dat"},
  {"e": "⏱", "n": "节奏", "d": "wait(400) 改大一点，就慢一点"}],
  "note": "改完存回板子，拔插一次 USB 就生效"}})

S.append({"template": "flow", "pad": 1.0, "lines": [
  L("girl", "怎么让它不接电脑也能玩？"),
  L("boy", "install_demo 干两件事：把程序存成 demo01.py，再把 main.py 改一行。"),
  L("girl", "然后呢？"),
  L("boy", "拔插一次 USB，就自己跑起来了。")],
 "props": {"head": "让它自己开机就跑", "dir": "lr", "nodes": [
  {"t": "存成 demo01.py", "s": "alp.py put\n把程序放进书包"},
  {"t": "改 main.py", "s": "写成\nimport demo01"},
  {"t": "拔插 USB", "s": "重新开机\n自己就跑"}],
  "links": ["", ""], "note": "装完拔插一次才生效，别在原地等"}})

S.append({"template": "card", "pad": 1.6, "lines": [
  L("boy", "这一期记住四句话。"),
  L("girl", "第一句？"),
  L("boy", "代码不用编译，存进书包它自己读。"),
  L("girl", "第二句？"),
  L("boy", "boot 查证件、main 点名；alp.py 慢慢送、发完核对；主循环一圈一圈，心跳不能停。")],
 "props": {"title": "AlphaPi · 第二期小结", "items": [
  "代码不用编译，板子自己读", "boot → main → demo，开机按顺序点名",
  "alp.py：慢慢发、发完核对", "主循环一圈一圈转，心跳不能停"],
  "foot": "课后小任务：把 words 换成自己的名字，让板子滚给你看"}})

S.append({"template": "outro", "pad": 1.5, "lines": [
  L("girl", "我想把名字滚到屏幕上。"),
  L("boy", "回家改 words 就行。下一期，我们把这些串起来，做一个自己的小玩具。")],
 "props": {"lines": ["代码不用编译，板子自己读", "alp.py 替你慢慢说", "下一期：把它变成你的玩具"], "tag": "码"}})

open("content/alphapi2.json", "w").write(json.dumps(d, ensure_ascii=False, indent=2))
print(len(S), "scenes", sum(len(s["lines"]) for s in S), "lines")
