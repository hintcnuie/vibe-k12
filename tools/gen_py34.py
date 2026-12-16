# 生成四年级 Python 第 3–4 课合集的剧本 content/py34.json
# 依据：python-grade4-cpp-plan 的 lessons/第03课-布尔值与if分支.md、
#       lessons/第04课-while循环.md（本地只读目录，不重复 clone）
# 台词规矩见 README「台词怎么写」：一句最多一个逗号、单句 ≤20 字为宜、
# 英文与符号全走 say（True→特鲁、False→佛斯、==→两个等号、Ctrl C→Ctrl C）
import json

def L(w, t, say=None, **kw):
    d = {"who": w, "text": t}
    if say:
        d["say"] = say
    d.update(kw)
    return d

BOOL_DEMO = [
    {"t": "a = 5"},
    {"t": "b = 3"},
    {"t": ""},
    {"t": "print(a > b)        # True", "hl": True},
    {"t": "print(a == b)       # False", "hl": True},
    {"t": "print(a != b)       # True"},
    {"t": "print(a >= 5, a <= 4)   # True False"}]

SANDWICH = [
    {"t": "score = 85"},
    {"t": ""},
    {"t": "# C++: score >= 60 && score <= 100", "k": "c"},
    {"t": "if 60 <= score <= 100:", "hl": True},
    {"t": "    print(\"分数在 60 到 100 之间\")", "hl": True}]

IF_ELSE = [
    {"t": "score = int(input(\"请输入分数：\"))"},
    {"t": ""},
    {"t": "if score >= 60:", "hl": True},
    {"t": "    print(\"及格\")", "hl": True},
    {"t": "else:"},
    {"t": "    print(\"不及格\")"}]

INDENT_ERR = [
    {"t": "if score >= 60:"},
    {"t": "   print(\"及格\")     # 三个空格"},
    {"t": "# IndentationError: 缩进不齐", "k": "c"},
    {"t": ""},
    {"t": "else score < 60:      # else 不能带条件"},
    {"t": "# SyntaxError", "k": "c"}]

GRADE = [
    {"t": "if score >= 90:", "hl": True},
    {"t": "    print(\"优秀\")"},
    {"t": "elif score >= 80:", "hl": True},
    {"t": "    print(\"良好\")"},
    {"t": "elif score >= 60:"},
    {"t": "    print(\"及格\")"},
    {"t": "else:", "hl": True},
    {"t": "    print(\"不及格\")"}]

WHILE_BASIC = [
    {"t": "i = 1              # ① 初值", "hl": True},
    {"t": "while i <= 5:      # ② 条件", "hl": True},
    {"t": "    print(i)"},
    {"t": "    i += 1         # ③ 更新", "hl": True},
    {"t": "print(\"循环结束\")"}]

PWD = [
    {"t": "while True:", "hl": True},
    {"t": "    pwd = input(\"请输入密码：\")"},
    {"t": "    if pwd == \"1234\":", "hl": True},
    {"t": "        print(\"解锁成功\")"},
    {"t": "        break      # 紧急出口", "hl": True},
    {"t": "    print(\"密码错误，再试一次\")"}]

CONTINUE = [
    {"t": "i = 1"},
    {"t": "while i <= 5:"},
    {"t": "    i += 1         # 更新先做", "hl": True},
    {"t": "    if i == 3:"},
    {"t": "        continue   # 这题跳过", "hl": True},
    {"t": "    print(i)       # 2 4 5 6"}]

ROCKET = [
    {"t": "i = 10"},
    {"t": "while i >= 1:"},
    {"t": "    print(i)"},
    {"t": "    i -= 1", "hl": True},
    {"t": "print(\"火箭发射！\")", "hl": True}]

TOTAL = [
    {"t": "total = 0          # 罐子先清零", "hl": True},
    {"t": "count = 0"},
    {"t": "i = 1"},
    {"t": "while i <= 100:"},
    {"t": "    total += i     # 累加"},
    {"t": "    count += 1     # 计数"},
    {"t": "    i += 1"},
    {"t": "print(total, count)   # 5050 100"}]

PAPER = [
    {"t": "thick = 0.0001     # 0.1 毫米，换成米"},
    {"t": "n = 0"},
    {"t": "while thick <= 8848:"},
    {"t": "    thick = thick * 2", "hl": True},
    {"t": "    n += 1", "hl": True},
    {"t": "print(n)            # 27 次"}]

