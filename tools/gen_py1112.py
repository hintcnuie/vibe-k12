# 生成四年级 Python 第 11–12 课合集的剧本 content/py1112.json
# 依据：python-grade4-cpp-plan 的 lessons/第11课-综合项目-石头剪刀布.md、
#       lessons/第12课-结业项目-数字猜谜.md（本地只读目录，不重复 clone）
# 台词规矩见 README「台词怎么写」：一句最多一个逗号、短句、英文与符号走 say
import json

def L(w, t, say=None, **kw):
    d = {"who": w, "text": t}
    if say:
        d["say"] = say
    d.update(kw)
    return d

ONE = [
    {"t": "player = input(\"出拳：石头 剪刀 布：\")"},
    {"t": "computer = random.choice([\"石头\", \"剪刀\", \"布\"])"},
    {"t": "print(\"电脑出了：\", computer)"},
    {"t": "if player == computer:"},
    {"t": "    print(\"平局！\")"},
    {"t": "elif (player == \"石头\" and computer == \"剪刀\") or \\", "hl": True},
    {"t": "     (player == \"剪刀\" and computer == \"布\") or \\"},
    {"t": "     (player == \"布\" and computer == \"石头\"):"},
    {"t": "    print(\"你赢了！\")", "hl": True},
    {"t": "else:"},
    {"t": "    print(\"你输了！\")"}]

LOOP = [
    {"t": "choices = [\"石头\", \"剪刀\", \"布\"]"},
    {"t": "while True:"},
    {"t": "    player = input(\"出拳，或输入 q 退出：\")"},
    {"t": "    if player == \"q\":              # 退出判断放最前", "hl": True},
    {"t": "        break"},
    {"t": "    if player not in choices:      # 乱写的不要", "hl": True},
    {"t": "        print(\"只能出石头、剪刀、布哦\")"},
    {"t": "        continue"},
    {"t": "    computer = random.choice(choices)"}]

SCORE = [
    {"t": "win = 0"},
    {"t": "lose = 0"},
    {"t": "draw = 0"},
    {"t": "if player == computer:"},
    {"t": "    draw += 1                    # 平局 +1"},
    {"t": "elif (player == \"石头\" and computer == \"剪刀\") or \\"},
    {"t": "     (player == \"剪刀\" and computer == \"布\") or \\"},
    {"t": "     (player == \"布\" and computer == \"石头\"):"},
    {"t": "    win += 1                     # 你赢 +1", "hl": True},
    {"t": "else:"},
    {"t": "    lose += 1                    # 你输 +1"},
    {"t": "print(\"战绩：赢\", win, \"输\", lose, \"平\", draw)", "hl": True}]

GUESS1 = [
    {"t": "answer = random.randint(1, 100)"},
    {"t": "count = 0"},
    {"t": "while True:"},
    {"t": "    guess = int(input(\"猜 1 到 100：\"))"},
    {"t": "    count += 1"},
    {"t": "    if guess > answer:"},
    {"t": "        print(\"大了，再想想！\")"},
    {"t": "    elif guess < answer:"},
    {"t": "        print(\"小了，再想想！\")"},
    {"t": "    else:"},
    {"t": "        print(\"猜对了！用了\", count, \"次\")", "hl": True},
    {"t": "        break"}]

GUESS2 = [
    {"t": "guessed = False           # 标记变量：猜中了吗"},
    {"t": "while count < 7:          # 最多七次"},
    {"t": "    guess = int(input(\"再猜一个：\"))"},
    {"t": "    count += 1"},
    {"t": "    if guess == answer:    # 大了小了和版本1一样"},
    {"t": "        print(\"猜对了！用了\", count, \"次\")"},
    {"t": "        guessed = True     # 猜中：插上小旗子", "hl": True},
    {"t": "        break"},
    {"t": "if not guessed:", "hl": True},
    {"t": "    print(\"机会用完！答案是\", answer)"}]

