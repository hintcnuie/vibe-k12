# 生成四年级 Python 第 5–6 课合集的剧本 content/py56.json
# 依据：python-grade4-cpp-plan 的 lessons/第05课-for循环与range.md、
#       lessons/第06课-循环进阶与嵌套循环.md（本地只读目录，不重复 clone）
# 台词规矩见 README「台词怎么写」：一句最多一个逗号、短句、英文与符号走 say
import json

def L(w, t, say=None, **kw):
    d = {"who": w, "text": t}
    if say:
        d["say"] = say
    d.update(kw)
    return d

RANGE_BASIC = [
    {"t": "for i in range(5):", "hl": True},
    {"t": "    print(i)        # 0 1 2 3 4"},
    {"t": ""},
    {"t": "for i in range(1, 6):", "hl": True},
    {"t": "    print(i)        # 1 2 3 4 5"}]

RANGE_STEP = [
    {"t": "for i in range(1, 10, 2):", "hl": True},
    {"t": "    print(i)        # 1 3 5 7 9"},
    {"t": ""},
    {"t": "for i in range(10, 0, -1):", "hl": True},
    {"t": "    print(i)        # 10 9 8 7 … 1"}]

CHARS = [
    {"t": "for ch in \"Python\":", "hl": True},
    {"t": "    print(ch)       # P y t h o n"},
    {"t": ""},
    {"t": "for ch in \"你好呀\":", "hl": True},
    {"t": "    print(ch)       # 你 好 呀"}]

STAR = [
    {"t": "for i in range(1, 6):", "hl": True},
    {"t": "    print(\"*\" * i)", "hl": True},
    {"t": ""},
    {"t": "# 第一行 1 颗　第五行 5 颗", "k": "c"}]

SUM100 = [
    {"t": "total = 0", "hl": True},
    {"t": "for i in range(1, 101):", "hl": True},
    {"t": "    total += i"},
    {"t": "print(total)     # 5050", "hl": True}]

SKIP = [
    {"t": "for i in range(1, 7):"},
    {"t": "    if i == 3:"},
    {"t": "        continue    # 跳过 3", "hl": True},
    {"t": "    print(i)        # 1 2 4 5 6"},
    {"t": ""},
    {"t": "for i in range(1, 7):"},
    {"t": "    if i == 3:"},
    {"t": "        break       # 碰到 3 就走", "hl": True},
    {"t": "    print(i)        # 1 2"}]

TABLE9 = [
    {"t": "for i in range(1, 10):", "hl": True},
    {"t": "    for j in range(1, i + 1):", "hl": True},
    {"t": "        print(f\"{j}×{i}={i * j}\", end=\"\\t\")"},
    {"t": "    print()        # 一行结束才换行"}]

JARS = [
    {"t": "count = 0"},
    {"t": "for i in range(1, 101):"},
    {"t": "    if i % 7 == 0:"},
    {"t": "        count += 1      # 14 个", "hl": True},
    {"t": ""},
    {"t": "found = False", "hl": True},
    {"t": "for i in range(1, 30):"},
    {"t": "    if i * i > 100:"},
    {"t": "        found = True    # 找到就打个记号", "hl": True},
    {"t": "        break"}]

LUCKY = [
    {"t": "for i in range(1, 51):", "hl": True},
    {"t": "    if i % 7 == 0 or i % 10 == 7 or i // 10 == 7:", "hl": True},
    {"t": "        print(i)    # 7 14 17 21 …"}]

CHICKEN = [
    {"t": "for chicken in range(0, 36):", "hl": True},
    {"t": "    rabbit = 35 - chicken"},
    {"t": "    if chicken * 2 + rabbit * 4 == 94:", "hl": True},
    {"t": "        print(\"鸡\", chicken, \"兔\", rabbit)   # 23 12"}]

d = {"meta": {"id": "py56",
  "title": "它自己会数数：四年级 Python 第 5–6 课",
  "subtitle": "for → range → break/continue → 嵌套循环",
  "fps": 30, "width": 1920, "height": 1080, "theme": "kids",
  "lead_in": 0.8, "tail": 3.0, "subtitles": True,
  "speakers": {"girl": "妹妹", "boy": "哥哥"},
  "bgm_gain": 0.085, "bgm_seed": 53},
 "voices": {"girl": {"engine": "index", "name": "girl_ertong_mengmengbaobei", "speed": 1.0, "duration_factor": 1.0},
            "boy": {"engine": "index", "name": "boy_hero", "speed": 1.0, "duration_factor": 1.0}},
 "scenes": []}