d = {"meta": {"id": "py34",
  "title": "想清楚再走：四年级 Python 第 3–4 课",
  "subtitle": "True/False → if/elif/else → while → break/continue",
  "fps": 30, "width": 1920, "height": 1080, "theme": "kids",
  "lead_in": 0.8, "tail": 3.0, "subtitles": True,
  "speakers": {"girl": "妹妹", "boy": "哥哥"},
  "bgm_gain": 0.085, "bgm_seed": 52},
 "voices": {"girl": {"engine": "index", "name": "girl_ertong_mengmengbaobei", "speed": 1.0, "duration_factor": 1.0},
            "boy": {"engine": "index", "name": "boy_hero", "speed": 1.0, "duration_factor": 1.0}},
 "scenes": []}

S = d["scenes"]

# 0 封面
S.append({"template": "cover", "pad": 1.4, "lines": [
  L("girl", "今天的程序会自己挑路吗？"),
  L("boy", "会。还会自己绕圈。"),
  L("girl", "挑路和绕圈是啥呀？"),
  L("boy", "一个叫 if。一个叫 while。")],
 "props": {"kicker": "vibe 知识 · Python 星球 · 第 3–4 课",
  "title": "会挑路，也会绕圈",
  "sub": "从 C++ 转学 Python · 四年级<br>if → elif → while",
  "seal": "选", "corner": "VIBE · K12 · PYTHON 第 3–4 课",
  "art": "assets/images/py-art.png", "size": 54}})

# 1 True / False 大小写
S.append({"template": "compare", "pad": 1.0, "lines": [
  L("girl", "C++ 里那个小写的 true 呢？"),
  L("boy", "到 Python 得改大写。写 True。", say="到 Python 得改大写。写特鲁。"),
  L("girl", "写小写不行吗？"),
  L("boy", "不行。它认不出小写的你。")],
 "props": {"left": {"title": "C++ · 小写就行", "items": [
   "true", "false", "&&", "||", "!"]},
  "right": {"title": "Python · 首字母大写", "items": [
   "True", "False", "and", "or", "not"]}}})

# 2 比较运算
S.append({"template": "code", "pad": 1.1, "lines": [
  L("girl", "那怎么让它比大小？"),
  L("boy", "用大于小于。比出来只有两种答案。"),
  L("girl", "哪两种呀？"),
  L("boy", "真和假。真叫 True。假叫 False。", say="真和假。真叫特鲁。假叫佛斯。")],
 "props": {"file": "bool_demo.py", "tag": "Python",
  "lines": BOOL_DEMO, "note": "比的都是数字　答的都是真或假", "fs": 28, "w": 1080}})

# 3 一个等号两个等号
S.append({"template": "statement", "pad": 1.0, "lines": [
  L("girl", "一个等号两个等号有啥区别？"),
  L("boy", "一个等号是装箱。两个等号才是问一样不一样。"),
  L("girl", "写错会怎样？"),
  L("boy", "它会直接报语法错误。不跟你客气。")],
 "props": {"lines": ["一个等号是装箱", "两个等号问一样"],
  "foot": "if score = 60:　→　SyntaxError"}})

# 4 连续比较
S.append({"template": "code", "pad": 1.1, "lines": [
  L("girl", "分数在 60 到 100 之间怎么写？"),
  L("boy", "可以夹三明治。把 score 夹在中间。"),
  L("girl", "C++ 得写两遍吧？"),
  L("boy", "对。C++ 要用 and 连起来。Python 一行就够。")],
 "props": {"file": "sandwich.py", "tag": "Python",
  "lines": SANDWICH, "note": "60 ≤ score ≤ 100　一行夹住，C++ 没有这写法", "fs": 27, "w": 1140}})

# 5 and / or / not
S.append({"template": "table", "pad": 1.3, "lines": [
  L("girl", "要是两个条件一起看呢？"),
  L("boy", "用 and。两边都得真才算真。"),
  L("girl", "有一个真就行呢？"),
  L("boy", "用 or。想反过来的用 not。")],
 "props": {"title": "and、or、not 三兄弟", "cols": ["要什么", "写什么", "C++ 里"],
  "widths": [1.5, 1.0, 1.2], "rows": [
   {"cells": ["两边都得真", "and", "&&"]},
   {"cells": ["一个真就行", "or", "||"]},
   {"cells": ["唱反调", "not", "!"]}],
  "note": "优先级：not 最高　and 其次　or 最后　记不住就加括号", "scale": 0.95}})

