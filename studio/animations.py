"""vibe-k12 动画规则库与「每期动态动画档案」。

界面（Web / 桌面）不写死任何动画说明，全部从这里生成：
  - ANIMATION_RULES：全系列硬性规则（纯函数、SVG 原生动画、频率红线、安全区…）
  - TEMPLATE_ANIMATIONS：每个模板的设计要点 + 代码实现（对应 templates/scenes.js）
  - SERIES_ANIMATION_RULES：每个系列附加规则
  - BENCHMARK：冬至（S02-dongzhi / S02-dongzhi-dy）作为动画标杆的逐屏拆解
  - build_episode_animation()：给任意一期生成「规则 + 逐屏动画设计」档案

新增模板时：先在 templates/scenes.js 实现，再到这里补一条 TEMPLATE_ANIMATIONS；
否则管线台会显式标成「未登记模板」，避免规则和成片脱节。
"""
from __future__ import annotations

from typing import Any

ANIMATION_RULES: list[dict[str, str]] = [
    {
        "id": "AR-01",
        "title": "纯函数时间驱动",
        "detail": "每个模板的 update(local, dur) 只依赖 local 时间；禁止 Date.now / requestAnimationFrame / CSS keyframes / transition，保证任意跳帧与断点续渲一致。",
    },
    {
        "id": "AR-02",
        "title": "统一时间轴与入场节奏",
        "detail": "入场 0–0.8s、主体 0.5–2.6s、脚注 1.9–2.6s；同类元素统一错峰 0.11 / 0.22 / 0.28 / 0.45s，缓动只用 eo / ei / eInOut / eBack 与 frac。",
    },
    {
        "id": "AR-03",
        "title": "每期至少 1 个 SVG 原生动画",
        "detail": "淡入和上浮不算动画；每期至少 1 个（建议 2–4 个）由时间改变 SVG 几何/属性/描边的画面：描边生长、沿线奔跑、属性插值、逐格点亮、慢推近。",
    },
    {
        "id": "AR-04",
        "title": "运动学不能骗人",
        "detail": "匀速、相遇、竞走类模板（motion / race / meet）位置必须与时间线性成正比，禁止缓动；只有出场/生长可用 eOut / eBack。",
    },
    {
        "id": "AR-05",
        "title": "循环与呼吸",
        "detail": "循环位移/呼吸一律用 sin(local) 或 frac(local/period) 计算；focus 呼吸 2.2、光环 3.0，落雪/流动周期 ≥ 0.3s，禁止频闪。",
    },
    {
        "id": "AR-06",
        "title": "长过程按整屏时长归一化",
        "detail": "九九消寒、倒计时、烧录进度等用 (local - start) / span（span 由 dur 推导），保证换配音时长后仍与旁白同步完成。",
    },
    {
        "id": "AR-07",
        "title": "几何与线条一致性",
        "detail": "terms_circle：立春置顶顺时针 24 格、四季绿/粉/橙/蓝；四等分与十二等分线统一 var(--ink-2) 1.6px；24 细线 ≥1.35px / 28% alpha 且 stroke-dasharray:none，禁止同图出现粗细/明暗两套线。",
    },
    {
        "id": "AR-08",
        "title": "竖版原生重排与安全区",
        "detail": "抖音版（body.douyin）不是裁切横版：镜头/图形按 1080×1920 重排，底部 200px 留给大字幕，动画顺序与横版一致。",
    },
    {
        "id": "AR-09",
        "title": "性能与合规红线",
        "detail": "只动 stroke-dashoffset / SVG 属性 / transform / opacity / clip-path；不用 filter blur/glow；单屏强调色 ≤2，图标 ≤6 个，频率 ≤3Hz。",
    },
    {
        "id": "AR-10",
        "title": "以冬至为动画标杆",
        "detail": "新片先对照冬至 20 屏（S02-dongzhi / S02-dongzhi-dy）的圆盘、人物慢推、九九消寒三处主动画；每期必须在管线台登记本期规则与逐屏设计要点，抽帧检查起点/中段/末尾三帧明显不同。",
    },
]

