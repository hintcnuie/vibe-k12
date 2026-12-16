# 生成第二期剧本 content/alphapi2.json
# 依据：alpha-pi-one-s-port-report/kids-science/01-如何在AlphaPi-Zero上显示Hello.md
# 第 1 课：让 25 颗小灯滚出 HELLO（写清单 → 送进 main.py → 重启它跑）
import json

def L(w, t, say=None, **kw):
    d = {"who": w, "text": t}
    if say:
        d["say"] = say
    d.update(kw)
    return d

d = {"meta": {"id": "alphapi2",
  "title": "让 25 颗小灯说出 HELLO：AlphaPi Zero 第 1 课",
  "subtitle": "写清单 → 送进 main.py → 重启它跑",
  "fps": 30, "width": 1920, "height": 1080, "theme": "kids",
  "lead_in": 0.8, "tail": 3.0, "subtitles": True,
  "speakers": {"girl": "妹妹", "boy": "哥哥"},
  "bgm_gain": 0.085, "bgm_seed": 41},
 "voices": {"girl": {"engine": "index", "name": "girl_ertong_mengmengbaobei", "speed": 1.0, "duration_factor": 1.0},
            "boy": {"engine": "index", "name": "boy_hero", "speed": 1.0, "duration_factor": 1.0}},
 "scenes": []}

S = d["scenes"]

# 0 封面
S.append({"template": "cover", "pad": 1.4, "lines": [
  L("girl", "这块板子上面怎么有这么多灯呀？"),
  L("boy", "那是能点亮的小灯，横着五个竖着五个，一共二十五颗。"),
  L("girl", "那它能不能也出点声音呀？"),
  L("boy", "今天先只做这一件事。")],
 "props": {"kicker": "vibe 知识 · 第二期 · 第 1 课",
  "title": "让 25 颗小灯说出 HELLO",
  "sub": "AlphaPi Zero · 把清单送进去",
  "seal": "灯", "corner": "核桃 AlphaPi Zero · 第 1 课 · 显示 HELLO",
  "art": "assets/images/08-alphapi-zero.png", "size": 60}})

# 1 板子上的小队伍
S.append({"template": "figure", "pad": 1.0, "lines": [
  L("girl", "它身上都有什么呀？"),
  L("boy", "脸上是二十五颗小灯。底下三个按键，叫 A、B、C。角落里还有个小喇叭。中间那颗芯片就是它的大脑。"),
  L("girl", "那今天轮到谁上场？"),
  L("boy", "今天只有灯上班。按键和喇叭先歇着。")],
 "props": {"img": "assets/images/board-map.png", "kicker": "板面上的小队伍",
  "title": "灯、键、喇叭和大脑", "fs": 52,
  "lines": ["点阵：5 行 5 列，二十五颗灯", "按键：A、B、C，今天先不按", "喇叭：它的嘴巴，今天不出声"],
  "cap": "图：AlphaPi Zero 的板面布局（本项目插图）"}})

# 2 一个字 = 一张格子图
S.append({"template": "statement", "pad": 1.1, "lines": [
  L("girl", "这么多灯怎么拼出一个字母呀？"),
  L("boy", "拿一张横着五格竖着五格的方格纸，画个 H 试试：左边一竖，右边一竖，中间横一道。"),
  L("girl", "板子也这么画呀？"),
  L("boy", "它心里存着一张格子图。图上哪个格子该亮，就点亮哪颗灯。")],
 "props": {"lines": ["一个字，", "就是一张格子图"], "foot": "5 行 × 5 列：亮哪格，就点哪颗"}})

# 3 滚动的字像小火车
S.append({"template": "figure", "pad": 1.0, "lines": [
  L("girl", "那五个字母能一次全放下吗？"),
  L("boy", "摆不下。二十五颗灯一次只够一个字母，所以它得排队走过去。"),
  L("girl", "像什么呀？"),
  L("boy", "像一列小火车。先亮 H，然后 E 从右边补进来，一个接一个往左走。"),
  L("girl", "原来我看到的字是跑出来的呀。"),
  L("boy", "其实每一瞬间它只亮着一个字母。")],
 "props": {"img": "assets/images/hello-loop.png", "kicker": "滚动的字",
  "title": "像一列小火车", "fs": 52,
  "lines": ["H 先亮，E 从右边进来", "一个接一个，往左走出去", "每一瞬间，只亮着一个字母"],
  "cap": "图：大脑把滚动这件事交给小助手，每三点五秒再喊一次"}})