S = d["scenes"]

# 0 封面
S.append({"template": "cover", "pad": 1.4, "lines": [
  L("girl", "这个循环不用我自己数了吗？"),
  L("boy", "不用。它自己会数。"),
  L("girl", "那我去干别的呀？"),
  L("boy", "对。你只说数到几就行。")],
 "props": {"kicker": "vibe 知识 · Python 星球 · 第 5–6 课",
  "title": "它自己会数数",
  "sub": "从 C++ 转学 Python · 四年级<br>for → range → 嵌套循环",
  "seal": "数", "corner": "VIBE · K12 · PYTHON 第 5–6 课",
  "art": "assets/images/py-art.png", "size": 54}})

# 1 while 与 for
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "上节课的 while 像什么呀？"),
  L("boy", "像认真小朋友。自己数，还怕忘加一。"),
  L("girl", "今天这个呢？"),
  L("boy", "像发牌机。一张一张发到你手里。")],
 "props": {"lines": ["while 自己数", "for 自动发牌"],
  "foot": "for i in range(5):　→　0 1 2 3 4"}})

# 2 range 基本
S.append({"template": "code", "pad": 1.2, "lines": [
  L("girl", "第一句怎么写呀？"),
  L("boy", "写 for。再写 i in range 五。冒号。缩进。"),
  L("girl", "它会给哪几个数？"),
  L("boy", "从零开始。零一二三四。没有五。")],
 "props": {"file": "range_basic.py", "tag": "Python",
  "lines": RANGE_BASIC, "note": "range(5) 从 0 数到 4　range(1, 6) 才是 1 到 5", "fs": 28, "w": 1100}})

# 3 包头不包尾
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "range 一到五有几个数呀？"),
  L("boy", "四个。一二三四。五不在里面。"),
  L("girl", "为什么把五漏掉了？"),
  L("boy", "它走到门口不进去。这叫包头不包尾。")],
 "props": {"lines": ["包住起点", "不包终点"],
  "foot": "range(1, 5) → 1 2 3 4　　range(1, 6) → 1 2 3 4 5"}})

# 4 C++ 三段式对照
S.append({"template": "compare", "pad": 1.0, "lines": [
  L("girl", "C++ 的 for 怎么写来着？"),
  L("boy", "三段。从几开始。到几为止。每次加一。"),
  L("girl", "Python 也要写三段吗？"),
  L("boy", "不用。起点终点都塞进 range 里。")],
 "props": {"left": {"title": "C++ · 三段式", "items": [
   "初值 i = 1", "条件 i &lt;= 10", "每轮 i++"]},
  "right": {"title": "Python · 一个 range", "items": [
   "for i in range(1, 11)", "起点写前面", "终点要加一写成 11", "不用写加一"]}}})

# 5 步长与倒序
S.append({"template": "code", "pad": 1.2, "lines": [
  L("girl", "想跳着数呢？"),
  L("boy", "加第三个参数。它叫步长。"),
  L("girl", "倒着数也行吗？"),
  L("boy", "行。步长写负一。起点要比终点大。")],
 "props": {"file": "range_step.py", "tag": "Python",
  "lines": RANGE_STEP, "note": "第三个参数是步长　写负一就倒着走", "fs": 27, "w": 1140}})

# 6 终点要加一
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "那想数到十怎么办呀？"),
  L("boy", "终点写十一。多写一个就行。"),
  L("girl", "这是最容易忘的吧？"),
  L("boy", "对。C++ 的老习惯最容易在这儿翻车。")],
 "props": {"lines": ["终点要加一", "步长可正可负"],
  "foot": "range(1, 11) 才是 1 到 10"}})

# 7 遍历字符串
S.append({"template": "code", "pad": 1.2, "lines": [
  L("girl", "for 只能数数吗？"),
  L("boy", "不只能数。它还能从一排东西里一个个拿。"),
  L("girl", "拿字符串也行呀？"),
  L("boy", "行。每个字母都请出来一次。")],
 "props": {"file": "chars.py", "tag": "Python",
  "lines": CHARS, "note": "for 不是只会数数　它是逐个取出来", "fs": 28, "w": 1080}})