# 模板动画库：与 templates/scenes.js 一一对应
# key=True 表示承担「知识动画」的主要动效（不是纯入场）
TEMPLATE_ANIMATIONS: dict[str, dict[str, Any]] = {
    "cover": {
        "name": "开场封面",
        "key": True,
        "design": [
            "kicker → 标题按 22px 上浮错峰入场，建立第一眼层级",
            "黄色横线由 0 拉到 320px，印章 1.14→1 倍并 -7°→0° 回正",
            "右侧主插画按 sin(l*1.3) 上下漂浮 10px，画面开场即呼吸",
            "角标与副标题延后淡入，避免和标题抢第一秒",
        ],
        "implementation": "templates/scenes.js cover(): rise(kicker/title/sub)、rule width=ei(1.05,.9)*320、seal scale/rotate、art translateY(sin(l*1.3)*10*ap)。",
    },
    "seasons": {
        "name": "四季分栏",
        "key": False,
        "design": ["四栏错峰上浮，色块与季节字同步出现", "每栏顶部色条从左向右生长"],
        "implementation": "templates/scenes.js seasons(): 四栏 rise + 色条 width/scaleX 随 eo(l, .3+i*.18) 展开。",
    },
    "seasons_pie": {
        "name": "四季扇形披萨",
        "key": True,
        "design": [
            "四个象限扇形依次从圆心展开，形成「一年四等分」直觉",
            "春绿 / 夏粉 / 秋橙 / 冬蓝与标签同色，文字后到不挡形",
            "中央轴心最后弹出，强调四块来自同一个圆",
        ],
        "implementation": "templates/scenes.js seasons_pie(): 四个 path 用 eBack 逐个 scale/rotate 生长，标签与中心圆错峰 pop。",
    },
    "terms_circle": {
        "name": "二十四节气圆盘（标杆）",
        "key": True,
        "benchmark_note": "冬至第 4 屏 4.5s 聚焦冬至：扇形 eBack 长出后按 .84+.16*sin((l-F0)*2.2) 呼吸，光环按 sin((l-F0)*3.0) 扩散，其余 23 格压暗到 50%；立春 12 点起顺时针 24 格，四季四色。",
        "design": [
            "立春置顶，顺时针排 24 格；二分二至落 12/3/6/9 点，四季四色块",
            "圆环与四季底色先出，四等分线 0.12s 起同步显出，12 辐条 1.5s 错峰 0.1s，24 辐条 2.3s 错峰 0.08s，标签 3.1s 错峰 0.055s",
            "焦点节气（如冬至）扇形 4.5s 由圆心长出（eBack）并呼吸，标签放大描红 + 光环脉动，其余 23 格压暗到 50%",
            "四等分线 .tc-diam 与十二等分线 .tc-m12 必须同为 var(--ink-2) / 1.6px；24 细线 ≥1.35px / 28% alpha 且 dasharray:none",
        ],
        "implementation": "templates/scenes.js terms_circle(): F0=4.5；focus wedge eBack + .84+.16*sin((l-F0)*2.2)；halo sin((l-F0)*3.0)；非焦点 opacity→.5；线宽/颜色在 templates/style.css 固定。",
    },
    "statement": {
        "name": "观点大字",
        "key": True,
        "design": [
            "两行标题 26/34px 上浮错峰，先结论后解释",
            "关键词下方 SVG 笔刷下划线与文字同步描出，引导视线",
            "背景装饰圆点按 sin/cos 慢飘并呼吸半径，不干扰阅读",
        ],
        "implementation": "templates/scenes.js statement(): rise(l1/l2)、SVG brush pathLength=1 + strokeDashoffset、装饰点 sin(l) 漂移。",
    },
    "bigchar": {
        "name": "大字汉字",
        "key": False,
        "design": ["汉字自上而下擦出，拼音/释义延后淡入", "右侧义项按 0.35s 错峰上浮"],
        "implementation": "templates/scenes.js bigchar(): wipeDown(char)、py/gloss opacity、pairs rise(stagger .35)。",
    },
    "quote": {
        "name": "引文",
        "key": True,
        "design": [
            "顶部细线横向长到 210px，制造「翻到典籍」的停顿",
            "引文逐行自上而下擦出（clipPath），不是整块淡入",
            "出处最后淡入，保留余韵",
        ],
        "implementation": "templates/scenes.js quote(): rule width、每行 wipeDown(eo(l, .55+i*.55, .8))、source 1.95s fade。",
    },
    "compare": {
        "name": "左右对比",
        "key": False,
        "design": ["左右标题错峰 0.3s 上浮，中轴分隔线向下生长", "两组条目按 0.22–0.3s 错峰进入，左右同序便于对照"],
        "implementation": "templates/scenes.js compare(): 两列标题/列表 rise(stagger)、中间 divider scaleY。",
    },
    "code": {
        "name": "代码讲解",
        "key": False,
        "design": ["窗口栏先淡入，代码逐行 0.11s 上浮，模拟敲出节奏", "重点行用高亮带 scaleX 从左扫出，note 在行尾后淡入"],
        "implementation": "templates/scenes.js code(): bar opacity、rows rise(stagger .11)、.cd-band scaleX=ei(l, .6+idx*.11, .7)。",
    },
    "timeline": {
        "name": "时间线",
        "key": True,
        "design": ["轴线从左向右生长，节点按 0.35s 错峰落下", "红色游标沿轴滑到当前节点并停住，形成时间流动锚点", "事实说明 2.5s 后淡入"],
        "implementation": "templates/scenes.js timeline(): axis scaleX、nodes rise(stagger .35)、run left=eInOut(p(l,1.0,1.3))、fact fade。",
    },
    "ritual": {
        "name": "步骤/仪式",
        "key": True,
        "design": ["标题上浮后，步骤按 0.45s 错峰上浮", "背景圆环缓慢旋转 40° 并逐渐显现，串起多步骤"],
        "implementation": "templates/scenes.js ritual(): head rise、steps rise(stagger .45)、ring rotate(ei(l,0,3.2)*40deg)。",
    },
    "food": {
        "name": "美食卡片",
        "key": False,
        "design": ["标题淡入后，卡片按 0.9→1 pop 错峰出现", "底部说明最后淡入，卡片不滚动、适合截图收藏"],
        "implementation": "templates/scenes.js food(): cards pop(eo(l, start+i*.3), .9→1)、note fade 1.95s。",
    },
    "table": {
        "name": "表格",
        "key": False,
        "design": ["表头按 0.12s 错峰下落，行按 0.22s 错峰上浮", "重点行 2.0s 起依次高亮，note 2.6s 淡入"],
        "implementation": "templates/scenes.js table(): heads/bodies rise(stagger)、hl rows class toggled at 2.0+i*.25、note fade。",
    },
    "formula": {
        "name": "公式拆解",
        "key": False,
        "design": ["三个词项按 0.34s（竖版 0.42s）错峰 pop，算子随后淡入", "每条释义 0.3s 错峰上浮，note 最后出现"],
        "implementation": "templates/scenes.js formula(): terms pop(eo(l, .15+i*.34, .7))、ops fade、caps rise(stagger .3)。",
    },
    "motion": {
        "name": "路程时间速度小车（标杆）",
        "key": True,
        "design": [
            "小车沿公路按 d = v * t 线性前进，绝不使用缓动，保证「匀速」可信",
            "顶部时间/路程/速度三块读数与车位置同帧联动",
            "每到一个单位刻度，上方里程标记即时亮起；起点终点标签固定两侧",
        ],
        "implementation": "templates/scenes.js motion(): pr=p(l,.9,span)，t=tMax*pr，d=min(v*t,L)，car translateX(xOf(d))；读数 textContent 同步。",
    },
    "ratio": {
        "name": "关系三角",
        "key": True,
        "design": ["两条连线以 pathLength=1 描出，连接路程/速度/时间三节点", "三节点 pop 后公式逐条上浮，形成「一个关系三句话」"],
        "implementation": "templates/scenes.js ratio(): .ra-line strokeDashoffset=300*(1-ei(...))、nodes pop、formulas rise(stagger .35)。",
    },
    "race": {
        "name": "竞走跑道",
        "key": True,
        "design": [
            "三条跑道按各自速度 v=d/t 同步线性推进，顶部总时钟推进",
            "小人头顶实时显示已走米数，到终点才亮出「每分多少米」结论",
            "刻度尺固定 0–280 米，三跑道共时钟保证公平对比",
        ],
        "implementation": "templates/scenes.js race(): t=tMax*p(l,.55,span)，actor translateX(X0+(v*t/L)*SPAN)，now 文本同步；匀速无缓动。",
    },
    "meet": {
        "name": "相遇问题",
        "key": True,
        "design": [
            "两人从两端相向匀速出发，合走米数实时累加，进度条百分比同步",
            "临近相遇各退 26px 避免完全重叠，标签先淡出",
            "相遇瞬间旗帜出现、扩散光圈 flash r/opacity 读出「相遇！」",
        ],
        "implementation": "templates/scenes.js meet(): pr=p(l,.8,span)，左右坐标 clamp 到中点 ±26px；bar width、nD 同步；done 时 flag + flash(r,opacity)。",
    },
    "glyph": {
        "name": "汉字演变",
        "key": True,
        "design": [
            "朝代徽标先出，字形卡 0.9→1 放大淡入，注释按 0.35s 错峰上浮",
            "snow:true 背景 12 片雪花按周期/相位确定性下落（纯 local 计算）",
            "anim:catch 雪花落手心后融水滴落；anim:crack 龟甲裂纹逐条描出；均为属性动画",
        ],
        "implementation": "templates/scenes.js glyph(): flake cy=(l/period+phase)%1；cf translateY + drop cy；cr-l strokeDashoffset=p(l,.3+i*.3,.7)。",
    },
    "magnet": {
        "name": "电磁铁",
        "key": True,
        "design": [
            "前 55% 时长通电：开关闭合、铁芯变红、回形针依次上升吸住",
            "后 45% 断电：开关抬起、磁光消失、回形针同时掉回桌面",
            "状态徽标「通电·有磁性 / 断电·失磁性」与动画同帧切换",
        ],
        "implementation": "templates/scenes.js magnet(): mid=max(1.2,D*.55)，lever rotate(0/-28)，clips y 由 eo/p 计算 REST↔ATT(396/508)。",
    },
    "figure": {
        "name": "人物/文物插图（标杆）",
        "key": True,
        "benchmark_note": "冬至第 14 屏张仲景、第 18 屏九九消寒图：图片淡入后全程慢推 scale(1+.012*ei(.6,12)) ≈ 1.2%，四角取景角标逐段描出，文字 0.55s 起错峰上浮。",
        "design": [
            "插图淡入 + 上浮 24px + scale .97→1，落位后整屏慢推 1.2%",
            "四角取景角标用 strokeDashoffset 依次描出，像镜头对上焦",
            "标题/正文/图注按 0.55s 左右错峰出现，图先于字",
        ],
        "implementation": "templates/scenes.js figure(): art opacity/rise/scale .97→1，慢推 scale(1+.012*ei(.6,12))，四角 pathLength=1 strokeDashoffset。",
    },
    "plum": {
        "name": "九九消寒图（标杆）",
        "key": True,
        "benchmark_note": "冬至第 19 屏：9 朵梅 × 9 瓣 = 81 瓣，S0=1.2s，span=max(2.2,dur-1.6)；每瓣按 prog 逐瓣染红并轻弹 1+.12，同时驱动「第 N 天」计数、进度条与九朵标签，结束 done 淡入。",
        "design": [
            "81 瓣固定几何排成 9 朵梅，花瓣按索引顺序逐瓣染色，不随机跳瓣",
            "k=round(prog*81) 同时驱动花瓣、天数、进度条、每九标签",
            "新瓣 scale 1→1.12→1 轻弹，结尾 done 文案 1.6s 前淡入",
        ],
        "implementation": "templates/scenes.js plum(): S0=1.2，span=max(2.2,dur-S0-1.6)，k=round(prog*81)，逐瓣 scale(1+.12*pop) 与填色；进度条 width、计数 textContent 同步。",
    },
    "card": {
        "name": "结尾知识卡",
        "key": False,
        "design": ["卡片盒 0.93→1 pop 落位，逐行 0.45s 错峰上浮", "底注延迟淡入，画面最后定格便于截图收藏"],
        "implementation": "templates/scenes.js card(): box pop(.93→1)、rows rise(stagger .45)、foot fade(2.2s)。",
    },
    "flow": {
        "name": "流程图",
        "key": True,
        "design": ["节点按 0.5s 错峰 pop，箭头线 pathLength=1 描出、箭头尖后画", "线画完后小红点沿线循环流动，节点文字与连接词随后出现"],
        "implementation": "templates/scenes.js flow(): nodes pop(.35+i*.5)、arrow line/head strokeDashoffset=1-q、spark 沿路径 frac 循环；支持 lr/td。",
    },
    "tilt": {
        "name": "加速度计演示",
        "key": True,
        "design": [
            "按屏时长分段：平放 → 摇一摇 → 倾斜 → 翻面，动作与读数同步",
            "板子按 rotateX/rotate/translate 表现姿态，x/y/z 与合量进度条实时变化",
            "合量超界时整行高亮告警，note 固定在右侧",
        ],
        "implementation": "templates/scenes.js tilt(): f=l/dur 分段；shake sin(l*7.5)、tilt rotate(34deg)、flip rotateX(180deg)；setBar 更新条宽与读数。",
    },
    "growth": {
        "name": "代码行数生长（标杆）",
        "key": True,
        "design": [
            "左卡 13 行代码条逐行描出，数字计数器同步涨；右卡先画旧 13 行、再逐行描新增 50 行",
            "新增段括号 path 描出并标注三个小帮手；最后扫描光沿新增段循环巡检",
            "整屏 18s 内极慢推 2.2%，保持画面不死板",
        ],
        "implementation": "templates/scenes.js growth(): 行条 pathLength=1 strokeDashoffset；T 时间表（pl .42 / pr 1.9 / brk 4.05 / foot 4.95），scan frac((l-T.foot)/3.4)。",
    },
    "tickclock": {
        "name": "3.5 秒怎么等（标杆）",
        "key": True,
        "design": [
            "上轨：一条大弧线描出「睡一大觉」，zzz 循环上飘，1.6s 闹钟响并扩散圆环",
            "下轨：播放头一遍遍扫过 0→3.5 秒（每 0.1 秒一格），35 格逐格点亮并轻弹",
            "扫描结束停 0.9s 显示「看过按钮 35 次」，读数与刻度同帧",
        ],
        "implementation": "templates/scenes.js tickclock(): T0=1.25, SWEEP=4.2, PAUSE=.9；phLine/phDot x/cx 随 p，tick y1/y2 改高度，ring2 r/opacity。",
    },
    "helpers": {
        "name": "三个小帮手（标杆）",
        "key": True,
        "design": [
            "三张卡 0.55s 错峰 pop，线稿图标用 pathLength=1 逐笔描出",
            "图标完成后轻微呼吸缩放，卡片每 4.2s 轮播高亮一张",
            "编号、名字、职责与比喻逐层出现，最后 footer 淡入",
        ],
        "implementation": "templates/scenes.js helpers(): svg strokeDashoffset=1-ei(l,D0+i*1.15,1)；transform scale(1+.045*sin(l*2.1+i*1.4))；waveIdx 高亮。",
    },
    "loopmap": {
        "name": "主循环四站（标杆）",
        "key": True,
        "design": [
            "体育场形环路 0.25–1.15s 描出，随后虚线沿路流动",
            "小圆点 1.35s 起每 3.4s 跑一圈，靠近哪站哪站高亮",
            "四个站点卡按 0.28s 错峰上浮，形成循环直觉",
        ],
        "implementation": "templates/scenes.js loopmap(): draw strokeDashoffset、flow strokeDashoffset=-(l*70)%36、posAt(s) 分段参数方程驱动 dot cx/cy；距离<180 高亮站点。",
    },
    "pinmap": {
        "name": "插口对照（标杆）",
        "key": True,
        "design": [
            "板卡、P1/P2 插座、GPIO 标签依次上浮，四条连线按 .95–2.15s 描出",
            "流光点沿线循环跑；模块卡弹出后红外半球波纹 r/opacity 脉冲、10 颗彩灯 fill-opacity 跑马",
            "端口颜色与模块边框同色（红 P1 / 蓝 P2），对应关系一眼可见",
        ],
        "implementation": "templates/scenes.js pinmap(): wires pathLength=1 strokeDashoffset=1-ei(l,WT[i],.55)，dot getPointAtLength；rips r=50+ph*42；rleds fillOpacity 相位错开。",
    },
    "irsense": {
        "name": "红外读数",
        "key": True,
        "design": [
            "0→1→0 方波按播放头进度分段描出，播放头每周期扫 10 秒",
            "读数 v 与气泡 0/1 同帧翻转，半球只在 v=1 时发 0.9s 周期波纹（≥0.3s 不频闪）",
            "事件标记卡在波形对应时刻（挥手→变 1 / 过几秒→回 0）",
        ],
        "implementation": "templates/scenes.js irsense(): T0=1.3, SWEP=5.2；segs strokeDashoffset 按 tt 分段；ph/phd x/y；ir-wave frac(ts/.9-k/3)。",
    },
    "rgbring": {
        "name": "14 颗彩灯",
        "key": True,
        "design": [
            "ShowRainbow 亮 0.5s → clear 灭 0.5s 周期 1.0s，14 颗 LED 按 0.03s 相位差逐颗亮起",
            "中心状态文字与上下两行伪代码高亮同步切换",
            "右侧方波由播放头 clipPath 宽度画亮，说明程序 0–13 ↔ 板上 1–14",
        ],
        "implementation": "templates/scenes.js rgbring(): PER=1.0, HI=.5；onPhase=frac(ts/PER)<HI && inPh>=i*.03；fillOpacity 1/.10，r LR+2/LR；clip rect width。",
    },
    "relay": {
        "name": "三路接力",
        "key": True,
        "design": [
            "2.6 秒内三条泳道同时跑：走马灯 x 平移、42 根声波竖线随播放头起伏、彩灯每 180ms 翻转",
            "播放头扫过方波并 clipPath 画亮，三个通道共享同一时钟",
            "结束后停顿 1.5s 显示「声音送完·灯灭·恢复站岗」",
        ],
        "implementation": "templates/scenes.js relay(): T0=1.5, T=2.6, PAUSE=1.5；mq x 平移、bars y1/y2 按 tt 振幅、led 每 floor(tt/.18) 翻转、clip rect width。",
    },
    "flash": {
        "name": "网页刷机",
        "key": True,
        "design": [
            "4 块固件各 1.2s 顺序写入（间隔 0.28s），进度条 width 与百分比同帧推进",
            "日志按进度淡入，最后对勾 pathLength 描出、完成圈脉冲扩散",
            "左侧 HTML 说明卡先落位，右侧烧录过程成为视觉主体",
        ],
        "implementation": "templates/scenes.js flash(): T0=.9, CH=1.2, GAP=.28；barfill width=BW*p，blocks opacity=clamp01(p*4-i)，oktick strokeDashoffset，okring r/opacity。",
    },
    "wifi": {
        "name": "配网四跳",
        "key": True,
        "design": [
            "四个节点按 0.2s 错峰上浮，三道弧线按 1.0s/跳依次描出，数据包圆点沿线跑",
            "到站节点高亮，首节点热点雷达圈循环扩散（2.2s）",
            "底部 chips 与注释最后出现，重申 192.168.4.1 关键跳",
        ],
        "implementation": "templates/scenes.js wifi(): T0=1.3, HOP=1.0；arcs strokeDashoffset=1-pr，dot getPointAtLength，nodes class on；rips r=92+ph*52。",
    },
    "arch": {
        "name": "板子 → NAS 架构（第六期）",
        "key": True,
        "design": [
            "左列两块设备卡（AlphaPi STEM / R1）与右列三个数据源错峰落位，中间 NAS 服务卡先浮起并轻微呼吸",
            "五条链路用 pathLength=1 描边依次生长（请求线暖橙、返回线青绿），沿线橙/青两颗数据包按 2.2s 周期往返",
            "NAS 服务卡外两圈光环按 frac(l/2.2) 扩散，机架 LED 每 0.24s 轮换闪烁，实时圆点 sin 呼吸",
            "底部脚注延后出现，给旁白留出读图时间",
        ],
        "implementation": "templates/scenes.js arch(): T0=.55, T1=1.35, LOOP=2.2；bas strokeDashoffset=1-ei(.72+i*.11,.62)；数据包 getPointAtLength(frac(on/LOOP))；halos frac(l/2.2+k*.5)；leds floor(l*4.2+i*.63)%3。",
    },
    "transcode": {
        "name": "服务端实时转码（第六期）",
        "key": True,
        "design": [
            "左 44 根原始波形竖条随播放头往返扫亮（2.8s 一圈），已扫过的竖条变色，表现 44.1k 立体声输入",
            "中间 ffmpeg 双层转码环反向持续旋转，三行规格（采样率 / 位深 / 声道）按 0.28s 错峰点亮",
            "右侧 36 根量化竖条幅度只落在 8 个台阶（round(abs*7)/7），视觉上明确「8bit 量化」",
            "两段短链路描边生长，橙/青数据方块循环穿过，脚注最后淡入",
        ],
        "implementation": "templates/scenes.js transcode(): T0=1.0, SW=2.8；play x=56+ph*43*8.9；ringA/B rotate(l*150 / -l*202.5)；spec on at 1.1+i*.28；qbars raw→round(clamp01(raw)*7)/7；pk/pk2 frac(ts/1.35)。",
    },
    "bookforge": {
        "name": "有声书六站生产线（第六期）",
        "key": True,
        "design": [
            "六张工序卡（找书 → 分析 → 转写稿 → 配音 → 章节 MP3 → 发布 NAS）0.08s 错峰入场，底部轨道随进度描边推进",
            "数据包沿轨道逐站移动，当前站放大 1.04 并高亮，完成站描出圆形对勾，状态行同步播报该站输入输出",
            "图标小动作区分站点：书页轻摆、配音声波竖条起伏、章节唱片旋转、发布上传箭头上下浮动",
            "整条产线按 6 站 × 0.56s 固定节奏跑完，完成后数据包变绿淡出，状态改为「板子打开列表就能看到这本书」",
        ],
        "implementation": "templates/scenes.js bookforge(): T0=.7, STEP=.56, N=6；raw=(l-T0)/STEP；rail strokeDashoffset=1-raw/N；cards active scale(1.04)/done；checks strokeDashoffset；icos[3] line y1/y2 随 sin(l*9)；icos[4] rotate((l-T0-3*STEP)*190)。",
    },
    "shengyuan": {
        "name": "生员：科举最低一层（S07 第一期）",
        "key": True,
        "design": [
            "左侧四层小阶梯自下而上落位：生员（红框高亮、呼吸描边）→ 举人 → 贡士 → 进士，上方三层压暗为背景",
            "阶梯中轴一条路径从生员描边向上生长，光点持续上移，箭头落位强调“从生员往上考”",
            "右侧定义卡落位（生员 = 秀才 · 童试录取 · 府州县学），三条分支分别描边接到廪膳生 / 增广生 / 附学生三张卡",
            "三张卡错峰翻入后按 1.35s 轮转高亮；附学生卡标注“初入学”，廪膳生卡标注“食廪”",
        ],
        "implementation": "templates/scenes.js shengyuan(): base eo(.10)；ups eo(.30+(2-i)*.18)；spine ei(.55,1.0) + spark getPointAtLength(frac((l-.55)/2.4))；branches ei(1.15+i*.18)；cards eo(1.55+i*.36)；hi 轮转 rawAct=floor((l-4.1)/1.35)%3。",
    },
    "exam_ladder": {
        "name": "科举阶梯三态（S07 第一期）",
        "key": True,
        "design": [
            "四级阶梯（童试→生员→乡试→举人→会试→贡士→殿试→进士）逐级错峰升起，focus=lower/upper/kejia 三态分段点亮，非当前段压暗为背景",
            "kejia 态：举人、进士两阶描红呼吸，右侧公式卡翻入（科甲出身 = 文举人 + 文进士），五贡侧梯卡从生员接出",
            "底部折线路径 pathLength 描边生长，脉冲圆点沿底边提示“生员→五贡”另一条正途",
            "殿试块内三甲细分（一甲·3名 / 二甲 / 三甲）随块体升起后静态可读",
        ],
        "implementation": "templates/scenes.js exam_ladder(): 4 块固定坐标统一 y+h=560；focus 决定 t0/ghost；kejia 时 his[1]/his[3] sin 呼吸，formula eo(.92)/wg eo(1.55)，branch ei(1.22)，bdot sin 脉动。",
    },
    "wugong_hub": {
        "name": "五贡组成图（S07 第一期）",
        "key": True,
        "design": [
            "中央“五贡·正途出身”印章缓慢呼吸，外圈虚线轮盘持续旋转；恩→拔→副→岁→优五张节点卡顺时针依次翻入",
            "五条连接线按 pathLength 描边生长，全部长出后按 1.55s 节拍轮转高亮对应卡片",
            "底部虚线框“例贡（捐纳）不算五贡”单独落位，与五贡明确区隔",
        ],
        "implementation": "templates/scenes.js wugong_hub(): T0=.85, STEP=.78；hub scale 1+.018*sin(l*2.3)；ring rotate(l*14)；paths ei(T0+i*.14,.55)；轮转 hi dot sin 呼吸；eg eo(10.0,.6)。",
    },
    "wugong_table": {
        "name": "五贡细目表（S07 第一期）",
        "key": True,
        "design": [
            "表格 5 行 × 4 列（名目 / 怎么来的 / 节奏与名额 / 大致去路与地位），行按讲述顺序 岁→恩→副→拔→优 逐行高亮",
            "拔贡、优贡两行红色标记“最珍贵 / 与拔贡并重”，作为视觉重点",
            "高亮节拍由整屏时长归一化（span=max(6, dur-3.4)），脚注在末行高亮后淡入",
        ],
        "implementation": "templates/scenes.js wugong_table(): order=[0,1,4,2,3]；activePos=floor((l-T0)/STEP)；cells class on 切换；rows 逐格 opacity/translateY。",
    },
    "zheng_tu": {
        "name": "正途 / 异途分流与天花板（S07 第一期）",
        "key": True,
        "design": [
            "左侧“正途”框（科甲 / 五贡 / 荫生）与“异途”框分列，三条通道按 pathLength 描边生长，光点沿线循环流动",
            "focus=ceiling 时顶部天花板框点亮，锁扣落下、五贡上行虚线在锁下被 X 拦停，科甲通道直达翰林/詹事府/吏礼二部",
            "天花板内嵌《清史稿》古文，下方补小字“惟旗员不拘此例”，脚注说明五贡主要去路",
        ],
        "implementation": "templates/scenes.js zheng_tu(): pK/pW/pY strokeDashoffset；setDot getPointAtLength(frac((l-1.8)/2.8+phase))；barrier translateY 落锁；blkOn ei(1.28,.65)；xg eo(1.98) scale。",
    },
    "record_board": {
        "name": "榜、录、碑档案板（S07 第一期）",
        "key": True,
        "design": [
            "四张档案卡（乡试录 / 会试录 / 登科录·题名录 / 朱卷）错峰上浮，朱卷卡最后出现并轻微摆动",
            "右侧进士题名碑从下升起，碑面刻字条按行逐条显现，模拟国子监石刻档案",
        ],
        "implementation": "templates/scenes.js record_board(): 卡片 RC 坐标错峰 eo(.28+i*.36)，i=3 时 1.72s + sin(l*2.4)*.7；stele eo(1.22,.7)；rows eo(1.62+row*.085+i%3*.025,.42)。",
    },
    "references": {
        "name": "片尾资料来源屏（S07 第一期）",
        "key": True,
        "design": [
            "两栏十项文献（左：古籍原文 5 条；右：研究论文与资料 5 条），逐项错峰上浮，行高撑满版面",
            "标题、红色分隔线、右上角“考”印章依次落位；底部核对说明最后淡入，整屏停留 5 秒以上",
        ],
        "implementation": "templates/scenes.js references(): items 逐条 rise(.22+i*.13,.6)；colh 先入；rule scaleX；foot eo(最后,.7)；CSS .rf-col 纵向 flex、.rf-item flex:1 撑满。",
    },
    "outro": {
        "name": "结尾预告",
        "key": False,
        "design": ["每行 0.6s 错峰上浮，最后一行放大为落版", "印章 1.3→1 倍并 -8°→0° 盖下"],
        "implementation": "templates/scenes.js outro(): lines rise(stagger .6)、seal scale/rotate。",
    },
}