# 6 if / else 基本写法
S.append({"template": "code", "pad": 1.2, "lines": [
  L("girl", "if 该怎么写呀？"),
  L("boy", "条件后面加冒号。换行。再缩进四格。"),
  L("girl", "那大括号呢？"),
  L("boy", "没有大括号。缩进就是它的围墙。")],
 "props": {"file": "if_else.py", "tag": "Python",
  "lines": IF_ELSE, "note": "冒号开头　四格缩进　一句 else 兜底", "fs": 27, "w": 1080}})

# 7 三件事
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "就这三件事？"),
  L("boy", "对。冒号。换行。四格缩进。"),
  L("girl", "空格多一个少一个都不行？"),
  L("boy", "同一个家里的人。必须站齐。")],
 "props": {"lines": ["条件后面加冒号", "下一行缩进四格"],
  "foot": "缩进就是 Python 的围墙"}})

# 8 缩进报错
S.append({"template": "code", "pad": 1.2, "lines": [
  L("girl", "缩进写乱了会怎样？"),
  L("boy", "它会当场喊装修不合格。报 IndentationError。",
    say="它会当场喊装修不合格。报 Indentation Error。"),
  L("girl", "那 else 后面能写条件吗？"),
  L("boy", "不能。else 的意思就是剩下的都归我。")],
 "props": {"file": "oops.py", "tag": "Python",
  "lines": INDENT_ERR, "note": "三个空格对不齐　else 后面不带条件", "fs": 26, "w": 1140}})

# 9 elif 五档
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "那好几档怎么办呀？"),
  L("boy", "用 elif 往下排。排到最后才写 else。"),
  L("girl", "每个都要写小于 90 吗？"),
  L("boy", "不用。走到这一行，就已经不到 90 了。")],
 "props": {"file": "grade.py", "tag": "Python",
  "lines": GRADE, "note": "从上往下排　有一个中了，后面就不看了", "fs": 25, "w": 1000}})

# 10 第 3 课小结
S.append({"template": "card", "pad": 1.5, "lines": [
  L("girl", "第三课记几句呀？"),
  L("boy", "四句。True 和 False 要首字母大写。"),
  L("girl", "还有呢？"),
  L("boy", "两个等号才比较。冒号加四格缩进。")],
 "props": {"title": "第 3 课 · 四句话", "items": [
  "True、False 首字母必须大写",
  "一个等号装箱，两个等号比较",
  "条件后面冒号，下一行缩进四格",
  "else if 合成 elif，else 不带条件"],
  "foot": "60 ≤ score ≤ 100　C++ 里要写两遍，Python 一行"}})

# 11 while 钩子
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "第四课学什么呀？"),
  L("boy", "循环过山车。系好安全带。"),
  L("girl", "一直转圈不会晕吗？"),
  L("boy", "会。转错了一直停不下来。")],
 "props": {"lines": ["循环过山车", "while"],
  "foot": "第四课：让程序自己转圈"}})

# 12 while 三兄弟
S.append({"template": "code", "pad": 1.2, "lines": [
  L("girl", "while 怎么写呀？"),
  L("boy", "也要冒号。里面放要做的事。"),
  L("girl", "为什么你一直强调三样东西？"),
  L("boy", "初值。条件。更新。少一样就出事。")],
 "props": {"file": "while_basic.py", "tag": "Python",
  "lines": WHILE_BASIC, "note": "① 初值　② 条件　③ 更新　缺一不可", "fs": 27, "w": 1060}})

# 13 死循环
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "少了更新会怎样？"),
  L("boy", "i 一直是 1。条件一直成立。"),
  L("girl", "那就一直打印 1 呀？"),
  L("boy", "对。这叫死循环。按 Ctrl 加 C 刹车。")],
 "props": {"lines": ["忘了加一", "就是死循环"],
  "foot": "Ctrl C 是紧急刹车"}})

# 14 while True + break
S.append({"template": "code", "pad": 1.2, "lines": [
  L("girl", "不知道要问几次怎么办？"),
  L("boy", "写 while True。一直问下去。"),
  L("girl", "那什么时候停呀？"),
  L("boy", "密码对了就 break。这叫紧急出口。")],
 "props": {"file": "pwd.py", "tag": "Python",
  "lines": PWD, "note": "无限循环　加一个 break 出口", "fs": 26, "w": 1120}})

# 15 continue
S.append({"template": "code", "pad": 1.2, "lines": [
  L("girl", "continue 又是什么呀？"),
  L("boy", "这题跳过。下一题接着来。"),
  L("girl", "它跟 break 不一样吧？"),
  L("boy", "不一样。它只跳过这一轮。整台机器不关。")],
 "props": {"file": "skip.py", "tag": "Python",
  "lines": CONTINUE, "note": "更新要写在 continue 前面，否则又死循环", "fs": 26, "w": 1060}})

