# 生成四年级 Python 第 1–2 课合集的剧本 content/python4.json
# 依据：python-grade4-cpp-plan 的 lessons/第01课-输入输出与变量.md、
#       lessons/第02课-数字运算与类型转换.md（本地只读目录不重复 clone）
# 台词规矩见 README「台词怎么写：停顿、语气、音色」：一句最多一个逗号、短句、
# 数字与符号全走 say（"/"→斜杠、"//"→两个斜杠、"%"→百分号、"**"→两个星号）
import json

def L(w, t, say=None, **kw):
    d = {"who": w, "text": t}
    if say:
        d["say"] = say
    d.update(kw)
    return d

# —— 代码卡内容 ——
TWO_LINES = [
    {"t": "name = input(\"请输入你的名字：\")", "hl": True},
    {"t": "print(\"你好，\" + name + \"！\")", "hl": True}]

PRINT_DEMO = [
    {"t": "print(\"你好\")", "hl": True},
    {"t": "print(\"你好\", \"小明\")            # 你好 小明"},
    {"t": "print(\"A\", \"B\", sep=\"-\")        # A-B"},
    {"t": "print(\"正在加载\", end=\"\")         # 不换行"},
    {"t": "print(\"哈\" * 3)                  # 哈哈哈"}]

INPUT_TRAP = [
    {"t": "age = input(\"请输入你的年龄：\")", "hl": True},
    {"t": "print(age + 3)"},
    {"t": ""},
    {"t": "# TypeError: can only concatenate str"},
    {"t": "# (not \"int\") to str", "k": "c"}]

VAR_DEMO = [
    {"t": "a = 10"},
    {"t": "price = 3.5"},
    {"t": "name = \"小明\""},
    {"t": ""},
    {"t": "x, y = 3, 5"},
    {"t": "x, y = y, x      # 直接换位置", "hl": True},
    {"t": "print(x, y)      # 5 3"}]

FSTRING = [
    {"t": "name = \"小明\""},
    {"t": "age = 9"},
    {"t": ""},
    {"t": "print(name + \"今年\" + str(age) + \"岁\")   # 老办法"},
    {"t": "print(f\"{name}今年{age}岁\")              # 新办法", "hl": True},
    {"t": "print(f\"明年{age + 1}岁\")                # 大括号里能算", "hl": True}]

ROBOT = [
    {"t": "name = input(\"请输入你的名字：\")"},
    {"t": "age = int(input(\"请输入你的年龄：\"))"},
    {"t": "print(f\"你好，{name}！很高兴认识你！\")", "hl": True},
    {"t": "print(f\"{name}今年{age}岁，再过3年你{age + 3}岁。\")", "hl": True}]

OPS = [
    {"t": "print(7 + 2)     # 9"},
    {"t": "print(7 - 2)     # 5"},
    {"t": "print(7 * 2)     # 14"},
    {"t": "print(7 / 2)     # 3.5  一个斜杠", "hl": True},
    {"t": "print(7 // 2)    # 3    两个斜杠", "hl": True},
    {"t": "print(7 % 2)     # 1    百分号"},
    {"t": "print(2 ** 10)   # 1024 两个星号"}]

PLUS_EQ = [
    {"t": "i = 0"},
    {"t": "i += 1          # 加一", "hl": True},
    {"t": "score -= 2      # 减二"},
    {"t": "score *= 3      # 乘三"},
    {"t": ""},
    {"t": "# i++  在 Python 里不存在", "k": "c"}]

COMMENT = [
    {"t": "# 算圆的面积"},
    {"t": "radius = 3"},
    {"t": "area = 3.14 * radius * radius"},
    {"t": "print(area)"},
    {"t": ""},
    {"t": "\"\"\" 这也能写好几行注释 \"\"\"", "hl": True}]

CALC = [
    {"t": "n = int(input(\"请输入一个整数：\"))"},
    {"t": "print(\"平方是：\", n ** 2)", "hl": True},
    {"t": "print(\"除以 2 的整数结果是：\", n // 2)", "hl": True},
    {"t": "print(\"除以 2 的余数是：\", n % 2)", "hl": True},
    {"t": ""},
    {"t": "# 进阶层：total = int(input(...))"},
    {"t": "hour = total // 3600"},
    {"t": "minute = (total % 3600) // 60"}]

d = {"meta": {"id": "python4",
  "title": "两行代码，就能打招呼：四年级 Python 第 1–2 课",
  "subtitle": "print → input → 变量 → 五个符号 → 类型转换",
  "fps": 30, "width": 1920, "height": 1080, "theme": "kids",
  "lead_in": 0.8, "tail": 3.0, "subtitles": True,
  "speakers": {"girl": "妹妹", "boy": "哥哥"},
  "bgm_gain": 0.085, "bgm_seed": 51},
 "voices": {"girl": {"engine": "index", "name": "girl_ertong_mengmengbaobei", "speed": 1.0, "duration_factor": 1.0},
            "boy": {"engine": "index", "name": "boy_hero", "speed": 1.0, "duration_factor": 1.0}},
 "scenes": []}

