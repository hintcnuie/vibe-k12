# 生成四年级 Python 第 9–10 课合集的剧本 content/py910.json
# 依据：python-grade4-cpp-plan 的 lessons/第09课-列表综合与random.md、
#       lessons/第10课-自定义函数.md（本地只读目录，不重复 clone）
# 台词规矩见 README「台词怎么写」：一句最多一个逗号、短句、英文与符号走 say
import json

def L(w, t, say=None, **kw):
    d = {"who": w, "text": t}
    if say:
        d["say"] = say
    d.update(kw)
    return d

DICE = [
    {"t": "import random   # 工具箱：写一次就够", "hl": True},
    {"t": ""},
    {"t": "print(random.randint(1, 6))    # 1 到 6 都能掷到", "hl": True},
    {"t": "print(random.randint(1, 100))  # 1 到 100 随便挑"},
    {"t": ""},
    {"t": "# range(1, 6) 不含 6　randint(1, 6) 两头都包", "k": "c"}]

PICK = [
    {"t": "names = [\"小明\", \"小红\", \"小刚\", \"小丽\"]"},
    {"t": ""},
    {"t": "print(random.choice(names))      # 抓阄：只抽一个", "hl": True},
    {"t": "random.shuffle(names)            # 洗牌：原地打乱", "hl": True},
    {"t": "print(names)                     # 顺序全变了"},
    {"t": "print(random.sample(names, 2))   # 抽两个：不重复", "hl": True}]

BATTLE = [
    {"t": "me = random.randint(1, 6)"},
    {"t": "computer = random.randint(1, 6)"},
    {"t": "print(\"你掷出\", me, \"电脑掷出\", computer)"},
    {"t": "if me > computer:"},
    {"t": "    print(\"你赢了！\")", "hl": True},
    {"t": "elif me < computer:"},
    {"t": "    print(\"你输了！\")", "hl": True},
    {"t": "else:"},
    {"t": "    print(\"平局！\")"}]

LOTTERY = [
    {"t": "names = [\"小明\", \"小红\", \"小刚\", \"小丽\", \"小强\"]"},
    {"t": "if len(names) < 3:", "hl": True},
    {"t": "    print(\"人数不够，无法抽三人奖\")"},
    {"t": "else:"},
    {"t": "    winners = random.sample(names, 3)", "hl": True},
    {"t": "    for i in range(3):"},
    {"t": "        print(\"第\", i + 1, \"名：\", winners[i])"}]

GREET = [
    {"t": "def greet(name):          # 定义：写配方"},
    {"t": "    print(\"你好，\" + name)   # 缩进四格"},
    {"t": ""},
    {"t": "greet(\"小明\")             # 调用：按一下", "hl": True},
    {"t": "greet(\"小红\")             # 再按一下"},
    {"t": "# 只定义不调用　程序什么都不会做", "k": "c"}]

ADD = [
    {"t": "def add(a, b):"},
    {"t": "    return a + b          # 把结果交出去", "hl": True},
    {"t": ""},
    {"t": "result = add(3, 5)       # 用变量接住"},
    {"t": "print(result)            # 8"},
    {"t": "print(add(10, 20) * 2)   # 60　还能接着算", "hl": True}]

BOX = [
    {"t": "def add_print(a, b):"},
    {"t": "    print(a + b)        # 喇叭：喊一声 8"},
    {"t": ""},
    {"t": "def add_return(a, b):"},
    {"t": "    return a + b        # 快递盒：递出 8"},
    {"t": ""},
    {"t": "x = add_print(3, 5)    # 屏幕有 8　x 是 None", "hl": True},
    {"t": "y = add_return(3, 5)   # 屏幕没字　y 是 8", "hl": True},
    {"t": "print(x, y)            # None 8"}]

LOCAL = [
    {"t": "def add(a, b):"},
    {"t": "    result = a + b     # 局部变量：在函数里出生"},
    {"t": "    return result"},
    {"t": ""},
    {"t": "print(add(3, 5))       # 8"},
    {"t": "print(result)          # NameError：门外不认识", "hl": True}]

DEFAULT = [
    {"t": "def greet(name=\"同学\"):     # 默认参数：放后面", "hl": True},
    {"t": "    print(\"你好，\" + name)"},
    {"t": ""},
    {"t": "greet()                      # 你好，同学"},
    {"t": "greet(\"小明\")                 # 你好，小明"},
    {"t": "greet(name=\"小红\")            # 关键字参数：指名道姓", "hl": True}]