BINARY = [
    {"t": "answer = random.randint(1, 1000)"},
    {"t": "low = 1"},
    {"t": "high = 1000"},
    {"t": "while low <= high:"},
    {"t": "    guess = (low + high) // 2    # 每次猜中间", "hl": True},
    {"t": "    print(\"电脑猜：\", guess)"},
    {"t": "    if guess > answer:"},
    {"t": "        high = guess - 1         # 大了：右边的不要"},
    {"t": "    elif guess < answer:"},
    {"t": "        low = guess + 1          # 小了：左边的不要"},
    {"t": "    else:"},
    {"t": "        print(\"猜对了！\")"},
    {"t": "        break"}]

d = {"meta": {"id": "py1112",
  "title": "会猜拳还会猜数：四年级 Python 第 11–12 课",
  "subtitle": "综合项目 → 结业作品",
  "fps": 30, "width": 1920, "height": 1080, "theme": "kids",
  "lead_in": 0.8, "tail": 3.0, "subtitles": True,
  "speakers": {"girl": "妹妹", "boy": "哥哥"},
  "bgm_gain": 0.085, "bgm_seed": 56},
 "voices": {"girl": {"engine": "index", "name": "girl_ertong_mengmengbaobei", "speed": 1.0, "duration_factor": 1.0},
            "boy": {"engine": "index", "name": "boy_hero", "speed": 1.0, "duration_factor": 1.0}},
 "scenes": []}

S = d["scenes"]

# 0 封面
S.append({"template": "cover", "pad": 1.4, "lines": [
  L("girl", "最后一课了。我们要做什么呀？"),
  L("boy", "做两个能玩的小游戏。"),
  L("girl", "哪两个呀？"),
  L("boy", "石头剪刀布。还有数字猜谜。")],
 "props": {"kicker": "vibe 知识 · Python 星球 · 第 11–12 课",
  "title": "会猜拳，还会猜数",
  "sub": "从 C++ 转学 Python · 四年级<br>综合项目 → 结业作品",
  "seal": "毕", "corner": "VIBE · K12 · PYTHON 第 11–12 课",
  "art": "assets/images/py-art.png", "size": 54}})

# 1 需求分析
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "做游戏第一步是什么？"),
  L("boy", "先把要做的想清楚。"),
  L("girl", "石头剪刀布要想什么？"),
  L("boy", "你出拳。电脑出拳。然后比输赢。")],
 "props": {"lines": ["先别急着写代码", "先把要做的想清楚"],
  "foot": "输入：石头 剪刀 布 或 q　处理：出拳比输赢　输出：结果和战绩"}})

# 2 版本 1：只玩一局
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "先做最简单的版本吧。"),
  L("boy", "好。只玩一局。你出拳。电脑也出。"),
  L("girl", "电脑的拳从哪儿来？"),
  L("boy", "用 choice。从石头剪刀布里抽一个。")],
 "props": {"file": "one_round.py", "tag": "Python",
  "lines": ONE, "note": "先写平局　再写赢的三句　剩下都是输", "fs": 21, "w": 1300}})

# 3 赢的三种情况
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "赢不止一种情况吧？"),
  L("boy", "对。石头砸剪刀。剪刀剪布。布包石头。"),
  L("girl", "三种都要写吗？"),
  L("boy", "用 or 连起来。一行太长就用反斜杠。")],
 "props": {"lines": ["平局先写", "赢的三句用 or 连"],
  "foot": "石头赢剪刀　剪刀赢布　布赢石头　剩下都是输"}})

# 4 版本 2：while + q + continue
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "只能玩一局不过瘾。"),
  L("boy", "那就套一个 while True。一直玩。"),
  L("girl", "怎么退出呀？"),
  L("boy", "输入 q。马上 break。")],
 "props": {"file": "play_loop.py", "tag": "Python",
  "lines": LOOP, "note": "q 先判断　不在名单就 continue 重新问", "fs": 23, "w": 1260}})

