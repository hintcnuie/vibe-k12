# 《会摇骰子的售货机》第 9–10 课 · B 站投稿清单

成片：`out/py910/py910.mp4`（1920×1080 / 30fps / 5:52 / 21.5MB / H.264 High yuv420p tv range + AAC 44.1k 立体声 / faststart，md5 见 issue #19）
封面：`covers/py910/cover-bili-16x9.png`（1920×1080）、`covers/py910/preview-4x3.png`（站内 4:3 裁切预览）、`covers/py910/toutiao-16x9.png`（头条版备用）
剧本：`content/py910.json`（23 屏 92 句 1239 字，girl_ertong_mengmengbaobei + boy_hero，与第 1–8 课同一组音色、同一套版式、同一套台词规矩）
讲稿依据：`python-grade4-cpp-plan` 的 `lessons/第09课-列表综合与random.md`、`lessons/第10课-自定义函数.md`

## 一、标题（主推 + 备选）

主推（和封面同一句）：

> 会摇骰子的售货机｜四年级 Python 第 9–10 课：random、def 和 return

备选：

1. 同一段代码抄三遍？不如造台自动售货机
2. print 是喇叭，return 是快递盒：一分钟分清
3. randint 两头都包，range 不包
4. def 写配方，调用投币，return 出货

命名规则：系列统一「VIBE · K12」；标题第一次出现写全「Python」。`random`、`def`、`return` 在标题里保留原拼写。

## 二、封面

- 16:9 · 1920×1080；主标「会摇骰子的售货机」，副题「从 C++ 转学 Python · 四年级 / random → def → return」。
- 三枚 pill「摇骰子 / def 配方 / return 出货」，角标「第 9–10 课 · 随机与函数」，印章「摇」，底下一句「print 是喇叭，喊一声给你听；return 是快递盒，把结果递到你手上」。
- 沿用第 1–8 课同一张简笔画（笔记本 + 挥手机器人 + 灯泡），系列感一致；生成器 `tools/make_cover_py.py py910`（一套模板换文案）。

## 三、简介（直接粘贴）

```
第 9 课请来一位会碰运气的帮手 random，第 10 课造一台按一下就出货的自动售货机，还是哥哥妹妹一问一答。

以前的程序都很老实：你给它 10，它永远答 10。它不会碰运气。今天请一位随机大师进门，它叫 random，写在程序最上面：import random。

掷骰子只要一行：random.randint(1, 6)。这里有个和 range 正好相反的性格：range(1, 6) 不含 6，randint(1, 6) 两头都包，1 到 6 每个数都能掷到。

再来三个小把戏：random.choice(names) 是抓阄，从名单里随手抽一个；random.shuffle(names) 是洗牌，把原来的列表原地打乱；random.sample(names, 2) 是不重复地抽两个，得到一个新列表。注意 shuffle 洗完牌不还给你牌，它的返回值是 None，千万别写 names = random.shuffle(names)。

有了随机就能做游戏：骰子大战，你和电脑各摇一个比大小，if / elif / else 分输赢和平局；班级抽奖机，先用 len(names) 数一数，不够三个人就提醒「人数不够」，够了就 shuffle 取前三个或者 sample 抽三个，保证不重复。下次石头剪刀布，电脑的拳头也是这样用 choice 抽出来的。

第 10 课：如果同一段代码要写三遍，抄到第三遍手都酸了。聪明办法是造一台自动售货机——函数。用 def 写配方：def greet(name): 后面缩进四格。定义的时候它不会跑，你得叫它、也就是调用它，它才动，所以定义要写在调用前面。

想让它把结果交出来，就用 return。return 把结果交出去，可以用变量接住，也可以直接拿去算：add(10, 20) * 2。

全场最重要的区别：print 是喇叭，喊一声大家听见；return 是快递盒，把结果递到你手上。看这两个函数：x = add_print(3, 5)，屏幕上有 8，但 x 是 None；y = add_return(3, 5)，屏幕上什么都不显示，但 y 就是 8。想让结果接着算，一定要用 return；return 一执行，函数就立刻结束。

还有几件事：函数里新造的变量是私人抽屉，出了门就不认识，外面喊它会报 NameError。记住一句话：数据从参数进，结果从 return 出。默认参数 def greet(name="同学")，不传就用默认值，默认参数要放后面；也能指名道姓地传：greet(name="小红")，这叫关键字参数。

练手三个小函数：三角形面积 triangle_area(base, height) 返回底乘高除以二；判断偶数 is_even(n) 返回 n % 2 == 0；计算器 calc(a, b, op)，加减除各走一条路，除法之前先拦住除数为 0 的情况，直接 return 一句「除数不能是 0」，不认识的运算符返回「不支持这个运算符」。

最后把函数的三件事串起来：def 写配方，调用就是投币，return 是出货口，写一次，叫千次。

适合：四年级以上、学过 if 和循环的小朋友；也适合想把 C++ 换成 Python 的大人。不用装环境，跟着看就能懂。

工程与资料：https://github.com/hintcnuie/vibe-k12
讲稿原文：https://github.com/hintcnuie/python-grade4-cpp-plan
```