S = d["scenes"]

# 0 封面
S.append({"template": "cover", "pad": 1.4, "lines": [
  L("girl", "这也是 C++ 吗？"),
  L("boy", "不是。这是 Python。同样的活，它只用两行。"),
  L("girl", "两行就够了？"),
  L("boy", "够了。剩下的它自己猜。")],
 "props": {"kicker": "vibe 知识 · Python 星球 · 第 1–2 课",
  "title": "两行代码，就能打招呼",
  "sub": "从 C++ 转学 Python · 四年级",
  "seal": "码", "corner": "核桃 Python 星球 · 第 1–2 课",
  "art": "assets/images/py-art.png", "size": 54}})

# 1 C++ / Python 对照
S.append({"template": "compare", "pad": 1.0, "lines": [
  L("girl", "先比一比吧。"),
  L("boy", "左边是 C++。头文件、main、分号、return 0，一样不少。"),
  L("girl", "像不像穿西装上班的大人？"),
  L("boy", "右边 Python 就两行。它连分号都懒得写。")],
 "props": {"left": {"title": "C++ · 穿西装上班", "items": [
   "#include &lt;iostream&gt;", "int main() { … }", "每句结尾都要分号", "最后还得 return 0"]},
  "right": {"title": "Python · 两行就够", "items": [
   "name = input(名字)", "print(你好 + name)", "不写分号，靠缩进", "不用 return 0"]}}})

# 2 两行程序
S.append({"template": "code", "pad": 1.1, "lines": [
  L("girl", "那这两行在干什么？"),
  L("boy", "第一行问名字。第二行把名字塞进一句话里。"),
  L("girl", "问名字的时候屏幕上会出字吗？"),
  L("boy", "会。括号里那句会直接当提示显示出来。")],
 "props": {"file": "hello.py", "tag": "Python",
  "lines": TWO_LINES, "note": "一行问，一行答", "fs": 32, "w": 1180}})

# 3 print 三个秘密
S.append({"template": "code", "pad": 1.1, "lines": [
  L("girl", "print 和老朋友 cout 一样吗？"),
  L("boy", "干活一样。写法省事多了。"),
  L("girl", "省在哪儿？"),
  L("boy", "三处。圆括号。不写分号。逗号会自动变空格。")],
 "props": {"file": "print_demo.py", "tag": "Python",
  "lines": PRINT_DEMO, "note": "括号代替尖括号　分号不要　逗号自动补空格", "fs": 26, "w": 1240}})

# 4 字符串乘法
S.append({"template": "statement", "pad": 1.0, "lines": [
  L("girl", "那想连说三声哈呢？"),
  L("boy", "不用写三遍。print 里写哈乘三。"),
  L("girl", "文字也能乘？"),
  L("boy", "能。乘几就重复几遍。")],
 "props": {"lines": ["哈乘三", "就是哈哈哈"], "foot": "print(\"哈\" * 3)　→　哈哈哈"}})

# 5 input 大坑
S.append({"template": "code", "pad": 1.2, "lines": [
  L("girl", "input 有什么坑吗？"),
  L("boy", "有。它拿回来的永远是文字。"),
  L("girl", "我输入 9 呢？"),
  L("boy", "那也是文字 9。盒子上写着 9，里面装的是一张纸条。")],
 "props": {"file": "trap.py", "tag": "Python",
  "lines": INPUT_TRAP, "note": "文字不能加数字　Python 会报 TypeError", "fs": 26, "w": 1100}})

# 6 拆箱
S.append({"template": "statement", "pad": 1.0, "lines": [
  L("girl", "那怎么把它变成真数字？"),
  L("boy", "用 int 拆箱。外面再套一层 input。"),
  L("girl", "拆完就能算了？"),
  L("boy", "能。9 加 3 得 12，不再报红字。")],
 "props": {"lines": ["拆箱", "int(input())"], "foot": "input 回来是文字　int 才变数字"}})

# 7 变量
S.append({"template": "code", "pad": 1.1, "lines": [
  L("girl", "变量还要写 int 吗？"),
  L("boy", "不用。写 a 等于 10 就行。它自己看自己猜。"),
  L("girl", "一次能写好几个吗？"),
  L("boy", "能。还能直接换位置。不用找第三个杯子。")],
 "props": {"file": "var.py", "tag": "Python",
  "lines": VAR_DEMO, "note": "不写类型　不写分号　两个变量能直接换位置", "fs": 27, "w": 1080}})