SMALL = [
    {"t": "def triangle_area(base, height):"},
    {"t": "    return base * height / 2"},
    {"t": ""},
    {"t": "def is_even(n):"},
    {"t": "    return n % 2 == 0", "hl": True},
    {"t": ""},
    {"t": "print(triangle_area(6, 4))   # 12.0"},
    {"t": "print(is_even(7))            # False"}]

CALC = [
    {"t": "def calc(a, b, op):"},
    {"t": "    if op == \"+\":"},
    {"t": "        return a + b", "hl": True},
    {"t": "    if op == \"/\" and b == 0:"},
    {"t": "        return \"除数不能是 0\"", "hl": True},
    {"t": "    if op == \"/\":"},
    {"t": "        return a / b"},
    {"t": "    return \"不支持这个运算符\""}]

FLOW = {"head": "函数三件事", "nodes": [
    {"t": "def 写配方", "s": "def add(a, b):\nreturn a + b"},
    {"t": "调用投币", "s": "add(3, 5)\n3 和 5 投进去"},
    {"t": "return 出货", "s": "结果 8\n想接就用变量接"}],
    "links": ["写好放着", "按一下"], "note": "写一次　叫千次"}

d = {"meta": {"id": "py910",
  "title": "会摇骰子的售货机：四年级 Python 第 9–10 课",
  "subtitle": "random → def → return",
  "fps": 30, "width": 1920, "height": 1080, "theme": "kids",
  "lead_in": 0.8, "tail": 3.0, "subtitles": True,
  "speakers": {"girl": "妹妹", "boy": "哥哥"},
  "bgm_gain": 0.085, "bgm_seed": 55},
 "voices": {"girl": {"engine": "index", "name": "girl_ertong_mengmengbaobei", "speed": 1.0, "duration_factor": 1.0},
            "boy": {"engine": "index", "name": "boy_hero", "speed": 1.0, "duration_factor": 1.0}},
 "scenes": []}

S = d["scenes"]

# 0 封面
S.append({"template": "cover", "pad": 1.4, "lines": [
  L("girl", "今天我们要请谁来帮忙？"),
  L("boy", "请一个爱碰运气的。它叫 random。"),
  L("girl", "它会干什么呀？"),
  L("boy", "会掷骰子。还会帮我们造一台机器。")],
 "props": {"kicker": "vibe 知识 · Python 星球 · 第 9–10 课",
  "title": "会摇骰子的售货机",
  "sub": "从 C++ 转学 Python · 四年级<br>random → def → return",
  "seal": "摇", "corner": "VIBE · K12 · PYTHON 第 9–10 课",
  "art": "assets/images/py-art.png", "size": 54}})

# 1 钩子：程序不会碰运气
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "电脑每次都只说一样的话吗？"),
  L("boy", "给它十。它就永远答十。"),
  L("girl", "它自己不会碰运气呀？"),
  L("boy", "不会。所以我们要请帮手。")],
 "props": {"lines": ["程序不会自己碰运气", "要请一位随机大师"],
  "foot": "random 一进门　同一个程序每次都不一样"}})

# 2 C++ 随机 vs Python random
S.append({"template": "compare", "pad": 1.0, "lines": [
  L("girl", "C++ 里怎么弄随机数呀？"),
  L("boy", "先撒种子。再取余数。最后加一。"),
  L("girl", "听起来好麻烦。"),
  L("boy", "Python 只要一行。import random。")],
 "props": {"left": {"title": "C++ · 自己摇", "items": [
   "先撒一把种子", "再算余数加一", "步步自己动手"]},
  "right": {"title": "Python · 摇骰子", "items": [
   "import 请进门", "randint 摇一下", "点一下出一个"]}}})

# 3 掷骰子 randint
S.append({"template": "code", "pad": 1.2, "lines": [
  L("girl", "掷骰子怎么写呀？"),
  L("boy", "import random。写在最上面。"),
  L("girl", "我想掷出 1 到 6。"),
  L("boy", "randint 一到六。两头都能拿到。")],
 "props": {"file": "dice.py", "tag": "Python",
  "lines": DICE, "note": "randint 两头都包　和 range 正好相反", "fs": 22, "w": 1320}})

