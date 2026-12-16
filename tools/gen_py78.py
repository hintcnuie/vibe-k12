# 生成四年级 Python 第 7–8 课合集的剧本 content/py78.json
# 依据：python-grade4-cpp-plan 的 lessons/第07课-列表基础.md、
#       lessons/第08课-列表进阶.md（本地只读目录，不重复 clone）
# 台词规矩见 README「台词怎么写」：一句最多一个逗号、短句、英文与符号走 say
import json

def L(w, t, say=None, **kw):
    d = {"who": w, "text": t}
    if say:
        d["say"] = say
    d.update(kw)
    return d

CREATE = [
    {"t": "scores = [90, 85, 77]", "hl": True},
    {"t": "names = [\"小明\", \"小红\"]"},
    {"t": "mixed = [1, \"苹果\", True]"},
    {"t": ""},
    {"t": "print(scores[0])    # 90   下标从 0 开始"},
    {"t": "print(scores[-1])   # 77   最后一个"},
    {"t": "print(len(scores))  # 3    一共几个"}]

OOB = [
    {"t": "nums = [10, 20, 30]"},
    {"t": "print(nums[0])    # 10"},
    {"t": "print(nums[2])    # 30   下标最大就是 2", "hl": True},
    {"t": ""},
    {"t": "print(nums[3])    # IndexError!", "hl": True},
    {"t": "# 三个元素　最大下标是 2", "k": "c"}]

ADD = [
    {"t": "nums = [1, 2, 3]"},
    {"t": "nums.append(4)       # 排队：站到末尾", "hl": True},
    {"t": "nums.insert(1, 9)    # 插队：插到下标 1", "hl": True},
    {"t": "nums.extend([5, 6])  # 接上一串"},
    {"t": ""},
    {"t": "print(nums)  # [1, 9, 2, 3, 4, 5, 6]"}]

DELETE = [
    {"t": "nums = [10, 20, 30, 40]"},
    {"t": "nums.remove(20)     # 喊名字：删值，只删第一个", "hl": True},
    {"t": "last = nums.pop()   # 叫号：最后一位出门，还带礼物", "hl": True},
    {"t": "first = nums.pop(0) # 叫号：指定下标那位"},
    {"t": "del nums[0]         # 按座位号直接删"},
    {"t": "nums.clear()        # 一键清空：放学了"}]

LOOP_LIST = [
    {"t": "fruits = [\"苹果\", \"香蕉\", \"西瓜\"]"},
    {"t": ""},
    {"t": "for fruit in fruits:          # 直接拿元素", "hl": True},
    {"t": "    print(fruit)"},
    {"t": ""},
    {"t": "for i in range(len(fruits)):  # 编号 + 元素", "hl": True},
    {"t": "    print(i, fruits[i])"}]

COPY = [
    {"t": "a = [1, 2, 3]"},
    {"t": "b = a                 # 不是复制！是同一把钥匙", "hl": True},
    {"t": "b.append(4)"},
    {"t": "print(a)              # [1, 2, 3, 4]  a 也变了", "hl": True},
    {"t": ""},
    {"t": "c = a.copy()          # 复印一份（也能写 a[:]）", "hl": True},
    {"t": "c.append(5)"},
    {"t": "print(a, c)           # a 没变，c 多了一个 5"}]

FIND = [
    {"t": "treasures = [\"金币\", \"宝石\", \"藏宝图\", \"钥匙\"]"},
    {"t": "print(\"宝石\" in treasures)       # True", "hl": True},
    {"t": "print(\"水壶\" not in treasures)   # True"},
    {"t": "print(treasures.index(\"藏宝图\")) # 2", "hl": True},
    {"t": "print(treasures.count(\"金币\"))   # 1", "hl": True},
    {"t": "# index 找不到会报错　先用 in 问一声", "k": "c"}]

SORT = [
    {"t": "scores = [88, 95, 72, 95, 60]"},
    {"t": "scores.sort()                # [60, 72, 88, 95, 95]", "hl": True},
    {"t": "scores.sort(reverse=True)    # [95, 95, 88, 72, 60]", "hl": True},
    {"t": "scores.reverse()             # 整个倒过来"},
    {"t": ""},
    {"t": "scores = scores.sort()       # 千万别写！变成 None", "hl": True}]

SLICE = [
    {"t": "nums = [10, 20, 30, 40, 50]"},
    {"t": "print(nums[1:4])   # [20, 30, 40]        下标 1、2、3", "hl": True},
    {"t": "print(nums[:2])    # [10, 20]            从头切两块"},
    {"t": "print(nums[3:])    # [40, 50]            从 3 切到末尾"},
    {"t": "print(nums[-2:])   # [40, 50]            最后两块"},
    {"t": "print(nums[::2])   # [10, 30, 50]        隔一个取一个"},
    {"t": "print(nums[::-1])  # [50, 40, 30, 20, 10] 倒着走", "hl": True}]

