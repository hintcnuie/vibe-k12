#!/usr/bin/env python3
"""生成第一期科举视频剧本 content/keju-wugong.json

主题：清代科举里的「科甲」与「五贡」——不是举人，也能做官？
依据：docs/keju-wugong.md（审阅稿）
      docs/keju-wugong-transcript.md（视频 transcript 稿）
      用户提供论文书页 assets/keju-wugong/images/p1.png—p5.png
台词规矩：短句；生僻字/多音字走 say；凡画面出现古文、史料统计、制度条文，
        场景顶层带 cite（播放器在画面下方常驻来源条）。
配音：IndexTTS Gateway（engine=index，音色 adult_male_narrator），不用 Edge TTS。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def L(t, say=None, **kw):
    d = {"who": "narr", "text": t}
    if say:
        d["say"] = say
    d.update(kw)
    return d


META = {
    "id": "keju-wugong",
    "title": "不是举人，也能做官？——清代科举里的「科甲」与「五贡」",
    "short_title": "不是举人，也能做官？",
    "series": "科举与制度",
    "subtitle": "科甲 · 五贡 · 正途与异途",
    "fps": 30, "width": 1920, "height": 1080, "theme": "paper",
    "lead_in": 0.8, "tail": 3.0, "subtitles": True,
    "speakers": {"narr": ""},
    "bgm_gain": 0.075, "bgm_seed": 77,
    "doc_ref": "`docs/keju-wugong.md`；`docs/keju-wugong-transcript.md`；用户提供论文书页 5 张（`assets/keju-wugong/images/p1.png`—`p5.png`）",
    "dialogue_note": (
        "本期是 **S07 科举与制度** 第 1 期，面向中学生/大学生的知识向单人口播。"
        "配音改用 IndexTTS Gateway（`engine: index`，音色 `adult_male_narrator`，`speed 1.04`），不再使用 Edge TTS。\n\n"
        "全片 20 屏 / 52 句 1320 字，约 5 分钟；逐屏旁白、画面要点、来源栏与考据说明见 `docs/keju-wugong-transcript.md`。\n\n"
        "硬要求：\n\n"
        "1. **古文必带来源栏**：凡画面出现古文/引文（第 10、11、16、17、18 屏），场景带 `cite`，播放器在画面下方字幕上方常驻来源条。\n"
        "2. **片尾资料来源屏**：最后一屏为独立 `references` 模板，两栏十项古籍与论文，停留 5 秒以上。\n"
        "3. **层级图**：`shengyuan`（生员＝最低一层，廪膳/增广/附学生三类）+ `exam_ladder`（科举阶梯三态）+ `zheng_tu`（正途/异途分流与天花板）。\n"
        "4. **五贡独立图**：`wugong_hub` 组成图 + `wugong_table` 细目表，均为 SVG 原生动画。\n"
        "5. **考据**：生员色目（廪膳、增广、附学生）出《清史稿·选举志一》；科甲引文出光绪《大清会典》卷一〇五（不归《清史稿》）；正途/天花板引文出《清史稿·选举志五·任官之法》，口播补出“旗员除外”。"
    ),
}

VOICES = {
    "narr": {"engine": "index", "name": "adult_male_narrator",
             "speed": 1.04, "duration_factor": 1.0},
}

CITE_X = "《清史稿·选举志一》·《钦定大清会典》卷三十三"
CITE_KEJIA = "光绪《大清会典》卷一〇五 · 转引自《清代科举世家与地方政务》"
CITE_ZONG = "《清代科举世家与地方政务——以婺源县程允中家族为例》"
CITE_RENZHI = "《清史稿·选举志五·任官之法》· 识典古籍「任官之法」"
CITE_WUGONG = "《清史稿·选举志一》·《清代的五贡与地方社会》"
CITE_WG_ALL = "《清史稿·选举志一》·《清代的五贡与地方社会》·《清代举人、贡生和监生入仕初探》"

scenes = [
    # 01
    {
        "name": "封面 · 不是举人，也能做官？", "template": "cover", "pad": 1.5,
        "lines": [L("不是举人，也能做官？看清朝科举里的科甲与五贡。")],
        "props": {
            "kicker": "VIBE · K12 · 科举与制度 第 1 期",
            "title": "不是举人，<br>也能做官？",
            "sub": "清代科举里的「科甲」与「五贡」",
            "seal": "贡", "size": 92,
            "corner": "S07 · 科举与制度 · 第 1 期",
        },
    },
    # 02
    {
        "name": "两个家族的数字", "template": "statement", "pad": 1.3,
        "lines": [
            L("先看两个清代家族的数字。"),
            L("安徽婺源程氏，出过 7 个举人。", say="安徽务源程氏，出过七个举人。"),
            L("江苏阳湖庄氏，却有 28 名五贡。", say="江苏阳湖庄氏，却有二十八名五贡。"),
        ],
        "props": {
            "lines": ["程氏：7 个举人", "庄氏：28 名五贡"], "s2": 128,
            "foot": "一个反常识的问题：举人更少，为什么做官的人反而更多？",
        },
        "cite": CITE_ZONG + " · 表 2",
    },
    # 03
    {
        "name": "程氏与庄氏：做官机会对比", "template": "compare", "pad": 1.4,
        "lines": [
            L("程家 7 个举人里，只有程鸾台一人做到知县。", say="程家七个举人里，只有程鸾台一人做到知县。"),
            L("庄家 28 名五贡，只有 4 人没有出仕，入仕率超过 85%。", say="庄家二十八名五贡，只有四人没有出仕，入仕率超过百分之八十五。"),
            L("再把继续考中举人、进士的 10 人算进来，38 人里，做官机会接近 89%。", say="再把继续考中举人、进士的十人算进来，三十八人里，做官机会接近百分之八十九。"),
        ],
        "props": {
            "left": {"title": "婺源程氏 · 7 位举人",
                     "items": ["仅 1 人任知县", "另有 5 人由五贡入仕", "拔贡做到知府"]},
            "right": {"title": "阳湖庄氏 · 28 名五贡",
                      "items": ["仅 4 人未出仕", "入仕率超过 85%", "38 人中，89% 做官"]},
        },
        "cite": CITE_ZONG + " · 表 2",
    },
    # 04
    {
        "name": "论文书页：程允中家族", "template": "figure", "pad": 1.5,
        "lines": [
            L("这不是随口说的，数字来自论文里的统计。"),
            L("程允中家族有 7 个举人，其中只有 1 人任知县；由五贡入仕的有 5 人，3 人做地方官。",
              say="程允中家族有七个举人，其中只有一人任知县；由五贡入仕的有五人，三人做地方官。"),
            L("拔贡程尚义，还做到广西平乐、思恩府知府。"),
        ],
        "props": {
            "img": "assets/keju-wugong/images/p1.png", "wide": True,
            "kicker": "论文书页 · 程允中家族",
            "title": "7 个举人，<br>1 个知县", "fs": 74,
            "lines": [
                "7 位举人中，仅程鸾台 1 人任知县",
                "正途五贡 5 人，其中 3 人做地方官",
                "拔贡程尚义官至广西平乐、思恩府知府",
            ],
            "cap": "《清代科举世家与地方政务》书页 · 用户提供论文图片",
        },
        "cite": CITE_ZONG + " · 北京市东城区图书馆 PDF",
    },
    # 05
    {
        "name": "论文书页：表 2 庄氏五贡", "template": "figure", "pad": 1.5,
        "lines": [
            L("庄氏家族的统计更直观。"),
            L("28 名五贡：副贡 14，拔贡 5，恩贡 3，岁贡 6。", say="二十八名五贡：副贡十四，拔贡五，恩贡三，岁贡六。"),
            L("只有 4 人没有出仕，入仕率超过 85%；再加上继续考中举人、进士的 10 人，38 人里，做官机会达到 89%。",
              say="只有四人没有出仕，入仕率超过百分之八十五；再加上继续考中举人、进士的十人，三十八人里，做官机会达到百分之八十九。"),
        ],
        "props": {
            "img": "assets/keju-wugong/images/p3.png", "wide": True,
            "kicker": "论文书页 · 表 2 续页",
            "title": "28 名五贡的去向", "fs": 70,
            "lines": [
                "副贡 14 · 拔贡 5 · 恩贡 3 · 岁贡 6",
                "仅 4 人未出仕，入仕率 85% 以上",
                "加中举、中进士 10 人：38 人中 89% 做官",
            ],
            "cap": "《清代科举世家与地方政务》表 2（续表）· 用户提供论文图片",
        },
        "cite": CITE_ZONG + " · 表 2（续表）· 论文书页",
    },
    # 06
    {
        "name": "抛出问题", "template": "statement", "pad": 1.2,
        "lines": [L("举人不是比贡生高一级吗？"), L("五贡凭什么也能做官？")],
        "props": {
            "lines": ["举人比贡生高，", "五贡凭什么做官？"], "s2": 128,
            "foot": "先把科举金字塔和五贡看清楚",
        },
    },
    # 07
    {
        "name": "生员：科举的最低一层", "template": "shengyuan", "pad": 1.5,
        "lines": [
            L("科举的最低一层，是生员，民间俗称秀才。"),
            L("读书人通过童试，进入府、州、县学读书，就取得生员资格。",
              say="读书人通过童试，进入府州县学读书，就取得生员资格。"),
            L("生员分为廪膳生、增广生、附学生三种。",
              say="生员分为凛膳生、增广生、附学生三种。"),
            L("五贡从生员里选，举人、贡士、进士，也都从这一层往上考。"),
        ],
        "props": {
            "head": "生员：科举的最低一层",
            "foot": "童试录取 → 入府、州、县学 → 俗称秀才；生员不是官，却是科举的起点层",
        },
        "cite": "《清史稿·选举志一》· 识典古籍「选举志一」",
    },
    # 08
    {
        "name": "科举阶梯（上）：童试到举人", "template": "exam_ladder", "pad": 1.3,
        "lines": [
            L("先看科举的台阶。"),
            L("读书人先参加童试，包括县试、府试、院试。"),
            L("考中者叫生员，也就是秀才；生员是科举的最低一层，分为廪生、增生、附生。",
              say="考中者叫生员，也就是秀才；生员是科举的最低一层，分为凛生、增生、附生。"),
            L("有了生员资格，才能继续参加乡试，考中就是举人。"),
        ],
        "props": {
            "head": "科举阶梯（上）：童试 → 生员 → 乡试 → 举人", "focus": "lower",
            "foot": "童试三级全过，才算生员；生员不是官，但有了继续应考的资格",
        },
        "cite": CITE_X,
    },
    # 08
    {
        "name": "科举阶梯（下）：会试到进士", "template": "exam_ladder", "pad": 1.3,
        "lines": [
            L("成了举人，第二年春天进京参加会试，考中叫贡士。"),
            L("接着由皇帝亲自主持殿试，所有贡士都成为进士。"),
            L("进士分三甲：一甲三名，状元、榜眼、探花；二甲赐进士出身；三甲赐同进士出身。"),
        ],
        "props": {
            "head": "科举阶梯（下）：会试 → 贡士 → 殿试 → 进士", "focus": "upper",
            "foot": "殿试不淘汰，只排等级：一甲三名、二甲、三甲",
        },
        "cite": CITE_X,
    },
    # 09
    {
        "name": "科甲出身：文举人 + 文进士", "template": "exam_ladder", "pad": 1.4,
        "lines": [
            L("但在清人眼里，科甲出身只算两种人：文举人和文进士。"),
            L("五贡不在科甲里面，却从生员这条侧梯，通向另一条正途。"),
        ],
        "props": {
            "head": "科甲出身 = 文举人 + 文进士", "focus": "kejia",
            "foot": "举人和进士都算科甲，但含金量差得很远；五贡是另一条侧梯",
        },
        "cite": CITE_KEJIA,
    },
    # 10
    {
        "name": "古文引文：科甲出身", "template": "quote", "pad": 1.7,
        "lines": [L("《大清会典》原文说：文进士、文举人出身者，均谓之科甲出身。",
                  say="大清会典原文说：文进士、文举人出身者，均谓之科甲出身。")],
        "props": {
            "mode": "h", "font": 92,
            "lines": ["文进士、文举人出身者，", "均谓之科甲出身。"],
            "source": "光绪《大清会典》卷一〇五",
        },
        "cite": CITE_KEJIA,
    },
    # 11
    {
        "name": "榜、录、碑：科举身份档案", "template": "record_board", "pad": 1.5,
        "lines": [
            L("科举不是考完就散，每一步都有档案。"),
            L("乡试有《乡试录》，会试有《会试录》，进士还有《登科录》《题名录》。"),
            L("北京国子监还立着进士题名碑，把姓名、籍贯、甲第刻在石头上。"),
            L("考中者刊刻朱卷，卷首列家世功名。"),
        ],
        "props": {
            "head": "榜、录、碑：科举身份被写进档案",
            "foot": "乡试有《乡试录》，会试有《会试录》，进士有《登科录》《题名录》；国子监立进士题名碑",
        },
        "cite": "《清进士题名碑考述》· 中研院史语所《清代科举考试有多重要？》",
    },
    # 12
    {
        "name": "五贡组成图（独立展示）", "template": "wugong_hub", "pad": 1.5,
        "lines": [
            L("那五贡是什么？"),
            L("生员考到白头，也不一定能中举。清廷于是把优秀或资深的生员，贡进国子监，称为贡生。"),
            L("贡生有六种：岁贡、恩贡、拔贡、优贡、副贡、例贡。前五种合称五贡，属于正途；例贡靠捐纳，不算五贡。"),
        ],
        "props": {
            "head": "五贡组成图：恩、拔、副、岁、优",
            "foot": "五贡是五种功名资格，不是五种官职；例贡靠捐纳，不算五贡",
        },
        "cite": CITE_WUGONG,
    },
    # 13
    {
        "name": "五贡细目表", "template": "wugong_table", "pad": 1.5,
        "lines": [
            L("五贡内部也不平等。"),
            L("岁贡靠年资挨序，多授本省训导；恩贡是岁贡的恩典版，随恩诏加贡。"),
            L("副贡来自乡试副榜，不是举人，但仍是正途。"),
            L("拔贡和优贡最珍贵：都由学政考选，名额少；朝考或廷试优等，可以授知县、教职，甚至七品小京官。"),
        ],
        "props": {
            "head": "五贡细目：怎么来、多久一次、去向哪里",
            "cols": ["名目", "怎么来的", "节奏与名额", "大致去路与地位"],
            "rows": [
                {"cells": ["岁贡", "府、州、县学廪生按食廪年资挨序，俗称“挨贡”",
                           "清初：府学岁 1、州学三岁 2、县学二岁 1",
                           "多授本省训导，也有教谕等教职"]},
                {"cells": ["恩贡", "遇登极、大婚、庆典等恩诏，以当年岁贡名额加贡一次",
                           "随恩诏，无固定年份",
                           "岁贡的“恩典版”；也有特赐圣贤后裔入监"]},
                {"cells": ["拔贡", "学政考选文行兼优、年富力强的生员",
                           "清初六年一次，乾隆七年改十二年一次，名额极少",
                           "五贡中含金量最高；朝考优等授知县、教职，乾隆四十一年起兼用七品小京官"],
                 "hot": True, "star": "最珍贵"},
                {"cells": ["优贡", "学政三年任满，会同督抚考选文行兼优的生员",
                           "乾隆四年定额：大省 5–6、中省 3–4、小省 1–2",
                           "与拔贡并重；同治二年起廷试，一、二等知县/教职，三等训导"],
                 "hot": True, "star": "与拔贡并重"},
                {"cells": ["副贡", "乡试正榜之外取副榜，中副榜者准作贡生",
                           "随乡试三年一科",
                           "不是举人，但属正途；可入监、继续应考、就职就教"]},
            ],
            "order": [0, 1, 4, 2, 3],
            "foot": "按讲述顺序高亮：岁 → 恩 → 副 → 拔 → 优；拔贡、优贡最珍贵",
        },
        "cite": CITE_WG_ALL,
    },
    # 14
    {
        "name": "划重点：资格，不是官职", "template": "statement", "pad": 1.2,
        "lines": [L("记住：五贡是五种功名资格，不是五种官职；例贡靠捐纳，不算五贡。")],
        "props": {
            "lines": ["五贡是五种资格，", "不是五种官职"],
            "foot": "例贡靠捐纳，属异途，不在五贡之列",
        },
        "cite": CITE_WUGONG,
    },
    # 15
    {
        "name": "正途 vs 异途", "template": "zheng_tu", "pad": 1.4,
        "lines": [
            L("那么，五贡为什么算正途？"),
            L("《清史稿》把出身分成两类：科甲、五贡、荫生，是正途；捐纳、杂流、吏员，是异途。",
              say="清史稿把出身分成两类：科甲、五贡、印生，是正途；捐纳、杂流、吏员，是异途。"),
            L("异途出身的人，汉人如果没有保举，不能授京官和正印官；升迁也常受限制。"),
        ],
        "props": {
            "head": "正途 vs 异途：五贡站在哪一边？", "focus": "both",
            "foot": "正途 = 科甲 + 五贡 + 荫生；异途 = 捐纳、杂流、吏员等",
        },
        "cite": CITE_RENZHI,
    },
    # 16
    {
        "name": "古文引文：正途与异途", "template": "quote", "pad": 1.7,
        "lines": [L("《清史稿》原文说：由科甲及恩、拔、副、岁、优贡生、荫生出身者，为正途，余为异途。",
                  say="清史稿原文说：由科甲及恩、拔、副、岁、优贡生、印生出身者，为正途，余为异途。")],
        "props": {
            "mode": "h", "font": 80,
            "lines": ["由科甲及恩、拔、副、岁、优贡生、", "荫生出身者，为正途，余为异途。"],
            "source": "《清史稿·选举志五·任官之法》",
        },
        "cite": CITE_RENZHI,
    },
    # 17
    {
        "name": "正途，但不是科甲：天花板", "template": "zheng_tu", "pad": 1.5,
        "lines": [
            L("但五贡是正途，不是科甲。"),
            L("《清史稿》还有一句：非科甲正途，不为翰、詹及吏、礼二部官；旗员除外。",
              say="清史稿还有一句：非科甲正途，不为翰、詹及吏、礼二部官；旗员除外。"),
            L("五贡更多走向地方教职、佐贰和基层正印官；想进权力核心，还得继续考举人、中进士。",
              say="五贡更多走向地方教职、佐二和基层正印官；想进权力核心，还得继续考举人、中进士。"),
        ],
        "props": {
            "head": "正途，但不是科甲：天花板在哪里？", "focus": "ceiling",
            "foot": "五贡：地方教职、佐贰、基层正印官；想进翰林、吏礼二部，仍要考举人、中进士",
        },
        "cite": CITE_RENZHI,
    },
    # 18
    {
        "name": "收束", "template": "statement", "pad": 1.3,
        "lines": [
            L("所以，科甲是塔尖，五贡是塔身的一条侧梯。"),
            L("它不改变进士最贵，却给普通生员开了一扇正门。"),
        ],
        "props": {
            "lines": ["科甲是塔尖，", "五贡是侧梯"],
            "foot": "不改变“进士最贵”，却让普通生员有一条体面的正途",
        },
    },
    # 19
    {
        "name": "资料来源（片尾独立屏）", "template": "references", "pad": 6.5,
        "lines": [
            L("最后，把本期引用的古籍和论文列在这里。"),
            L("看清五贡，才算真正看清清代科举社会的流动方式。"),
        ],
        "props": {
            "kicker": "SOURCES · 文献与考据", "title": "资料来源", "seal": "考",
            "left_title": "古籍原文", "right_title": "研究论文与资料",
            "left": [
                {"no": "01", "t": "赵尔巽等《清史稿·选举志一》· 识典古籍",
                 "u": "https://www.shidianguji.com/book/CADAL02078262/chapter/1lcgm4f7cw012"},
                {"no": "02", "t": "《清史稿·选举志五·任官之法》· 识典古籍",
                 "u": "https://www.shidianguji.com/book/LS0025/chapter/1kt95inj97ci4"},
                {"no": "03", "t": "《清史稿·志八十一》· 汉典古籍",
                 "u": "https://gj.zdic.net/shibu/103/5314.html"},
                {"no": "04", "t": "《钦定大清会典》卷三十三 · 识典古籍",
                 "u": "https://www.shidianguji.com/book/CADAL02088170/chapter/1ldcsshfqai46"},
                {"no": "05", "t": "光绪《大清会典》卷一〇五 · 转引自程氏家族论文",
                 "u": "转引自《清代科举世家与地方政务》"},
            ],
            "right": [
                {"no": "06", "t": "《清代科举世家与地方政务——以婺源县程允中家族为例》",
                 "u": "https://www.bjdclib.cn/ztfw/kjjc/examthesis/202301/P020230116682214687529.pdf"},
                {"no": "07", "t": "《清代的五贡与地方社会》",
                 "u": "https://m.renrendoc.com/free-down/6153013150000044.pdf"},
                {"no": "08", "t": "《清代举人、贡生和监生入仕初探》",
                 "u": "https://www.docin.com/p-1728722734.html"},
                {"no": "09", "t": "《清进士题名碑考述》",
                 "u": "https://www.bjdclib.cn/ztfw/kjjc/examthesis/202301/P020230116681487116732.pdf"},
                {"no": "10", "t": "中研院史语所《清代科举考试有多重要？》",
                 "u": "https://museum.sinica.edu.tw/ja/knowledge-base/item/235/"},
            ],
            "foot": "古文引文据原文核对；家族统计据论文书页与表 2；用户提供论文书页 5 张。完整链接见视频简介与 docs/keju-wugong-transcript.md。",
        },
    },
]

d = {"meta": META, "voices": VOICES, "scenes": scenes}


def validate():
    errs = []
    ok_tpl = {"cover", "statement", "compare", "figure", "quote",
              "shengyuan", "exam_ladder", "wugong_hub", "wugong_table", "zheng_tu",
              "record_board", "references"}
    for i, sc in enumerate(scenes, 1):
        tpl = sc["template"]
        if tpl not in ok_tpl:
            errs.append(f"{i:02d} 未知模板 {tpl}")
        if not sc.get("lines"):
            errs.append(f"{i:02d} 无台词")
        for j, ln in enumerate(sc.get("lines") or []):
            if ln["who"] not in VOICES:
                errs.append(f"{i:02d}-{j} who 未定义：{ln['who']}")
            if len(ln["text"]) > 60:
                errs.append(f"{i:02d}-{j} 句子过长({len(ln['text'])})：{ln['text']}")
        # 古文/引文场景必须有来源栏
        if tpl in ("quote", "shengyuan", "exam_ladder", "wugong_hub", "wugong_table", "zheng_tu",
                   "record_board") and not sc.get("cite"):
            errs.append(f"{i:02d} {tpl} 缺少 cite")
    if scenes[-1]["template"] != "references":
        errs.append("最后一屏必须是 references")
    if errs:
        raise SystemExit("\n".join(errs))


validate()
out = ROOT / "content" / "keju-wugong.json"
out.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
n_sc = len(scenes)
n_ln = sum(len(s["lines"]) for s in scenes)
n_ch = sum(len(l["text"]) for s in scenes for l in s["lines"])
print(f"已写出 {out}")
print(f"scenes={n_sc} lines={n_ln} chars={n_ch}")
for i, sc in enumerate(scenes, 1):
    print(f"  {i:02d} {sc['template']:<12} {len(sc['lines'])}句  {sc['name']}")