# 16 密码是文字
S.append({"template": "compare", "pad": 1.0, "lines": [
  L("girl", "密码能写成数字吗？"),
  L("boy", "不能。input 回来的是文字。"),
  L("girl", "那怎么比呀？"),
  L("boy", "加引号。写成带引号的 1234。")],
 "props": {"left": {"title": "这样永远不对", "items": [
   "pwd == 1234", "文字跟数字比", "永远不相等", "一直问你密码"]},
  "right": {"title": "这样才对", "items": [
   "pwd == \"1234\"", "两边都是文字", "一比对就中", "break 走人"]}}})

# 17 倒计时火箭
S.append({"template": "code", "pad": 1.2, "lines": [
  L("girl", "今天的游戏是什么呀？"),
  L("boy", "倒计时火箭。从十数到一。"),
  L("girl", "数完就发射吗？"),
  L("boy", "对。最后大喊一声火箭发射。")],
 "props": {"file": "rocket.py", "tag": "Python",
  "lines": ROCKET, "note": "倒数用减一　数到 1 还要再减，才出得来", "fs": 28, "w": 1020}})

# 18 累加器计数器
S.append({"template": "code", "pad": 1.2, "lines": [
  L("girl", "循环还能加东西玩吗？"),
  L("boy", "能。放两个罐子。一个累加。一个计数。"),
  L("girl", "罐子要先清零吗？"),
  L("boy", "要。写在循环外面。写里面每次都归零。")],
 "props": {"file": "total.py", "tag": "Python",
  "lines": TOTAL, "note": "1 加到 100 是 5050　一共 100 个数", "fs": 26, "w": 1160}})

# 19 break vs continue 表
S.append({"template": "table", "pad": 1.3, "lines": [
  L("girl", "break 和 continue 差在哪儿？"),
  L("boy", "一个下班。一个跳过。"),
  L("girl", "下班是什么意思呀？"),
  L("boy", "整个循环直接关掉。后面的都不跑了。")],
 "props": {"title": "两个快捷键", "cols": ["碰到它", "这一轮", "整个循环"],
  "widths": [1.4, 1.2, 1.4], "rows": [
   {"cells": ["break", "不跑了", "直接结束"], "hl": True},
   {"cells": ["continue", "跳过这一轮", "接着转"]}],
  "note": "break 是下班铃　continue 是跳过键", "scale": 1.0}})

# 20 折纸比珠峰
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "还有难一点的题吗？"),
  L("boy", "折纸比珠峰。一张纸厚 0.1 毫米。"),
  L("girl", "折几次能比山高呀？"),
  L("boy", "每折一次翻倍。折 27 次就超过 8848 米。")],
 "props": {"file": "paper.py", "tag": "Python",
  "lines": PAPER, "note": "0.1 毫米先换成米　翻倍 27 次就超过珠峰", "fs": 26, "w": 1180}})

# 21 第 4 课小结
S.append({"template": "card", "pad": 1.5, "lines": [
  L("girl", "第四课记几句呀？"),
  L("boy", "三句。初值条件更新，一样都不能少。"),
  L("girl", "遇到死循环呢？"),
  L("boy", "按 Ctrl 加 C。写完先念这三句再运行。")],
 "props": {"title": "第 4 课 · 三句话", "items": [
  "初值给了吗，条件对吗，变量变了吗",
  "break 是下班铃，continue 是跳过键",
  "密码是文字，比较要带引号"],
  "foot": "无限循环 + break：不知道转几圈时最好用"}})

# 22 结尾
S.append({"template": "outro", "pad": 1.5, "lines": [
  L("girl", "下一课学什么呀？"),
  L("boy", "学一个比 while 省事的循环。叫 for。"),
  L("girl", "它怎么省事？"),
  L("boy", "不用你手动加一。它自己会数数。")],
 "props": {"lines": ["第 3–4 课：会挑路、会绕圈",
   "True · if · elif · while · break",
   "下一课：会数数的 for"], "tag": "选"}})

(open("content/py34.json", "w", encoding="utf-8")
 .write(json.dumps(d, ensure_ascii=False, indent=2) + "\n"))
print("scenes", len(S), "lines", sum(len(x["lines"]) for x in S),
      "chars", sum(len(l["text"]) for x in S for l in x["lines"]))
