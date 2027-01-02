#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 content/xiaohan.json（二十四节气 · 小寒）

素材与数据来源：
  - 用户提供的 9 张小寒资料图（小寒时间/黄经 285°、三九、腊祭、储冰、腊八粥、元稹诗、“寒”字演变）
  - 圭表资料：/Users/think/Documents-Local/dev/guibiao-beijing-solar-terms
    deliverables/圭表与二十四节气-ThreeJS互动演示.html（截帧：tools/capture_xiaohan_guibiao.py）
  - 北京小寒数据：黄经 285°，赤纬 -22.60°，正午太阳高度 27.50°，表高 80 mm 时影长 153.68 mm
运行：
  ~/miniconda3/envs/vibe12/bin/python tools/gen_xiaohan.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

cfg = {
    "meta": {
        "id": "xiaohan",
        "title": "小寒",
        "subtitle": "小寒连大吕 · 欢鹊垒新巢",
        "fps": 30,
        "width": 1920,
        "height": 1080,
        "theme": "kids",
        "lead_in": 0.8,
        "tail": 2.6,
        "subtitles": True,
    },
    "voice": {
        "engine": "index",
        "name": "boy_hero",
        "speed": 1.0,
        "duration_factor": 1.0,
    },
    "scenes": [
        # 01 封面（首屏直接展示新版 16:9 封面图）
        {
            "template": "cover",
            "pad": 1.2,
            "narration": "隆冬时节，梅花开了。一年里最冷的日子到了。今天认识二十四节气里的第二十三个节气——小寒。",
            "props": {
                "full": "assets/images/cover-bili-16x9.png",
                "hideSub": True,
            },
        },
        # 02 小寒的时间与含义
        {
            "template": "statement",
            "pad": 1.2,
            "narration": "每年一月六日前后，太阳走到黄经二百八十五度，就是小寒。古人觉得，这时冷了，但还没冷到极点，所以叫「小寒」。小寒和大寒合起来三十天，正是一年里最冷的一段时间，俗话说：小寒大寒，冻成一团。",
            "props": {
                "lines": ["太阳黄经 285°", "小寒，还没冷到极点"],
                "foot": "1月6日前后 · 小寒大寒，冻成一团",
            },
        },
        # 03 节气圆盘定位
        {
            "template": "terms_circle",
            "pad": 1.3,
            "narration": "在二十四节气圆盘上，小寒是第二十三个节气，也是冬天的第五个节气。它在冬至后面、大寒前面，太阳黄经二百八十五度。",
            "props": {
                "head": "二十四节气圆盘 · 小寒在这里",
                "focus": "小寒",
            },
        },
        # 04 小寒专属圭表 Three.js 动画
        {
            "template": "guibiao_clip",
            "pad": 1.5,
            "narration": "把地球和太阳放进同一张图里看。冬至到小寒，太阳从黄经二百七十度走到二百八十五度。这时太阳直射南纬二十二点六度，北京正午太阳高度只有二十七点五度。八十毫米高的表，影子长一百五十三点六八毫米，是夏至的六倍半。",
            "cite": "动画：圭表与二十四节气 Three.js 互动演示 · 北京版（表高 80 mm，39.9°N）",
            "props": {
                "head": "地球走到小寒，影子有多长？",
                "caption": "左：地球公转与黄道 ｜ 右：北京正午圭表测影（太阳黄经 285°）",
                "count": 360,
                "fps": 30,
            },
        },
        # 05 “寒”字总览
        {
            "template": "bigchar",
            "pad": 1.2,
            "narration": "小寒的「寒」是什么意思？先看这个字：上面是屋顶，中间是铺开的草，下面是一个人，最底下两点是冰。你看，寒，就是躲在堆满草的屋子里。",
            "props": {
                "char": "寒",
                "pinyin": "hán",
                "gloss": "躲在堆满草的屋子里",
                "pairs": [
                    {"k": "宀", "v": "屋顶，遮风挡雨"},
                    {"k": "草", "v": "铺在屋里的草"},
                    {"k": "人", "v": "躲进屋里的人"},
                    {"k": "冫", "v": "屋外的两块冰"},
                ],
            },
        },
        # 06 金文“寒”
        {
            "template": "glyph",
            "pad": 1.2,
            "narration": "金文的「寒」像一幅小画：最上面是房舍，屋外已经结了冰，最下面是两块冰。为了避寒，人躲进屋里，脚冻得冰凉，所以特别突出了脚；屋里铺上草，可还是冷。",
            "props": {
                "era": "金文 · 寒",
                "img": "assets/images/han-jinwen.png",
                "tone": "var(--blue)",
                "snow": True,
                "notes": [
                    "最上面是房舍，屋外已经结冰",
                    "人躲进屋里，脚冻得冰凉，所以突出脚",
                    "屋里铺上草，可还是挡不住寒气",
                ],
            },
        },
        # 07 小篆“寒”
        {
            "template": "glyph",
            "pad": 1.1,
            "narration": "到了小篆，变化不算大：人下面的脚省掉了，屋外的冰块变成了冰凌的样子。",
            "props": {
                "era": "小篆 · 寒",
                "img": "assets/images/han-xiaozhuan.png",
                "tone": "var(--ink)",
                "snow": True,
                "notes": [
                    "变化不算大：人下面的脚省掉了",
                    "屋外的冰块，变成了冰凌的样子",
                ],
            },
        },
        # 08 楷书“寒”
        {
            "template": "glyph",
            "pad": 1.3,
            "narration": "到了楷书，屋顶变成宝盖头，稻草变成中间的样子，人变成下面的人，冰凌变成最下面两点。寒的本义是寒冷；后来也有了生活贫穷的「贫寒」，和心里害怕的「心寒」。所以人们说：梅花香自苦寒来。",
            "props": {
                "era": "楷书 · 寒",
                "img": "assets/images/han-kaishu.png",
                "tone": "var(--ink)",
                "snow": True,
                "notes": [
                    "屋顶变成「宀」，稻草变成中间的样子",
                    "人变成下面的「人」，冰凌变成最下面两点",
                    "本义是寒冷；也引申出贫寒、心寒",
                ],
            },
        },
        # 09 元稹《咏廿四气诗·小寒十二月节》
        {
            "template": "quote",
            "pad": 1.4,
            "narration": "唐代诗人元稹，给二十四节气每个节气都写了一首诗。小寒这一首，是这样写的：小寒连大吕，欢鹊垒新巢。拾食寻河曲，衔紫绕树梢。霜鹰近北首，雊雉隐聚茅。莫怪严凝切，春冬正月交。",
            "say": "唐代诗人元稹，给二十四节气每个节气都写了一首诗。小寒这一首，是这样写的：小寒连大吕，欢鹊垒新巢。拾食寻河曲，衔紫绕树梢。霜鹰近北首，够雉隐聚茅。莫怪严凝切，春冬正月交。",
            "props": {
                "lines": [
                    "小寒连大吕，",
                    "欢鹊垒新巢。",
                    "拾食寻河曲，",
                    "衔紫绕树梢。",
                    "霜鹰近北首，",
                    "雊雉隐聚茅。",
                    "莫怪严凝切，",
                    "春冬正月交。",
                ],
                "font": 76,
                "source": "唐 · 元稹《咏廿四气诗 · 小寒十二月节》",
                "img": "assets/images/plum-poem.png",
                "imgCap": "梅花香自苦寒来",
            },
        },
        # 10 诗意讲解
        {
            "template": "statement",
            "pad": 1.2,
            "narration": "诗里藏着小寒的物候：喜鹊开始垒新巢，野鸡躲在茅草丛里鸣叫。古人把十二月和十二律相配，十二月对应大吕，所以说「小寒连大吕」。最后一句说：别怪天寒地冻，冬春正在正月前后悄悄交接。冷到深处，春天也就不远了。",
            "props": {
                "lines": ["小寒连大吕", "春冬正月交"],
                "foot": "欢鹊筑巢 · 雉鸡鸣叫｜十二月配大吕，冬春悄悄交接",
            },
        },
        # 11 腊月民俗：腊祭、三九、储冰、腊八
        {
            "template": "food",
            "pad": 1.2,
            "narration": "小寒前后，常常正赶上农历十二月，古人叫它腊月。腊月里要举行腊祭，怀念祖先，祈求平安；忙了一年，也趁机歇一歇。小寒一过，最冷的「三九」就来了，人们炖羊肉、喝热汤，说「三九补一冬，来年无病痛」。冬天还有储冰的习俗，把冰藏进冰窖，留到夏天用。",
            "props": {
                "title": "腊月小寒 · 老习俗",
                "items": [
                    {"e": "腊", "n": "腊祭", "d": "怀念祖先，祈求平安"},
                    {"e": "九", "n": "三九", "d": "补一冬，来年无病痛"},
                    {"e": "冰", "n": "储冰", "d": "冬天藏冰，夏天取用"},
                    {"e": "粥", "n": "腊八", "d": "腊月初八，喝腊八粥"},
                ],
                "note": "小寒大寒，冻成一团",
            },
        },
        # 12 腊八粥的来历
        {
            "template": "food",
            "pad": 1.2,
            "narration": "小寒常常和腊月初八碰在一起。传说十二月初八是佛祖成道日，寺院熬粥、施粥；更早的周朝，腊月初八要祭八方神灵，祈求风调雨顺。到了明朝，宫廷用红枣、粳米、白果、核桃仁、栗子煮粥。后来，喝腊八粥成了民间传统。",
            "props": {
                "title": "腊八粥 · 从寺院到民间",
                "items": [
                    {"e": "佛", "n": "佛祖成道", "d": "寺院熬粥，施给穷人"},
                    {"e": "周", "n": "周朝祭八神", "d": "祈求来年风调雨顺"},
                    {"e": "明", "n": "明代宫廷", "d": "红枣煮汤，加米果煮"},
                    {"e": "民", "n": "传入民间", "d": "喝腊八粥，成了传统"},
                ],
                "note": "八样主料：糯米、小米、红豆、黄豆、薏米、花生、红枣、桂圆",
                "tight": True,
            },
        },
        # 13 各地腊八粥
        {
            "template": "food",
            "pad": 1.2,
            "narration": "同是腊八粥，各地做法不同。北京人用薏米、白米、小米、栗子、枣泥打底，再用桃仁、松子等点染。陕北加干果、豆腐和肉；老南京人煮菜饭，矮脚黄青菜配咸肉、香肠、板鸭丁；苏州人放慈菇、荸荠、核桃、芡实、金针菇。",
            "props": {
                "title": "一碗腊八粥 · 一地一味",
                "items": [
                    {"e": "京", "n": "北京", "d": "栗子枣泥，桃仁松子"},
                    {"e": "陕", "n": "陕北", "d": "加干果、豆腐和肉"},
                    {"e": "宁", "n": "老南京", "d": "矮脚黄青菜煮菜饭"},
                    {"e": "苏", "n": "苏州", "d": "加慈菇、荸荠、芡实"},
                ],
                "note": "食材不同，心愿一样：把日子熬得热气腾腾",
            },
        },
        # 14 腊八粥里的好彩头
        {
            "template": "food",
            "pad": 1.2,
            "narration": "腊八粥里的每样东西都有好彩头：红枣、花生盼早生贵子；核桃代表和和美美；桂圆象征富贵团圆；栗子表示大吉大利。喝一碗热乎乎的腊八粥，攒足能量，等春天来。",
            "props": {
                "title": "一碗粥里 · 藏着好彩头",
                "items": [
                    {"e": "枣", "n": "红枣花生", "d": "早生贵子"},
                    {"e": "桃", "n": "核桃", "d": "和和美美"},
                    {"e": "桂", "n": "桂圆", "d": "富贵团圆"},
                    {"e": "栗", "n": "栗子", "d": "大吉大利"},
                ],
                "note": "寒是冬季主气，吃碗热粥，攒足能量迎接春天",
            },
        },
        # 15 小结
        {
            "template": "card",
            "pad": 1.3,
            "narration": "记住小寒三件事：一月六日前后，太阳黄经二百八十五度；北京八十毫米高的圭表，小寒影长一百五十三点六八毫米；寒字是屋顶、稻草、人和两点冰。冷到深处，春天也就不远了。我们下个节气见。",
            "props": {
                "title": "小寒 · 记三件事",
                "items": [
                    "小寒：1月6日前后，太阳黄经 285°",
                    "圭表影长：北京小寒 153.68 毫米",
                    "寒：屋顶、稻草、人和两点冰，本义寒冷",
                ],
                "foot": "小寒连大吕，欢鹊垒新巢｜下个节气：大寒",
            },
        },
    ],
}