SERIES_ANIMATION_RULES: dict[str, list[str]] = {
    "alphapi": [
        "每课至少保留 2 个硬件/流程 SVG 原生动画（点灯、时序、主循环、插口、红外、配网等），不能退化成静态幻灯片。",
        "代码屏沿用 code 模板 0.11s 逐行节奏；新增硬件动画优先使用 SVG 属性（pathLength / getPointAtLength / r / y1-y2）。",
        "竖版抖音由 out/<id>/douyin/ 单独渲染，横版与竖版共用同一时间轴与配音，不重配 TTS。",
        "技术向单人口播（第六期起）：每个知识点配 1 个 SVG 原生动画（arch / transcode / bookforge 等），字幕按 `say` 读法朗读、屏幕保留原文，动画终态必须能独立看懂。",
    ],
    "solar": [
        "圆盘必须立春置顶顺时针 24 格、四季四色；四等分与十二等分线同为 ink-2 / 1.6px，24 细线 1.35px / 28% 且无虚线。",
        "冬至是动画标杆：terms_circle 聚焦呼吸、figure 慢推 + 四角取景、plum 81 瓣归一化染色，改任一节气模板不得破坏这三处。",
        "竖版节气片使用原生 1080×1920 布局（body.douyin），底部 200px 字幕安全区。",
    ],
    "python": [
        "代码屏与概念屏交替；每期至少一个非代码 SVG 动画（growth / tickclock / helpers / loopmap / flow 等）验证概念。",
        "重点代码行用高亮带 scaleX 扫出；长清单 growth 必须按行描边并让计数器同步到最终行数。",
    ],
    "math": [
        "所有运动类动画位置必须与时间线性成正比（motion / race / meet），禁止缓动，否则会把匀速画成变速。",
        "动画主体旁边必须同时有实时读数（时间/路程/速度或合走），图与数字同帧变化。",
    ],
    "science": [
        "电磁铁 magnet 必须清晰区分通电/断电两段并让 5 枚回形针依次吸起、同时掉落；状态徽标同帧切换。",
        "拼装步骤用 ritual 0.45s 错峰节奏，背景圆环缓慢旋转提供连续运动感。",
    ],
    "keju": [
        "凡画面出现古文、史料统计、制度条文，场景顶层必须带 `cite`，由播放器在字幕上方常驻来源条。",
        "古文引文必须逐字核对原文：科甲定义出光绪《大清会典》卷一〇五；正途/天花板出《清史稿·选举志五·任官之法》（原文续“惟旗员不拘此例”，口播要补“旗员除外”）。",
        "成片最后一屏必须是独立 `references` 资料来源屏，列全古籍与论文，停留 5 秒以上，不能淡出跳过。",
        "科举制度与五贡必须使用层级/组成图（shengyuan / exam_ladder / wugong_hub / zheng_tu），五贡另配独立直观动画图与细目表，不能退化成纯静态表格。",
        "生员必须作为科举最低一层出现：shengyuan 独立屏展示廪膳生 / 增广生 / 附学生，exam_ladder 首块标题为生员并标“最低一层”。",
        "生僻字与多音字走 say：婺源→务源、荫生→印生、佐贰→佐二、廪生→凛生、廪膳生→凛膳生；屏幕与字幕保留原文。",
    ],
    "english": [
        "课本页镜头跟随：每句从上一句中心线移到当前句中心，0.55s 内到位后保持稳定，不做持续抖动或反复缩放。",
        "字幕条按句切换（英文 37/46px、中文 27px），明信片/问答板块置顶，其余贴底，不挡课本正文。",
        "句子间保留 1.0s / 1.35s / 1.8s 停顿，问句后多留 0.5s，节奏由配音与停顿驱动而非随机动画。",
    ],
}