# 4 九行清单总览
S.append({"template": "code", "pad": 1.0, "lines": [
  L("boy", "清单就九行，写的是 MicroPython。",
    say="清单就九杭，写的是麦克罗 Python。"),
  L("girl", "九行就够了呀？",
    say="九杭就够了呀？"),
  L("boy", "够用。先看整体，等会儿一行一行拆。",
    say="够用。先看整体，等会儿一杭一杭拆。")],
 "props": {"file": "code/board/hello_only_c3.py", "tag": "Python", "lines": [
  {"t": "import time"},
  {"t": "import controlBoard as cb"},
  {"t": "from basic import DataStruct"},
  {"t": ""},
  {"t": "hello = DataStruct(\"HELLO\").StringValue()"},
  {"t": ""},
  {"t": "while True:"},
  {"t": "    cb.led_show_string_async(hello)"},
  {"t": "    time.sleep_ms(3500)"}],
  "note": "九行，一行一件事；记住这个骨架，后面都用它", "fs": 34}})

# 5 借工具
S.append({"template": "code", "pad": 1.0, "lines": [
  L("girl", "第一行借的是什么？",
    say="第一杭借的是什么？"),
  L("boy", "import time 就是借个计时器，等会儿要算等了多久。"),
  L("girl", "那第二行呢？",
    say="那第二杭呢？"),
  L("boy", "import controlBoard as cb 是借板子的控制工具箱。cb 是小名，写起来省事。"),
  L("girl", "干嘛要起小名呀？"),
  L("boy", "名字短写起来省事，就跟喊同学小名一样。")],
 "props": {"file": "hello_only_c3.py ① 借工具", "tag": "Python", "lines": [
  {"t": "import time", "hl": True},
  {"t": "import controlBoard as cb", "hl": True}],
  "note": "import 就是借工具；as cb 是给工具箱起个小名", "fs": 44, "w": 1120}})

# 6 打包机
S.append({"template": "code", "pad": 1.0, "lines": [
  L("girl", "板子不认识字母吗？"),
  L("boy", "板子只认一串信号。所以得先把 HELLO 塞进打包机。"),
  L("girl", "那个打包机叫什么呀？"),
  L("boy", "DataStruct。打完包再取出来，给它起个名字叫 hello。",
    say="Data Struct。打完包再取出来，给它起个名字叫 hello。"),
  L("girl", "中间那个点是干嘛的？"),
  L("boy", "就是「然后」的意思：先打包，再取出来。")],
 "props": {"file": "hello_only_c3.py ② 打包", "tag": "Python", "lines": [
  {"t": "from basic import DataStruct", "k": "k"},
  {"t": ""},
  {"t": "hello = DataStruct(\"HELLO\").StringValue()", "hl": True}],
  "note": "先打包，再取出来，最后给包裹起个名字：hello", "fs": 42, "w": 1220}})

# 7 循环 + 喊一声 + 等一会儿
S.append({"template": "code", "pad": 1.0, "lines": [
  L("girl", "while True 是啥意思呀？"),
  L("boy", "只要条件还成立就一直重复下面的事。所以它永远停不下来。"),
  L("girl", "那下面一句呢？"),
  L("boy", "cb 是工具箱，led_show_string 是让小灯显示一串字。括号里放刚才那个包裹。",
    say="cb 是工具箱，led show string 是让小灯显示一串字。括号里放刚才那个包裹。"),
  L("girl", "后面那个 async 是干嘛的？"),
  L("boy", "念「诶辛克」。意思是喊一声就转身走，不站在那儿等。")],
 "props": {"file": "hello_only_c3.py ③ 循环、喊一声、等一会儿", "tag": "Python", "lines": [
  {"t": "while True:", "k": "k", "hl": True},
  {"t": "    cb.led_show_string_async(hello)", "hl": True},
  {"t": "    time.sleep_ms(3500)"}],
  "note": "while True = 只要天没塌，就一直重复下面的事", "fs": 40, "w": 1220}})

# 8 节奏
S.append({"template": "statement", "pad": 1.1, "lines": [
  L("girl", "后来呢？"),
  L("boy", "然后它睡三点五秒，醒了再喊一次。"),
  L("girl", "它就一直这样转下去呀？"),
  L("boy", "一圈接一圈，中间不断档。")],
 "props": {"lines": ["喊一圈，", "等三点五秒"], "foot": "上一圈快结束，正好把下一圈喊起来"}})

