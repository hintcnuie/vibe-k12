#!/usr/bin/env python3
"""生成第一期科举视频剧本 content/keju-wugong.json

主题：贡生有五种，也是科举正途，你知道吗？——清代科举里的「科甲」与「五贡」
依据：docs/keju-wugong.md（审阅稿）
      docs/keju-wugong-transcript.md（视频 transcript 稿）
改版：删去开篇程氏/庄氏家族例子，开宗明义直接讲五贡；主题改淡蓝科技风。
台词规矩：短句；生僻字/多音字走 say；凡画面出现古文、史料统计、制度条文，
        场景顶层带 cite（播放器在画面下方常驻来源条）。
配音：IndexTTS Gateway（engine=index，音色 news_f 新闻主播女声 + 人声通透滤镜），不用 Edge TTS。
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
    "title": "贡生有五种，也是科举正途，你知道吗？——清代科举里的「科甲」与「五贡」",
    "short_title": "贡生有五种，也是科举正途，你知道吗？",
    "series": "科举与制度",
    "subtitle": "清代科举里的「科甲」与「五贡」",
    "fps": 30, "width": 1920, "height": 1080, "theme": "tech",
    "lead_in": 0.8, "tail": 3.0, "subtitles": True,
    "speakers": {"narr": ""},
    "bgm_gain": 0.075, "bgm_seed": 77,
    "doc_ref": "`docs/keju-wugong.md`；`docs/keju-wugong-transcript.md`",
    "dialogue_note": (
        "本期是 **S07 科举与制度** 第 1 期，面向中学生/大学生的知识向单人口播。"
        "配音改用 IndexTTS Gateway（`engine: index`，音色 `news_f` 新闻主播女声，`speed 1.06` + 人声通透滤镜），不再使用 Edge TTS。\n\n"
        "全片 22 屏 / 64 句 1900 字，约 7 分 33 秒；逐屏旁白、画面要点、来源栏与考据说明见 `docs/keju-wugong-transcript.md`。\n\n"
        "硬要求：\n\n"
        "1. **古文必带来源栏**：凡画面出现古文/引文（第 8、18、19 屏及片尾），场景带 `cite`，播放器在画面下方字幕上方常驻来源条。\n"
        "2. **片尾资料来源屏**：最后一屏为独立 `references` 模板，两栏十项古籍与论文，停留 5 秒以上。\n"
        "3. **层级图**：`shengyuan_base`（生员＝科举基础，独立一屏）+ `shengyuan`（生员三等：附学生初入学→增广生→廪膳生）+ `exam_ladder`（科举阶梯三态）+ `zheng_tu`（正途/异途分流与天花板，顶部写“清朝重要职位”）。\n"
        "3b. **生员注册与选拔 / 举人 / 进士 / 功名金字塔（v5）**：`school_system`（地方府州学注籍→学政岁科两试→五贡考选→贡生入国子监为太学生；重点辨析“贡生≠贡士”）+ `juren`（1290 名/科、144480 人、科甲身份、不许捐纳、左宗棠/94 人）+ `jinshi`（112 科、26391 人、甲科授官、会试地域、三鼎甲与翰林）+ `keju_pyramid`（童生→生员→五贡→举人→进士→鼎甲，已去掉家族视角），举人/进士数据据张杰《清代科举家族》。\n"
        "4. **五贡独立图**：`wugong_hub` 组成图 + `gongyuan` 贡生缘起 + `wugong_timeline` 五贡演变（岁→恩→拔→副→优）+ `wugong_table` 细目表，均为 SVG 原生动画；五贡沿革据《明史·选举志一》《清史稿·选举志一》与《清代的五贡与地方社会》。\n"
        "5. **考据**：生员色目（廪膳、增广、附学生）出《清史稿·选举志一》；科甲引文出光绪《大清会典》卷一〇五（不归《清史稿》）；正途/天花板引文出《清史稿·选举志五·任官之法》，口播补出“旗员除外”。"
    ),
}

VOICES = {
    "narr": {"engine": "index", "name": "news_f",
             "speed": 1.06, "duration_factor": 1.0,
             "fx": "highpass=f=70,equalizer=f=280:t=q:w=1.0:g=-1.5,equalizer=f=1000:t=q:w=0.9:g=1.0,equalizer=f=3200:t=q:w=1.0:g=1.5,treble=g=1.0:f=6500,acompressor=threshold=-20dB:ratio=2.2:attack=5:release=90:makeup=1.5dB,alimiter=limit=0.95"},
}

CITE_X = "《清史稿·选举志一》·《钦定大清会典》卷三十三"
CITE_KEJIA = "光绪《大清会典》卷一〇五 · 转引自《清代科举世家与地方政务》"
CITE_ZONG = "《清代科举世家与地方政务——以婺源县程允中家族为例》"
CITE_RENZHI = "《清史稿·选举志五·任官之法》· 识典古籍「任官之法」"
CITE_WUGONG = "《清史稿·选举志一》·《清代的五贡与地方社会》"
CITE_WG_ALL = "《清史稿·选举志一》·《清代的五贡与地方社会》·《清代举人、贡生和监生入仕初探》"
CITE_GY = "《明史·选举志一》·《清史稿·选举志一》"
CITE_TL = "《明史·选举志一》·《清史稿·选举志一》·《清代的五贡与地方社会》"
CITE_JR = "张杰《清代科举家族》· 光绪《大清会典事例》卷二五四 · 《藤阴杂记》· 《旧典备征》"
CITE_JS = "张杰《清代科举家族》·《清史稿·选举志》·《皇朝琐屑录》"
CITE_PY = "《清史稿·选举志一》·《清史稿·选举志五》"

scenes = [
    # 01
    {
        "name": "封面 · 贡生有五种，也是科举正途", "template": "cover", "pad": 1.5,
        "lines": [L("贡生有五种，也是科举正途，你知道吗？")],
        "props": {
            "kicker": "VIBE · K12 · 科举与制度 第 1 期",
            "kickerStyle": "font-size:23px;letter-spacing:.24em;margin-bottom:24px;",
            "title": "贡生有五种，<br><span class='cv-subline'>也是<span class='cv-em'>科举正途</span>，<br>你知道吗？</span>",
            "sub": "清代科举里的「科甲」与「五贡」",
            "subStyle": "font-size:30px;letter-spacing:.10em;",
            "art": "assets/wugong-hub-art.png",
            "artStyle": "right:3%;bottom:7%;height:72%;box-shadow:none;border-radius:24px;",
            "seal": "贡", "size": 108,
            "corner": "S07 · 科举与制度 · 第 1 期",
        },
    },
    # 02
    {
        "name": "开宗明义：五贡是哪五种", "template": "statement", "pad": 1.3,
        "lines": [
            L("这五种贡生，是恩贡、拔贡、副贡、岁贡、优贡。"),
            L("合称五贡，都是科举正途。"),
            L("要了解五贡，得先来看科举的基本层次。"),
        ],
        "props": {
            "lines": ["恩 · 拔 · 副 · 岁 · 优", "合称五贡，都是正途"], "s2": 128,
            "foot": "贡生有六种；第六种例贡靠捐纳，属异途，不算五贡",
        },
        "cite": CITE_WUGONG,
    },
    # 03
    {
        "name": "生员：科举的最低一层（基础）", "template": "shengyuan_base", "pad": 1.4,
        "lines": [
            L("先说生员。童试考中，就算生员，也就是平时说的秀才。"),
            L("他是科举四层里最低的一层，也是往上考的起点。"),
            L("有了生员资格，才能接着考举人；后来要挑贡生，也只能从生员里挑。"),
        ],
        "props": {
            "head": "生员：科举的最低一层",
            "foot": "生员不是官，是功名身份；乡试和五贡，都要从这一层起步",
        },
        "cite": "《清史稿·选举志一》· 识典古籍「选举志一」",
    },
    # 04
    {
        "name": "生员三等：附学生 · 增广生 · 廪膳生", "template": "shengyuan", "pad": 1.3,
        "lines": [
            L("进了学，生员又分三等。"),
            L("刚入学的是附学生；往外增额的是增广生；吃官廪的是廪膳生。",
              say="刚入学的是附学生；往外增额的是增广生；吃官凛的是凛膳生。"),
            L("廪生和增生都有定额，岁、科两试考得好，才能往上补。",
              say="凛生和增生都有定额，岁、科两试考得好，才能往上补。"),
        ],
        "props": {
            "head": "生员三等：附学生 · 增广生 · 廪膳生",
            "foot": "三等都算生员；岁贡多从廪膳生里挨序，拔贡、优贡不限廪膳、增广、附学",
        },
        "cite": "《清史稿·选举志一》· 识典古籍「选举志一」",
    },
    # 04b 生员注册管理 / 县学与太学 / 贡生≠贡士
    {
        "name": "生员在哪注册：地方学与国子监（太学）", "template": "school_system", "pad": 1.5,
        "lines": [
            L("生员进了学，名籍就挂在当地的府学、州学或县学，由学官管理；学政按岁试、科试考核等第。"),
            L("优秀的或资历深的，由学政选出来，贡进国子监——也就是太学，成为太学生。"),
            L("五贡，就是从生员里选出来的：岁贡、恩贡、拔贡、副贡、优贡；选中了称贡生，送进国子监。"),
            L("这里要分清：贡生是生员选贡的资格；贡士，是会试考中、殿试之前的称呼，不是一回事。"),
        ],
        "props": {
            "head": "生员在哪注册：地方学与国子监（太学）",
            "foot": "生员在府、州、县学注籍，学政考选五贡；选中称贡生，入国子监为太学生，和会试考中的贡士不是一回事",
        },
        "cite": CITE_X,
    },
    # 08
    {
        "name": "科举阶梯（上）：童试到举人", "template": "exam_ladder", "pad": 1.3,
        "lines": [
            L("再看科举的正式台阶。"),
            L("读书人先过童试：县试、府试、院试，考中才是生员，也就是秀才。"),
            L("有了生员资格，才能参加乡试；乡试考中，就是举人。"),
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
            L("贡士还得通过复试，才能参加殿试；殿试本身不淘汰，只排等级，考中的都成为进士。"),
            L("但复试不合格、试卷有弊，或因丁忧、患病，也可能被除名、罚停，或错过殿试。"),
            L("进士分三甲：一甲三名，状元、榜眼、探花；二甲赐进士出身；三甲赐同进士出身。"),
        ],
        "props": {
            "head": "科举阶梯（下）：会试 → 贡士 → 殿试 → 进士", "focus": "upper",
            "foot": "殿试本身不淘汰、只排等级；但新贡士须先复试：不合格、试卷有弊或丁忧患病，可能除名、罚停或错过殿试",
        },
        "cite": "《清史稿·选举志一、三》·《钦定大清会典》卷三十三",
    },
    # 07
    {
        "name": "古文引文：科甲出身", "template": "quote", "pad": 1.6,
        "lines": [L("《大清会典》原文说：文进士、文举人出身者，均谓之科甲出身。",
                  say="大清会典原文说：文进士、文举人出身者，均谓之科甲出身。")],
        "props": {
            "mode": "h", "font": 92,
            "lines": ["文进士、文举人出身者，", "均谓之科甲出身。"],
            "source": "光绪《大清会典》卷一〇五",
        },
        "cite": CITE_KEJIA,
    },
    # 08
    {
        "name": "科甲出身：文举人 + 文进士", "template": "exam_ladder", "pad": 1.4,
        "lines": [
            L("按这个标准，科甲出身只算两种人：文举人和文进士。"),
            L("五贡不在科甲里面，却从生员这条侧梯，通向另一条正途。"),
        ],
        "props": {
            "head": "科甲出身 = 文举人 + 文进士", "focus": "kejia",
            "foot": "《大清会典》定下的标准：科甲只算文举人、文进士；五贡是另一条侧梯",
        },
        "cite": CITE_KEJIA,
    },
# 09 举人
    {
        "name": "举人：科甲出身，也是一道拥挤的窄门", "template": "juren", "pad": 1.5,
        "lines": [
            L("先说举人。乡试中式就是举人；乾隆时每科约一千二百九十名，清代一百一十二科，共约十四万四千人。"),
            L("举人和进士都算科甲出身，举人功名不许捐纳，只极少数特例才赏给举人。"),
            L("但举人不是人人能做官：候补知县动辄等三十多年，清廷用大挑、截取来疏通。"),
            L("左宗棠是清代唯一举人出身的大学士；做到尚书、侍郎、总督、巡抚的汉人举人，多达九十四人。"),
        ],
        "props": {
            "head": "举人：科甲出身，也是一道拥挤的窄门",
            "foot": "举人取自乡试、每科约 1290 名；有科甲身份和出仕机会，但并非人人能做官",
        },
        "cite": CITE_JR,
    },
    # 10 进士
    {
        "name": "进士：两万六千多人，几乎人人出仕", "template": "jinshi", "pad": 1.5,
        "lines": [
            L("再说进士。清代会试一百一十二科，录取进士两万六千多人；进士叫甲科，出仕机会几乎百分之百。"),
            L("一甲状元授修撰，榜眼、探花授编修；二三甲授主事、知县等官。"),
            L("会试在北京，康熙五十二年前各省没有固定名额，江浙取中最多。"),
            L("三鼎甲只有三百多人；有句话：非进士不入翰林，非翰林不入内阁。汉族大学士一百一十九人，状元只有十四人。"),
        ],
        "props": {
            "head": "进士：两万六千多人，几乎人人出仕",
            "foot": "进士出仕机会近百分之百，但鼎甲仍极稀少：26391 名进士，平均 200 多人才出一位大学士",
        },
        "cite": CITE_JS,
    },
    # 12
    {
        "name": "五贡组成图（独立展示）", "template": "wugong_hub", "pad": 1.5,
        "lines": [
            L("这五贡，是从哪里来的？"),
            L("生员考到白头，也不一定能中举。清廷于是把优秀或资深的生员，贡进国子监，称为贡生。"),
            L("贡生有六种：岁贡、恩贡、拔贡、优贡、副贡、例贡。前五种合称五贡，属于正途；例贡靠捐纳，不算五贡。"),
        ],
        "props": {
            "head": "五贡组成图：恩、拔、副、岁、优",
            "foot": "五贡是五种功名资格，不是五种官职；例贡靠捐纳，不算五贡",
        },
        "cite": CITE_WUGONG,
    },
    # 11
    {
        "name": "贡生缘起：国子监要人，生员找出路", "template": "gongyuan", "pad": 1.4,
        "lines": [
            L("那为什么会有贡生？说到底，是国子监要人，生员也要出路。"),
            L("国子监是朝廷的最高学府，也是贡生读书、候选用人的地方。"),
            L("地方上，生员越积越多，能中举的终究是少数；考不动了，总得有条出路。"),
            L("最早的贡生叫岁贡：把府、州、县学里资历最老的廪生，按年挨次送进国子监。",
              say="最早的贡生叫岁贡：把府、州、县学里资历最老的凛生，按年挨次送进国子监。"),
        ],
        "props": {
            "head": "贡生从哪来：给国子监送人，也给生员找出路",
            "foot": "贡生的本意，是把地方生员“贡”进国子监；最早的岁贡，就是这套制度的底子",
        },
        "cite": CITE_GY,
    },
    # 12
    {
        "name": "五贡演变：岁 → 恩 → 拔 → 副 → 优", "template": "wugong_timeline", "pad": 1.6,
        "lines": [
            L("按出现先后，岁贡最老；恩贡、拔贡的前身选贡、副贡，都是明朝陆续添出来的。"),
            L("恩贡是碰上登极、庆典，把当年的岁贡名额多贡一次。"),
            L("拔贡的前身是明朝的选贡：弘治、嘉靖年间试行，清朝顺治元年改行拔贡。岁贡靠熬年头，选贡靠考选，专挑年轻有本事的。"),
            L("副贡来自乡试副榜，是给差一点中举的人，一条准贡的出路。"),
            L("到清朝又添了优贡：雍正朝定名，乾隆四年定额，同治二年才正式廷试授官。"),
            L("所以五贡不是一开始就有五种：先有岁贡作主干，后来一步步补齐，到清代才定型。"),
        ],
        "props": {
            "head": "五贡不是一天凑齐的：岁贡最老，优贡最晚",
            "foot": "先有岁贡作主干，恩、拔、副陆续添入，清代再补优贡，五贡才定型",
        },
        "cite": CITE_TL,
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
    # 20 科举功名金字塔
    {
        "name": "科举功名金字塔：大多数人停在哪一层", "template": "keju_pyramid", "pad": 1.4,
        "lines": [
            L("把这些功名排起来，就是一座科举金字塔。"),
            L("塔底是没进学的童生，往上依次是生员、五贡、举人、进士，塔尖是鼎甲。"),
            L("但并非人人都能考到塔顶；大多数读书人，往往停在中下层。"),
        ],
        "props": {
            "head": "科举功名金字塔：越往上，人越少",
            "foot": "从童生到鼎甲：名额一层比一层少，多数读书人停在生员、五贡这一层",
        },
        "cite": CITE_PY,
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
                {"no": "03", "t": "张廷玉等《明史·选举志一》· 国学导航",
                 "u": "http://www.guoxue123.com/shibu/0101/00ms/068.htm"},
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
                {"no": "10", "t": "张杰《清代科举家族》· 社会科学文献出版社",
                 "u": "清代举人、进士与五贡的统计资料（用户提供书页）"},
            ],
            "foot": "古文引文均据原文核对；五贡沿革据《明史》《清史稿》；举人、进士及五贡数据据张杰《清代科举家族》。完整链接见视频简介与 docs/keju-wugong-transcript.md。",
        },
    },
]

d = {"meta": META, "voices": VOICES, "scenes": scenes}


def validate():
    errs = []
    ok_tpl = {"cover", "statement", "compare", "figure", "quote",
              "shengyuan", "shengyuan_base", "exam_ladder", "wugong_hub", "gongyuan",
              "juren", "jinshi", "keju_pyramid", "school_system",
              "wugong_timeline", "wugong_table", "zheng_tu",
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
                   "record_board", "juren", "jinshi", "keju_pyramid", "school_system") and not sc.get("cite"):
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