BENCHMARK: dict[str, Any] = {
    "id": "dongzhi",
    "codes": ["S02-dongzhi", "S02-dongzhi-dy"],
    "title": "冬至的故事（横版 + 抖音竖版）",
    "why": "20 屏里同时具备圆盘聚焦呼吸、人物慢推取景、九九消寒 81 瓣归一化染色三大主动画，且横竖版同时间轴；后续所有视频以它为动效与节奏标杆。",
    "signature": [
        "第 4 屏 terms_circle：立春置顶 24 格披萨，4.5s 长出冬至少年扇形并呼吸，其余 23 格压暗 50%，光环扩散。",
        "第 14 / 18 屏 figure：张仲景与九九消寒图先落位，再全程慢推 1.2%，四角取景角标逐段描出。",
        "第 19 屏 plum：9 朵梅 × 9 瓣，按整屏时长归一化为 81 步，花瓣、天数、进度条、九朵标签四路同步。",
        "全片统一规则：入场 0–0.8s、主体 0.55–2.6s、脚注 1.9–2.6s；所有运动为 local 纯函数，任意跳帧一致。",
    ],
    "reference_code": [
        "templates/scenes.js terms_circle (F0=4.5 / eBack / sin 呼吸)",
        "templates/scenes.js figure (scale 1+.012*ei(.6,12) / 四角描边)",
        "templates/scenes.js plum (S0=1.2 / span=max(2.2,dur-1.6) / 81 petals)",
    ],
}