# 8 for 还是 while
S.append({"template": "table", "pad": 1.3, "lines": [
  L("girl", "那 while 还要用吗？"),
  L("boy", "要。看你要不要数圈数。"),
  L("girl", "怎么分呀？"),
  L("boy", "知道转几圈的用 for。看条件的用 while。")],
 "props": {"title": "什么时候用谁", "cols": ["情形", "用哪个", "例子"],
  "widths": [1.9, 1.0, 2.0], "rows": [
   {"cells": ["知道要转几圈", "for", "打印 1 到 100"], "hl": True},
   {"cells": ["不知道几次，等条件", "while", "密码问到达标"]},
   {"cells": ["从一排东西里逐个拿", "for", "遍历字符串"]}],
  "note": "别拿大炮打蚊子　也别拿勺子挖隧道", "scale": 0.9}})

# 9 星星塔
S.append({"template": "code", "pad": 1.2, "lines": [
  L("girl", "今天的游戏是什么呀？"),
  L("boy", "星星塔。第一行一颗。第五行五颗。"),
  L("girl", "一颗一颗摆上去吗？"),
  L("boy", "不用。星星乘几就是几颗。")],
 "props": {"file": "star.py", "tag": "Python",
  "lines": STAR, "note": "字符串乘几　就复制几份", "fs": 28, "w": 1020}})

# 10 1 加到 100
S.append({"template": "code", "pad": 1.2, "lines": [
  L("girl", "还能让它算数吗？"),
  L("boy", "能。从 1 加到 100。答案是 5050。"),
  L("girl", "一个个加要加一百次呀？"),
  L("boy", "循环替你加。你只管给起点和终点。")],
 "props": {"file": "sum100.py", "tag": "Python",
  "lines": SUM100, "note": "罐子写在循环外面　结尾那个数要写成 101", "fs": 28, "w": 1000}})

# 11 第 5 课小结
S.append({"template": "card", "pad": 1.5, "lines": [
  L("girl", "第五课记几句呀？"),
  L("boy", "四句。for 配 range。冒号加缩进。"),
  L("girl", "还有两句呢？"),
  L("boy", "range 五从零开始。包头不包尾。")],
 "props": {"title": "第 5 课 · 四句话", "items": [
  "for i in range(…)：冒号加四格缩进",
  "range(5) 从 0 数到 4",
  "包头不包尾，想数到 10 就写 11",
  "知道转几圈用 for，看条件用 while"],
  "foot": "口诀：包头不包尾　终点要加一"}})

# 12 第 6 课钩子
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "第六课学什么呀？"),
  L("boy", "两招组合拳。还要挑战九九表。"),
  L("girl", "组合拳是哪两招？"),
  L("boy", "break 和 continue。我们上节课见过一个。")],
 "props": {"lines": ["两招组合拳", "再战九九表"],
  "foot": "第六课：循环里面再放一个循环"}})

# 13 skip 与 break
S.append({"template": "code", "pad": 1.2, "lines": [
  L("girl", "先猜一个。遇到 3 跳过会输出什么？"),
  L("boy", "一二四五六。三不见了。"),
  L("girl", "那换成 break 呢？"),
  L("boy", "只剩一二。整个循环都关掉了。")],
 "props": {"file": "skip.py", "tag": "Python",
  "lines": SKIP, "note": "上面跳过 3　下面碰到 3 就走", "fs": 24, "w": 1000}})

# 14 continue 与 break
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "所以它俩差在哪儿？"),
  L("boy", "一个跳过这一轮。一个直接回家。"),
  L("girl", "回家就不回来了？"),
  L("boy", "对。整个循环都关了。后面的都不跑。")],
 "props": {"lines": ["continue 跳过", "break 下班"],
  "foot": "一个像跳过一格　一个像直接回家"}})