# 9 同步与异步
S.append({"template": "compare", "pad": 1.0, "lines": [
  L("girl", "要是不用 async 呢？"),
  L("boy", "那就得站那儿盯着它滚完，三秒半啥也干不了。"),
  L("girl", "它去睡觉了，不也是没干活吗？"),
  L("boy", "这一课确实没干别的。但记住一句话，能让别人干的活就派出去。")],
 "props": {
  "left": {"title": "同步：站着等", "items": ["喊完就盯着看", "三秒半啥也不干", "清单长了照顾不过来"]},
  "right": {"title": "异步：喊完就走", "items": ["喊一声就转身", "腾出手去睡觉", "以后能同时管几件事"]}}})

# 10 为什么是 3.5 秒
S.append({"template": "table", "pad": 1.0, "lines": [
  L("girl", "三点五秒是谁定的呀？"),
  L("boy", "没人规定，是试出来的。太短会打架，太长会空着。"),
  L("girl", "原来刚刚好呀。"),
  L("boy", "上一圈快结束时，正好把下一圈喊起来。")],
 "props": {"title": "为什么是三点五秒", "cols": ["等多久", "会发生什么"], "rows": [
  {"cells": ["半秒", "一圈还没滚完又喊，字会卡住、跳一下"]},
  {"cells": ["三点五秒", "上一圈快结束，正好接上，中间不断档"], "hl": True},
  {"cells": ["十秒", "滚完半天没人理，看着像卡住"]}],
  "note": "这个数是试出来的，课本上没有规定", "widths": [0.8, 2.2]}})

# 11 三步送进去
S.append({"template": "flow", "pad": 1.0, "lines": [
  L("girl", "代码在电脑里，怎么才能进去呀？"),
  L("boy", "三步：插线、找门牌号、敲一条命令。"),
  L("girl", "干嘛还要找门牌号呀？"),
  L("boy", "电脑上可能还插着鼠标、U 盘、别的板子，得靠门牌号认出谁是谁。")],
 "props": {"head": "把清单送进板子，三步", "dir": "lr", "nodes": [
  {"t": "插 USB 线", "s": "敲敲门\n让板子醒过来"},
  {"t": "查门牌号", "s": "ls /dev/cu.*\n认准 AlphaPi2"},
  {"t": "一条命令", "s": "deploy_c3.py\n把清单送进去"}],
  "links": ["", ""], "note": "插线是敲门，门牌号认人，命令才把清单送到"}})

# 12 终端两条命令
S.append({"template": "code", "pad": 1.0, "lines": [
  L("girl", "这两条命令好长呀。"),
  L("boy", "前一条只是看门牌号。第二条才干活，把清单送进去。"),
  L("girl", "最前面那个 conda 是干嘛的？"),
  L("boy", "那是进项目的小房间。大人装好的，照着敲就行。")],
 "props": {"file": "终端（Mac 叫终端，Windows 叫命令提示符）", "tag": "bash", "lines": [
  {"t": "ls /dev/cu.usbmodemAlphaPi*", "hl": True},
  {"t": ""},
  {"t": "conda activate alphapi"},
  {"t": "python code/host/deploy_c3.py code/board/hello_only_c3.py", "hl": True}],
  "note": "看到 /dev/cu.usbmodemAlphaPi2，就说明找对了 Zero", "fs": 32}})

# 13 板子的回话
S.append({"template": "code", "pad": 1.0, "lines": [
  L("girl", "这些字我都看不懂呀。"),
  L("boy", "只看中间那行就行，写进去了三百零七个字。",
    say="只看中间那杭就行，写进去了三百零七个字。"),
  L("girl", "为什么是三百零七呀？"),
  L("boy", "它把整个文件都抄进去了，一个字都没漏。")],
 "props": {"file": "屏幕上会跳出三行", "tag": "text", "lines": [
  {"t": "deploy hello_only_c3.py -> main.py 307 chars"},
  {"t": "write: b'WROTE 307'", "hl": True},
  {"t": "reset: b''"}],
  "note": "只认一件事：WROTE 307 —— 写进去了，三百零七个字符", "fs": 36}})