ENGLISH_ANIMATION: dict[str, Any] = {
    "scenes": [
        {
            "template": "zoompan",
            "name": "课本镜头跟随",
            "design": [
                "每句一个片段：镜头中心从上一句位置线性移到当前句中心，0.55s 内 settle 后保持",
                "不同板块预设不同 zoom 倍率；长句气泡单独放宽 zoom，防止切掉句子",
                "片段帧数 = 该句配音时长 × 30fps，镜头与声音逐句对齐",
            ],
            "implementation": "english/unit5-weather/build_book.py: zoompan z=zoom, x/y=mx0+(mx1-mx0)*min(on/16,1)，clip 到边界；分段 001.mp4… 后 concat。",
        },
        {
            "template": "subtitle-overlay",
            "name": "英中字幕条",
            "design": [
                "每句一张 1920×1080 透明字幕 PNG：说话人徽标 + 英文大字 + 中文小字",
                "明信片 / 问答板块字幕条置顶（body.top），其余板块贴底，避开课本正文",
                "英文 >60 字符自动缩到 37px；字幕随句切换，无逐字打字机效果",
            ],
            "implementation": "english/unit5-weather/overlay.html window.render(i) 填 who/en/zh；build_book.py 逐句截图 overlay 后与 zoompan 背景 overlay 合成。",
        },
        {
            "template": "pacing",
            "name": "停顿与节奏",
            "design": [
                "句间停顿按板块分档：1.0s / 1.35s / 1.8s；问句后再多留 0.5s 等孩子反应",
                "语速固定 0.90；不额外叠加入场/退场动画，保证跟读清晰",
            ],
            "implementation": "english/unit5-weather/build_book.py gap_after() + dialogue.json; 音频 48kHz 拼接后 -shortest 封装。",
        },
    ],
    "rules": [
        "镜头只在句首 0.55s 移动，之后保持静止，避免眩晕和遮挡。",
        "字幕条按板块换位（贴底/置顶），绝不遮住课本正文与手写笔记。",
        "一切时长由逐句配音决定；不得为动画效果改变句间停顿。",
    ],
}