# 4 choice / shuffle / sample
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "还能抓阄和洗牌吗？"),
  L("boy", "能。choice 是抓阄。只抽一个名字。"),
  L("girl", "我想一次抽两个呢？"),
  L("boy", "shuffle 洗牌。或者用 sample 抽两个。")],
 "props": {"file": "pick.py", "tag": "Python",
  "lines": PICK, "note": "choice 抽一个　shuffle 原地洗　sample 不重复抽", "fs": 23, "w": 1320}})

# 5 shuffle 的坑
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "shuffle 洗完牌会还给我吗？"),
  L("boy", "不还。它把原来的牌堆原地打乱。"),
  L("girl", "那能写 names 等于 shuffle 吗？"),
  L("boy", "别写。你会得到一个 None。")],
 "props": {"lines": ["shuffle 原地洗牌", "返回值是 None"],
  "foot": "names = random.shuffle(names) → 变成 None"}})

# 6 骰子大战
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "来玩骰子大战吧。"),
  L("boy", "好。你摇一个。电脑也摇一个。"),
  L("girl", "谁大谁赢吗？"),
  L("boy", "对。一样大就是平局。")],
 "props": {"file": "dice_battle.py", "tag": "Python",
  "lines": BATTLE, "note": "你摇一个　电脑摇一个　比大小分胜负", "fs": 23, "w": 1180}})

# 7 班级抽奖机
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "再来做一个班级抽奖机吧。"),
  L("boy", "好。先把同学们的名字装进列表。"),
  L("girl", "人不够三个怎么办呀？"),
  L("boy", "先用 len 数一数。不够就提醒大家。")],
 "props": {"file": "lottery.py", "tag": "Python",
  "lines": LOTTERY, "note": "先 len 数人数　再 sample 抽三个不重复的", "fs": 23, "w": 1310}})

# 8 给下一课的伏笔：电脑出拳
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "我想试试电脑有多会碰运气。"),
  L("boy", "用 choice。从石头剪刀布里抽一个。"),
  L("girl", "连抽五次看看。"),
  L("boy", "每次都不一样。这是下一课的伏笔。")],
 "props": {"lines": ["电脑的拳头", "用 choice 抽出来"],
  "foot": "random.choice([\"石头\", \"剪刀\", \"布\"])"}})

# 9 第 9 课小结
S.append({"template": "card", "pad": 1.5, "lines": [
  L("girl", "第九课记几句呀？"),
  L("boy", "四句。import 写最上面。randint 两头都包。"),
  L("girl", "还有呢？"),
  L("boy", "shuffle 原地洗。抽多个用 sample。")],
 "props": {"title": "第 9 课 · 四句话", "items": [
  "import random 写在最上面",
  "randint 两头都包，range 不包",
  "shuffle 原地洗牌，返回 None",
  "抽多个用 sample，先用 len 数人数"],
  "foot": "练手：掷骰子　骰子大战　班级抽奖机"}})

# 10 第 10 课钩子
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "如果同一段代码要写三遍呢？"),
  L("boy", "抄三遍呀。抄到第三遍手都酸了。"),
  L("girl", "有没有更聪明的办法？"),
  L("boy", "造一台自动售货机。按一下就出一份。")],
 "props": {"lines": ["同样的活儿写三遍", "不如造台售货机"],
  "foot": "def 写配方　调用按按钮　return 出货"}})

# 11 def 定义与调用
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "售货机怎么造呀？"),
  L("boy", "先写 def。后面跟名字和括号。"),
  L("girl", "写完它就会自己跑吗？"),
  L("boy", "不会。你得叫它。它才动。")],
 "props": {"file": "greet.py", "tag": "Python",
  "lines": GREET, "note": "def 函数名(参数):　函数体缩进　定义不执行", "fs": 25, "w": 1180}})

# 12 return 返回值
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "它能给我结果吗？"),
  L("boy", "能。用 return。把结果交出来。"),
  L("girl", "交出来放哪儿呀？"),
  L("boy", "找个变量接住。或者直接拿去算。")],
 "props": {"file": "add.py", "tag": "Python",
  "lines": ADD, "note": "return 把结果交出去　还能接着参与运算", "fs": 24, "w": 1220}})

# 13 喇叭 vs 快递盒
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "print 和 return 有什么不一样？"),
  L("boy", "print 是喇叭。喊一声大家听见。"),
  L("girl", "那 return 呢？"),
  L("boy", "return 是快递盒。把东西递到你手上。")],
 "props": {"lines": ["print 是喇叭", "return 是快递盒"],
  "foot": "print：屏幕有字　手里没货　return：手里有货"}})