# 5 版本 3：计分
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "我还想记战绩。"),
  L("boy", "那就要三个计分板。赢。输。平。"),
  L("girl", "每局都报一次吗？"),
  L("boy", "对。退出以后再来一个总结算。")],
 "props": {"file": "score.py", "tag": "Python",
  "lines": SCORE, "note": "三个计分板各加各的　最后一起打印", "fs": 21, "w": 1300}})

# 6 调试：固定电脑
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "怎么知道程序有没有写对呀？"),
  L("boy", "测试时把电脑固定成石头。"),
  L("girl", "然后呢？"),
  L("boy", "你出三种拳各试一次。都对才行。")],
 "props": {"lines": ["测游戏先让电脑不动", "把拳头固定成石头"],
  "foot": "固定成石头测三种输入　程序停不下来就查 break"}})

# 7 升级：三局两胜
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "能改成三局两胜吗？"),
  L("boy", "能。把 while True 换掉。"),
  L("girl", "换成什么？"),
  L("boy", "只要还没人赢两局。就继续比。")],
 "props": {"lines": ["三局两胜", "赢够两局就收工"],
  "foot": "while win < 2 and lose < 2:　平局不算数"}})

# 8 第 11 课小结
S.append({"template": "card", "pad": 1.5, "lines": [
  L("girl", "第十一课记几句呀？"),
  L("boy", "四句。先想需求。再写中文步骤。"),
  L("girl", "还有呢？"),
  L("boy", "q 退出放最前。测游戏先固定电脑。")],
 "props": {"title": "第 11 课 · 四句话", "items": [
  "先写清需求，再写中文步骤",
  "q 退出放最前，乱写就 continue",
  "平局先写，赢的三种用 or 连",
  "测游戏先把电脑拳头固定成石头"],
  "foot": "升级：三局两胜　玩家积分　蜥蜴斯波克"}})

# 9 第 12 课钩子
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "第十二课我们玩什么？"),
  L("boy", "电脑心里想一个数。你来猜。"),
  L("girl", "它会告诉我大了还是小了吗？"),
  L("boy", "会。猜对了它才结束。")],
 "props": {"lines": ["电脑心里想个数", "你猜，它说大了小了"],
  "foot": "answer = random.randint(1, 100)"}})

# 10 版本 1：猜对为止
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "答案怎么藏呀？"),
  L("boy", "randint 一到一百。放进 answer。"),
  L("girl", "什么时候结束？"),
  L("boy", "猜对了就 break。别忘了数次数。")],
 "props": {"file": "guess_v1.py", "tag": "Python",
  "lines": GUESS1, "note": "大了／小了／猜对了　三选一", "fs": 22, "w": 1180}})

# 11 input 是文字
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "为什么外面要套一个 int 呀？"),
  L("boy", "input 拿回来的是文字。不能比大小。"),
  L("girl", "不套会怎样？"),
  L("boy", "十比九还小。因为它在按字一个个比。")],
 "props": {"lines": ["input 拿回来的是文字", "套上 int 才是数字"],
  "foot": "\"10\" < \"9\" 居然是真的　int(\"10\") > 9 才是对的"}})

# 12 标记变量
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "为什么不能直接问用完没呀？"),
  L("boy", "因为可能是猜中的。也可能是用完的。"),
  L("girl", "那怎么分清？"),
  L("boy", "拿面小旗子。猜中就插上。")],
 "props": {"lines": ["标记变量像一面小旗", "猜中就把它插上"],
  "foot": "guessed = False 起步　猜中改 True　最后 if not guessed 公布答案"}})

# 13 版本 2：限次数
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "能不能只给七次机会？"),
  L("boy", "能。while 后面写 count 小于七。"),
  L("girl", "机会用完还没猜中呢？"),
  L("boy", "看小旗子。没插上就公布答案。")],
 "props": {"file": "guess_v2.py", "tag": "Python",
  "lines": GUESS2, "note": "大了小了照抄版本1　重点是小旗子 guessed", "fs": 24, "w": 1200}})