# 15 九九乘法表
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "九九乘法表怎么写呀？"),
  L("boy", "外面一层管行。里面一层管列。"),
  L("girl", "里面写到哪里为止？"),
  L("boy", "写到 i 加一。要包括 i 自己。")],
 "props": {"file": "table9.py", "tag": "Python",
  "lines": TABLE9, "note": "外层是行　内层是列　i 加一才是包头不包尾", "fs": 23, "w": 1290}})

# 16 内层 break
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "里面那层 break 能跳出去吗？"),
  L("boy", "只能跳出它自己这一层。"),
  L("girl", "外面那层不管它？"),
  L("boy", "对。外面的客厅还在开派对。")],
 "props": {"lines": ["内层 break", "只跳内层"],
  "foot": "想两层一起停，就加一个标记变量"}})

# 17 三个罐子
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "循环里要记东西怎么记？"),
  L("boy", "放罐子。一个计数。一个标记。"),
  L("girl", "标记是干嘛的？"),
  L("boy", "找到就写 True。找不到还是 False。", say="找到就写特鲁。找不到还是佛斯。")],
 "props": {"file": "jars.py", "tag": "Python",
  "lines": JARS, "note": "罐子先清零　找到才改口", "fs": 21, "w": 1210}})

# 18 幸运数字
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "今天的游戏是什么呀？"),
  L("boy", "找幸运数字。1 到 50 里找 7。"),
  L("girl", "怎么算幸运呀？"),
  L("boy", "七的倍数。个位是七。或者十位是七。")],
 "props": {"file": "lucky.py", "tag": "Python",
  "lines": LUCKY, "note": "三个条件用 or 连起来", "fs": 23, "w": 1310}})

# 19 鸡兔同笼
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "还有一个老题目吗？"),
  L("boy", "鸡兔同笼。三十五颗头。九十四只脚。"),
  L("girl", "这怎么用循环算呀？"),
  L("boy", "让鸡从零只试到三十五只。脚对上了就找到了。")],
 "props": {"file": "chicken.py", "tag": "Python",
  "lines": CHICKEN, "note": "数学列方程　程序一只一只试", "fs": 23, "w": 1310}})

# 20 三个罐子表
S.append({"template": "table", "pad": 1.3, "lines": [
  L("girl", "三个罐子都叫啥呀？"),
  L("boy", "计数。累加。标记。"),
  L("girl", "什么时候用哪个？"),
  L("boy", "问几个用计数。问一共多少用累加。问有没有用标记。")],
 "props": {"title": "三个罐子", "cols": ["罐子", "干嘛", "怎么写"],
  "widths": [1.0, 1.6, 1.4], "rows": [
   {"cells": ["计数", "有几个", "count += 1"]},
   {"cells": ["累加", "一共多少", "total += i"]},
   {"cells": ["标记", "有没有", "found = True"], "hl": True}],
  "note": "罐子先清零，再进循环", "scale": 0.95}})

# 21 第 6 课小结
S.append({"template": "card", "pad": 1.5, "lines": [
  L("girl", "第六课记几句呀？"),
  L("boy", "四句。continue 跳过。break 下班。"),
  L("girl", "还有两句呢？"),
  L("boy", "内层 break 只跳内层。两层变量别重名。")],
 "props": {"title": "第 6 课 · 四句话", "items": [
  "continue 跳过这一轮，break 关掉整个循环",
  "内层 break 只跳内层，外面照旧转",
  "外层 i 内层 j，两层别用同一个名字",
  "计数累加标记，三个罐子先进循环外清零"],
  "foot": "练手：九九表、幸运数字、鸡兔同笼"}})

# 22 结尾
S.append({"template": "outro", "pad": 1.5, "lines": [
  L("girl", "下一课学什么呀？"),
  L("boy", "学列表。想装多少装多少的收纳箱。"),
  L("girl", "能装不一样的东西吗？"),
  L("boy", "能。数字文字都能放进去。")],
 "props": {"lines": ["第 5–6 课：会数、会绕",
   "for · range · 嵌套循环",
   "下一课：想装多少装多少的列表"], "tag": "数"}})

(open("content/py56.json", "w", encoding="utf-8")
 .write(json.dumps(d, ensure_ascii=False, indent=2) + "\n"))
print("scenes", len(S), "lines", sum(len(x["lines"]) for x in S),
      "chars", sum(len(l["text"]) for x in S for l in x["lines"]))