# 14 add_print vs add_return
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "我不信。它们真的不一样吗？"),
  L("boy", "看这两个函数。一个喊。一个递。"),
  L("girl", "那 x 和 y 分别是什么？"),
  L("boy", "x 是 None。y 是八。差别可大了。")],
 "props": {"file": "box.py", "tag": "Python",
  "lines": BOX, "note": "print 只显示　return 才把结果交出来", "fs": 22, "w": 1280}})

# 15 局部变量
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "函数里新造的变量呢？"),
  L("boy", "那是它的私人抽屉。出门不带。"),
  L("girl", "我在外面叫它也不行吗？"),
  L("boy", "不行。会报 Name Error。")],
 "props": {"lines": ["函数里的变量是私人抽屉", "出了门就不认识"],
  "foot": "数据从参数进　结果从 return 出"}})

# 16 局部变量代码
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "那数据怎么进出呀？"),
  L("boy", "数据从参数进。结果从 return 出。"),
  L("girl", "中间用到的呢？"),
  L("boy", "用完就留在里面。别在外面找。")],
 "props": {"file": "local.py", "tag": "Python",
  "lines": LOCAL, "note": "result 是局部变量　出了函数就不认识它", "fs": 23, "w": 1240}})

# 17 默认参数与关键字参数
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "每次都要传名字。好麻烦。"),
  L("boy", "可以给个默认值。不传就用它。"),
  L("girl", "传了呢？"),
  L("boy", "传了就用你给的。还能按名字传。")],
 "props": {"file": "default.py", "tag": "Python",
  "lines": DEFAULT, "note": "默认参数放后面　关键字参数指名道姓", "fs": 23, "w": 1280}})

# 18 小函数：面积与偶数
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "来写两个小函数练练手吧。"),
  L("boy", "三角形面积。底乘高除以二。"),
  L("girl", "还有吗？"),
  L("boy", "判断偶数。余数等于零就是。")],
 "props": {"file": "small_fn.py", "tag": "Python",
  "lines": SMALL, "note": "函数写一次　到处都能叫它", "fs": 23, "w": 1100}})

# 19 计算器函数 calc
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "最难的是计算器函数吧？"),
  L("boy", "对。加减乘除各走一条路。"),
  L("girl", "除数是零呢？"),
  L("boy", "提前拦住。直接 return 一句提醒。")],
 "props": {"file": "calc.py", "tag": "Python",
  "lines": CALC, "note": "return 一执行　后面的代码就不走了", "fs": 24, "w": 1100}})

# 20 函数三件事 flow
S.append({"template": "flow", "pad": 1.4, "lines": [
  L("girl", "函数记住哪三件事呀？"),
  L("boy", "def 写配方。调用就是投币。"),
  L("girl", "那 return 呢？"),
  L("boy", "return 是出货口。结果从这儿出来。")],
 "props": FLOW})

# 21 第 10 课小结
S.append({"template": "card", "pad": 1.5, "lines": [
  L("girl", "第十课记几句呀？"),
  L("boy", "四句。def 写定义。调用才执行。"),
  L("girl", "还有呢？"),
  L("boy", "print 是喇叭。return 是快递盒。")],
 "props": {"title": "第 10 课 · 四句话", "items": [
  "定义用 def 加冒号，函数体缩进",
  "定义不执行，调用才执行",
  "print 是喇叭，return 是快递盒",
  "参数进 return 出，局部变量不出门"],
  "foot": "练手：三角形面积　判断偶数　计算器"}})

# 22 结尾
S.append({"template": "outro", "pad": 1.5, "lines": [
  L("girl", "下一课我们要做什么呀？"),
  L("boy", "做一个全班都能玩的小游戏。"),
  L("girl", "是什么呀？"),
  L("boy", "石头剪刀布。还有数字猜谜等着。")],
 "props": {"lines": ["第 9–10 课：会摇骰子，会造机器",
   "random · def · return",
   "下一课：石头剪刀布"], "tag": "摇"}})

(open("content/py910.json", "w", encoding="utf-8")
 .write(json.dumps(d, ensure_ascii=False, indent=2) + "\n"))
print("scenes", len(S), "lines", sum(len(x["lines"]) for x in S),
      "chars", sum(len(l["text"]) for x in S for l in x["lines"]))