# 8 命名规矩
S.append({"template": "compare", "pad": 1.0, "lines": [
  L("girl", "名字能随便起吗？"),
  L("boy", "不能。字母数字下划线可以。不能拿数字开头。"),
  L("girl", "还有讲究？"),
  L("boy", "别用 print、input 当变量名。像给同学起名叫老师。")],
 "props": {"left": {"title": "可以这么起", "items": ["name", "age_2", "total_price", "x1"]},
  "right": {"title": "不行", "items": ["2name　数字开头", "my-age　有减号", "Name 和 name 是两个人", "print　自带名字别占用"]}}})

# 9 f-string
S.append({"template": "code", "pad": 1.1, "lines": [
  L("girl", "自我介绍还能更短吗？"),
  L("boy", "能。用 f-string。引号前面加一个小写 f。"),
  L("girl", "变量放哪儿？"),
  L("boy", "放进大括号。大括号里还能直接算。")],
 "props": {"file": "fstring.py", "tag": "Python",
  "lines": FSTRING, "note": "引号前加 f　变量进大括号　大括号里能算", "fs": 26, "w": 1240}})

# 10 机器人成品
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "今天的小游戏是什么？"),
  L("boy", "名字打招呼机器人。输入名字和年龄。"),
  L("girl", "它会说什么？"),
  L("boy", "说你好。还告诉你三年后几岁。")],
 "props": {"file": "robot.py", "tag": "Python",
  "lines": ROBOT, "note": "跑起来：你好，小明！小明今年 9 岁，再过 3 年你 12 岁。", "fs": 27, "w": 1240}})

# 11 第一课三句话
S.append({"template": "card", "pad": 1.5, "lines": [
  L("girl", "第一课就记三句？"),
  L("boy", "对。第一句不写分号。第二句 input 给的是文字。"),
  L("girl", "第三句呢？"),
  L("boy", "f-string 最好用。记住这三句就过关。")],
 "props": {"title": "第 1 课 · 三句话带上船", "items": [
  "不写分号，代码靠缩进分家",
  "input 拿回来的永远是文字",
  "拼句子用 f-string，最快最好看"],
  "foot": "要算数还得拆箱：int()　课后任务：换成你自己的名字"}})

# 12 第二课钩子
S.append({"template": "statement", "pad": 1.1, "lines": [
  L("girl", "那第二课呢？"),
  L("boy", "给机器人装上数学大脑。"),
  L("girl", "第一件事是什么？"),
  L("boy", "先搞清楚那串红字。为什么 9 加 3 会出错。")],
 "props": {"lines": ["装上", "数学大脑"], "foot": "先弄懂那串红字：TypeError"}})

# 13 运算符表
S.append({"template": "table", "pad": 1.3, "lines": [
  L("girl", "除法也有脾气吗？"),
  L("boy", "有。C++ 里 7 除以 2 得 3。Python 得 3.5。"),
  L("girl", "为什么不一样？"),
  L("boy", "Python 觉得能除出小数，就别藏起来。")],
 "props": {"title": "五个符号，五种脾气", "cols": ["写法", "结果", "跟 C++ 比"],
  "widths": [1.2, 1.2, 1.8], "rows": [
   {"cells": ["7 + 2", "9", "一样"]},
   {"cells": ["7 / 2", "3.5", "不一样！C++ 得 3"], "hl": True},
   {"cells": ["7 // 2", "3", "这才是整数除法", ], "hl": True},
   {"cells": ["7 % 2", "1", "一样，余数"]},
   {"cells": ["2 ** 3", "8", "C++ 得写 pow"]}],
  "note": "先算两个星号　再算乘除　最后加减　不确定就加括号", "scale": 0.95}})

# 14 一个斜杠两个斜杠
S.append({"template": "statement", "pad": 1.0, "lines": [
  L("girl", "那我想要整数怎么办？"),
  L("boy", "写两个斜杠。7 两个斜杠 2 得 3。"),
  L("girl", "一个斜杠呢？"),
  L("boy", "得 3.5。记住，一个得小数，两个得整数。")],
 "props": {"lines": ["/ 得小数", "// 得整数"],
  "foot": "7 / 2 = 3.5　　·　　7 // 2 = 3"}})

# 15 运算符全家
S.append({"template": "code", "pad": 1.2, "lines": [
  L("girl", "还有别的符号吗？"),
  L("boy", "还有两个。百分号取余数。两个星号是乘方。"),
  L("girl", "乘方是啥？"),
  L("boy", "2 两个星号 10 就是 1024。像两只小拳头一碰。")],
 "props": {"file": "ops.py", "tag": "Python",
  "lines": OPS, "note": "百分号看奇偶　两个星号算乘方", "fs": 25, "w": 1160}})