# 14 二分法
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "七次真的够猜一百个数吗？"),
  L("boy", "够。每次猜中间的数。"),
  L("girl", "为什么呀？"),
  L("boy", "一次砍掉一半。七次只剩一个。")],
 "props": {"lines": ["每次猜中间的数", "一次砍掉一半"],
  "foot": "2 的 7 次方是 128　比 100 大　所以七次必中"}})

# 15 版本 3：电脑猜 1 到 1000
S.append({"template": "code", "pad": 1.3, "lines": [
  L("girl", "那猜一千个数要几次？"),
  L("boy", "十次。二的十次方是一千零二十四。"),
  L("girl", "让电脑猜给我们看吧。"),
  L("boy", "好。它每次取中间。范围越缩越小。")],
 "props": {"file": "binary.py", "tag": "Python",
  "lines": BINARY, "note": "low 和 high 夹住范围　每次砍一半", "fs": 21, "w": 1220}})

# 16 开发方法
S.append({"template": "statement", "pad": 1.2, "lines": [
  L("girl", "做这么长的程序有秘诀吗？"),
  L("boy", "有。先做最小的版本。能跑通再说。"),
  L("girl", "然后呢？"),
  L("boy", "一次只加一个功能。加完就测一遍。")],
 "props": {"lines": ["先跑通最小的一版", "一次只加一个功能"],
  "foot": "版本1 单局 → 版本2 循环 → 版本3 计分 → 升级三局两胜"}})

# 17 十二课本领清单
S.append({"template": "table", "pad": 1.4, "lines": [
  L("girl", "十二课学下来。我们都会什么了？"),
  L("boy", "会说话。会做决定。会转圈圈。"),
  L("girl", "还有呢？"),
  L("boy", "会装东西。会碰运气。还会造机器。")],
 "props": {"title": "十二课本领清单", "cols": ["本领", "学过的东西"],
  "widths": [1.0, 2.4], "rows": [
   {"cells": ["开口说话", "print、input 与 int"]},
   {"cells": ["做决定", "if、elif 与 else"]},
   {"cells": ["转圈圈", "while、for 与 range"]},
   {"cells": ["装东西", "列表、增删、排序、切片"]},
   {"cells": ["碰运气", "random、choice、shuffle"]},
   {"cells": ["造机器", "def、return 与参数"], "hl": True}],
  "note": "恭喜毕业　接下来是图形和字典的新大陆", "scale": 0.9}})

# 18 第 12 课小结
S.append({"template": "card", "pad": 1.5, "lines": [
  L("girl", "第十二课记几句呀？"),
  L("boy", "四句。先想需求。再一版一版加功能。"),
  L("girl", "还有呢？"),
  L("boy", "input 要套 int。二分法每次猜中间。")],
 "props": {"title": "第 12 课 · 四句话", "items": [
  "先想需求，再一版一版加功能",
  "input 拿到的是文字，要算先 int",
  "标记变量：猜中翻 True，用完看旗子",
  "每次猜中间，二分法七次必中 100"],
  "foot": "练手：记录猜过的数　再来一局　选难度"}})

# 19 结尾
S.append({"template": "outro", "pad": 1.5, "lines": [
  L("girl", "十二课都学完了。接下来学什么呀？"),
  L("boy", "学画图。还学字典。新大陆多着呢。"),
  L("girl", "那我们毕业了吗？"),
  L("boy", "毕业了。你也会写会玩的小游戏了。")],
 "props": {"lines": ["第 11–12 课：两个毕业作品",
   "石头剪刀布 · 数字猜谜",
   "下一站：turtle 图形和字典"], "tag": "毕"}})

(open("content/py1112.json", "w", encoding="utf-8")
 .write(json.dumps(d, ensure_ascii=False, indent=2) + "\n"))
print("scenes", len(S), "lines", sum(len(x["lines"]) for x in S),
      "chars", sum(len(l["text"]) for x in S for l in x["lines"]))