def main():
    out = ROOT / "content" / "xiaohan.json"
    out.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    total = sum(len(s.get("narration", "")) for s in cfg["scenes"])
    print(f"✔ {out}  {len(cfg['scenes'])} 屏 / {total} 字")

    # 抖音竖版：同一套配音与时间轴，1080×1920 原生竖屏（meta.layout=douyin），首屏换用 9:16 封面
    dy = json.loads(json.dumps(cfg))
    dy["meta"].update({
        "id": "xiaohan-dy",
        "title": "小寒（抖音竖版）",
        "subtitle": "小寒连大吕 · 欢鹊垒新巢",
        "width": 1080,
        "height": 1920,
        "layout": "douyin",
        "base_id": "xiaohan",
    })
    dy["scenes"][0]["props"] = {
        "full": "assets/images/cover-douyin-9x16.png",
        "hideSub": True,
    }
    # 竖屏引文不放左侧梅枝图，给八列诗句留出完整宽度
    dy["scenes"][8]["props"].pop("img", None)
    dy["scenes"][8]["props"].pop("imgCap", None)
    out_dy = ROOT / "content" / "xiaohan-dy.json"
    out_dy.write_text(json.dumps(dy, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"✔ {out_dy}  {len(dy['scenes'])} 屏 / {total} 字")


if __name__ == "__main__":
    main()