## 四、投稿页面选项

| 项目 | 填什么 |
|---|---|
| 分区 | 科技 → 计算机技术（B 站新版投稿页只有一级「科技数码」，系列统一选它） |
| 类型 | 自制 |
| 标签 | Python、少儿编程、random、函数、def、return、四年级、小学生编程、STEAM、C++ 对照（10 个，B 站上限 10） |
| 合集 | 「VIBE · K12 编程课」，第 5 集（第 1 集《两行代码，就能打招呼》、第 2 集《会挑路，也会绕圈》、第 3 集《它自己会数数》、第 4 集《想装多少装多少》） |
| 封面 | `cover-bili-16x9.png`（4:3 与 16:9 双比例同步） |
| 字幕 | 画面已烧字幕，**不要**开 B 站自动字幕 |
| 转载/二创 | 原创，禁止转载 |
| 定时发布 | 建议工作日 18:30–20:00 |
| 简介字数 | 上面那版约 1460 字，B 站上限 2000 字，够放 |

## 五、章节（粘进简介末尾）

```
00:00 开场：会摇骰子的售货机
00:16 程序不会自己碰运气
00:30 C++ 自己摇 vs Python random
00:46 掷骰子：randint 两头都包
01:00 choice 抓阄，shuffle 洗牌，sample 抽两个
01:17 shuffle 原地洗，返回 None
01:32 骰子大战
01:45 班级抽奖机
02:01 电脑的拳头：choice 抽一个
02:17 第 9 课四句话
02:33 第 10 课：造一台售货机
02:49 def 定义与调用
03:04 return 把结果交出来
03:19 print 是喇叭，return 是快递盒
03:34 add_print vs add_return
03:50 局部变量：私人抽屉
04:04 函数里生，函数里长
04:20 默认参数与关键字参数
04:34 小函数：面积与偶数
04:48 计算器函数 calc
05:04 函数三件事
05:19 第 10 课四句话
05:33 下一课：石头剪刀布
```

## 六、置顶评论

```
剧本、生成器和封面脚本都在 vibe-k12 仓库：content/py910.json、tools/gen_py910.py、tools/make_cover_py.py。
讲稿原文在 python-grade4-cpp-plan 的 lessons/第09课、第10课。
新手最容易卡的三处：shuffle 返回 None（别接返回值）、print 只显示 return 才交货（x = add_print(3, 5) 的 x 是 None）、局部变量出了函数就 NameError。
下一课是石头剪刀布，把判断、循环、列表、随机、函数全用上。
```

## 七、审核与合规提醒

- 片中只有代码与终端文字，无真人、无第三方素材；插图与封面为简笔画原创。
- 不出现购物链接、不引导加群；工程与原文链接只放简介。
- 纠音：`random` / `randint` / `choice` / `shuffle` / `sample` / `def` / `return` / `print` 直接念英文；`None` 念「None」；`NameError` 口播拆成「Name Error」；数字一律中文读法，代码卡只做画面，口播不逐字读。
- 配音为本地 Index TTS 合成童声，非真人；如需标注 AI 配音可在简介补一句（可选）。