GRID = [
    {"t": "grid = [[1, 2, 3],"},
    {"t": "        [4, 5, 6]]"},
    {"t": ""},
    {"t": "print(grid[1][2])   # 6：第 2 行第 3 列", "hl": True},
    {"t": "grid[0][1] = 20     # 改第 1 行第 2 列"},
    {"t": "print(grid[0])      # [1, 20, 3]"}]

KEEP = [
    {"t": "nums = [3, 5, 8, 10]"},
    {"t": "# 错：一边 for 一边 remove，会漏人", "k": "c"},
    {"t": ""},
    {"t": "kept = []                 # 新箱子：装要留的", "hl": True},
    {"t": "for x in nums:"},
    {"t": "    if x % 2 != 0:"},
    {"t": "        kept.append(x)"},
    {"t": "nums = kept"},
    {"t": "print(nums)   # [3, 5]", "hl": True}]

d = {"meta": {"id": "py78",
  "title": "想装多少装多少：四年级 Python 第 7–8 课",
  "subtitle": "列表 → 下标 → 增删 → 排序 → 切片",
  "fps": 30, "width": 1920, "height": 1080, "theme": "kids",
  "lead_in": 0.8, "tail": 3.0, "subtitles": True,
  "speakers": {"girl": "妹妹", "boy": "哥哥"},
  "bgm_gain": 0.085, "bgm_seed": 54},
 "voices": {"girl": {"engine": "index", "name": "girl_ertong_mengmengbaobei", "speed": 1.0, "duration_factor": 1.0},
            "boy": {"engine": "index", "name": "boy_hero", "speed": 1.0, "duration_factor": 1.0}},
 "scenes": []}

S = d["scenes"]

# 0 封面
S.append({"template": "cover", "pad": 1.4, "lines": [
  L("girl", "今天的箱子能装好多东西吗？"),
  L("boy", "能。想装多少装多少。"),
  L("girl", "它有名字吗？"),
  L("boy", "它叫列表。能变大也能变小。")],
 "props": {"kicker": "vibe 知识 · Python 星球 · 第 7–8 课",
  "title": "想装多少装多少",
  "sub": "从 C++ 转学 Python · 四年级<br>列表 → 下标 → 增删 → 切片",
  "seal": "装", "corner": "VIBE · K12 · PYTHON 第 7–8 课",
  "art": "assets/images/py-art.png", "size": 54}})

# 1 变量 vs 列表
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "以前的变量能装几个呀？"),
  L("boy", "一个格子。放了十就放不了别的。"),
  L("girl", "那今天这个呢？"),
  L("boy", "魔法收纳箱。想装多少装多少。")],
 "props": {"lines": ["一个格子放一个", "列表是一个收纳箱"],
  "foot": "a = 10 只能装一个　列表 items = [1, 2, 3, 4, 5]"}})

# 2 C++ 数组 vs Python 列表
S.append({"template": "compare", "pad": 1.0, "lines": [
  L("girl", "C++ 不是有数组吗？"),
  L("boy", "对。数组出生就定好了长度。"),
  L("girl", "想再加一个怎么办呀？"),
  L("boy", "换个更大的。把东西一个个搬过去。")],
 "props": {"left": {"title": "C++ · 定长数组", "items": [
   "出生就定好长度", "多一个位子都不行", "想加就得搬家"]},
  "right": {"title": "Python · 列表", "items": [
   "像橡皮筋书包", "塞进去就变大", "还能混装不同类型"]}}})

# 3 创建与下标
S.append({"template": "code", "pad": 1.2, "lines": [
  L("girl", "列表怎么写呀？"),
  L("boy", "方括号。把东西用逗号隔开装进去。"),
  L("girl", "不能写花括号吧？"),
  L("boy", "不能。花括号在 Python 里另外有用。")],
 "props": {"file": "list_basic.py", "tag": "Python",
  "lines": CREATE, "note": "方括号　下标从 0 开始　len 数个数", "fs": 27, "w": 1180}})

# 4 负下标
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "负下标是什么呀？"),
  L("boy", "从后门进。负一就是最后一个。"),
  L("girl", "那不用算长度了？"),
  L("boy", "对。直接写负一。别再减一了。")],
 "props": {"lines": ["负下标从后门进", "-1 就是最后一个"],
  "foot": "scores[-1] → 77　　scores[-2] → 85"}})