# 14 命令背后的四步
S.append({"template": "flow", "pad": 1.0, "lines": [
  L("girl", "它到底替你干了什么呀？"),
  L("boy", "先连拍三下 Ctrl-C 让板子安静。再开一条紧急通道，把内容整个写进 main.py。最后重启。",
    say="先连拍三下 Ctrl C 让板子安静。再开一条紧急通道，把内容整个写进 main 点 P Y。最后重启。"),
  L("girl", "为什么非要写进 main.py 呀？",
    say="为什么非要写进 main 点 P Y 呀？"),
  L("boy", "板子每次上电，第一件事就是读 main.py。写进去它就忘不掉。",
    say="板子每次上电，第一件事就是读 main 点 P Y。写进去它就忘不掉。")],
 "props": {"head": "那条命令替你做了四件事", "dir": "lr", "nodes": [
  {"t": "连拍三下停", "s": "Ctrl-C\n让它安静听你说"},
  {"t": "开紧急通道", "s": "绕过原程序\n直接对话"},
  {"t": "写进 main.py", "s": "整个文件\n抄进板子"},
  {"t": "重启", "s": "读 main.py\n照着清单做"}],
  "links": ["", "", ""], "note": "写进 main.py，它就忘不掉：每次上电第一件事就是读它"}})

# 15 跑起来看到什么
S.append({"template": "statement", "pad": 1.1, "lines": [
  L("girl", "跑起来以后看到什么呀？"),
  L("boy", "H 从右边进来，一个字母一个字母往左走。走完 HELLO 空一小下，又来一遍。"),
  L("girl", "它为什么一直滚不停呀？"),
  L("boy", "因为我们写了 while True，让它一圈一圈转。")],
 "props": {"lines": ["H 从右边进来，", "走完 HELLO 再来一遍"], "foot": "停不下来，因为写了 while True"}})

# 16 改一个字
S.append({"template": "table", "pad": 1.0, "lines": [
  L("girl", "那我能改成自己的名字吗？"),
  L("boy", "能，用大写字母或者数字就行。改完保存，再敲一遍一模一样的命令。"),
  L("girl", "为什么还要再送一次呀？"),
  L("boy", "板子身上那份旧的还躺着。不重新送，它不会自己变。")],
 "props": {"title": "改一个字，再送一遍", "cols": ["把 HELLO 改成", "会怎样"], "rows": [
  {"cells": ["HI", "滚出 HI，两秒钟就一圈"]},
  {"cells": ["AMY / TOM", "换成自己的英文名也行"]},
  {"cells": ["2027", "数字也能显示"]},
  {"cells": ["汉字、小写字母", "二十五格塞不下，别用"], "hl": True}],
  "note": "改完一定要保存，再敲一遍一模一样的命令", "widths": [1.0, 2.0]}})

# 17 三条排查
S.append({"template": "table", "pad": 1.0, "lines": [
  L("girl", "第一次要是没成功怎么办呀？"),
  L("boy", "先查三条：线、文件夹、拔插一次。"),
  L("girl", "那再不行呢？"),
  L("boy", "就交给大人，别自己硬试。")],
 "props": {"title": "第一次没成功，先看这三条", "cols": ["现象", "大概是什么", "怎么办"], "rows": [
  {"cells": ["ls 没反应", "线没插紧", "拔下来重插"]},
  {"cells": ["灯不动", "不在项目文件夹", "先 cd 再敲"]},
  {"cells": ["板子像睡死", "它卡住了", "拔 USB 等几秒"]}],
  "note": "这三条能解决九成问题，剩下一成找大人", "widths": [1.5, 1.7, 1.6]}})

# 18 小结
S.append({"template": "card", "pad": 1.6, "lines": [
  L("boy", "今天只干了一件事：让灯滚出 HELLO。"),
  L("girl", "可是我感觉学了不少东西呀。"),
  L("boy", "四样东西。一个三步口诀，三个词，一个「数字是试出来的」直觉，还有不怕出错的心态。")],
 "props": {"title": "第 1 课 · 口袋里装进了什么", "items": [
  "三步口诀：写清单 → 送进 main.py → 重启它跑",
  "三个词：点阵、异步、main.py",
  "数字是试出来的：三点五秒刚刚好",
  "没跑通先查三条，别怕出错"],
  "foot": "课后小任务：把 HELLO 改成自己的名字，再送一遍"}})

# 19 结尾
S.append({"template": "outro", "pad": 1.5, "lines": [
  L("girl", "那下一课学什么呀？"),
  L("boy", "下一课让它听见你按按钮。骨架还是这三步，只是清单变长了。")],
 "props": {"lines": ["写清单 → 送进 main.py → 重启", "骨架不变，后面只管往上加", "下一课：听你按按钮"], "tag": "灯"}})

open("content/alphapi2.json", "w").write(json.dumps(d, ensure_ascii=False, indent=2))
print(len(S), "scenes", sum(len(s["lines"]) for s in S), "lines")
