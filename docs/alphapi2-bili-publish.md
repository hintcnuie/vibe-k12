# 《让 25 颗小灯说出 HELLO》第 1 课 · B 站投稿清单（v5）

成片：`out/alphapi2/alphapi2.mp4`（1920×1080 / 30fps / 378.6s = 6:19 / 26.2MB / H.264 High yuv420p tv range + AAC 44.1k 立体声 / faststart，md5 `7403972483bea3a28c3649468df42478`）
封面：`covers/alphapi2/cover-bili-16x9.png`（B 站 16:9，1920×1080）、`covers/alphapi2/preview-4x3.png`（站内 4:3 裁切预览，投稿仍上传 16:9）
剧本：`content/alphapi2.json`（18 屏 76 句，girl_ertong_mengmengbaobei + boy_hero，与第一期同一组音色、同一套版式）
改写依据：`alpha-pi-one-s-port-report/kids-science/01-如何在AlphaPi-Zero上显示Hello.md`

## 一、标题（主推 + 备选）

主推（和封面同一句，钩子落在“小灯怎么说话”）：

> 九行代码，让 25 颗小灯滚出 HELLO｜AlphaPi Zero 第 1 课

备选：

1. 25 颗小灯怎么拼出字母？跟着小学生看懂点阵
2. 写清单 → 送进 main.py → 重启它跑｜AlphaPi Zero 第 1 课
3. 一块板子怎么把代码吃进去：三步送进去，它就自己滚
4. 小学生也能上板：让灯滚出 HELLO，只要九行

命名规则：标题里第一次出现写全「AlphaPi」或「AlphaPi Zero」；字幕/配音念「阿尔法派」「阿尔法派 zero」（zero 保留英文读音）。不要写成「Alpha Pi STEM」，那是板子丝印上的字，不是产品名。

## 二、封面

- 16:9 · 1920×1080；文字和板子实拍都在居中 1440 安全区（站内缩略图会按 4:3 裁切，`preview-4x3.png` 就是裁切后的样子）。
- 文案：`让 25 颗小灯 / 说出 HELLO` + `VIBE · K12 · AlphaPi 第 1 课`，右侧真板实拍（点阵亮着 H），角标「第 1 课 · 显示 HELLO」，印章「灯」。
- 与第一期封面同模板（`tools/make_cover_alphapi2.py`），系列感一致。
- **改片不改封面**：v5 只删了屏、台词没动骨架，封面文案和标题都不用改。

## 三、简介（直接粘贴）

```
第 1 课：不讲原理，先把一块板子弄亮。

AlphaPi Zero（念「阿尔法派 zero」）脸上有 25 颗小灯，排成 5 行 5 列。一个字母，其实就是一张格子图：格子上哪个点该亮，就点亮哪颗灯。把几张小格子图连起来快速播放，看起来就是字在往前走——像一列小火车。

这一期只做一件事：让它滚出 HELLO。九行代码，一行一件事：
1 import time 借个计时器　2 import controlBoard as cb 借控制工具箱、起个小名
3 from basic import DataStruct 借打包机　5 hello = DataStruct("HELLO").StringValue() 把 HELLO 打包成板子认识的信号
7–9 while True: 滚一次字 → 睡 3.5 秒 → 再滚一遍

然后是三步送进去：
· 插 USB 线（板子没有屏幕，插上就醒）
· ls /dev/cu.usbmodemAlphaPi* 找门牌号（电脑上可能还插着鼠标、U 盘，得认人）
· conda activate alphapi + python code/host/deploy_c3.py code/board/hello_only_c3.py

那条命令背后干了四件事：连拍三下 Ctrl-C 让板子安静 → 开一条不用回话的紧急通道 → 把整个文件写成 main.py → 重启。所以它断电再上电，第一件事还是读 main.py，你的字还在。

三个「为什么」也讲了：为什么要 while True（不写它，滚完一圈就停）、为什么是异步的（喊一声就转身走，不站着等那三秒半）、为什么是 3.5 秒（试出来的，不是课本规定，太短会打架，太长会空着）。最后给了三条排查法和一个课后小任务：把 HELLO 换成自己的名字。

适合：小学中高年级；也适合刚摸 ESP32、MicroPython 的大人。全程哥哥妹妹一问一答，不用买板子也能看懂。

工程与资料：https://github.com/hintcnuie/vibe-k12
本课原文与全部插图：https://github.com/hintcnuie/alpha-pi-one-s-port-report
```

## 四、投稿页面选项

| 项目 | 填什么 |
|---|---|
| 分区 | 科技 → 计算机技术（系列统一走这条；也可投 知识 → 科学科普） |
| 类型 | 自制 |
| 标签 | 单片机、MicroPython、ESP32、AlphaPi、Python、点阵、小学生编程、STEAM（8 个，B 站上限 10） |
| 合集 | 「AlphaPi 上板说明书」，第 2 集（第 1 集《给小学生介绍 AlphaPi》） |
| 封面 | `cover-bili-16x9.png` |
| 字幕 | 画面已烧字幕，**不要**开 B 站自动字幕 |
| 转载/二创 | 原创，禁止转载 |
| 定时发布 | 建议工作日 18:30–20:00 |
| 简介字数 | 上面那版约 930 字，B 站上限 2000 字，够放 |

## 五、章节（粘进简介末尾就会自动出章节条）

```
00:01 开场：脸上怎么有这么多灯
00:18 板上一共有谁
00:40 一个字 = 一张格子图
01:02 像一列小火车
01:32 那份清单，九行
01:44 ① 先借三样工具
02:11 ② 把 HELLO 装进格子
02:38 ③ 循环、喊一声、等一会儿
03:08 为什么是三点五秒
03:25 三步送进板子
03:45 打开终端，认准门牌号
04:04 屏幕跳出三行
04:22 那条命令做了四件事
04:47 它凭什么一直滚
05:08 改一个字，再送一遍
05:30 没成功？先查三条
05:45 口袋里装进了什么
06:04 下一课：听你按按钮
```

## 六、置顶评论

```
片子里的九行代码在 code/board/hello_only_c3.py，上板脚本是 code/host/deploy_c3.py，
两边都在 vibe-k12 仓库里，照着敲就行。
第一次一定要先 ls /dev/cu.usbmodemAlphaPi* 看到门牌号，再去跑 deploy，不然会连到别的设备。
换成自己的名字试一次最容易有成就感：HELLO → AMY（大写字母，五个以内最稳）。
```

## 七、审核与合规提醒（沿用第一期结论）

- 板子丝印是 `AlphaPi STEM`，属于硬件实拍，不遮挡；口播与字幕统一叫 AlphaPi / AlphaPi Zero。
- 界面截图里的路径、用户名已确认不含个人信息（只出现 `code/...`、`/dev/cu.usbmodemAlphaPi2`）。
- 不出现购物链接、不引导加群；工程与原文链接只放简介。
- 纠音：`行`在「九行 / 第一行 / 中间那行」里念 háng，配音用同音字「杭」送进 TTS，字幕仍显示「行」；`MicroPython`、`DataStruct`、`led_show_string`、`Ctrl-C`、`main.py`、`WROTE 307` 同理都有专用读法。
- 配音为本地 Index TTS 合成童声，非真人；如需按平台要求标注 AI 配音，可在简介补一句（可选）。