# 5 下标越界
S.append({"template": "code", "pad": 1.2, "lines": [
  L("girl", "下标写大了会怎样？"),
  L("boy", "三个元素的列表。最大下标是二。"),
  L("girl", "写三呢？"),
  L("boy", "它会报 Index Error。别贪心。", say="它会报 Index Error。别贪心。")],
 "props": {"file": "oops.py", "tag": "Python",
  "lines": OOB, "note": "下标从 0 数　三个元素最大就是 2", "fs": 26, "w": 1040}})

# 6 append / insert
S.append({"template": "code", "pad": 1.2, "lines": [
  L("girl", "怎么往箱子里放东西呀？"),
  L("boy", "append 是排队。新来的站到最后。"),
  L("girl", "想插队呢？"),
  L("boy", "用 insert。告诉它插第几个。")],
 "props": {"file": "add.py", "tag": "Python",
  "lines": ADD, "note": "append 排队站末尾　insert 插队报下标", "fs": 24, "w": 1280}})

# 7 remove / pop / del
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "那怎么请出去呀？"),
  L("boy", "remove 是喊名字。只删第一个。"),
  L("girl", "pop 呢？"),
  L("boy", "pop 是叫号。出门还塞给你小礼物。")],
 "props": {"lines": ["remove 喊名字", "pop 叫号带礼物"],
  "foot": "remove 按值删（只删第一个）　pop 按下标删并返回它"}})

# 8 删除代码
S.append({"template": "code", "pad": 1.2, "lines": [
  L("girl", "还有更直接的吗？"),
  L("boy", "del 按座位号删。clear 一键清空。"),
  L("girl", "清空就是放学呀？"),
  L("boy", "对。全走了。箱子还在。")],
 "props": {"file": "delete.py", "tag": "Python",
  "lines": DELETE, "note": "remove 按值　pop 和 del 按下标", "fs": 23, "w": 1310}})

# 9 遍历列表
S.append({"template": "code", "pad": 1.2, "lines": [
  L("girl", "怎么把箱子里的东西一个个拿出来？"),
  L("boy", "for fruit in fruits。一个一个拿。"),
  L("girl", "想要编号呢？"),
  L("boy", "那就用 range。配上 len。")],
 "props": {"file": "loop_list.py", "tag": "Python",
  "lines": LOOP_LIST, "note": "直接拿元素　或者下标加元素都要会", "fs": 26, "w": 1180}})

# 10 大坑 b = a
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "最后的大坑来了。b 等于 a 是复制吗？"),
  L("boy", "不是双胞胎。是同一个人两个外号。"),
  L("girl", "我改了 b 会怎样？"),
  L("boy", "a 也跟着变。因为开的是同一个箱子。")],
 "props": {"lines": ["b = a 不是复制", "是同一个箱子两把钥匙"],
  "foot": "b.append(4) → 打印 a 也多了个 4"}})

# 11 copy
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "那真要复制怎么办？"),
  L("boy", "用 copy。或者写 a 方括号。"),
  L("girl", "新箱子改了就互不影响了？"),
  L("boy", "对。那才是复印了一份。")],
 "props": {"file": "copy.py", "tag": "Python",
  "lines": COPY, "note": "a.copy() 或 a[:] 才是复印", "fs": 23, "w": 1310}})

# 12 第 7 课小结
S.append({"template": "card", "pad": 1.5, "lines": [
  L("girl", "第七课记几句呀？"),
  L("boy", "四句。方括号。下标从零。还能变长。"),
  L("girl", "还有呢？"),
  L("boy", "负下标从后门进。copy 才是复印。")],
 "props": {"title": "第 7 课 · 四句话", "items": [
  "列表用方括号，下标从 0 数，能变长",
  "负下标从后门进，-1 就是最后一个",
  "remove 删值只删第一个，pop 叫号带礼物",
  "b = a 不是复制，copy 才是复印"],
  "foot": "口诀：方括号　从 0 数　能变长"}})

# 13 第 8 课钩子
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "第八课学什么呀？"),
  L("boy", "给收纳箱升级三项技能。"),
  L("girl", "哪三项呀？"),
  L("boy", "找东西。排队。还有切蛋糕。")],
 "props": {"lines": ["给收纳箱升三级", "找东西、排队、切蛋糕"],
  "foot": "第八课：in → sort → 切片"}})

# 14 in / index / count
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "怎么知道箱子里有没有宝石？"),
  L("boy", "写 in。像门禁刷卡。有就放你进。"),
  L("girl", "知道它在第几个呢？"),
  L("boy", "用 index。找不到会报错。先 in 再 index。"),
  L("girl", "count 是干嘛的？"),
  L("boy", "点名。数一数这个名字来了几次。")],
 "props": {"file": "find.py", "tag": "Python",
  "lines": FIND, "note": "in 先问　index 再找　count 点名", "fs": 22, "w": 1310}})