def _scene_label(sc: dict) -> str:
    p = sc.get("props") or {}
    label = (
        p.get("title")
        or p.get("head")
        or p.get("kicker")
        or (p.get("lines") or [None])[0]
        or (p.get("left") or {}).get("title")
        or p.get("char")
        or sc.get("template")
        or ""
    )
    return str(label)


def build_episode_animation(
    ep_id: str,
    code: str,
    title: str,
    series_id: str,
    pipeline_id: str,
    cfg: dict | None = None,
) -> dict[str, Any]:
    """生成一期的动态动画规则与逐屏设计档案。"""
    is_english = pipeline_id == "english"
    is_benchmark = ep_id in ("dongzhi", "dongzhi-dy")
    series_id = series_id if series_id in SERIES_ANIMATION_RULES else "solar"

    if is_english:
        scenes = [{"index": i + 1, "key": True, **sc} for i, sc in enumerate(ENGLISH_ANIMATION["scenes"])]
        must = list(ENGLISH_ANIMATION["rules"])
        summary = "English 跟读线：镜头每句 0.55s 平移跟随 + 板块化英中字幕条，节奏完全由配音驱动。"
        key_scene_count = len(scenes)
        scene_count = 0
    else:
        raw_scenes = (cfg or {}).get("scenes") or []
        scene_count = len(raw_scenes)
        scenes = []
        for idx, sc in enumerate(raw_scenes):
            tpl = str(sc.get("template") or "unknown")
            spec = TEMPLATE_ANIMATIONS.get(tpl)
            if spec is None:
                item = {
                    "index": idx + 1,
                    "template": tpl,
                    "label": _scene_label(sc),
                    "name": "未登记模板",
                    "key": False,
                    "design": ["该模板尚未登记动画设计要点，请在 studio/animations.py 的 TEMPLATE_ANIMATIONS 补充。"],
                    "implementation": "templates/scenes.js",
                    "unregistered": True,
                }
            else:
                item = {
                    "index": idx + 1,
                    "template": tpl,
                    "label": _scene_label(sc),
                    "name": spec["name"],
                    "key": bool(spec.get("key")),
                    "design": list(spec.get("design") or []),
                    "implementation": spec.get("implementation", ""),
                    "unregistered": False,
                }
                if spec.get("benchmark_note"):
                    item["benchmark_note"] = spec["benchmark_note"]
            if is_benchmark:
                item["benchmark"] = True
            scenes.append(item)
        key_scene_count = sum(1 for s in scenes if s.get("key"))
        must = [
            "每期至少 1 个（建议 2–4 个）由时间改变 SVG 几何/属性的主动画；纯淡入上浮不计。",
            f"本期主图形按「{BENCHMARK['title']}」标杆对照：先落位再运动，所有状态是 local 的纯函数。",
            "底部预留 200px 字幕安全区；重点动画在手机宽度 360px 下仍能看懂。",
            "出片前用 snap.py 抽动画起点 / 中段 / 末尾三帧，三帧必须明显不同，且跳回同一 local 画面可复原。",
        ]
        series_rules = SERIES_ANIMATION_RULES.get(series_id, [])
        must.extend(series_rules)
        summary = (
            f"{scene_count} 屏 · {key_scene_count} 个主 SVG 动画屏；"
            + ("本期即动画标杆：横竖同时间轴，" if is_benchmark else "以冬至为标杆，")
            + "主图形按「落位 → 过程 → 定格」三段推进。"
        )

    return {
        "rule_id": f"{code}-ANIM",
        "code": code,
        "episode_id": ep_id,
        "rule_name": f"{title} · 动态动画规则",
        "summary": summary,
        "is_benchmark": is_benchmark,
        "benchmark_ref": BENCHMARK["id"],
        "benchmark_codes": BENCHMARK["codes"],
        "must": must,
        "scene_count": scene_count,
        "key_scene_count": key_scene_count,
        "scenes": scenes,
        "global_rules": [{"id": r["id"], "title": r["title"]} for r in ANIMATION_RULES],
    }


def guidelines() -> dict[str, Any]:
    """供管线台首页展示的全局动画规范。"""
    return {
        "rules": ANIMATION_RULES,
        "templates": [
            {"template_key": k, **v} for k, v in TEMPLATE_ANIMATIONS.items()
        ],
        "series_rules": [
            {"series_id": sid, "rules": rules} for sid, rules in SERIES_ANIMATION_RULES.items()
        ],
        "benchmark": BENCHMARK,
        "english": ENGLISH_ANIMATION,
    }