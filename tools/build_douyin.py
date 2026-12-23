#!/usr/bin/env python3
"""渲染抖音竖版 1080×1920：复用横版逐帧管线，换一个竖版播放页。

做法：把 templates/player-v.html（16:9 舞台按 0.5625 缩进卡片 + 大字幕）
连同 timeline.js/scenes.js 等拷到 out/<slug>/dy/，写入本期 dyconfig.js
（栏目名 + 每屏小标题），直接逐帧截图；音频优先取 out/<slug>/<编号>-nosub.mp4，
没有 nosub 母版时退回复用横版成片 out/<slug>/<编号>.mp4 的音轨，编码成竖版成片。

用法：~/miniconda3/envs/vibe12/bin/python tools/build_douyin.py [slug] [clip]
      slug 缺省 alphapi；clip 为只渲前 N 秒（试片）
产物：out/<slug>/douyin/<编号>-douyin.mp4（编号 = 系列编号-<slug>，如 S01-alphapi）
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.render import render_frames  # noqa: E402
from studio.pipelines import video_code_for  # noqa: E402

FOOT = "完整工程与实测数据 · 评论区置顶"

# 每期竖版配置：顶部栏目名 + 每屏小标题（条数 = timeline 场景数）
EPISODES = {
    "alphapi": {
        "top": "vibe-k12 · 单片机第一课",
        "labels": [
            "开场 · 这块小板子是什么", "正面：点阵屏和三个按键", "单片机 = 一颗小电脑", "它和电脑差在哪",
            "只做三件事：输入 · 判断 · 输出", "它藏在电饭锅和电梯里", "芯片参数：ESP32-C3",
            "两个小脑子：一个想，一个做", "连线图：USB-C 与 UART", "为什么不让一个全干", "小书包：四个文件",
            "三个动作，三句话", "加速度计读到的数字", "三种动作，三把尺子", "你可以自己拧的旋钮", "本期小结",
            "下一期：把它拆开",
        ],
    },
    "alphapi2": {
        "top": "vibe-k12 · AlphaPi 第 1 课",
        "labels": [
            "开场 · 这块板子怎么这么多灯", "零件点名：灯 / 键 / 喇叭", "点阵屏：5×5 拼字母",
            "五个字母排队滚过去", "清单只有九行", "借两个工具：time 与 controlBoard",
            "打包 HELLO：DataStruct", "while 循环：滚字不停", "3.5 秒是试出来的",
            "送板三步：插线 · 找门牌 · 敲命令", "终端两行命令", "写进去了 307 个字",
            "命令替你干了三件事", "上板效果：HELLO 滚起来", "改字重送：换成你的名字",
            "没成功？先查三条", "本期小结：四样收获", "下一课：让它听见你按按钮",
        ],
    },
    "alphapi3": {
        "top": "vibe-k12 · AlphaPi 第 2 课",
        "labels": [
            "开场 · 按一下它就说话", "零件点名：灯 / 键 / 喇叭", "三键台词：诶 / 比 / 西—西",
            "骨架不动，多出两件事", "清单从九行变十七行", "配对表 + 派活不等人",
            "给三个按键拍照片", "上升沿：只认刚按下那一下",
            "咦，怎么突然变长了？", "这 3.5 秒怎么等？",
            "多了 3 个小帮手", "主循环四步转圈", "0 和 1：按钮就是门铃",
            "声音卡片 → 倒进小瓶子", "三件事：22050 · 8 位 · 46 字节", "送板：还是三步，换个文件名",
            "踩坑：别老去问小助手", "按 A 之后发生的五步", "大脑判断，小助手干活",
            "眼睛写字 · 手指听铃 · 嘴说话", "本期小结：五样本事", "下一课：装上小智 AI",
        ],
    },
    "alphapi4": {
        "top": "vibe-k12 · AlphaPi 第 3 课",
        "labels": [
            "开场 · 三步做出迎宾小机器人", "今天的目标：有人来，它就欢迎", "新零件①：红外眼睛",
            "新零件②：RGB 彩灯板", "今天分三小步走", "先认 P1 和 P2：5 号脚 / 4 号脚",
            "第 1 步 · 借工具、选端口", "第 1 步 · 每 0.2 秒读一次", "挥挥手：0 → 1 → 0",
            "拆开看：选端口就是选脚", "第 2 步 · 认彩灯、定亮度", "第 2 步 · 亮半秒灭半秒",
            "14 颗彩灯一闪一闪", "第 3 步 · 做一张声音卡片", "第 3 步 · 开头多了 welcome",
            "do_welcome：两边派活 + 打心跳", "心跳为什么不能睡", "到点换灯，主循环看门",
            "一次欢迎的接力赛", "只认 0 → 1 那一下", "一张图看完第 3 课",
            "部署：一步一条命令", "两道小挑战", "第 3 课小结",
            "下一课：给 Zero 刷上小智 AI",
        ],
    },
    "alphapi5": {
        "top": "vibe-k12 · AlphaPi 第 4 课",
        "labels": [
            "开场 · 给 Zero 刷上小智 AI", "换一本大书，住进小伙伴", "安全提醒：请大人陪你",
            "刷机前三件准备", "先认门牌号：是不是 Zero", "备份：拍一张系统照片",
            "报 Failed to connect 怎么办", "网页刷机：一个 HTML 全搞定", "网页里点哪几下",
            "只认安全地址", "刷完先看串口版本号", "告诉它 Wi-Fi：四跳",
            "领 6 位号码去报到", "大坑：旧号码不作数", "正确顺序：切官方 → 新号码 → 绑定",
            "两边都激活才算成功", "给大人的五条小规矩", "按住 C 键说句话",
            "想换回去：写回备份", "步骤太多，请 AI 帮手", "Skill 是给 AI 的说明书",
            "AI 照 Skill 做的 8 件事（上）", "AI 照 Skill 做的 8 件事（下）", "不是让板子变聪明",
            "第 4 课小结", "下一站：自己也来试一试",
        ],
    },
}


def main(slug: str = "alphapi", clip: float | None = None) -> None:
    cfg = EPISODES[slug]
    out = ROOT / "out" / slug
    dy = out / "dy"
    code = video_code_for(slug)
    src_audio = out / f"{code}-nosub.mp4"
    if not src_audio.exists():
        src_audio = out / f"{code}.mp4"
    if not src_audio.exists():
        src_audio = out / f"{slug}-nosub.mp4"
    if not src_audio.exists():
        src_audio = out / f"{slug}.mp4"
    final = out / "douyin" / f"{code}-douyin.mp4"

    tl = json.loads((out / "timeline.json").read_text())
    total = float(tl["total"])
    if len(cfg["labels"]) != len(tl["scenes"]):
        raise SystemExit(f"{slug}: LABELS {len(cfg['labels'])} 条 ≠ 场景 {len(tl['scenes'])} 屏")
    dy.mkdir(parents=True, exist_ok=True)
    for f in ("player-v.html", "style.css", "scenes.js", "icons.js"):
        shutil.copy2(ROOT / "templates" / f, dy / f)
    shutil.copy2(out / "timeline.js", dy / "timeline.js")
    (dy / "dyconfig.js").write_text(
        "window.__DY_CFG__ = " + json.dumps(
            {"top": cfg["top"], "foot": FOOT, "labels": cfg["labels"]}, ensure_ascii=False) + ";\n",
        encoding="utf-8")
    if not (dy / "assets").exists():
        (dy / "assets").symlink_to(out / "assets")

    frames = dy / "frames"
    n = render_frames(str(dy / "player-v.html"), str(frames), total, 30, 1080, 1920,
                      clip=clip, fmt="jpg", quality=92, log=print)
    final.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-framerate", "30", "-i", str(frames / "f_%05d.jpg"),
           "-i", str(src_audio),
           "-vf", "scale=out_range=tv:in_range=full",
           "-c:v", "libx264", "-preset", "medium", "-crf", "19",
           "-profile:v", "high", "-level", "4.0",
           "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709",
           "-c:a", "aac", "-b:a", "128k", "-ar", "44100",
           "-shortest", "-movflags", "+faststart", str(final)]
    subprocess.run(cmd, check=True)
    size = final.stat().st_size / 1e6
    print(f"抖音版：{final}  {total:.1f}s  {size:.1f}MB  帧数 {n}  音轨 {src_audio.name}")
    shutil.rmtree(frames, ignore_errors=True)


if __name__ == "__main__":
    args = sys.argv[1:]
    slug = "alphapi"
    if args and args[0] in EPISODES:
        slug = args.pop(0)
    clip = float(args[0]) if args else None
    main(slug, clip)