# 15 sort 的坑
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "排队怎么排呀？"),
  L("boy", "sort 从小到大。加 reverse 就从大到小。"),
  L("girl", "写成 scores 等于 scores.sort() 呢？"),
  L("boy", "完了。列表变成 None 了。哭都来不及。")],
 "props": {"lines": ["sort 原地排", "别接返回值"],
  "foot": "scores.sort() 直接排　scores = scores.sort() → None"}})

# 16 sort / reverse
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "它不给你新列表吗？"),
  L("boy", "不给。自己站那儿不动。让它自己排。"),
  L("girl", "reverse 呢？"),
  L("boy", "整个队倒过来。跟大小没关系。")],
 "props": {"file": "sort.py", "tag": "Python",
  "lines": SORT, "note": "sort 原地排　返回 None　reverse 整个倒过来", "fs": 23, "w": 1310}})

# 17 切片
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "切蛋糕是什么呀？"),
  L("boy", "切片。从第几个切到第几个。"),
  L("girl", "1 到 4 是几块呀？"),
  L("boy", "下标一二三。三块。含头不含尾。"),
  L("girl", "最帅气的是哪一刀？"),
  L("boy", "倒着走。两个冒号负一。整个反过来。")],
 "props": {"file": "slice.py", "tag": "Python",
  "lines": SLICE, "note": "含头不含尾　切下来是新列表", "fs": 21, "w": 1320}})

# 18 二维列表
S.append({"template": "code", "pad": 1.2, "lines": [
  L("girl", "列表里还能再放列表吗？"),
  L("boy", "能。像一栋教学楼。两个方括号。"),
  L("girl", "第一层第二间怎么写？"),
  L("boy", "先找楼层。再找房间。别写逗号。")],
 "props": {"file": "grid.py", "tag": "Python",
  "lines": GRID, "note": "两个方括号　先楼层后房间", "fs": 26, "w": 1060}})

# 19 别边遍历边删
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "想把偶数删掉怎么办呀？"),
  L("boy", "别一边遍历一边删。会漏人。"),
  L("girl", "那怎么删？"),
  L("boy", "拿个新箱子。把要留的放进去。最后换回来。")],
 "props": {"file": "keep.py", "tag": "Python",
  "lines": KEEP, "note": "别边遍历边 remove　新建一个列表装要留的", "fs": 23, "w": 1180}})

# 20 四个小助手表
S.append({"template": "table", "pad": 1.3, "lines": [
  L("girl", "有没有现成的帮手呀？"),
  L("boy", "有。sum 求和。max 最大。min 最小。"),
  L("girl", "求平均分呢？"),
  L("boy", "加起来再除以个数。一句话搞定。")],
 "props": {"title": "四个小助手", "cols": ["助手", "干嘛", "例子"],
  "widths": [1.0, 1.5, 1.7], "rows": [
   {"cells": ["sum", "加起来", "sum(scores)"]},
   {"cells": ["max / min", "找最大最小", "max(scores)"]},
   {"cells": ["len", "数个数", "len(scores)"], "hl": True},
   {"cells": ["平均分", "总和 ÷ 个数", "sum / len"]}],
  "note": "循环累加的本事也别丢　工具和基本功都要有", "scale": 0.92}})

# 21 第 8 课小结
S.append({"template": "card", "pad": 1.5, "lines": [
  L("girl", "第八课记几句呀？"),
  L("boy", "四句。in 先问。index 再找。"),
  L("girl", "还有呢？"),
  L("boy", "sort 原地排。切片含头不含尾。")],
 "props": {"title": "第 8 课 · 四句话", "items": [
  "in 先问一句，index 再找位置",
  "sort 原地排，返回值是 None",
  "切片含头不含尾，[::-1] 倒着走",
  "别边遍历边删，拿新箱子装要留的"],
  "foot": "练手：猜宝藏、成绩排行榜"}})

# 22 结尾
S.append({"template": "outro", "pad": 1.5, "lines": [
  L("girl", "下一课学什么呀？"),
  L("boy", "请一位重量级嘉宾。它叫 random。"),
  L("girl", "它很厉害吗？"),
  L("boy", "它能掷骰子。让程序学会碰运气。")],
 "props": {"lines": ["第 7–8 课：装得下、找得到、切得开",
   "列表 · 下标 · 排序 · 切片",
   "下一课：random 掷骰子"], "tag": "装"}})

(open("content/py78.json", "w", encoding="utf-8")
 .write(json.dumps(d, ensure_ascii=False, indent=2) + "\n"))
print("scenes", len(S), "lines", sum(len(x["lines"]) for x in S),
      "chars", sum(len(l["text"]) for x in S for l in x["lines"]))