# 16 2.0 与奇偶
S.append({"template": "statement", "pad": 1.0, "lines": [
  L("girl", "那 4 除以 2 呢？"),
  L("boy", "得 2.0。带小数点的 2 也是正经数字。"),
  L("girl", "百分号最常干嘛？"),
  L("boy", "看奇偶。除 2 余 0 是偶数，余 1 是奇数。")],
 "props": {"lines": ["4 / 2 = 2.0", "余 0 是偶数"],
  "foot": "余 1 是奇数　除 2 就能看出奇偶"}})

# 17 没有 i++
S.append({"template": "code", "pad": 1.1, "lines": [
  L("girl", "C++ 里写 i 加加很帅吧？"),
  L("boy", "帅。Python 不认识它，会直接报错。"),
  L("girl", "那怎么加一？"),
  L("boy", "写 i 加等于 1。意思一样，写法换了。")],
 "props": {"file": "plus_eq.py", "tag": "Python",
  "lines": PLUS_EQ, "note": "Python 没有 i++　只有 += 1", "fs": 26, "w": 1080}})

# 18 类型转换三兄弟
S.append({"template": "table", "pad": 1.3, "lines": [
  L("girl", "int 到底能变什么？"),
  L("boy", "三个兄弟。int 变整数。float 变小数。str 变文字。"),
  L("girl", "有什么讲究吗？"),
  L("boy", "int 遇到 3.9 一刀切，得 3。遇到文字 3.5 会报错。")],
 "props": {"title": "类型转换三兄弟", "cols": ["想要什么", "写什么", "结果"],
  "widths": [1.1, 1.6, 1.6], "rows": [
   {"cells": ["整数", "int(\"10\")", "10"]},
   {"cells": ["小数", "float(\"3.5\")", "3.5"]},
   {"cells": ["文字", "str(123)", "\"123\""]},
   {"cells": ["砍掉小数", "int(3.9)", "3，不是 4"], "hl": True},
   {"cells": ["文字带点", "int(\"3.5\")", "报错，先 float"], "hl": True}],
  "note": "先看内容再动手：文字里有小数点，就得先 float", "scale": 0.92}})

# 19 注释
S.append({"template": "code", "pad": 1.1, "lines": [
  L("girl", "代码写多了会忘吗？"),
  L("boy", "三天后大概率忘光。所以写注释。"),
  L("girl", "怎么写？"),
  L("boy", "行首加井号。好几行就用三个引号包起来。")],
 "props": {"file": "comment.py", "tag": "Python",
  "lines": COMMENT, "note": "井号后面电脑不看　三引号能包好几行", "fs": 27, "w": 1100}})

# 20 两个游戏
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "今天的游戏是什么？"),
  L("boy", "猜数字计算器。输入一个数，报平方、整除和余数。"),
  L("girl", "还有难一点的？"),
  L("boy", "时间换算器。3661 秒是几小时几分几秒。")],
 "props": {"file": "calc.py", "tag": "Python",
  "lines": CALC, "note": "小时用两个斜杠　分钟和秒用百分号", "fs": 26, "w": 1220}})

# 21 小结
S.append({"template": "card", "pad": 1.6, "lines": [
  L("girl", "今天一共装进兜里几样东西？"),
  L("boy", "五样。print、input、变量、五个符号、类型转换。"),
  L("girl", "还有口诀吗？"),
  L("boy", "有。一个斜杠得小数。两个斜杠得整数。")],
 "props": {"title": "口袋里装进了五样", "items": [
  "print：圆括号、无分号、逗号补空格",
  "input 拿回文字，要算数先 int 拆箱",
  "变量不写类型，名字有规矩",
  "一个斜杠得小数，两个斜杠得整数",
  "没有 i++，只有 += 1"],
  "foot": "口诀：转类型，先看内容再动手"}})

# 22 结尾
S.append({"template": "outro", "pad": 1.5, "lines": [
  L("girl", "下一课学什么？"),
  L("boy", "学做选择。if 和布尔值。"),
  L("girl", "程序会自己挑路了？"),
  L("boy", "会。就像过马路看红绿灯。")],
 "props": {"lines": ["第 1–2 课：会说话、会算数",
   "print · input · 变量 · 五个符号",
   "下一课：让程序学会做选择"], "tag": "码"}})

(open("content/python4.json", "w", encoding="utf-8")
 .write(json.dumps(d, ensure_ascii=False, indent=2) + "\n"))
print("scenes", len(S), "lines", sum(len(x["lines"]) for x in S),
      "chars", sum(len(l["text"]) for x in S for l in x["lines"]))
