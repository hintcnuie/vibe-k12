/* ============================================================
   场景模板库
   每个模板 = (props) => { el, update(local, dur) }
   update 必须是纯函数：给定 local 时间，画面状态唯一确定
   —— 这样 Playwright 才能任意跳帧，渲染可断点续跑
   ============================================================ */
(function () {
  const clamp01 = v => v < 0 ? 0 : v > 1 ? 1 : v;
  const eOut = t => 1 - Math.pow(1 - t, 3);
  const eInOut = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  // 轻微回弹，只用于"切片长出来"这类有体积感的动作
  const c1 = 1.70158, c3 = c1 + 1;
  const eBack = t => 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
  const p = (l, s, d) => clamp01((l - s) / d);
  const eo = (l, s, d) => eOut(p(l, s, d));
  const ei = (l, s, d) => eInOut(p(l, s, d));
  // 取小数部分（循环动画用：扫光、小圆点转圈、卡片轮播高亮）
  const frac = v => v - Math.floor(v);
  // 同一页里多个实例需要唯一 id（clipPath 用）
  let __uid = 0;

  // 竖版：模板需要按 1080×1440 重排时用它分支
  // 注意 scenes.js 在 player 注入 portrait class 之前就已求值，必须调用时再判断
  const isPortrait = () => document.body.classList.contains('portrait');

  /* 字形演变线稿：100×100 视口风格，stroke=currentColor，太阳/红点单独上色 */
  const GLYPHS = {
    /* 甲骨文：一缕丝线拱起，两头各打一个疙瘩（结） */
    jiagu: `
      <path d="M72 246 Q72 78 150 78 Q228 78 228 246"/>
      <circle cx="72" cy="246" r="27"/>
      <circle cx="228" cy="246" r="27"/>`,
    /* 金文：圆天幕罩住太阳，左右两横像锁 */
    jinwen: `
      <path d="M64 236 Q64 84 150 84 Q236 84 236 236"/>
      <line x1="64" y1="236" x2="64" y2="272"/>
      <line x1="236" y1="236" x2="236" y2="272"/>
      <line x1="48" y1="196" x2="108" y2="196"/>
      <line x1="192" y1="196" x2="252" y2="196"/>
      <circle class="gl-sun" cx="150" cy="146" r="32"/>
      <circle class="gl-dot" cx="150" cy="146" r="7"/>`,
    /* 小篆：日消失，天幕下添冰凌交叉 */
    xiaozhuan: `
      <path d="M78 150 Q78 74 150 74 Q222 74 222 150"/>
      <line x1="52" y1="172" x2="248" y2="172"/>
      <line x1="116" y1="206" x2="150" y2="266"/>
      <line x1="184" y1="206" x2="150" y2="266"/>
      <line x1="150" y1="196" x2="150" y2="226"/>`,

    /* 雪 · 甲骨文：雨字头（横+穹顶+雨滴），下面两只手（乂） */
    xuejiagu: `
      <line x1="90" y1="34" x2="210" y2="34"/>
      <path d="M78 96 Q78 56 150 56 Q222 56 222 96"/>
      <line x1="150" y1="56" x2="150" y2="104"/>
      <line x1="100" y1="112" x2="96" y2="132"/>
      <line x1="150" y1="112" x2="150" y2="132"/>
      <line x1="200" y1="112" x2="204" y2="132"/>
      <line x1="86" y1="168" x2="134" y2="224"/>
      <line x1="134" y1="168" x2="86" y2="224"/>
      <line x1="166" y1="168" x2="214" y2="224"/>
      <line x1="214" y1="168" x2="166" y2="224"/>`,
    /* 雪 · 金文：上为落雪分叉，中为接雪三横（手），下为融水水波纹 */
    xuejinwen: `
      <line x1="105" y1="58" x2="105" y2="178"/>
      <line x1="195" y1="58" x2="195" y2="178"/>
      <line x1="105" y1="58" x2="88" y2="42"/>
      <line x1="105" y1="58" x2="122" y2="42"/>
      <line x1="195" y1="58" x2="178" y2="42"/>
      <line x1="195" y1="58" x2="212" y2="42"/>
      <line x1="72" y1="112" x2="228" y2="112"/>
      <line x1="72" y1="140" x2="228" y2="140"/>
      <line x1="72" y1="168" x2="228" y2="168"/>
      <line x1="105" y1="178" x2="96" y2="196"/>
      <line x1="105" y1="178" x2="114" y2="196"/>
      <line x1="195" y1="178" x2="186" y2="196"/>
      <line x1="195" y1="178" x2="204" y2="196"/>
      <path d="M70 222 Q100 212 130 222 T190 222 T230 222"/>
      <path d="M84 246 Q114 236 144 246 T204 246"/>
      <path d="M100 268 Q130 258 160 268 T210 268"/>`,
    /* 兆 · 小篆：三个卜形（比金文多一个卜） */
    zhaoxiaozhuan: `
      <line x1="226" y1="70" x2="226" y2="230"/>
      <line x1="206" y1="130" x2="244" y2="130"/>
      <line x1="158" y1="100" x2="158" y2="220"/>
      <line x1="136" y1="130" x2="176" y2="130"/>
      <line x1="96" y1="110" x2="96" y2="216"/>
      <line x1="76" y1="138" x2="114" y2="138"/>`,
    /* 雪 · 小篆：雨字头 + 彗（两枝竹枝）+ 下手形三横带弯尾 */
    xuexiaozhuan: `
      <line x1="90" y1="34" x2="210" y2="34"/>
      <path d="M78 92 Q78 54 150 54 Q222 54 222 92"/>
      <line x1="104" y1="76" x2="138" y2="76"/>
      <line x1="162" y1="76" x2="196" y2="76"/>
      <line x1="150" y1="54" x2="150" y2="100"/>
      <line x1="105" y1="120" x2="105" y2="176"/>
      <line x1="105" y1="138" x2="88" y2="126"/>
      <line x1="105" y1="138" x2="122" y2="126"/>
      <line x1="195" y1="120" x2="195" y2="176"/>
      <line x1="195" y1="138" x2="178" y2="126"/>
      <line x1="195" y1="138" x2="212" y2="126"/>
      <line x1="84" y1="206" x2="216" y2="206"/>
      <line x1="84" y1="228" x2="216" y2="228"/>
      <line x1="84" y1="250" x2="216" y2="250"/>
      <path d="M216 206 Q232 228 214 250"/>`
  };

  /* 六角雪花（线稿，currentColor） */
  const flakeSvg = (r = 10) => `
    <svg viewBox="-12 -12 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
      <line x1="-${r}" y1="0" x2="${r}" y2="0"/>
      <line x1="-${(r * .5).toFixed(1)}" y1="-${(r * .866).toFixed(1)}" x2="${(r * .5).toFixed(1)}" y2="${(r * .866).toFixed(1)}"/>
      <line x1="-${(r * .5).toFixed(1)}" y1="${(r * .866).toFixed(1)}" x2="${(r * .5).toFixed(1)}" y2="-${(r * .866).toFixed(1)}"/>
    </svg>`;

  const mk = (tag, cls, html) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    return e;
  };
  const rise = (n, pr, dist = 34) => {
    n.style.opacity = pr.toFixed(3);
    n.style.transform = `translateY(${(1 - pr) * dist}px)`;
  };
  const pop = (n, pr, from = .88) => {
    const s = from + (1 - from) * pr;
    n.style.opacity = pr.toFixed(3);
    n.style.transform = `scale(${s.toFixed(3)})`;
  };
  const wipeDown = (n, pr) => {
    n.style.clipPath = `inset(0 0 ${((1 - pr) * 100).toFixed(2)}% 0)`;
  };

  window.SCENES = {

    /* 01 封面 */
    cover(p_) {
      if (p_.full) {
        const el = mk('div', 'cover full', `<img class="cv-full" src="${p_.full}" alt="">`);
        return { el, update() {} };
      }
      const multi = (p_.title || '').includes('<br>') ? ' cv-multi' : '';
      const el = mk('div', 'cover' + (p_.art ? ' has-art' : ''), `
        ${p_.art ? `<img class="cv-art" src="${p_.art}" alt=""${p_.artStyle ? ` style="${p_.artStyle}"` : ''}>` : ''}
        <div class="cv-kicker"${p_.kickerStyle ? ` style="${p_.kickerStyle}"` : ''}>${p_.kicker || ''}</div>
        <div class="cv-title${multi}"${p_.size ? ` style="font-size:${p_.size}px"` : ''}>${p_.title || ''}</div>
        <div class="cv-rule"></div>
        <div class="cv-sub"${p_.subStyle ? ` style="${p_.subStyle}"` : ''}>${p_.sub || ''}</div>
        <div class="cv-seal seal" style="width:74px;height:118px;">${p_.seal || ''}</div>
        <div class="cv-corner">${p_.corner || ''}</div>`);
      const q = s => el.querySelector(s);
      const kicker = q('.cv-kicker'), title = q('.cv-title'),
            rule = q('.cv-rule'), sub = q('.cv-sub'), seal = q('.cv-seal'),
            art = q('.cv-art');
      return {
        el, update(l) {
          kicker.style.opacity = eo(l, 0, .6).toFixed(3);
          const tp = eo(l, .18, 1.0);
          title.style.opacity = tp.toFixed(3);
          title.style.transform = `translateY(${(1 - tp) * 22}px)`;
          rule.style.width = (ei(l, 1.05, .9) * 320).toFixed(1) + 'px';
          sub.style.opacity = eo(l, 1.3, .7).toFixed(3);
          const sp = eo(l, 1.75, .65);
          seal.style.opacity = (sp * .92).toFixed(3);
          seal.style.transform = `scale(${(1.14 - .14 * sp).toFixed(3)}) rotate(${(-7 + 7 * sp).toFixed(2)}deg)`;
          if (art) {
            /* 插图轻微上下漂浮（连续待机动画，位置由 local 时间纯函数算出） */
            const ap = eo(l, 1.2, .8);
            art.style.opacity = ap.toFixed(3);
            art.style.transform = `translateY(${(Math.sin(l * 1.3) * 10 * ap).toFixed(1)}px)`;
          }
        }
      };
    },

    /* 02 四季 */
    seasons(p_) {
      const items = p_.items || [];
      const el = mk('div', 'seasons', `
        <div class="sz-head">${p_.head || '一年四季'}</div>
        <div class="sz-row">${items.map(it => `
          <div class="sz-item"><div class="sz-c">${it.t}</div><div class="sz-s">${it.s}</div></div>`).join('')}
        </div>
        <div class="sz-baseline"></div>`);
      const head = el.querySelector('.sz-head');
      const nodes = [...el.querySelectorAll('.sz-item')];
      const base = el.querySelector('.sz-baseline');
      const act = typeof p_.active === 'number' ? p_.active : -1;
      const actAt = .35 + Math.max(0, act) * .28 + 1.0;
      return {
        el, update(l) {
          head.style.opacity = eo(l, 0, .55).toFixed(3);
          nodes.forEach((n, i) => {
            const pr = eo(l, .35 + i * .28, .7);
            pop(n, pr, .9);
            n.classList.toggle('on', i === act && l >= actAt);
          });
          base.style.opacity = ei(l, .1, 1.1).toFixed(3);
        }
      };
    },

    /* 02b 四季披萨：四块 90° 扇形依次生长（几何由时间直接算出） */
    seasons_pie(p_) {
      const items = (p_.items || []).slice(0, 4);
      const R = 268, CX = 300, CY = 300;
      const midOf = i => (-45 + 90 * i) * Math.PI / 180;
      const labs = items.map((it, i) => {
        const a = midOf(i), lx = CX + .60 * R * Math.cos(a), ly = CY + .60 * R * Math.sin(a);
        return `<g class="pie-lab"><text class="pie-l-c" x="${lx.toFixed(1)}" y="${(ly - 16).toFixed(1)}">${it.t || ''}</text>
                <text class="pie-l-s" x="${lx.toFixed(1)}" y="${(ly + 40).toFixed(1)}">${it.s || ''}</text></g>`;
      }).join('');
      const el = mk('div', 'pie', `
        <div class="pie-head">${p_.head || '一年四季'}</div>
        <div class="pie-dial">
          <svg class="pie-svg" viewBox="0 0 600 600">
            <circle class="pie-ring" cx="300" cy="300" r="292"></circle>
            ${items.map((_, i) => `<path class="pie-slice s${i}" d=""></path>`).join('')}
            <path class="pie-arc" d=""></path>
            <circle class="pie-hub" cx="300" cy="300" r="36"></circle>
            <text class="pie-hub-t" x="300" y="300">年</text>
            ${labs}
          </svg>
        </div>`);
      const head = el.querySelector('.pie-head');
      const ring = el.querySelector('.pie-ring');
      const hub = el.querySelector('.pie-hub');
      const hubT = el.querySelector('.pie-hub-t');
      const slices = [...el.querySelectorAll('.pie-slice')];
      const labels = [...el.querySelectorAll('.pie-lab')];
      const harc = el.querySelector('.pie-arc');

      const arc = (i, r) => {
        const a0 = (-90 + 90 * i) * Math.PI / 180;
        const a1 = (-90 + 90 * (i + 1)) * Math.PI / 180;
        const x0 = (CX + r * Math.cos(a0)).toFixed(2), y0 = (CY + r * Math.sin(a0)).toFixed(2);
        const x1 = (CX + r * Math.cos(a1)).toFixed(2), y1 = (CY + r * Math.sin(a1)).toFixed(2);
        return `M${CX},${CY} L${x0},${y0} A${r},${r} 0 0,1 ${x1},${y1} Z`;
      };

      return {
        el, update(l) {
          head.style.opacity = eo(l, 0, .55).toFixed(3);
          ring.style.opacity = ei(l, 0, .9).toFixed(3);
          slices.forEach((n, i) => {
            const st = .32 + i * .42;
            const r = R * Math.min(1, eBack(p(l, st, .95)));
            n.setAttribute('d', arc(i, Math.max(r, .5)));
            n.style.opacity = eo(l, st, .2) > 0 ? 1 : 0;
            labels[i].style.opacity = eo(l, st + .45, .6).toFixed(3);
          });
          const hp = eo(l, 2.45, .7);          // 冬至那块收尾高亮
          const A0 = 180 * Math.PI / 180, A1 = 270 * Math.PI / 180;
          const hr = R * 1.002;
          const hx0 = (CX + hr * Math.cos(A0)), hy0 = (CY + hr * Math.sin(A0));
          const hx1 = (CX + hr * Math.cos(A1)), hy1 = (CY + hr * Math.sin(A1));
          harc.setAttribute('d', `M${hx0.toFixed(1)},${hy0.toFixed(1)} A${hr},${hr} 0 0,1 ${hx1.toFixed(1)},${hy1.toFixed(1)}`);
          const arcLen = Math.PI / 2 * hr;
          harc.style.strokeDasharray = `${(arcLen * hp).toFixed(1)} 999`;
          harc.style.opacity = hp > 0 ? 1 : 0;
          if (hp > 0) {
            labels[3].style.transform = `scale(${(1 + .08 * hp).toFixed(3)})`;
            labels[3].style.transformOrigin = `${CX}px ${CY}px`;
          }
          hub.style.opacity = ei(l, 2.1, .6).toFixed(3);
          hubT.style.opacity = ei(l, 2.15, .6).toFixed(3);
        }
      };
    },

    /* 02c 黄道圆盘：圆 → 十字四分 → 12 月 → 24 节气，24 名按黄经落位 */
    terms_circle(p_) {
      /* 从春分（0°，正上方）起顺时针；card=二分二至 */
      /* 按传统顺序从「立春」起顺时针排：四立落在 12/3/6/9 点，与通行节气图一致 */
      const TERMS = [
        ["立春", 0], ["雨水", 0], ["惊蛰", 0],
        ["春分", 1], ["清明", 0], ["谷雨", 0],
        ["立夏", 0], ["小满", 0], ["芒种", 0],
        ["夏至", 1], ["小暑", 0], ["大暑", 0],
        ["立秋", 0], ["处暑", 0], ["白露", 0],
        ["秋分", 1], ["寒露", 0], ["霜降", 0],
        ["立冬", 0], ["小雪", 0], ["大雪", 0],
        ["冬至", 1], ["小寒", 0], ["大寒", 0]
      ];
      const CX = 300, CY = 300, R = 205, LR = 252;
      const rad = i => i * 15 * Math.PI / 180;
      const pt = (r, i) => [CX + r * Math.sin(rad(i)), CY - r * Math.cos(rad(i))];

      const diam = [0, 90, 180, 270];                       // 十字两条直径
      const m12 = [30, 60, 120, 150, 210, 240, 300, 330];   // 四分之一再三等分
      const m24 = [15, 45, 75, 105, 135, 165, 195, 225, 255, 285, 315, 345]; // 再二分

      /* 四季色块：画面里 24 块「披萨」按春绿 / 夏粉 / 秋橙 / 冬蓝分组。
         quarterFill=true（如《节气的由来》边画线边数份数）时只铺 4 个 90° 象限，
         不提前画出 24 道白缝，避免抢在旁白前面把圆分成 24 份。 */
      const sliceD = (a0, a1) => {
        const [x0, y0] = pt(R, a0), [x1, y1] = pt(R, a1);
        return `M${CX},${CY} L${x0.toFixed(2)},${y0.toFixed(2)} ` +
               `A${R},${R} 0 0,1 ${x1.toFixed(2)},${y1.toFixed(2)} Z`;
      };
      const sectorHtml = p_.quarterFill
        ? [0, 1, 2, 3].map(q =>
            `<path class="tc-sector s${q}" d="${sliceD(q * 6, (q + 1) * 6)}"></path>`).join('')
        : TERMS.map((_, i) =>
            `<path class="tc-sector s${Math.floor(i / 6)}" d="${sliceD(i - .46, i + .46)}"></path>`).join('');

      const spokes = arr => arr.map(a => {
        const i = Math.round(a / 15);
        const [x2, y2] = pt(R, i);
        return `<line class="tc-spoke" x1="${CX}" y1="${CY}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}"/>`;
      }).join('');

      const labHtml = TERMS.map(([name, card], i) => {
        const [lx, ly] = pt(LR, i);
        return `<text class="tc-lab${card ? ' card' : ''}" x="${lx.toFixed(1)}" y="${ly.toFixed(1)}">${name}</text>`;
      }).join('');

      /* 可选：focus = "冬至" —— 把一块「披萨」拉出来高亮（issue #1 要求强调冬至） */
      const focusName = p_.focus || '';
      const fi = focusName ? TERMS.findIndex(t => t[0] === focusName) : -1;
      const fA = fi >= 0 ? fi * 15 : 0;
      const wedgeD = r => {
        const [x0, y0] = [CX + r * Math.sin((fA - 7.5) * Math.PI / 180),
                          CY - r * Math.cos((fA - 7.5) * Math.PI / 180)];
        const [x1, y1] = [CX + r * Math.sin((fA + 7.5) * Math.PI / 180),
                          CY - r * Math.cos((fA + 7.5) * Math.PI / 180)];
        return `M${CX},${CY} L${x0.toFixed(2)},${y0.toFixed(2)} ` +
               `A${r.toFixed(2)},${r.toFixed(2)} 0 0,1 ${x1.toFixed(2)},${y1.toFixed(2)} Z`;
      };
      const [hlx, hly] = pt(LR, fi >= 0 ? fi : 0);

      const el = mk('div', 'tc tc-circle', `
        <div class="tc-head">${p_.head || '黄道二十四节气圆盘'}</div>
        <div class="tc-dial">
          <svg class="tc-svg" viewBox="0 0 600 600">
            <g class="tc-seasons">${sectorHtml}</g>
            <circle class="tc-ring" cx="${CX}" cy="${CY}" r="${R}"></circle>
            ${fi >= 0 ? `<path class="tc-wedge" d=""></path>
            <ellipse class="tc-halo" cx="${hlx.toFixed(1)}" cy="${hly.toFixed(1)}" rx="41" ry="26"></ellipse>` : ''}
            <g class="tc-diam">${spokes(diam)}</g>
            <g class="tc-m12">${spokes(m12)}</g>
            <g class="tc-m24">${spokes(m24)}</g>
            <circle class="tc-hub" cx="${CX}" cy="${CY}" r="30"></circle>
            <text class="tc-hub-t" x="${CX}" y="${CY}">节气</text>
            ${labHtml}
          </svg>
        </div>`);

      const ring = el.querySelector('.tc-ring');
      const seasons = el.querySelector('.tc-seasons');
      const diamG = el.querySelector('.tc-diam');
      const spokes12 = [...el.querySelectorAll('.tc-m12 .tc-spoke')];
      const spokes24 = [...el.querySelectorAll('.tc-m24 .tc-spoke')];
      const labNodes = [...el.querySelectorAll('.tc-lab')];
      const hub = el.querySelector('.tc-hub'), hubT = el.querySelector('.tc-hub-t');
      const wedge = el.querySelector('.tc-wedge');
      const halo = el.querySelector('.tc-halo');
      /* 高亮从最后一个标签出现之后开始，给够「先看全盘、再点出冬至」的节奏 */
      const F0 = fi >= 0 ? 4.5 : 9999;

      return {
        el, update(l) {
          const ringOp = ei(l, 0, .9);
          ring.style.opacity = ringOp.toFixed(3);
          seasons.style.opacity = ringOp.toFixed(3);
          diamG.style.opacity = ei(l, .12, .5).toFixed(3);
          spokes12.forEach((n, i) => n.style.opacity = eo(l, 1.5 + i * .1, .6).toFixed(3));
          spokes24.forEach((n, i) => n.style.opacity = eo(l, 2.3 + i * .08, .6).toFixed(3));
          const ft = fi >= 0 ? eo(l, F0, .6) : 0;        // 聚焦进度 0→1
          labNodes.forEach((n, i) => {
            const pr = eo(l, 3.1 + i * .055, .7);
            const dim = i === fi ? 1 : 1 - .5 * ft;      // 其余节气压暗，视线只留冬至
            n.style.opacity = (pr * dim).toFixed(3);
            const s = i === fi ? .9 + .1 * pr + .22 * ft : .9 + .1 * pr;
            n.style.transform = `scale(${s.toFixed(3)})`;
            if (i === fi) n.classList.toggle('focus', ft > .02);
          });
          hub.style.opacity = ei(l, 1.2, .6).toFixed(3);
          hubT.style.opacity = ei(l, 1.3, .6).toFixed(3);
          if (wedge) {
            /* 扇形从圆心「长」出来，落在冬至那一格；之后缓慢呼吸 */
            const gr = eBack(p(l, F0, .75));
            wedge.setAttribute('d', wedgeD(Math.max(R * gr, .5)));
            const breathe = .84 + .16 * Math.sin((l - F0) * 2.2);
            wedge.style.opacity = (ft * breathe).toFixed(3);
          }
          if (halo) {
            const rp = 1 + .10 * Math.sin((l - F0) * 3.0);
            halo.style.opacity = (.66 * ft).toFixed(3);
            halo.setAttribute('rx', (41 * (rp * ft + (1 - ft))).toFixed(2));
            halo.setAttribute('ry', (26 * (rp * ft + (1 - ft))).toFixed(2));
          }
        }
      };
    },

    /* 03 陈述：SVG 笔刷下划线描边生长（stroke-dashoffset）+ 童趣主题的浮动小圆点 */
    statement(p_) {
      const lines = p_.lines || [];
      const DECO = [[8, 20, 2.2, 'var(--yellow,#FFC53D)'], [92, 24, 1.8, 'var(--teal,#16C79A)'],
                    [10, 78, 2.0, 'var(--blue,#2E8BF0)'], [90, 80, 1.6, 'var(--red,#FF5B5B)'],
                    [30, 12, 1.3, 'var(--blue,#2E8BF0)'], [72, 90, 1.5, 'var(--teal,#16C79A)']];
      const deco = DECO.map(([x, y, r, c], i) =>
        `<circle class="st-dot" data-i="${i}" cx="${x}" cy="${y}" r="${r}" fill="${c}"/>`).join('');
      const el = mk('div', 'stmt', `
        <svg class="st-bg" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">${deco}</svg>
        <div class="st-l1">${lines[0] || ''}</div>
        <div class="st-l2"${p_.s2 ? ` style="font-size:${p_.s2}px"` : ''}>${lines[1] || ''}</div>
        <div class="st-line"><svg viewBox="0 0 460 26" preserveAspectRatio="none">
          <path class="st-brush" d="M8 17 C 70 5 130 7 196 13 S 330 19 452 8" pathLength="1"/></svg></div>
        <div class="st-foot">${p_.foot || ''}</div>`);
      const l1 = el.querySelector('.st-l1'), l2 = el.querySelector('.st-l2'),
            brush = el.querySelector('.st-brush'), foot = el.querySelector('.st-foot');
      const dots = [...el.querySelectorAll('.st-dot')];
      return {
        el, update(l) {
          rise(l1, eo(l, 0, .85), 26);
          rise(l2, eo(l, .55, .95), 34);
          const q = ei(l, 1.25, .85);
          brush.style.strokeDashoffset = (1 - q).toFixed(3);
          foot.style.opacity = eo(l, 1.85, .8).toFixed(3);
          dots.forEach((d, i) => {
            const ph = l * 1.35 + i * 1.7;
            const vis = eo(l, .3 + i * .12, .7);
            d.setAttribute('r', (DECO[i][2] * (0.85 + .25 * Math.sin(ph)) * vis).toFixed(2));
            d.setAttribute('cx', (DECO[i][0] + Math.sin(l * .5 + i * 1.3) * 1.8).toFixed(2));
            d.setAttribute('cy', (DECO[i][1] + Math.cos(l * .42 + i * .9) * 2.2).toFixed(2));
            d.style.opacity = (vis * (.40 + .20 * Math.sin(ph * .8 + 1))).toFixed(3);
          });
        }
      };
    },

    /* 04 单字 */
    bigchar(p_) {
      const el = mk('div', 'bc', `
        <div class="bc-left">
          <div class="bc-char">${p_.char || ''}</div>
          <div class="bc-py">${p_.pinyin || ''}</div>
          <div class="bc-gloss">${p_.gloss || ''}</div>
        </div>
        <div class="bc-right">${(p_.pairs || []).map(x => `
          <div class="bc-pair"><span class="bc-k">${x.k}</span><span class="bc-v">${x.v}</span></div>`).join('')}
        </div>`);
      const ch = el.querySelector('.bc-char'), py = el.querySelector('.bc-py'),
            gl = el.querySelector('.bc-gloss'),
            pairs = [...el.querySelectorAll('.bc-pair')];
      return {
        el, update(l) {
          wipeDown(ch, eo(l, 0, .95));
          py.style.opacity = eo(l, .8, .6).toFixed(3);
          gl.style.opacity = eo(l, 1.05, .75).toFixed(3);
          pairs.forEach((n, i) => rise(n, eo(l, 1.35 + i * .35, .8), 30));
        }
      };
    },

    /* 05 引文 */
    quote(p_) {
      const lines = p_.lines || [];
      const bodyStyle = p_.font ? `style="font-size:${p_.font}px;"` : '';
      const horiz = p_.mode === 'h' ? ' h' : '';   // 长句/童谣用横排，竖排一行放不下
      const el = mk('div', 'quote-wrap' + horiz, `
        <div class="q-rule"></div>
        <div class="q-body${horiz}" ${bodyStyle}>${lines.map(t => `<div class="q-line">${t}</div>`).join('')}</div>
        <div class="q-source">——${p_.source || ''}</div>`);
      const rule = el.querySelector('.q-rule');
      const ls = [...el.querySelectorAll('.q-line')];
      const src = el.querySelector('.q-source');
      return {
        el, update(l) {
          rule.style.width = (ei(l, 0, .8) * 210).toFixed(1) + 'px';
          ls.forEach((n, i) => wipeDown(n, eo(l, .3 + i * .7, 1.1)));
          src.style.opacity = eo(l, 1.95, .7).toFixed(3);
        }
      };
    },

    /* 06 对比 */
    compare(p_) {
      const col = c => `
        <div class="cmp-col">
          <div class="cmp-t">${c.title || ''}</div>
          <ul class="cmp-list">${(c.items || []).map(t => `<li><span class="cmp-dot"></span>${t}</li>`).join('')}</ul>
        </div>`;
      const el = mk('div', 'cmp',
        col(p_.left || {}) + `<div class="cmp-div"></div>` + col(p_.right || {}));
      const cols = [...el.querySelectorAll('.cmp-col')];
      const titles = [...el.querySelectorAll('.cmp-t')];
      const div = el.querySelector('.cmp-div');
      const lis = [...el.querySelectorAll('.cmp-list li')];
      const n = (p_.left.items || []).length;
      return {
        el, update(l) {
          titles.forEach((t, i) => t.style.opacity = eo(l, i * .3, .6).toFixed(3));
          div.style.height = (ei(l, .2, .9) * 470).toFixed(1) + 'px';
          lis.forEach((li, i) => {
            const col_ = i < n ? 0 : 1;
            const idx = i < n ? i : i - n;
            rise(li, eo(l, .55 + col_ * .3 + idx * .3, .7), 26);
          });
        }
      };
    },

    /* 代码卡片：文件条 + 行号 + 行级高亮（第二期讲代码用）
       props: file / tag / lines[{t,k:'c'|'k',hl}] / note / fs / w */
    code(p_) {
      const esc = v => String(v).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
      const rows = p_.lines || [];
      const el = mk('div', 'cd', `
        <div class="cd-bar">
          <span class="cd-dot"></span><span class="cd-dot"></span><span class="cd-dot"></span>
          <span class="cd-file">${esc(p_.file || 'demo.py')}</span>
          <span class="cd-tag">${esc(p_.tag || 'Python')}</span>
        </div>
        <div class="cd-body">
          ${rows.map((r, i) => {
            const t = typeof r === 'string' ? { t: r } : r;
            const cls = 'cd-line' + (t.hl ? ' hl' : '') + (t.k ? ' ' + t.k : '');
            return `<div class="${cls}"><span class="cd-num">${i + 1}</span>` +
                   `<span class="cd-src">${esc(t.t)}</span>` +
                   `${t.hl ? '<span class="cd-band"></span>' : ''}</div>`;
          }).join('')}
        </div>
        ${p_.note ? `<div class="cd-note">${p_.note}</div>` : ''}`);
      if (p_.w) el.style.width = p_.w + 'px';
      if (p_.fs) el.style.setProperty('--cd-fs', p_.fs + 'px');
      const bar = el.querySelector('.cd-bar'), note = el.querySelector('.cd-note');
      const ls = [...el.querySelectorAll('.cd-line')];
      const bands = [...el.querySelectorAll('.cd-band')];
      return {
        el, update(l) {
          bar.style.opacity = eo(l, .1, .5).toFixed(3);
          ls.forEach((n, i) => rise(n, eo(l, .35 + i * .11, .6), 16));
          bands.forEach(b => {
            const row = b.parentElement;
            const idx = ls.indexOf(row);
            const pr = ei(l, .6 + idx * .11, .7);
            b.style.transform = `scaleX(${pr.toFixed(3)})`;
            b.style.opacity = (.9 * pr).toFixed(3);
          });
          if (note) note.style.opacity = eo(l, .5 + rows.length * .11, .8).toFixed(3);
        }
      };
    },

    /* 07 时间线 */
    timeline(p_) {
      const pts = p_.points || [];
      const act = typeof p_.active === 'number' ? p_.active : -1;
      const el = mk('div', 'tl', `
        <div class="tl-badge">${p_.badge || ''}</div>
        <div class="tl-axis"></div>
        <div class="tl-nodes"><span class="tl-run"></span>${pts.map(t => `
          <div class="tl-node"><span class="tl-dot"></span><span class="tl-name">${t}</span></div>`).join('')}
        </div>
        <div class="tl-fact">${p_.fact || ''}</div>`);
      const badge = el.querySelector('.tl-badge'), axis = el.querySelector('.tl-axis'),
            nodes = [...el.querySelectorAll('.tl-node')], fact = el.querySelector('.tl-fact'),
            run = el.querySelector('.tl-run');
      return {
        el, update(l) {
          badge.style.opacity = eo(l, 0, .55).toFixed(3);
          axis.style.transform = `scaleX(${ei(l, .25, 1.0).toFixed(3)})`;
          nodes.forEach((n, i) => {
            const pr = eo(l, .9 + i * .35, .65);
            n.style.opacity = pr.toFixed(3);
            n.style.transform = `translateY(${(1 - pr) * 22}px)`;
            n.classList.toggle('on', i === act && l >= 2.3);
          });
          /* 红色游标沿轴走一遍，停在当前节点上（时间在流动的视觉锚点） */
          const gi = Math.max(0, act), span = 1120 / Math.max(1, pts.length - 1);
          const prog = eInOut(p(l, 1.0, 1.3));
          run.style.left = `${(60 + span * gi * prog - 6).toFixed(1)}px`;
          run.style.opacity = p(l, 1.0, 1.5) > 0 ? 1 : 0;
          fact.style.opacity = eo(l, 2.5, .8).toFixed(3);
        }
      };
    },

    /* 08 仪式 */
    ritual(p_) {
      const steps = p_.steps || [];
      const el = mk('div', 'rt', `
        <div class="rt-head">
          <div class="rt-kicker">${p_.kicker || ''}</div>
          <div class="rt-title">${p_.title || ''}</div>
        </div>
        <div class="rt-steps">${steps.map(s => `
          <div class="rt-step"><div class="rt-n">${s.n}</div><div class="rt-t">${s.t}</div></div>`).join('')}
        </div>
        <div class="rt-ring"></div>`);
      const head = el.querySelector('.rt-head');
      const st = [...el.querySelectorAll('.rt-step')];
      const ring = el.querySelector('.rt-ring');
      return {
        el, update(l) {
          head.style.opacity = eo(l, 0, .8).toFixed(3);
          head.style.transform = `translateY(${(1 - eo(l, 0, .8)) * 16}px)`;
          st.forEach((n, i) => rise(n, eo(l, 1.0 + i * .45, .75), 28));
          const rp = ei(l, 0, 3.2);
          ring.style.transform = `rotate(${(rp * 40).toFixed(2)}deg)`;
          ring.style.opacity = (0.5 + 0.3 * rp).toFixed(3);
        }
      };
    },

    /* 09 补冬 */
    food(p_) {
      const cards = p_.items || [];
      const el = mk('div', 'fd' + (p_.tight ? ' tight' : ''), `
        <div class="fd-title">${p_.title || ''}</div>
        <div class="fd-cards">${cards.map(c => `
          <div class="fd-card">
            <div class="fd-icon">${c.icon ? `<i class="fd-ico">${window.ICONS[c.icon] || ''}</i>` : c.e}</div>
            <div class="fd-name">${c.n}</div>
            <div class="fd-desc">${c.d}</div>
          </div>`).join('')}
        </div>
        <div class="fd-note">${p_.note || ''}</div>`);
      const title = el.querySelector('.fd-title');
      const cs = [...el.querySelectorAll('.fd-card')];
      const note = el.querySelector('.fd-note');
      return {
        el, update(l) {
          title.style.opacity = eo(l, 0, .6).toFixed(3);
          cs.forEach((n, i) => pop(n, eo(l, .75 + i * .3, .8), .9));
          note.style.opacity = eo(l, 1.95, .8).toFixed(3);
        }
      };
    },

    /* 11 成绩表（数学课用：表头 + 行，可高亮一行） */
    table(p_) {
      const cols = p_.cols || [];
      const rows = p_.rows || [];
      const widths = (p_.widths || cols.map(() => 1)).map(w => w + 'fr').join(' ');
      const el = mk('div', 'tb', `
        <div class="tb-inner" style="transform:scale(${p_.scale || 1})">
        <div class="tb-title">${p_.title || ''}</div>
        <div class="tb-grid" style="grid-template-columns:${widths};${p_.width ? `width:${p_.width}px;` : ''}">
          ${cols.map(c => `<div class="tb-cell tb-head">${c}</div>`).join('')}
          ${rows.map((r, i) => r.cells.map((c, j) =>
            `<div class="tb-cell tb-body" data-row="${i}">${j === 0 && r.icon && window.ICONS[r.icon] ? `<i class="tb-ico">${window.ICONS[r.icon]}</i>` : ''}${c}</div>`).join('')).join('')}
        </div>
        <div class="tb-note">${p_.note || ''}</div>
        </div>`);
      const title = el.querySelector('.tb-title'), note = el.querySelector('.tb-note');
      const heads = [...el.querySelectorAll('.tb-head')];
      const bodies = [...el.querySelectorAll('.tb-body')];
      const hlRows = rows.map((r, i) => r.hl ? i : -1).filter(i => i >= 0);
      return {
        el, update(l) {
          title.style.opacity = eo(l, 0, .6).toFixed(3);
          heads.forEach((h, i) => rise(h, eo(l, .3 + i * .12, .6), 14));
          bodies.forEach((b, i) => {
            const r = +b.dataset.row;
            rise(b, eo(l, .75 + r * .22, .6), 18);
            const on = hlRows.includes(r) && l >= 2.0 + hlRows.indexOf(r) * .25;
            b.classList.toggle('on', on);
          });
          note.style.opacity = eo(l, 2.6, .8).toFixed(3);
        }
      };
    },

    /* 12 公式：三个词 + 算子，逐块落下，每项带释义 */
    formula(p_) {
      if (isPortrait()) {
        const el = mk('div', 'fm', `
          <div class="fm-vbox">
            <div class="fm-v1 fm-term t0">${p_.a || ''}</div>
            <div class="fm-v1c fm-cap k0">${p_.ca || ''}</div>
            <div class="fm-v2">
              <span class="fm-vop fm-op o0">=</span>
              <span class="fm-vterm"><span class="fm-term t1">${p_.b || ''}</span><em class="fm-cap k1">${p_.cb || ''}</em></span>
              <span class="fm-vop fm-op o1">${p_.op || '÷'}</span>
              <span class="fm-vterm"><span class="fm-term t2">${p_.c || ''}</span><em class="fm-cap k2">${p_.cc || ''}</em></span>
            </div>
            <div class="fm-note">${p_.note || ''}</div>
          </div>`);
        const terms = [...el.querySelectorAll('.fm-term')];
        const ops = [...el.querySelectorAll('.fm-op')];
        const caps = [...el.querySelectorAll('.fm-cap')];
        const note = el.querySelector('.fm-note');
        return {
          el, update(l) {
            terms.forEach((n, i) => pop(n, eo(l, .2 + i * .42, .7), .88));
            ops.forEach(n => { n.style.opacity = eo(l, .75, .5).toFixed(3); });
            caps.forEach((n, i) => rise(n, eo(l, 1.4 + i * .26, .7), 14));
            note.style.opacity = eo(l, 2.5, .8).toFixed(3);
          }
        };
      }
      const el = mk('div', 'fm', `
        <div class="fm-grid">
          <span class="fm-term t0">${p_.a || ''}</span>
          <span class="fm-op o0">=</span>
          <span class="fm-term t1">${p_.b || ''}</span>
          <span class="fm-op o1">${p_.op || '÷'}</span>
          <span class="fm-term t2">${p_.c || ''}</span>
          <span class="fm-cap k0">${p_.ca || ''}</span><span></span>
          <span class="fm-cap k1">${p_.cb || ''}</span><span></span>
          <span class="fm-cap k2">${p_.cc || ''}</span>
        </div>
        <div class="fm-note">${p_.note || ''}</div>`);
      const terms = [...el.querySelectorAll('.fm-term')];
      const ops = [...el.querySelectorAll('.fm-op')];
      if (p_.fs) {   // 词条太长时整体缩字号（默认 92px 只装得下 3 个字）
        terms.forEach(n => n.style.fontSize = p_.fs + 'px');
        ops.forEach(n => n.style.fontSize = Math.round(p_.fs * .78) + 'px');
      }
      const caps = [...el.querySelectorAll('.fm-cap')];
      const note = el.querySelector('.fm-note');
      return {
        el, update(l) {
          terms.forEach((n, i) => pop(n, eo(l, .15 + i * .34, .7), .86));
          ops.forEach((n, i) => { n.style.opacity = eo(l, .55 + i * .34, .5).toFixed(3); });
          caps.forEach((n, i) => rise(n, eo(l, 1.35 + i * .3, .7), 16));
          note.style.opacity = eo(l, 2.5, .8).toFixed(3);
        }
      };
    },

    /* 13 运动：路面 + 小车 + 三个实时读数（路程/时间/速度） */
    motion(p_) {
      const v = p_.v || 80, L = p_.path || 240, tMax = p_.tMax || 3;
      const X0 = 250, X1 = 1650, Y = 620;
      const xOf = d => X0 + (d / L) * (X1 - X0);
      const uT = p_.unitT || '分', uD = p_.unitD || '米';
      const marks = [];
      for (let m = v; m < L - 1e-6; m += v) marks.push(m);
      const tk = [];
      const step = L / 6;
      for (let i = 0; i <= 6; i++) tk.push(i * step);
      const el = mk('div', 'mo', `
        <div class="mo-title">${p_.title || ''}</div>
        <div class="mo-read">
          <div class="mo-tile"><div class="mo-k">时间</div><div class="mo-n n-t">0.0</div><div class="mo-u">${uT}</div></div>
          <div class="mo-tile"><div class="mo-k">路程</div><div class="mo-n n-d">0</div><div class="mo-u">${uD}</div></div>
          <div class="mo-tile hi"><div class="mo-k">速度</div><div class="mo-n n-v">${v}</div><div class="mo-u">${uD}/${uT}</div></div>
        </div>
        <svg class="mo-svg" viewBox="0 0 1920 1080">
          <line class="mo-road" x1="${X0}" y1="${Y}" x2="${X1}" y2="${Y}"/>
          ${tk.map(d => `<line class="mo-tick" x1="${xOf(d).toFixed(1)}" y1="${Y + 6}" x2="${xOf(d).toFixed(1)}" y2="${Y + 22}"/>
            <text class="mo-tl" x="${xOf(d).toFixed(1)}" y="${Y + 58}">${Math.round(d)}</text>`).join('')}
          <rect class="mo-fill" x="${X0}" y="${Y - 9}" width="0" height="9" rx="4"/>
          ${marks.map((m, i) => `<g class="mo-mark" data-d="${m}" style="opacity:0">
            <line x1="${xOf(m).toFixed(1)}" y1="${Y - 46}" x2="${xOf(m).toFixed(1)}" y2="${Y - 16}"/>
            <text class="mo-ml" x="${xOf(m).toFixed(1)}" y="${Y - 62}">${i + 1}${uT} · ${Math.round(m)}${uD}</text></g>`).join('')}
          <g class="mo-car" transform="translate(${X0 - 46},${Y - 54})">
            <rect class="car-body" x="0" y="14" width="96" height="40" rx="12"/>
            <path class="car-top" d="M18,14 L30,-6 L66,-6 L78,14 Z"/>
            <circle class="car-wh" cx="24" cy="56" r="11"/><circle class="car-wh" cx="72" cy="56" r="11"/>
            <circle class="car-hub" cx="24" cy="56" r="4"/><circle class="car-hub" cx="72" cy="56" r="4"/>
          </g>
          <text class="mo-end" x="${X1 + 96}" y="${Y + 12}">${p_.endLabel || ''}</text>
          <text class="mo-str" x="${X0 - 40}" y="${Y + 12}" text-anchor="end">${p_.startLabel || ''}</text>
        </svg>
        <div class="mo-note">${p_.note || ''}</div>`);
      const title = el.querySelector('.mo-title'), note = el.querySelector('.mo-note');
      const svg = el.querySelector('.mo-svg'), car = el.querySelector('.mo-car');
      const fill = el.querySelector('.mo-fill');
      const nT = el.querySelector('.n-t'), nD = el.querySelector('.n-d');
      const markEls = [...el.querySelectorAll('.mo-mark')];
      const endLbl = el.querySelector('.mo-end'), strLbl = el.querySelector('.mo-str');
      const ticks = [...el.querySelectorAll('.mo-tick, .mo-tl')];
      return {
        el, update(l, D) {
          title.style.opacity = eo(l, 0, .6).toFixed(3);
          const intro = eo(l, .3, .8);
          svg.style.opacity = intro.toFixed(3);
          ticks.forEach(t => t.style.opacity = (.35 * intro).toFixed(3));
          endLbl.style.opacity = (intro * .8).toFixed(3);
          strLbl.style.opacity = (intro * .8).toFixed(3);
          /* 匀速：位移与时间成正比，绝不能用缓动（否则"速度"就不均匀了） */
          const span = Math.max(2.6, (D || 8) - 2.6);
          const pr = p(l, .9, span);
          const t = tMax * pr;
          const d = Math.min(v * t, L);
          const x = xOf(d);
          fill.setAttribute('width', (x - X0).toFixed(1));
          car.setAttribute('transform', `translate(${(x - 48).toFixed(1)},${Y - 54})`);
          nT.textContent = t.toFixed(1);
          nD.textContent = Math.round(d);
          markEls.forEach(m => {
            const md = +m.dataset.d;
            m.style.opacity = d >= md - .5 ? 1 : 0;
          });
          note.style.opacity = eo(l, .9 + span + .25, .8).toFixed(3);
        }
      };
    },

    /* 14 关系三角：路程在顶，速度×时间在下 */
    ratio(p_) {
      const el = mk('div', 'ra', `
        <div class="ra-title">${p_.title || ''}</div>
        <svg class="ra-svg" viewBox="0 0 960 470">
          <line class="ra-line l0" x1="480" y1="120" x2="248" y2="360"/>
          <line class="ra-line l1" x1="480" y1="120" x2="712" y2="360"/>
          <g class="ra-node n0"><circle cx="480" cy="110" r="86"/><text x="480" y="110">${p_.top || '路程'}</text></g>
          <g class="ra-node n1"><circle cx="232" cy="360" r="78"/><text x="232" y="360">${p_.left || '速度'}</text></g>
          <g class="ra-node n2"><circle cx="728" cy="360" r="78"/><text x="728" y="360">${p_.right || '时间'}</text></g>
          <text class="ra-x" x="480" y="404">×</text>
        </svg>
        <div class="ra-list">
          ${(p_.formulas || []).map((f, i) => `<div class="ra-f f${i}">${f}</div>`).join('')}
        </div>
        <div class="ra-note">${p_.note || ''}</div>`);
      const title = el.querySelector('.ra-title'), note = el.querySelector('.ra-note');
      const lines = [...el.querySelectorAll('.ra-line')];
      const nodes = [...el.querySelectorAll('.ra-node')];
      const cross = el.querySelector('.ra-x');
      const fs = [...el.querySelectorAll('.ra-f')];
      return {
        el, update(l) {
          title.style.opacity = eo(l, 0, .6).toFixed(3);
          lines.forEach((n, i) => {
            n.style.strokeDasharray = '300';
            n.style.strokeDashoffset = (300 * (1 - ei(l, .3 + i * .25, .8))).toFixed(1);
            n.style.opacity = p(l, .3 + i * .25, .2) > 0 ? 1 : 0;
          });
          nodes.forEach((n, i) => pop(n, eo(l, .55 + i * .3, .7), .84));
          cross.style.opacity = eo(l, 1.5, .5).toFixed(3);
          fs.forEach((n, i) => rise(n, eo(l, 1.75 + i * .35, .7), 18));
          note.style.opacity = eo(l, 2.9, .7).toFixed(3);
        }
      };
    },

    /* 15 相遇演示：两人从两头同时出发，相向而行，合走总路程（竖版 1080×1440） */
    /* 14b 竞走演示：三个动物在各自的跑道上按各自速度跑，一路读出米数和速度 */
    race(p_) {
      const L = p_.len || 280, tMax = p_.tMax || 4;
      const X0 = 300, X1 = 944, SPAN = X1 - X0;
      const lanes = p_.lanes || [];
      const TOP = [470, 720, 970];
      const el = mk('div', 'race', `
        <div class="rc-title">${p_.title || ''}</div>
        <div class="rc-clock"><span class="ck-n ck">0.0</span><span>&nbsp;分</span></div>
        <div class="rc-ruler">
          ${[0, 70, 140, 210, 280].map(v => `<span class="tk" style="left:${(v / L) * SPAN}px">${v}</span>`).join('')}
          <span class="ru">米</span>
        </div>
        ${lanes.map((ln, i) => `
          <div class="rc-lane" style="top:${TOP[i]}px;--lc:${ln.color || 'var(--ink)'}">
            <div class="rc-tag">
              <div class="rc-ico">${window.ICONS[ln.icon] || ''}</div>
              <div class="rc-name">${ln.name || ''}</div>
            </div>
            <div class="rc-track">
              <span class="rc-dot s"></span><span class="rc-dot e"></span>
            </div>
            <div class="rc-actor"><span class="rc-now"></span>${window.ICONS[ln.icon] || ''}</div>
            <div class="rc-out">${ln.t} 分 ${ln.d} 米　→　每分 ${Math.round(ln.d / ln.t)} 米</div>
          </div>`).join('')}
        <div class="rc-note">${p_.note || ''}</div>`);
      const title = el.querySelector('.rc-title');
      const ck = el.querySelector('.ck');
      const note = el.querySelector('.rc-note');
      const rows = lanes.map((ln, i) => {
        const lane = el.querySelectorAll('.rc-lane')[i];
        return {
          v: ln.d / ln.t, d: ln.d, t: ln.t,
          actor: lane.querySelector('.rc-actor'),
          now: lane.querySelector('.rc-now'),
          out: lane.querySelector('.rc-out'),
        };
      });
      return {
        el, update(l, D) {
          title.style.opacity = eo(l, 0, .6).toFixed(3);
          /* 时间推进：0 → tMax 分 */
          const span = Math.max(3.2, (D || 12) - 2.6);
          const pr = p(l, .55, span);
          const t = tMax * pr;
          ck.textContent = t.toFixed(1);
          rows.forEach(r => {
            const moved = Math.min(r.v * t, r.d);
            const x = (moved / L) * SPAN;
            r.actor.style.transform = `translateX(${(X0 + x - 36).toFixed(1)}px)`;
            /* 小人头顶实时米数：把"走了多远"直接写在运动上 */
            r.now.textContent = Math.round(moved) + ' 米';
            r.now.style.opacity = eo(l, .55, .4).toFixed(3);
            const done = t >= r.t - 1e-6;
            r.out.style.opacity = done ? eo(l, .55 + span * (r.t / tMax) - .2, .5).toFixed(3) : 0;
          });
          note.style.opacity = eo(l, 2.9, .7).toFixed(3);
        }
      };
    },

    meet(p_) {
      const L = p_.len || 500, v1 = p_.v1 || 60, v2 = p_.v2 || 40;
      const tMax = p_.tMax || Math.round(L / (v1 + v2) * 10) / 10;
      const X0 = 96, X1 = 984, Y = 800;
      const px = m => X0 + (m / L) * (X1 - X0);
      const meetX = px(L * v1 / (v1 + v2)).toFixed(1);
      const el = mk('div', 'meet', `
        <div class="meet-title">${p_.title || ''}</div>
        <div class="meet-read">
          <div class="meet-tile"><div class="meet-k">时间</div><div class="meet-n n-t">0.0</div><div class="meet-u">分</div></div>
          <div class="meet-tile hi"><div class="meet-k">两人合走</div><div class="meet-n n-d">0</div><div class="meet-u">米</div></div>
        </div>
        <div class="meet-rate rate"><span class="r1">每分靠近</span><span class="r2">${v1} + ${v2} = <b>${v1 + v2}</b></span><span class="r3">米</span></div>
        <div class="meet-bar"><i class="bar"></i></div>
        <div class="meet-bar-cap barcap">两人一起，靠近得越来越多</div>
        <svg class="meet-svg" viewBox="0 0 1080 1440">
          <line class="mt-cap" x1="${X0}" y1="${Y - 104}" x2="${X1}" y2="${Y - 104}"/>
          <text class="mt-txt small" x="540" y="${Y - 124}" text-anchor="middle">两地相距 ${L} 米</text>
          <line class="mt-road" x1="${X0}" y1="${Y}" x2="${X1}" y2="${Y}"/>
          <line class="mt-cap" x1="${X0}" y1="${Y - 18}" x2="${X0}" y2="${Y + 18}"/>
          <line class="mt-cap" x1="${X1}" y1="${Y - 18}" x2="${X1}" y2="${Y + 18}"/>
          <line class="mt-flag flag" x1="${meetX}" y1="${Y - 98}" x2="${meetX}" y2="${Y + 98}"/>
          <g class="mt-mover mL" transform="translate(${X0},${Y})">
            <circle r="28" fill="var(--blue)" stroke="#fff"/>
            <text class="mt-name nm" y="-54" fill="var(--blue)">${p_.n1 || '小明'}</text>
            <text class="mt-spd sp" y="60" fill="var(--blue)">每分 ${v1} 米</text>
            <text x="0" y="9" text-anchor="middle" font-size="24" fill="#fff" font-family="var(--sans)">${p_.c1 || '明'}</text>
          </g>
          <g class="mt-mover mR" transform="translate(${X1},${Y})">
            <circle r="28" fill="var(--red)" stroke="#fff"/>
            <text class="mt-name nm" y="-54" fill="var(--red)">${p_.n2 || '小红'}</text>
            <text class="mt-spd sp" y="60" fill="var(--red)">每分 ${v2} 米</text>
            <text x="0" y="9" text-anchor="middle" font-size="24" fill="#fff" font-family="var(--sans)">${p_.c2 || '红'}</text>
          </g>
          <circle class="mt-flash flash" cx="${meetX}" cy="${Y}" r="22"/>
          <text class="mt-meet-txt mtxt" x="${meetX}" y="${Y + 176}">相遇！</text>
          <text class="mt-txt stxt" x="540" y="${Y + 246}" text-anchor="middle">${p_.sumText || ''}</text>
        </svg>`);
      const title = el.querySelector('.meet-title');
      const nT = el.querySelector('.n-t'), nD = el.querySelector('.n-d');
      const mL = el.querySelector('.mL'), mR = el.querySelector('.mR');
      const flag = el.querySelector('.flag'), flash = el.querySelector('.flash');
      const mtxt = el.querySelector('.mtxt'), stxt = el.querySelector('.stxt');
      const road = el.querySelector('.mt-road');
      const rate = el.querySelector('.rate'), bar = el.querySelector('.bar');
      const barcap = el.querySelector('.barcap');
      const labels = [...el.querySelectorAll('.nm'), ...el.querySelectorAll('.sp')];
      return {
        el, update(l, D) {
          title.style.opacity = eo(l, 0, .6).toFixed(3);
          road.style.opacity = ei(l, .1, .6).toFixed(3);
          rate.style.opacity = eo(l, 1.0, .7).toFixed(3);
          bar.style.opacity = eo(l, 1.2, .6).toFixed(3);
          barcap.style.opacity = eo(l, 1.4, .6).toFixed(3);
          /* 相向而行，匀速：位置与时间成正比 */
          const span = Math.max(3.4, (D || 14) - 3.6);
          const pr = p(l, .8, span);
          const t = tMax * pr;
          const m1 = v1 * t, m2 = v2 * t;
          /* 临到相遇时各退 26px，让两个小人并排贴着而不是完全重叠 */
          const off = 26 * clamp01((pr - .96) / .04);
          const mid = px(L * v1 / (v1 + v2));
          const xl = Math.min(X0 + (m1 / L) * (X1 - X0), mid - off);
          const xr = Math.max(X1 - (m2 / L) * (X1 - X0), mid + off);
          mL.setAttribute('transform', `translate(${xl.toFixed(1)},${Y})`);
          mR.setAttribute('transform', `translate(${xr.toFixed(1)},${Y})`);
          nT.textContent = t.toFixed(1);
          nD.textContent = Math.round(m1 + m2);
          bar.style.width = (pr * 100).toFixed(1) + '%';
          /* 快到相遇时两人会叠在一起，把名字/速度标签淡出 */
          const lab = 1 - clamp01((pr - .86) / .12);
          labels.forEach(n => { n.style.opacity = lab.toFixed(3); });
          const done = pr >= .999;
          flag.style.opacity = done ? .9 : 0;
          mtxt.style.opacity = eo(l, .8 + span, .6).toFixed(3);
          stxt.style.opacity = eo(l, .8 + span + .35, .7).toFixed(3);
          const fp = p(l, .8 + span, 1.0);
          flash.style.opacity = done ? (1 - fp).toFixed(3) : 0;
          flash.setAttribute('r', (22 + 120 * fp).toFixed(1));
        }
      };
    },

    /* 15b 字形演变：朝代标签 + 大字/线稿字形 + 注释条目（竖版 1080×1440）
       p_.snow：背景落雪（确定性循环下落）；p_.anim='catch'：雪花落手、化水滴落下 */
    glyph(p_) {
      const notes = p_.notes || [];
      const isChar = p_.glyph === 'kaishu';
      const glyphHtml = p_.img
        ? `<img class="gl-img" src="${p_.img}" alt="">`
        : isChar
          ? `<div class="gl-char">${p_.char || '雪'}</div><div class="gl-py">${p_.pinyin || ''}</div>`
          : `<svg class="gl-svg" viewBox="0 0 300 300">${GLYPHS[p_.glyph] || ''}</svg>`;
      /* 落雪花片：参数由序号推出，update 只按 local 时间算位置（纯函数，可跳帧） */
      const flakes = Array.from({ length: 12 }, (_, i) => ({
        x: (i * 89) % 100, period: 3.4 + (i % 5) * .7,
        phase: i / 12, size: 9 + (i % 3) * 5, sway: 18 + (i % 4) * 8
      }));
      const snowHtml = p_.snow ? `<div class="gl-snow">${flakes.map((f, i) =>
        `<span class="gl-flake" data-i="${i}" style="width:${f.size}px;height:${f.size}px">${flakeSvg(f.size / 2)}</span>`).join('')}</div>` : '';
      const catchHtml = p_.anim === 'catch' ? `
        <div class="gl-anim">
          <svg viewBox="0 0 300 300">
            <g class="gl-cf" stroke="currentColor" fill="none" stroke-width="2.4" stroke-linecap="round">
              <line x1="-13" y1="0" x2="13" y2="0"/>
              <line x1="-6.5" y1="-11.3" x2="6.5" y2="11.3"/>
              <line x1="-6.5" y1="11.3" x2="6.5" y2="-11.3"/>
            </g>
            <ellipse class="gl-drop" cx="150" cy="0" rx="7" ry="10"/>
          </svg>
        </div>` : '';
      /* 裂纹生长：龟甲灼烧后或横或纵的裂纹逐条显现 */
      const crackHtml = p_.anim === 'crack' ? `
        <div class="gl-anim">
          <svg viewBox="0 0 300 300">
            <g stroke="currentColor" stroke-width="8" stroke-linecap="round" fill="none">
              <line class="cr-l" x1="150" y1="60" x2="150" y2="240"/>
              <line class="cr-l" x1="96" y1="104" x2="96" y2="216"/>
              <line class="cr-l" x1="74" y1="128" x2="112" y2="128"/>
              <line class="cr-l" x1="204" y1="104" x2="204" y2="216"/>
              <line class="cr-l" x1="188" y1="132" x2="226" y2="132"/>
            </g>
          </svg>
        </div>` : '';
      const el = mk('div', 'glyph', `
        <div class="gl-badge">${p_.era || ''}</div>
        <div class="gl-body">
          <div class="gl-card">${glyphHtml}${catchHtml}${crackHtml}</div>
          <div class="gl-notes">${notes.map(n =>
            `<div class="gl-note"><span class="gl-dot"></span><span>${n}</span></div>`).join('')}</div>
        </div>
        ${snowHtml}`);
      el.style.setProperty('--gc', p_.tone || 'var(--ink)');
      const badge = el.querySelector('.gl-badge'), card = el.querySelector('.gl-card');
      const nts = [...el.querySelectorAll('.gl-note')];
      const flakeEls = [...el.querySelectorAll('.gl-flake')];
      const cf = el.querySelector('.gl-cf'), drop = el.querySelector('.gl-drop');
      const crLines = [...el.querySelectorAll('.cr-l')];
      return {
        el, update(l) {
          const portrait = isPortrait();
          badge.style.opacity = eo(l, 0, .6).toFixed(3);
          const cp = eo(l, .2, .85);
          card.style.opacity = cp.toFixed(3);
          const sc = (0.9 + 0.1 * cp).toFixed(3);
          card.style.transform = portrait ? `translateX(-50%) scale(${sc})` : `scale(${sc})`;
          nts.forEach((n, i) => rise(n, eo(l, 1.0 + i * .35, .7), 24));
          if (p_.snow) {
            const W = window.innerWidth, H = window.innerHeight;
            flakeEls.forEach((elx, i) => {
              const f = flakes[i];
              const cy = ((l / f.period + f.phase) % 1) * H;
              const cx = f.x / 100 * W + Math.sin(l * .9 + f.phase * 6.28) * f.sway;
              const o = clamp01(cy / 120) * clamp01((H - cy) / 160);
              elx.style.opacity = (o * .9).toFixed(3);
              elx.style.transform = `translate(${cx.toFixed(1)}px, ${cy.toFixed(1)}px)`;
            });
          }
          if (cf) {
            /* 雪花先落到手心（180），停住；随后一滴融水落向水面 */
            const pr1 = p(l, .3, 1.9);
            const yf = 40 + 140 * Math.min(pr1, 1);
            cf.setAttribute('transform', `translate(150,${yf.toFixed(1)})`);
            const landed = l >= 2.2;
            const pr2 = p(l, 2.2, 1.6);
            drop.setAttribute('cy', (180 + 70 * pr2).toFixed(1));
            drop.style.opacity = landed ? ei(l, 2.2, .5).toFixed(3) : 0;
          }
          if (crLines.length) {
            const LEN = 180;
            crLines.forEach((n, i) => {
              const pr = p(l, .3 + i * .3, .7);
              n.style.strokeDasharray = LEN;
              n.style.strokeDashoffset = (LEN * (1 - pr)).toFixed(1);
              n.style.opacity = pr > 0 ? 1 : 0;
            });
          }
        }
      };
    },

    /* 17 电磁铁演示：电池 + 开关 + 线圈铁芯，通电吸起回形针，断电掉落 */
    magnet(p_) {
      const clips = [0, 1, 2, 3, 4].map(i => ({ x: 540 + i * 36 }));
      const el = mk('div', 'mg', `
        <div class="mg-title">${p_.title || '通电吸起 · 断电落下'}</div>
        <div class="mg-status"></div>
        <svg class="mg-svg" viewBox="0 0 1200 640">
          <g class="mg-wires" fill="none" stroke="var(--ink-2)" stroke-width="4" stroke-linecap="round">
            <path class="mg-w1" d="M260 300 L330 252 L560 196"/>
            <path class="mg-w2" d="M640 396 L640 470 L260 470 L260 400"/>
          </g>
          <g class="mg-batt">
            <rect x="90" y="300" width="170" height="100" rx="16" fill="#fff" stroke="var(--ink-2)" stroke-width="3"/>
            <line x1="175" y1="300" x2="175" y2="400" stroke="var(--line)" stroke-width="2"/>
            <text x="132" y="362" class="mg-txt" text-anchor="middle">+</text>
            <text x="218" y="362" class="mg-txt" text-anchor="middle">−</text>
          </g>
          <g class="mg-switch">
            <circle cx="330" cy="252" r="8" fill="var(--ink-2)"/>
            <circle cx="392" cy="252" r="8" fill="var(--ink-2)"/>
            <line class="mg-lever" x1="330" y1="252" x2="392" y2="252"
                  stroke="var(--ink-2)" stroke-width="6" stroke-linecap="round"/>
          </g>
          <ellipse class="mg-glow" cx="600" cy="396" rx="100" ry="24" fill="var(--red)" opacity="0"/>
          <rect class="mg-core" x="572" y="170" width="56" height="230" rx="12"
                fill="#DCE7F0" stroke="var(--ink-2)" stroke-width="3"/>
          <g class="mg-coil" stroke="#C07A4A" stroke-width="7" stroke-linecap="round">
            ${Array.from({ length: 8 }, (_, k) =>
              `<line x1="560" y1="${(196 + k * 26).toFixed(0)}" x2="640" y2="${(212 + k * 26).toFixed(0)}"/>`).join('')}
          </g>
          <g class="mg-clips">
            ${clips.map(c => `<g class="mg-clip" data-x="${c.x}" transform="translate(${c.x},508)">
              <rect x="-13" y="-18" width="26" height="36" rx="9" fill="none"
                    stroke="var(--ink-2)" stroke-width="4"/>
              <line x1="-5" y1="-10" x2="-5" y2="10" stroke="var(--ink-2)" stroke-width="3"/>
            </g>`).join('')}
          </g>
          <line class="mg-ground" x1="470" y1="540" x2="730" y2="540" stroke="var(--line)" stroke-width="3"/>
          <text class="mg-cap" x="600" y="592" text-anchor="middle">线圈绕在铁芯上，就是电磁铁探头</text>
        </svg>`);
      const title = el.querySelector('.mg-title');
      const status = el.querySelector('.mg-status');
      const lever = el.querySelector('.mg-lever');
      const glow = el.querySelector('.mg-glow');
      const core = el.querySelector('.mg-core');
      const clipEls = [...el.querySelectorAll('.mg-clip')];
      const ATT = 396, REST = 508;
      return {
        el, update(l, D) {
          title.style.opacity = eo(l, 0, .6).toFixed(3);
          const mid = Math.max(1.2, (D || 6) * 0.55);
          const on = l < mid;
          status.textContent = on ? '通电 · 有磁性' : '断电 · 失磁性';
          status.classList.toggle('on', on);
          const ang = on ? 0 : -28;
          lever.setAttribute('transform', `rotate(${ang} 330 252)`);
          glow.style.opacity = on ? (eo(l, .4, .5) * 0.22).toFixed(3) : 0;
          core.style.stroke = on ? 'var(--red)' : 'var(--ink-2)';
          clipEls.forEach((c, i) => {
            let y;
            if (on) {
              const rise = eo(l, .3 + i * .05, .7);
              y = REST - (REST - ATT) * rise;
            } else {
              const fall = p(l, mid, .7);
              y = ATT + (REST - ATT) * fall;
            }
            c.setAttribute('transform', `translate(${c.dataset.x},${y.toFixed(1)})`);
          });
        }
      };
    },

    /* 17 图片：给附件原图（文物/画像/拓片）一个稳妥的展示位
       props: img / kicker / title / lines[] / cap / wide(图片占更宽) */
    figure(p_) {
      const lines = p_.lines || [];
      const el = mk('div', 'fg' + (p_.wide ? ' wide' : ''), `
        <div class="fg-art"><img src="${p_.img || ''}" alt=""><div class="fg-mat"></div>
          <svg class="fg-frame" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
            <path class="fg-c" d="M1.5 13 V2 H13" pathLength="1" vector-effect="non-scaling-stroke"/>
            <path class="fg-c" d="M87 2 H98.5 V13" pathLength="1" vector-effect="non-scaling-stroke"/>
            <path class="fg-c" d="M98.5 87 V98 H87" pathLength="1" vector-effect="non-scaling-stroke"/>
            <path class="fg-c" d="M13 98 H1.5 V87" pathLength="1" vector-effect="non-scaling-stroke"/>
          </svg></div>
        <div class="fg-txt">
          <div class="fg-kicker">${p_.kicker || ''}</div>
          <div class="fg-title"${p_.fs ? ` style="font-size:${p_.fs}px"` : ''}>${p_.title || ''}</div>
          <div class="fg-lines">${lines.map(t => `<div class="fg-line">${t}</div>`).join('')}</div>
          <div class="fg-cap">${p_.cap || ''}</div>
        </div>`);
      const art = el.querySelector('.fg-art'), img = el.querySelector('.fg-art img');
      const kicker = el.querySelector('.fg-kicker'), title = el.querySelector('.fg-title');
      const ls = [...el.querySelectorAll('.fg-line')], cap = el.querySelector('.fg-cap');
      const crn = [...el.querySelectorAll('.fg-c')];
      return {
        el, update(l) {
          const ap = eo(l, 0, .9);
          art.style.opacity = ap.toFixed(3);
          art.style.transform = `translateY(${(1 - ap) * 24}px) scale(${(.97 + .03 * ap).toFixed(3)})`;
          /* 极慢的推近，让静态图也有呼吸感（位置由 local 纯函数算出） */
          img.style.transform = `scale(${(1 + .012 * ei(l, .6, 12)).toFixed(4)})`;
          kicker.style.opacity = eo(l, .35, .6).toFixed(3);
          rise(title, eo(l, .55, .85), 24);
          ls.forEach((n, i) => rise(n, eo(l, 1.15 + i * .55, .8), 22));
          cap.style.opacity = eo(l, 1.15 + lines.length * .55, .9).toFixed(3);
          crn.forEach((c, i) => c.style.strokeDashoffset =
            (1 - ei(l, .45 + i * .1, .55)).toFixed(3));
        }
      };
    },

    /* 18 九九消寒图：九朵梅 × 九瓣 = 81 瓣，一天染一瓣（时间驱动的主图形动画）
       props: head / note / done / ref（右下角可放原图对照） */
    plum(p_) {
      const CX = 50, CY = 44, PR = 25, RR = 12.6;   // 单朵：花心 + 9 瓣
      const petal = a => {
        const x = CX + PR * Math.cos(a * Math.PI / 180);
        const y = CY + PR * Math.sin(a * Math.PI / 180);
        return `<circle class="pl-petal" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${RR}"></circle>`;
      };
      const flower = i => `
        <div class="pl-flower">
          <svg viewBox="0 0 100 100">
            ${[0, 40, 80, 120, 160, 200, 240, 280, 320].map(petal).join('')}
            <circle class="pl-core" cx="${CX}" cy="${CY}" r="7.5"></circle>
          </svg>
          <div class="pl-tag">${['一九', '二九', '三九', '四九', '五九', '六九', '七九', '八九', '九九'][i]}</div>
        </div>`;
      const el = mk('div', 'pl', `
        <div class="pl-head">${p_.head || '九九消寒图'}</div>
        <div class="pl-grid">${[0, 1, 2, 3, 4, 5, 6, 7, 8].map(flower).join('')}</div>
        <div class="pl-side">
          <div class="pl-day"><span class="pl-num">0</span><span class="pl-unit">天</span></div>
          <div class="pl-bar"><i></i></div>
          <div class="pl-note">${p_.note || '一天染一瓣，染满八十一瓣，冬天就过完了'}</div>
          <div class="pl-done">${p_.done || '九九尽，春已归'}</div>
          ${p_.ref ? `<img class="pl-ref" src="${p_.ref}" alt="">` : ''}
        </div>`);
      const num = el.querySelector('.pl-num'), bar = el.querySelector('.pl-bar i');
      const note = el.querySelector('.pl-note'), done = el.querySelector('.pl-done');
      const tags = [...el.querySelectorAll('.pl-tag')];
      const petals = [...el.querySelectorAll('.pl-petal')];   // 81 瓣，按 九朵×九瓣 顺序
      const S0 = 1.2;                                        // 从几句解说之后再开始染
      return {
        el, update(l, dur) {
          const span = Math.max(2.2, (dur || 9) - S0 - 1.6);
          const prog = Math.min(1, Math.max(0, (l - S0) / span));
          const k = Math.round(prog * 81);                     // 已染瓣数
          petals.forEach((n, i) => {
            const on = i < k;
            n.classList.toggle('on', on);
            if (on) {
              /* 刚染上的那一瓣轻轻弹一下 */
              const age = Math.min(1, (k - i) / 2.5);
              n.style.transform = `scale(${(1 + .12 * (1 - age)).toFixed(3)})`;
              n.style.transformBox = 'fill-box';
              n.style.transformOrigin = 'center';
            }
          });
          num.textContent = k;
          bar.style.width = (prog * 100).toFixed(2) + '%';
          const cur = Math.min(8, Math.floor(k / 9) - (k % 9 === 0 ? 1 : 0));
          tags.forEach((t, i) => t.classList.toggle('on', i === cur && k > 0));
          note.style.opacity = eo(l, .6, .9).toFixed(3);
          done.style.opacity = eo(l, S0 + span + .1, .9).toFixed(3);
        }
      };
    },

    /* 19 流程图：一串节点 + 箭头，逐段长出来
       props: head / dir("lr"|"td") / nodes[{t,s,icon}] / links[每段箭头的文字] / note */
    flow(p_) {
      const nodes = p_.nodes || [];
      const links = p_.links || [];
      const td = (p_.dir || 'lr') === 'td';
      /* 连接线改用 SVG 路径：描边生长（stroke-dashoffset）+ 画完后流动的光点 */
      const arrow = () => td
        ? `<svg class="fl-arrow" viewBox="0 0 24 86" preserveAspectRatio="none">
             <path class="fl-arrow-line" d="M12 3 V70" pathLength="1"/>
             <path class="fl-arrow-head" d="M3 68 L12 85 L21 68" pathLength="1"/>
             <circle class="fl-spark" cx="12" cy="0" r="4.5"/>
           </svg>`
        : `<svg class="fl-arrow" viewBox="0 0 104 24" preserveAspectRatio="none">
             <path class="fl-arrow-line" d="M2 12 H84" pathLength="1"/>
             <path class="fl-arrow-head" d="M82 3 L101 12 L82 21" pathLength="1"/>
             <circle class="fl-spark" cx="0" cy="12" r="4.5"/>
           </svg>`;
      const el = mk('div', 'fl' + (td ? ' fl-td' : ''), `
        <div class="fl-head">${p_.head || ''}</div>
        <div class="fl-row">
          ${nodes.map((n, i) => `
            ${i ? `<div class="fl-link"><span class="fl-lb">${links[i - 1] || ''}</span>${arrow()}</div>` : ''}
            <div class="fl-node">
              ${n.icon && window.ICONS[n.icon] ? `<i class="fl-ico">${window.ICONS[n.icon]}</i>` : ''}
              <div class="fl-t">${n.t || ''}</div>
              <div class="fl-s">${(n.s || '').replace(/\n/g, '<br>')}</div>
            </div>`).join('')}
        </div>
        <div class="fl-note">${p_.note || ''}</div>`);
      const head = el.querySelector('.fl-head'), note = el.querySelector('.fl-note');
      const ns = [...el.querySelectorAll('.fl-node')];
      const arrows = [...el.querySelectorAll('.fl-arrow')];
      const lbs = [...el.querySelectorAll('.fl-lb')];
      const S = 0.5;      // 节点之间的出场间隔
      return {
        el, update(l) {
          head.style.opacity = eo(l, 0, .6).toFixed(3);
          ns.forEach((n, i) => pop(n, eo(l, .35 + i * S, .7), .9));
          arrows.forEach((a, i) => {
            const t0 = .35 + i * S + .26;
            const q = ei(l, t0, .5);
            const ln = a.querySelector('.fl-arrow-line'), hd = a.querySelector('.fl-arrow-head');
            ln.style.strokeDashoffset = (1 - q).toFixed(3);
            hd.style.strokeDashoffset = (1 - clamp01((l - t0 - .28) / .26)).toFixed(3);
            const sp = a.querySelector('.fl-spark');
            if (q >= 1) {
              const f = ((l - t0) * .55) % 1;
              if (td) { sp.setAttribute('cx', 12); sp.setAttribute('cy', (6 + f * 62).toFixed(1)); }
              else { sp.setAttribute('cx', (6 + f * 72).toFixed(1)); sp.setAttribute('cy', 12); }
              sp.style.opacity = (.35 + .55 * Math.sin(f * Math.PI)).toFixed(3);
            } else sp.style.opacity = '0';
          });
          lbs.forEach((b, i) => { b.style.opacity = eo(l, .35 + i * S + .38, .5).toFixed(3); });
          note.style.opacity = eo(l, .35 + nodes.length * S, .8).toFixed(3);
        }
      };
    },

    /* 20 加速度计：板子在 平放 → 摇一摇 → 倾斜 → 翻面 之间切换，读数实时变
       props: head / note */
    tilt(p_) {
      const dots = Array.from({ length: 25 }, () => '<span></span>').join('');
      const el = mk('div', 'tlt', `
        <div class="tlt-head">${p_.head || ''}</div>
        <div class="tlt-body">
          <div class="tlt-stage">
            <div class="tlt-board"><div class="tlt-5">${dots}</div><div class="tlt-name">AlphaPi</div></div>
            <div class="tlt-badge">平放</div>
          </div>
          <div class="tlt-read">
            ${['x', 'y', 'z'].map(k => `
              <div class="tlt-row"><span class="tlt-k">${k}</span>
                <div class="tlt-bar"><i></i><em></em></div>
                <span class="tlt-v">0</span></div>`).join('')}
            <div class="tlt-row tlt-mag"><span class="tlt-k">合量</span>
              <div class="tlt-bar"><span class="tlt-lo"></span><span class="tlt-hi"></span><i></i></div>
              <span class="tlt-v">0</span></div>
            <div class="tlt-note">${p_.note || ''}</div>
          </div>
        </div>`);
      const board = el.querySelector('.tlt-board'), badge = el.querySelector('.tlt-badge');
      const rows = [...el.querySelectorAll('.tlt-row')].filter(r => !r.classList.contains('tlt-mag'));
      const magRow = el.querySelector('.tlt-mag');
      const MAG_LO = 400, MAG_HI = 1300;

      const setBar = (row, v, lo, hi, fromCenter) => {
        const f = clamp01((v - lo) / (hi - lo));
        const fill = row.querySelector('i');
        if (fromCenter) {
          if (f >= .5) { fill.style.left = '50%'; fill.style.width = ((f - .5) * 100).toFixed(1) + '%'; }
          else { fill.style.left = (f * 100).toFixed(1) + '%'; fill.style.width = ((.5 - f) * 100).toFixed(1) + '%'; }
        } else {
          fill.style.left = '0'; fill.style.width = (f * 100).toFixed(1) + '%';
        }
        row.querySelector('.tlt-v').textContent = Math.round(v);
        return f;
      };

      return {
        el, update(l, dur) {
          const f = clamp01(l / Math.max(dur, 1));
          let x = 30, y = 60, z = -900, mag = 875, name = '平放', cls = '';
          if (f < .22) {                       /* 平放 */
            x = 30; y = 60; z = -900; mag = 875;
          } else if (f < .5) {                 /* 摇一摇 */
            const s = Math.sin(l * 7.5);
            x = 30 + 110 * s; y = 60 + 60 * Math.cos(l * 7.5 * 0.6);
            z = -900 + 40 * s; mag = 875 + 320 * s;
            name = '摇一摇'; cls = 'shake';
          } else if (f < .74) {                /* 倾斜 */
            x = 520; y = 300; z = -640; mag = 875;
            name = '倾斜'; cls = 'tilt';
          } else {                             /* 翻面 */
            x = 30; y = 60; z = 870; mag = 872;
            name = '翻面'; cls = 'flip';
          }
          /* 板子动作：平放静止；摇-横向抖动；倾斜-侧转；翻面-上下颠倒 */
          let tr = '';
          if (cls === 'shake') tr = `translateX(${(Math.sin(l * 7.5) * 26).toFixed(1)}px) rotate(${(Math.sin(l * 7.5) * 4).toFixed(2)}deg)`;
          else if (cls === 'tilt') tr = 'rotate(34deg)';
          else if (cls === 'flip') tr = 'rotateX(180deg)';
          board.style.transform = tr || 'none';
          board.className = 'tlt-board' + (cls === 'shake' ? ' is-shake' : '');
          badge.textContent = name;
          badge.className = 'tlt-badge' + (cls ? ' ' + cls : '');
          setBar(rows[0], x, -1000, 1000, true);
          setBar(rows[1], y, -1000, 1000, true);
          setBar(rows[2], z, -1000, 1000, true);
          const mf = setBar(magRow, mag, MAG_LO, MAG_HI, false);
          magRow.classList.toggle('out', mag > 1150 || mag < 550);
          magRow.style.opacity = eo(l, 0, .6).toFixed(3);
        }
      };
    },

    /* 16 知识卡：结尾定格，方便家长截图收藏 */
    card(p_) {
      const items = p_.items || [];
      const el = mk('div', 'card', `
        <div class="card-box">
          <div class="card-title">${p_.title || ''}</div>
          ${items.map((t, i) => `<div class="card-row"><span class="card-n">${i + 1}</span><span class="card-t">${t}</span></div>`).join('')}
          <div class="card-foot">${p_.foot || ''}</div>
        </div>`);
      const box = el.querySelector('.card-box');
      const rows = [...el.querySelectorAll('.card-row')];
      const foot = el.querySelector('.card-foot');
      return {
        el, update(l) {
          pop(box, eo(l, 0, .85), .93);
          rows.forEach((n, i) => rise(n, eo(l, .55 + i * .45, .7), 20));
          foot.style.opacity = eo(l, 2.2, .8).toFixed(3);
        }
      };
    },

    /* 21 清单变长：两份文件的行数逐行「长」出来（SVG 描边生长）+ 计数滚动 + 扫光 */
    growth(p_) {
      const LL = Object.assign({ tag: '第 1 课', file: 'hello_only_c3.py', rows: 13,
        stat: '13 行 · 0 个小帮手', note: '只管滚字' }, p_.left || {});
      const RR = Object.assign({ tag: '第 2 课', file: 'hello_keys_c3.py', rows: 63, base: LL.rows,
        stat: '63 行 · 3 个小帮手', note: '多出来的 50 行' }, p_.right || {});
      const extra = p_.extra || [];
      const PW = 600, PH = 660, PY = 16, LX = 60, RX = 760;
      const BX = 32, BW = 500, ROW0 = 126, PITCH = 6.6;
      const N = RR.rows, NB = Math.min(RR.base, N), NEXT = Math.max(0, N - NB);
      const rowY = i => PY + ROW0 + i * PITCH;
      const seedW = i => BW * (0.40 + 0.52 * frac(Math.abs(Math.sin(i * 12.9898 + 4.1) * 43758.5453)));
      const bar = (i, x, cls) =>
        `<line class="gr-bar ${cls}" x1="${(x + BX).toFixed(1)}" y1="${rowY(i).toFixed(1)}" ` +
        `x2="${(x + BX + seedW(i)).toFixed(1)}" y2="${rowY(i).toFixed(1)}" pathLength="1"/>`;
      const lRows = Array.from({ length: LL.rows }, (_, i) => bar(i, LX, 'old')).join('');
      const rOld = Array.from({ length: NB }, (_, i) => bar(i, RX, 'old')).join('');
      const rNew = Array.from({ length: NEXT }, (_, j) => bar(NB + j, RX, 'new')).join('');
      const extraH = NEXT * PITCH;
      const brkD = `M${RX + PW + 10} ${(rowY(NB) - 4).toFixed(1)} ` +
                   `h14 V${(rowY(Math.max(NB, N - 1)) + 3).toFixed(1)} h-14`;
      const groups = extra.map((name, k) => {
        const y0 = rowY(NB) + extraH * k / extra.length;
        const y1 = rowY(NB) + extraH * (k + 1) / extra.length;
        return { name, ym: (y0 + y1) / 2 + 9 };
      });
      const splitStat = s => {
        const m = /^(\d+)([\s\S]*)$/.exec(s);
        return m ? { n: +m[1], rest: m[2] } : { n: 0, rest: s };
      };
      const sL = splitStat(LL.stat), sR = splitStat(RR.stat);
      const el = mk('div', 'gr', `
        <div class="gr-head">${p_.head || ''}</div>
        <svg class="gr-svg" viewBox="0 0 1600 700">
          <g class="gr-pl">
            <rect x="${LX}" y="${PY}" width="${PW}" height="${PH}" rx="26"/>
            <text class="gr-tag" x="${LX + 32}" y="${PY + 46}">${LL.tag}</text>
            <text class="gr-file" x="${LX + 32}" y="${PY + 88}">${LL.file}</text>
            <g>${lRows}</g>
            <text class="gr-stat" x="${LX + 32}" y="${PY + PH - 64}"></text>
            <text class="gr-note" x="${LX + 32}" y="${PY + PH - 26}">${LL.note}</text>
          </g>
          <g class="gr-pr">
            <rect x="${RX}" y="${PY}" width="${PW}" height="${PH}" rx="26"/>
            <text class="gr-tag" x="${RX + 32}" y="${PY + 46}">${RR.tag}</text>
            <text class="gr-file" x="${RX + 32}" y="${PY + 88}">${RR.file}</text>
            <g class="gr-bo">${rOld}</g>
            <g class="gr-bn">${rNew}</g>
            <rect class="gr-scan" x="${RX + 16}" y="0" width="${PW - 32}" height="14" rx="7"/>
            <text class="gr-stat" x="${RX + 32}" y="${PY + PH - 64}"></text>
            <text class="gr-note" x="${RX + 32}" y="${PY + PH - 26}">${RR.note}</text>
            <path class="gr-brk" d="${brkD}" pathLength="1"/>
            ${groups.map(g => `<text class="gr-grp" x="${RX + PW + 38}" y="${g.ym.toFixed(1)}">${g.name}</text>`).join('')}
          </g>
        </svg>
        <div class="gr-foot">${p_.foot || ''}</div>`);
      const q = s => el.querySelector(s);
      const head = q('.gr-head'), foot = q('.gr-foot'), svg = q('.gr-svg');
      const pl = q('.gr-pl'), pr = q('.gr-pr');
      const barsL = [...pl.querySelectorAll('.gr-bar')];
      const barsRO = [...pr.querySelectorAll('.gr-bo .gr-bar')];
      const barsRN = [...pr.querySelectorAll('.gr-bn .gr-bar')];
      const statL = pl.querySelector('.gr-stat'), noteL = pl.querySelector('.gr-note');
      const statR = pr.querySelector('.gr-stat'), noteR = pr.querySelector('.gr-note');
      const brk = q('.gr-brk'), scan = q('.gr-scan');
      const grps = [...el.querySelectorAll('.gr-grp')];
      const T = { pl: .42, lb0: .95, lbStep: .06, pr: 1.9, rb0: 2.25, rbStep: .026,
                  brk: 4.05, grp: 4.5, foot: 4.95 };
      return {
        el, update(l) {
          const hq = eo(l, 0, .6);
          head.style.opacity = hq.toFixed(3);
          head.style.transform = `translateY(${((1 - hq) * 18).toFixed(1)}px)`;
          svg.style.transform = `scale(${(1 + .022 * ei(l, .4, 18)).toFixed(4)})`;
          const pp = eo(l, T.pl, .7);
          pl.style.opacity = pp.toFixed(3);
          pl.style.transform = `translateY(${((1 - pp) * 20).toFixed(1)}px)`;
          barsL.forEach((b, i) => {
            b.style.strokeDashoffset = (1 - eo(l, T.lb0 + i * T.lbStep, .38)).toFixed(3);
          });
          const nL = Math.round(sL.n * eo(l, T.lb0, LL.rows * T.lbStep + .3));
          statL.textContent = nL + sL.rest;
          statL.style.opacity = eo(l, T.lb0 - .1, .5).toFixed(3);
          noteL.style.opacity = eo(l, T.lb0 + .9, .6).toFixed(3);

          const pq = eo(l, T.pr, .7);
          pr.style.opacity = pq.toFixed(3);
          pr.style.transform = `translateY(${((1 - pq) * 20).toFixed(1)}px)`;
          barsRO.forEach((b, i) => {
            b.style.strokeDashoffset = (1 - eo(l, T.rb0 + i * T.rbStep, .34)).toFixed(3);
          });
          barsRN.forEach((b, i) => {
            b.style.strokeDashoffset = (1 - eo(l, T.rb0 + (NB + i) * T.rbStep, .3)).toFixed(3);
          });
          const nR = Math.round(sR.n * eo(l, T.rb0, N * T.rbStep + .35));
          statR.textContent = nR + sR.rest;
          statR.style.opacity = eo(l, T.rb0 - .1, .5).toFixed(3);
          noteR.style.opacity = eo(l, T.brk + .1, .6).toFixed(3);

          brk.style.strokeDashoffset = (1 - ei(l, T.brk, .7)).toFixed(3);
          grps.forEach((g, i) => {
            const gp = eo(l, T.grp + i * .16, .5);
            g.style.opacity = gp.toFixed(3);
            g.setAttribute('x', (RX + PW + 38 + (1 - gp) * 14).toFixed(1));
          });
          /* 建完后：一道柔光在新增的 50 行上来回巡（时间驱动，可任意跳帧） */
          if (l > T.foot && NEXT > 0) {
            const cyc = frac((l - T.foot) / 3.4);
            scan.setAttribute('y', (rowY(NB) + cyc * (extraH - 14)).toFixed(1));
            scan.style.opacity = (.30 * Math.sin(Math.PI * cyc)).toFixed(3);
          } else scan.style.opacity = '0';
          foot.style.opacity = eo(l, T.foot, .7).toFixed(3);
        }
      };
    },

    /* 22 「这 3.5 秒怎么等」：两条时间轴对比——第 1 课一觉睡到闹钟响；第 2 课每 0.1 秒睁一次眼 */
    tickclock(p_) {
      const L1 = Object.assign({ tag: '第 1 课', title: '睡一大觉', code: 'time.sleep_ms(3500)',
        bubble: '一觉睡到闹钟响', end: '醒了一次 → 喊滚一圈' }, p_.lane1 || {});
      const L2 = Object.assign({ tag: '第 2 课', title: '每 0.1 秒睁一次眼', code: 'time.ticks_ms() / ticks_diff()',
        end: '到 3500 毫秒 → 喊滚一圈' }, p_.lane2 || {});
      const chips = p_.chips || [];
      const AX0 = 372, AX1 = 1310, Y1 = 176, Y2 = 476, NT = 35;
      const tx = i => AX0 + (AX1 - AX0) * i / NT;
      const ticks = Array.from({ length: NT + 1 }, (_, i) => {
        const big = i % 10 === 0 || i === NT;
        const h = big ? 15 : 9;
        return `<line class="tk-tick${big ? ' big' : ''}" x1="${tx(i).toFixed(1)}" y1="${Y2 - h}" ` +
               `x2="${tx(i).toFixed(1)}" y2="${Y2 + h}"/>`;
      }).join('');
      const marks = [[0, '0'], [10, '1 秒'], [20, '2 秒'], [30, '3 秒'], [35, '3.5 秒']].map(([i, t]) =>
        `<text class="tk-mark" x="${tx(i).toFixed(1)}" y="${Y2 + 52}">${t}</text>`).join('');
      const el = mk('div', 'tk', `
        <div class="tk-head">${p_.head || ''}</div>
        <svg class="tk-svg" viewBox="0 0 1640 620">
          <g class="tk-l1">
            <text class="tk-tag" x="20" y="${Y1 - 68}">${L1.tag}</text>
            <text class="tk-title" x="20" y="${Y1 - 26}">${L1.title}</text>
            <text class="tk-code" x="20" y="${Y1 + 22}">${L1.code}</text>
            <path class="tk-axis" d="M${AX0} ${Y1} H${AX1 - 16}" pathLength="1"/>
            <path class="tk-arrowhead" d="M${AX1 - 26} ${Y1 - 11} L${AX1} ${Y1} L${AX1 - 26} ${Y1 + 11}" pathLength="1"/>
            <path class="tk-sleep" d="M${AX0} ${Y1} C ${AX0 + 300} ${Y1 - 116}, ${AX1 - 300} ${Y1 - 116}, ${AX1} ${Y1}" pathLength="1"/>
            <text class="tk-zbub" x="${(AX0 + AX1) / 2}" y="${Y1 - 92}">${L1.bubble}</text>
            <text class="tk-z" x="${AX0 + 190}" y="${Y1 - 38}">z</text>
            <text class="tk-z" x="${AX0 + 246}" y="${Y1 - 62}">z</text>
            <text class="tk-z" x="${AX0 + 304}" y="${Y1 - 86}">z</text>
            <circle class="tk-ring" cx="${AX1}" cy="${Y1}" r="0"/>
            <circle class="tk-bell" cx="${AX1}" cy="${Y1}" r="0"/>
            <text class="tk-end tk-end1" x="${AX1}" y="${Y1 + 58}">${L1.end}</text>
          </g>
          <g class="tk-l2">
            <text class="tk-tag" x="20" y="${Y2 - 68}">${L2.tag}</text>
            <text class="tk-title" x="20" y="${Y2 - 26}">${L2.title}</text>
            <text class="tk-code" x="20" y="${Y2 + 22}">${L2.code}</text>
            <text class="tk-cnt tk-ms" x="20" y="${Y2 + 76}"></text>
            <text class="tk-cnt tk-look" x="20" y="${Y2 + 110}"></text>
            <path class="tk-axis tk-axis2" d="M${AX0} ${Y2} H${AX1 - 16}" pathLength="1"/>
            <path class="tk-arrowhead tk-arrowhead2" d="M${AX1 - 26} ${Y2 - 11} L${AX1} ${Y2} L${AX1 - 26} ${Y2 + 11}" pathLength="1"/>
            ${ticks}
            ${marks}
            <circle class="tk-ring tk-ring2" cx="${AX1}" cy="${Y2}" r="0"/>
            <line class="tk-headline" x1="${AX0}" y1="${Y2 - 36}" x2="${AX0}" y2="${Y2 + 24}"/>
            <circle class="tk-headdot" cx="${AX0}" cy="${Y2}" r="11"/>
            <text class="tk-end tk-end2" x="${AX1}" y="${Y2 + 104}">${L2.end}</text>
          </g>
        </svg>
        <div class="tk-chips">${chips.map(c => `<span class="tk-chip">${c}</span>`).join('')}</div>
        <div class="tk-foot">${p_.foot || ''}</div>`);
      const q = s => el.querySelector(s);
      const head = q('.tk-head'), foot = q('.tk-foot');
      const l1 = q('.tk-l1'), l2 = q('.tk-l2');
      const sleep = q('.tk-sleep'), zs = [...el.querySelectorAll('.tk-z')];
      const bell = q('.tk-bell'), ring = q('.tk-l1 .tk-ring'), ring2 = q('.tk-ring2');
      const end1 = q('.tk-end1'), end2 = q('.tk-end2');
      const axis1 = q('.tk-l1 .tk-axis'), ah1 = q('.tk-l1 .tk-arrowhead');
      const axis2 = q('.tk-axis2'), ah2 = q('.tk-arrowhead2');
      const tickEls = [...el.querySelectorAll('.tk-tick')];
      const tickBig = i => (i % 10 === 0 || i === NT);
      const phLine = q('.tk-headline'), phDot = q('.tk-headdot');
      const msEl = q('.tk-ms'), lookEl = q('.tk-look');
      const chipsEls = [...el.querySelectorAll('.tk-chip')];
      const T0 = 1.25, SWEEP = 4.2, PAUSE = .9, CYC = SWEEP + PAUSE;
      return {
        el, update(l) {
          const hq = eo(l, 0, .55);
          head.style.opacity = hq.toFixed(3);
          head.style.transform = `translateY(${((1 - hq) * 16).toFixed(1)}px)`;
          l1.style.opacity = eo(l, .25, .6).toFixed(3);
          l2.style.opacity = eo(l, .7, .6).toFixed(3);
          axis1.style.strokeDashoffset = (1 - ei(l, .35, .6)).toFixed(3);
          ah1.style.strokeDashoffset = (1 - clamp01((l - .85) / .25)).toFixed(3);
          axis2.style.strokeDashoffset = (1 - ei(l, .8, .6)).toFixed(3);
          ah2.style.strokeDashoffset = (1 - clamp01((l - 1.3) / .25)).toFixed(3);

          /* 第 1 课：一条大弧线睡到底，zzz 循环往上飘，到点闹钟响一下 */
          sleep.style.strokeDashoffset = (1 - ei(l, .55, 1.15)).toFixed(3);
          const sleepOn = eo(l, 1.4, .5);
          zs.forEach((z, k) => {
            const cyc = frac(l * .52 + k / 3);
            z.setAttribute('y', (Y1 - 30 - cyc * 44).toFixed(1));
            z.style.opacity = (sleepOn * (0.15 + 0.6 * Math.sin(Math.PI * cyc))).toFixed(3);
          });
          const bellOn = eo(l, 1.6, .3);
          bell.setAttribute('r', (8 * bellOn).toFixed(2));
          if (l > 1.6) {
            const tp = frac((l - 1.6) / 1.15);
            ring.setAttribute('r', (10 + 26 * tp).toFixed(1));
            ring.style.opacity = (.55 * (1 - tp) * bellOn).toFixed(3);
          } else ring.style.opacity = '0';
          end1.style.opacity = eo(l, 1.75, .5).toFixed(3);

          /* 第 2 课：播放头一遍遍扫过 0 → 3.5 秒，每 0.1 秒点亮一格 */
          const cyc = l - T0;
          let p = 0, m = 0;
          if (cyc > 0) { m = cyc % CYC; p = clamp01(m / SWEEP); }
          const paused = cyc > 0 && m > SWEEP;
          const px = tx(p * NT);
          const showPh = eo(l, T0 - .2, .35);
          phLine.style.opacity = showPh.toFixed(3);
          phDot.style.opacity = showPh.toFixed(3);
          phLine.setAttribute('x1', px.toFixed(1)); phLine.setAttribute('x2', px.toFixed(1));
          phDot.setAttribute('cx', px.toFixed(1));
          const lit = Math.round(p * NT);
          tickEls.forEach((t, i) => {
            const on = cyc > 0 && i <= lit;
            t.classList.toggle('on', on);
            const since = (p * NT - i) * (SWEEP / NT);
            const popq = on ? clamp01(1 - since / .3) : 0;
            const h = (tickBig(i) ? 15 : 9) + popq * 6;
            t.setAttribute('y1', (Y2 - h).toFixed(1));
            t.setAttribute('y2', (Y2 + h).toFixed(1));
          });
          const nLook = Math.round(p * NT);
          msEl.textContent = l > T0 - .1 ? `现在：${nLook * 100} 毫秒` : '';
          lookEl.textContent = l > T0 - .1 ? `看过按钮：${nLook} 次` : '';
          if (paused) {
            const tp = frac((m - SWEEP) / PAUSE);
            ring2.setAttribute('r', (12 + 30 * tp).toFixed(1));
            ring2.style.opacity = (.55 * (1 - tp)).toFixed(3);
            end2.style.opacity = clamp01((m - SWEEP) / .22).toFixed(3);
          } else {
            ring2.style.opacity = '0';
            end2.style.opacity = '0';
          }
          chipsEls.forEach((c, i) => {
            const cp = eo(l, 2.2 + i * .3, .6);
            c.style.opacity = cp.toFixed(3);
            c.style.transform = `translateY(${((1 - cp) * 10).toFixed(1)}px)`;
          });
          foot.style.opacity = eo(l, 2.9, .7).toFixed(3);
        }
      };
    },

    /* 23 三个小帮手：三张卡 + 手绘 SVG 线稿描边生长（pathLength=1 → stroke-dashoffset 1→0） */
    helpers(p_) {
      const ICONS = {
        whistle: `
          <path d="M12 46 h42 v-14 h18 a10 10 0 0 1 10 10 v14 a18 18 0 0 1 -18 18 h-34 a16 16 0 0 1 -16 -16 Z"/>
          <circle cx="56" cy="58" r="7"/>
          <path d="M76 18 q12 5 16 16"/>
          <path d="M69 24 q8 4 10 11"/>`,
        camera: `
          <rect x="10" y="32" width="80" height="50" rx="12"/>
          <path d="M32 32 l8 -12 h20 l8 12"/>
          <circle cx="50" cy="57" r="16"/>
          <circle cx="50" cy="57" r="5.5"/>
          <line x1="74" y1="44" x2="82" y2="44"/>`,
        library: `
          <path d="M22 24 h30 v58 h-30 a6 6 0 0 1 -6 -6 v-46 a6 6 0 0 1 6 -6 Z"/>
          <line x1="30" y1="38" x2="46" y2="38"/>
          <line x1="30" y1="50" x2="46" y2="50"/>
          <rect x="54" y="30" width="36" height="46" rx="7"/>
          <path d="M65 44 l14 9 l-14 9 Z"/>`,
        book: `
          <path d="M50 30 C 40 23 27 23 15 27 V78 C 27 74 40 74 50 82 Z"/>
          <path d="M50 30 C 60 23 73 23 85 27 V78 C 73 74 60 74 50 82 Z"/>
          <line x1="25" y1="42" x2="40" y2="45"/>
          <line x1="25" y1="56" x2="40" y2="59"/>
          <line x1="60" y1="45" x2="75" y2="42"/>
          <line x1="60" y1="59" x2="72" y2="57"/>`,
        chip: `
          <rect x="28" y="28" width="44" height="44" rx="7"/>
          <rect x="40" y="40" width="20" height="20" rx="3"/>
          <line x1="38" y1="14" x2="38" y2="28"/><line x1="50" y1="14" x2="50" y2="28"/><line x1="62" y1="14" x2="62" y2="28"/>
          <line x1="38" y1="72" x2="38" y2="86"/><line x1="50" y1="72" x2="50" y2="86"/><line x1="62" y1="72" x2="62" y2="86"/>
          <line x1="14" y1="38" x2="28" y2="38"/><line x1="14" y1="50" x2="28" y2="50"/><line x1="14" y1="62" x2="28" y2="62"/>
          <line x1="72" y1="38" x2="86" y2="38"/><line x1="72" y1="50" x2="86" y2="50"/><line x1="72" y1="62" x2="86" y2="62"/>`,
        shield: `
          <path d="M50 14 L82 26 V50 C 82 68 68 80 50 88 C 32 80 18 68 18 50 V26 Z"/>
          <path d="M36 50 l10 11 l20 -22"/>`
      };
      const COLORS = ['var(--blue)', 'var(--teal)', 'var(--red)'];
      const cards = p_.cards || [];
      const el = mk('div', 'hp', `
        <div class="hp-head">${p_.head || ''}</div>
        <div class="hp-sub">${p_.sub || ''}</div>
        <div class="hp-cards">
          ${cards.map((c, i) => `
            <div class="hp-card" style="--hp-c:${COLORS[i % COLORS.length]}">
              <div class="hp-top"><span class="hp-n">${c.n || (i + 1)}</span><span class="hp-name">${c.name || ''}</span></div>
              <div class="hp-ico"><svg class="hp-svg" viewBox="0 0 100 100" fill="none" stroke="currentColor"
                stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round">${ICONS[c.icon] || ''}</svg></div>
              <div class="hp-what">${c.what || ''}</div>
              <div class="hp-like">${c.like || ''}</div>
            </div>`).join('')}
        </div>
        <div class="hp-foot">${p_.foot || ''}</div>`);
      el.querySelectorAll('.hp-svg path, .hp-svg circle, .hp-svg rect, .hp-svg line')
        .forEach(n => n.setAttribute('pathLength', '1'));
      const head = el.querySelector('.hp-head'), sub = el.querySelector('.hp-sub'), foot = el.querySelector('.hp-foot');
      const cardEls = [...el.querySelectorAll('.hp-card')];
      const svgs = [...el.querySelectorAll('.hp-svg')];
      const C0 = .45, CSTEP = .55, D0 = 1.55, DSTEP = 1.15, WAVE = 4.2, W0 = 4.9;
      return {
        el, update(l) {
          rise(head, eo(l, 0, .55), 16);
          sub.style.opacity = eo(l, .2, .6).toFixed(3);
          const waveIdx = l > W0 ? Math.floor(frac((l - W0) / WAVE) * cardEls.length) : -1;
          cardEls.forEach((c, i) => {
            pop(c, eo(l, C0 + i * CSTEP, .65), .92);
            const on = i === waveIdx;
            if (on) c.style.transform = 'scale(1.035)';
            c.classList.toggle('on', on);
            const dq = ei(l, D0 + i * DSTEP, 1.0);
            svgs[i].style.strokeDashoffset = (1 - dq).toFixed(3);
            const amb = l > D0 + i * DSTEP + 1.0 ? 1 + .045 * Math.sin(l * 2.1 + i * 1.4) : 1;
            svgs[i].style.transform = `scale(${amb.toFixed(4)})`;
          });
          foot.style.opacity = eo(l, W0 - .4, .7).toFixed(3);
        }
      };
    },

    /* 24 主循环四站：跑道形环路 + 流动虚线（stroke-dashoffset）+ 小圆点沿线跑 */
    loopmap(p_) {
      const st = (p_.stations || []).slice(0, 4);
      const XL = 200, XR = 1400, YT = 168, YB = 452, R = (YB - YT) / 2;
      const ARC = Math.PI * R, TOP = XR - XL, TOT = 2 * TOP + 2 * ARC;
      const trackD = `M${XL} ${YT} H${XR} A${R} ${R} 0 0 1 ${XR} ${YB} H${XL} A${R} ${R} 0 0 1 ${XL} ${YT} Z`;
      const CX = [530, 1070, 1070, 530], CY = [YT, YT, YB, YB];
      const S = [CX[0] - XL, CX[1] - XL,
                 TOP + ARC + (XR - CX[2]), TOP + ARC + (XR - CX[3])];
      const posAt = s => {
        s = ((s % TOT) + TOT) % TOT;
        if (s <= TOP) return [XL + s, YT];
        s -= TOP;
        if (s <= ARC) { const a = s / R; return [XR + R * Math.sin(a), YT + R - R * Math.cos(a)]; }
        s -= ARC;
        if (s <= TOP) return [XR - s, YB];
        s -= TOP;
        const a = s / R; return [XL - R * Math.sin(a), YB - R + R * Math.cos(a)];
      };
      const el = mk('div', 'lm', `
        <div class="lm-head">${p_.head || ''}</div>
        <svg class="lm-svg" viewBox="0 0 1600 620">
          <path class="lm-base" d="${trackD}"/>
          <path class="lm-draw" d="${trackD}" pathLength="1"/>
          <path class="lm-flow" d="${trackD}"/>
          ${st.map((n, i) => `
            <g class="lm-st" data-i="${i}">
              <rect x="${CX[i] - 180}" y="${CY[i] - 58}" width="360" height="116" rx="24"/>
              <text class="lm-t" x="${CX[i]}" y="${CY[i] - 4}">${n.t || ''}</text>
              <text class="lm-s" x="${CX[i]}" y="${CY[i] + 34}">${n.s || ''}</text>
            </g>`).join('')}
          <circle class="lm-dot" cx="0" cy="0" r="15" opacity="0"/>
        </svg>
        <div class="lm-foot">${p_.foot || ''}</div>`);
      const head = el.querySelector('.lm-head'), foot = el.querySelector('.lm-foot');
      const draw = el.querySelector('.lm-draw'), flow = el.querySelector('.lm-flow');
      const dot = el.querySelector('.lm-dot');
      const stEls = [...el.querySelectorAll('.lm-st')];
      const T0 = 1.35, LAP = 3.4;
      return {
        el, update(l) {
          rise(head, eo(l, 0, .55), 16);
          draw.style.strokeDashoffset = (1 - ei(l, .25, .9)).toFixed(3);
          flow.style.opacity = eo(l, .9, .5).toFixed(3);
          flow.style.strokeDashoffset = (-(l * 70) % 36).toFixed(1);
          stEls.forEach((g, i) => {
            const pr = eo(l, .55 + i * .28, .6);
            g.style.opacity = pr.toFixed(3);
            g.style.transform = `translateY(${((1 - pr) * 18).toFixed(1)}px)`;
          });
          foot.style.opacity = eo(l, 2.2, .7).toFixed(3);
          if (l < T0) {
            dot.style.opacity = '0';
            stEls.forEach(g => g.classList.remove('on'));
            return;
          }
          const s = ((l - T0) / LAP % 1) * TOT;
          const xy = posAt(s);
          dot.setAttribute('cx', xy[0].toFixed(1));
          dot.setAttribute('cy', xy[1].toFixed(1));
          dot.style.opacity = eo(l, T0, .3).toFixed(3);
          stEls.forEach((g, i) => {
            let d = Math.abs(s - S[i]);
            d = Math.min(d, TOT - d);
            g.classList.toggle('on', d < 180);
          });
        }
      };
    },

    /* 25 插口对照（第 4 期 · 第 3 课）：P1→GPIO5→红外模块，P2→GPIO4→RGB 彩灯板
       SVG 原生动画：连线描边生长（pathLength=1）+ 流光点沿线跑（getPointAtLength）
       + 红外半球波纹脉冲（r 属性 + opacity）+ 彩灯跑马（fill-opacity 相位错开）
       props: head / board / rows[{port,gpio,mod,code}] / foot */
    pinmap(p_) {
      const rows = (p_.rows || []).slice(0, 2);
      const RCY = [260, 400], CARDY = [150, 390], CCY = [250, 490];
      const CL = ['#E8604C', '#2E8BF0'];
      const WP = [
        `M322 ${RCY[0]} C 400 ${RCY[0] - 34}, 470 ${RCY[0] + 34}, 545 ${RCY[0]}`,
        `M322 ${RCY[1]} C 400 ${RCY[1] + 30}, 470 ${RCY[1] - 30}, 545 ${RCY[1]}`,
        `M725 ${RCY[0]} C 790 ${RCY[0]}, 830 ${CCY[0]}, 900 ${CCY[0]}`,
        `M725 ${RCY[1]} C 790 ${RCY[1]}, 830 ${CCY[1]}, 900 ${CCY[1]}`
      ];
      const ringDots = (cx, cy, n, r, rad) => Array.from({ length: n }, (_, i) => {
        const a = -Math.PI / 2 + i * 2 * Math.PI / n;
        return `<circle class="pm-rled" cx="${(cx + r * Math.cos(a)).toFixed(1)}" ` +
               `cy="${(cy + r * Math.sin(a)).toFixed(1)}" r="${rad}" ` +
               `fill="hsl(${Math.round(i * 360 / n)},82%,55%)"/>`;
      }).join('');
      const socket = i => {
        const r = rows[i] || {};
        return `<g class="pm-sock">
            <rect x="95" y="${RCY[i] - 52}" width="220" height="104" rx="20" stroke="${CL[i]}"/>
            <text class="pm-port" x="205" y="${RCY[i] + 18}" text-anchor="middle">${r.port || ''}</text>
          </g>`;
      };
      const card = i => {
        const r = rows[i] || {}, cy = CCY[i], x = 900;
        const ico = i === 0
          ? `<circle class="pm-dome" cx="${x + 92}" cy="${cy - 8}" r="46"/>
             <circle cx="${x + 76}" cy="${cy - 26}" r="10" fill="#3B4A5E"/>
             <rect x="${x + 46}" y="${cy + 32}" width="92" height="20" rx="6" fill="#2E6B63"/>
             <circle class="pm-rip" cx="${x + 92}" cy="${cy - 8}" r="0"/>
             <circle class="pm-rip" cx="${x + 92}" cy="${cy - 8}" r="0"/>`
          : ringDots(x + 92, cy - 8, 10, 40, 10);
        return `<g class="pm-card">
            <rect class="pm-bg" x="${x}" y="${CARDY[i]}" width="640" height="200" rx="26" stroke="${CL[i]}"/>
            ${ico}
            <text class="pm-ct" x="${x + 176}" y="${cy - 14}">${r.mod || ''}</text>
            <text class="pm-cs" x="${x + 176}" y="${cy + 28}">插 ${r.port || ''} 口 · 程序里写</text>
            <rect class="pm-chip" x="${x + 176}" y="${cy + 46}" width="320" height="48" rx="12"/>
            <text class="pm-code" x="${x + 192}" y="${cy + 79}">${r.code || ''}</text>
          </g>`;
      };
      const el = mk('div', 'pm', `
        <div class="pm-head">${p_.head || ''}</div>
        <svg class="pm-svg" viewBox="0 0 1600 640">
          <g class="pm-board">
            <rect x="40" y="110" width="330" height="430" rx="30"/>
            <text class="pm-board-t" x="205" y="172" text-anchor="middle">${p_.board || 'Alpha Pi Zero'}</text>
          </g>
          ${socket(0)}${socket(1)}
          ${[0, 1].map(i => `
            <g class="pm-gp">
              <rect x="545" y="${RCY[i] - 52}" width="180" height="104" rx="52" stroke="${CL[i]}"/>
              <text class="pm-gk" x="635" y="${RCY[i] - 12}" text-anchor="middle">GPIO</text>
              <text class="pm-gv" x="635" y="${RCY[i] + 30}" text-anchor="middle">${(rows[i] || {}).gpio || ''}</text>
            </g>`).join('')}
          ${WP.map((d, i) => `<path class="pm-wire" data-i="${i}" d="${d}" pathLength="1" stroke="${CL[(i === 0 || i === 2) ? 0 : 1]}"/>`).join('')}
          ${WP.map((_, i) => `<circle class="pm-dot" data-i="${i}" r="9" opacity="0" fill="${CL[(i === 0 || i === 2) ? 0 : 1]}"/>`).join('')}
          ${card(0)}${card(1)}
        </svg>
        <div class="pm-foot">${p_.foot || ''}</div>`);
      const q = s => el.querySelector(s), qa = s => [...el.querySelectorAll(s)];
      const head = q('.pm-head'), foot = q('.pm-foot');
      const board = q('.pm-board'), socks = qa('.pm-sock'), gps = qa('.pm-gp'), cards = qa('.pm-card');
      const wires = qa('.pm-wire'), dots = qa('.pm-dot');
      const wl = wires.map(w => w.getTotalLength());
      const rips = qa('.pm-rip'), rleds = qa('.pm-rled');
      const WT = [.95, 1.15, 1.95, 2.15];
      return {
        el, update(l) {
          rise(head, eo(l, 0, .55), 16);
          rise(board, eo(l, .2, .6), 18);
          socks.forEach((s, i) => rise(s, eo(l, .5 + i * .16, .55), 14));
          gps.forEach((s, i) => rise(s, eo(l, 1.4 + i * .14, .55), 14));
          wires.forEach((w, i) => {
            const pr = ei(l, WT[i], .55);
            w.style.strokeDashoffset = (1 - pr).toFixed(3);
            const dn = WT[i] + .6;
            if (l > dn + .05) {
              const cyc = frac((l - dn) / 1.7);
              const pt = w.getPointAtLength(cyc * wl[i]);
              dots[i].setAttribute('cx', pt.x.toFixed(1));
              dots[i].setAttribute('cy', pt.y.toFixed(1));
              dots[i].style.opacity = (.25 + .7 * Math.sin(Math.PI * cyc)).toFixed(3);
            } else dots[i].style.opacity = '0';
          });
          cards.forEach((c, i) => rise(c, eo(l, 2.4 + i * .22, .65), 16));
          const rip = eo(l, 2.75, .5);
          rips.forEach((r, k) => {
            if (rip <= 0) { r.style.opacity = '0'; return; }
            const ph = frac((l - 2.75) / 1.5 + k / 2);
            r.setAttribute('r', (50 + ph * 42).toFixed(1));
            r.style.opacity = (rip * .5 * Math.sin(Math.PI * ph)).toFixed(3);
          });
          rleds.forEach((d, i) => {
            const op = eo(l, 2.75, .5);
            d.style.fillOpacity = (op * (.45 + .5 * Math.sin(Math.PI * frac(l * .9 + i / 10)))).toFixed(3);
          });
          foot.style.opacity = eo(l, 3.3, .7).toFixed(3);
        }
      };
    },

    /* 26 红外读数（第 4 期 · 第 3 课）：半球发波纹 + 0→1→0 方波时间轴 + 播放头扫过
       SVG 原生动画：方波分段描边（每段 pathLength=1 按播放头进度描）+ 播放头 x/y 属性移动
       + 值标签随读数翻转 + 波纹 r/opacity 循环（周期 0.9s ≥ 0.3s 不频闪）
       props: head / chips[] / foot / total(秒) / hi[开始, 结束] */
    irsense(p_) {
      const TT = p_.total || 10, HI = p_.hi || [1.5, 6.5];
      const X0 = 600, X1 = 1540, YT = 150, YB = 340;
      const X = t => X0 + (X1 - X0) * t / TT;
      const hi0 = HI[0], hi1 = HI[1];
      const ticks = Array.from({ length: TT / 2 + 1 }, (_, i) => {
        const t = i * 2;
        return `<line class="ir-tk" x1="${X(t).toFixed(1)}" y1="470" x2="${X(t).toFixed(1)}" y2="482"/>` +
               `<text class="ir-xl" x="${X(t).toFixed(1)}" y="512">${t === 0 ? '0' : t + ' 秒'}</text>`;
      }).join('');
      const arcs = [150, 190, 230].map(r => {
        const a = 48 * Math.PI / 180;
        const sx = 290 + r * Math.cos(-a), sy = 370 + r * Math.sin(-a);
        const ex = 290 + r * Math.cos(a), ey = 370 + r * Math.sin(a);
        return `<path class="ir-wave" d="M${sx.toFixed(1)} ${sy.toFixed(1)} ` +
               `A${r} ${r} 0 0 1 ${ex.toFixed(1)} ${ey.toFixed(1)}" pathLength="1"/>`;
      }).join('');
      const segs = [
        `M${X(0)} ${YB} H${X(hi0)}`,
        `M${X(hi0)} ${YB} V${YT}`,
        `M${X(hi0)} ${YT} H${X(hi1)}`,
        `M${X(hi1)} ${YT} V${YB}`,
        `M${X(hi1)} ${YB} H${X(TT)}`
      ];
      const el = mk('div', 'ir', `
        <div class="ir-head">${p_.head || ''}</div>
        <svg class="ir-svg" viewBox="0 0 1600 620">
          <line class="ir-guide" x1="${X0}" y1="${YT}" x2="${X1}" y2="${YT}"/>
          <line class="ir-guide" x1="${X0}" y1="${YB}" x2="${X1}" y2="${YB}"/>
          <text class="ir-yl" x="${X0 - 18}" y="${YT + 10}" text-anchor="end">1 · 有人动</text>
          <text class="ir-yl" x="${X0 - 18}" y="${YB + 10}" text-anchor="end">0 · 没动静</text>
          <line class="ir-axis" x1="${X0}" y1="470" x2="${X1 + 6}" y2="470"/>
          ${ticks}
          <rect class="ir-band" x="${X(hi0)}" y="${YT - 34}" width="${(X(hi1) - X(hi0)).toFixed(1)}" height="${YB - YT + 68}" rx="20"/>
          <text class="ir-band-t" x="${((X(hi0) + X(hi1)) / 2).toFixed(1)}" y="${YT - 48}" text-anchor="middle">看到人：保持约 ${hi1 - hi0} 秒</text>
          <text class="ir-mark" x="${(X(hi0) + 12).toFixed(1)}" y="404">挥挥手 → 变 1</text>
          <text class="ir-mark" x="${(X(hi1) - 12).toFixed(1)}" y="404" text-anchor="end">过几秒，自己回 0</text>
          ${segs.map(d => `<path class="ir-seg" d="${d}" pathLength="1"/>`).join('')}
          <line class="ir-ph" x1="${X0}" y1="106" x2="${X0}" y2="470" opacity="0"/>
          <circle class="ir-phd" cx="${X0}" cy="${YB}" r="10" opacity="0"/>
          <rect class="ir-vbox" x="0" y="0" width="106" height="46" rx="12" opacity="0"/>
          <text class="ir-vtxt" x="0" y="0" text-anchor="middle">v = 0</text>
          <g class="ir-dome-g">
            <rect class="ir-pcb" x="140" y="400" width="300" height="80" rx="16"/>
            <circle cx="168" cy="440" r="9" fill="#C9B99A"/><circle cx="412" cy="440" r="9" fill="#C9B99A"/>
            <path class="ir-dome" d="M180 400 A110 110 0 0 1 400 400 Z"/>
            <ellipse cx="258" cy="330" rx="26" ry="14" fill="#3B4A5E" transform="rotate(-24 258 330)"/>
            <text class="ir-cap" x="290" y="440" text-anchor="middle">红外模块</text>
          </g>
          ${arcs}
          <text class="ir-big" x="200" y="212" text-anchor="middle">0</text>
          <text class="ir-bigl" x="200" y="248" text-anchor="middle">当前读数 v</text>
        </svg>
        <div class="ir-chips">${(p_.chips || []).map(c => `<span class="ir-chip">${c}</span>`).join('')}</div>
        <div class="ir-foot">${p_.foot || ''}</div>`);
      const q = s => el.querySelector(s), qa = s => [...el.querySelectorAll(s)];
      const head = q('.ir-head'), foot = q('.ir-foot'), domeG = q('.ir-dome-g');
      const segEls = qa('.ir-seg'), waves = qa('.ir-wave');
      const band = q('.ir-band'), bandT = q('.ir-band-t');
      const marks = qa('.ir-mark');
      const ph = q('.ir-ph'), phd = q('.ir-phd'), vbox = q('.ir-vbox'), vtxt = q('.ir-vtxt');
      const big = q('.ir-big'), chips = qa('.ir-chip');
      const guides = qa('.ir-guide'), axis = q('.ir-axis'), ticksEl = qa('.ir-tk'), xls = qa('.ir-xl');
      const T0 = 1.3, SW = 5.2, PA = 1.2, CYC = SW + PA;
      return {
        el, update(l) {
          rise(head, eo(l, 0, .55), 16);
          rise(domeG, eo(l, .25, .6), 16);
          guides.forEach(g => g.style.opacity = eo(l, .4, .6).toFixed(3));
          axis.style.strokeDashoffset = (1 - ei(l, .35, .7)).toFixed(3);
          ticksEl.forEach(n => n.style.opacity = eo(l, .6, .5).toFixed(3));
          xls.forEach(n => n.style.opacity = eo(l, .6, .5).toFixed(3));
          const ts = l - T0;
          let tt = -1;
          if (ts > 0) { const m = ts % CYC; tt = m <= SW ? m / SW * TT : TT; }
          const pr = [
            tt < 0 ? 0 : clamp01(tt / hi0),
            tt < 0 ? 0 : clamp01((tt - hi0) / .12),
            tt < 0 ? 0 : clamp01((tt - hi0) / (hi1 - hi0)),
            tt < 0 ? 0 : clamp01((tt - hi1) / .12),
            tt < 0 ? 0 : clamp01((tt - hi1) / (TT - hi1))
          ];
          segEls.forEach((s, i) => { s.style.strokeDashoffset = (1 - pr[i]).toFixed(3); });
          const inHi = tt >= hi0 && tt < hi1;
          const bandA = tt < 0 ? 0 : clamp01((tt - hi0) / .2) * clamp01((hi1 - tt) / .2);
          band.style.opacity = bandA.toFixed(3);
          bandT.style.opacity = bandA.toFixed(3);
          marks.forEach(m => m.style.opacity = eo(l, .8, .5).toFixed(3));
          /* 半球波纹：只在读数为 1 的时段发 */
          waves.forEach((w, k) => {
            if (!(ts > 0 && inHi)) { w.style.opacity = '0'; return; }
            const phs = frac(ts / .9 - k / 3);
            w.style.strokeDashoffset = (1 - phs).toFixed(3);
            w.style.opacity = (.72 * Math.sin(Math.PI * phs)).toFixed(3);
          });
          big.textContent = inHi ? '1' : '0';
          big.style.fill = inHi ? '#E8604C' : '#123A5A';
          const showPh = tt >= 0 ? '1' : '0';
          ph.style.opacity = showPh;
          phd.style.opacity = showPh;
          if (tt >= 0) {
            const px = X(tt), py = inHi ? YT : YB;
            ph.setAttribute('x1', px.toFixed(1)); ph.setAttribute('x2', px.toFixed(1));
            phd.setAttribute('cx', px.toFixed(1)); phd.setAttribute('cy', py.toFixed(1));
            phd.setAttribute('fill', inHi ? '#E8604C' : '#2E8BF0');
            const bx = Math.min(X1 - 110, px + 14);
            vbox.setAttribute('x', bx.toFixed(1));
            vbox.setAttribute('y', (py - 14).toFixed(1));
            vbox.style.opacity = '1';
            vtxt.setAttribute('x', (bx + 53).toFixed(1));
            vtxt.setAttribute('y', (py + 19).toFixed(1));
            vtxt.textContent = inHi ? 'v = 1' : 'v = 0';
            vtxt.style.opacity = '1';
            vbox.setAttribute('class', 'ir-vbox' + (inHi ? ' on' : ''));
          } else {
            vbox.style.opacity = '0'; vtxt.style.opacity = '0';
          }
          chips.forEach((c, i) => {
            const cp = eo(l, 1.0 + i * .35, .6);
            c.style.opacity = cp.toFixed(3);
            c.style.transform = `translateY(${((1 - cp) * 10).toFixed(1)}px)`;
          });
          foot.style.opacity = eo(l, 2.4, .7).toFixed(3);
        }
      };
    },

    /* 27 14 颗彩灯（第 4 期 · 第 3 课）：ShowRainbow() 亮 0.5 秒 → clear() 灭 0.5 秒
       SVG 原生动画：14 颗灯逐颗点亮（fill-opacity + r 属性）+ 方波节奏条被播放头"画亮"（clipPath 宽度）
       + 周期 1.0s（亮 0.5 + 灭 0.5，≥0.3s 不频闪）
       props: head / onText / offText / foot */
    rgbring(p_) {
      const N = 14, CX = 390, CY = 310, R = 200, LR = 27;
      const leds = Array.from({ length: N }, (_, i) => {
        const a = -Math.PI / 2 + i * 2 * Math.PI / N;
        return { x: CX + R * Math.cos(a), y: CY + R * Math.sin(a),
                 lx: CX + (R + 52) * Math.cos(a), ly: CY + (R + 52) * Math.sin(a) + 7,
                 hue: Math.round(i * 360 / N) };
      });
      const WX0 = 760, WX1 = 1560, WHI = 200, WLO = 250, CW = (WX1 - WX0) / 8;
      let wd = `M${WX0} ${WLO}`;
      for (let k = 0; k < 8; k++) wd += ` V${k % 2 === 0 ? WHI : WLO} H${(WX0 + (k + 1) * CW).toFixed(1)}`;
      const mid = [0, 1, 2, 3, 4].map(s =>
        `<line class="rr-tk" x1="${WX0 + s * 200}" y1="296" x2="${WX0 + s * 200}" y2="306"/>` +
        `<text class="rr-xl" x="${WX0 + s * 200}" y="330">${s} 秒</text>`).join('');
      const uid = ++__uid;
      const el = mk('div', 'rr', `
        <div class="rr-head">${p_.head || ''}</div>
        <svg class="rr-svg" viewBox="0 0 1600 620">
          <defs><clipPath id="rr-cp-${uid}"><rect class="rr-cr" x="${WX0}" y="${WHI - 36}" width="0" height="140"/></clipPath></defs>
          <circle class="rr-orbit" cx="${CX}" cy="${CY}" r="${R + 40}" pathLength="1"/>
          ${leds.map((d, i) => `
            <circle class="rr-led" cx="${d.x.toFixed(1)}" cy="${d.y.toFixed(1)}" r="${LR}" fill="hsl(${d.hue},82%,55%)"/>
            <text class="rr-num" x="${d.lx.toFixed(1)}" y="${d.ly.toFixed(1)}" text-anchor="middle">${i + 1}</text>`).join('')}
          <text class="rr-state" x="${CX}" y="${CY + 4}" text-anchor="middle"></text>
          <text class="rr-sub" x="${CX}" y="${CY + 42}" text-anchor="middle">14 颗彩灯</text>
          <text class="rr-c rr-c1" x="${WX0}" y="96">ShowRainbow()　→　等 0.5 秒　（亮）</text>
          <text class="rr-c rr-c2" x="${WX0}" y="136">clear()　→　等 0.5 秒　（灭）</text>
          <path class="rr-wave" d="${wd}"/>
          <path class="rr-wave-on" d="${wd}" clip-path="url(#rr-cp-${uid})"/>
          ${mid}
          <text class="rr-mk" x="${(WX0 + CW / 2).toFixed(1)}" y="${WHI - 14}" text-anchor="middle">亮 0.5 秒</text>
          <text class="rr-mk" x="${(WX0 + CW * 1.5).toFixed(1)}" y="${WLO + 32}" text-anchor="middle">灭 0.5 秒</text>
          <circle class="rr-dot" cx="${WX0}" cy="${WLO}" r="9" opacity="0"/>
          <text class="rr-m1" x="${WX0}" y="392">程序里：for i in range(14)　→　i = 0 … 13</text>
          <text class="rr-m2" x="${WX0}" y="436">板子上：丝印编号　　　　　→　1 … 14</text>
          <text class="rr-m3" x="${WX0}" y="486">板上的 1 号，就是程序里的 0 号</text>
        </svg>
        <div class="rr-foot">${p_.foot || ''}</div>`);
      const q = s => el.querySelector(s), qa = s => [...el.querySelectorAll(s)];
      const head = q('.rr-head'), foot = q('.rr-foot'), orbit = q('.rr-orbit');
      const ledEls = qa('.rr-led'), nums = qa('.rr-num'), stateEl = q('.rr-state');
      const cr = q('.rr-cr'), dot = q('.rr-dot'), c1 = q('.rr-c1'), c2 = q('.rr-c2');
      const m1 = q('.rr-m1'), m2 = q('.rr-m2'), m3 = q('.rr-m3'), mks = qa('.rr-mk');
      const ONT = p_.onText || 'ShowRainbow()', OFFT = p_.offText || 'clear()';
      const T0 = 1.7, PER = 1.0, HI = .5, SWP = .03;
      return {
        el, update(l) {
          rise(head, eo(l, 0, .55), 16);
          orbit.style.strokeDashoffset = (1 - ei(l, .25, .9)).toFixed(3);
          const ts = l - T0;
          const onPhase = ts >= 0 && frac(ts / PER) < HI;
          const inPh = ts >= 0 ? frac(ts / PER) : 0;       // 当前这半秒内的时间（秒）
          ledEls.forEach((d, i) => {
            const app = eo(l, .5 + i * .03, .5);
            const on = ts >= 0 && onPhase && inPh >= i * SWP;
            d.style.opacity = app.toFixed(3);
            d.style.fillOpacity = on ? '1' : '.10';
            d.setAttribute('r', (on ? LR + 2 : LR).toFixed(1));
          });
          nums.forEach((n, i) => n.style.opacity = (eo(l, .5 + i * .03, .5) * .95).toFixed(3));
          stateEl.textContent = ts < 0 ? '' : (onPhase ? ONT : OFFT);
          stateEl.classList.toggle('off', !onPhase);
          c1.style.opacity = eo(l, .8, .5).toFixed(3);
          c2.style.opacity = eo(l, .95, .5).toFixed(3);
          c1.classList.toggle('cur', ts >= 0 && onPhase);
          c2.classList.toggle('cur', ts >= 0 && !onPhase);
          mks.forEach((m, i) => m.style.opacity = eo(l, 1.1 + i * .1, .5).toFixed(3));
          m1.style.opacity = eo(l, 1.2, .6).toFixed(3);
          m2.style.opacity = eo(l, 1.35, .6).toFixed(3);
          m3.style.opacity = eo(l, 1.5, .6).toFixed(3);
          if (ts >= 0) {
            const prog = frac(ts / 4);
            const px = WX0 + prog * (WX1 - WX0);
            cr.setAttribute('width', Math.max(0, px - WX0).toFixed(1));
            dot.setAttribute('cx', px.toFixed(1));
            dot.setAttribute('cy', (Math.floor(prog * 8) % 2 === 0 ? WHI : WLO).toFixed(1));
            dot.style.opacity = eo(l, T0, .3).toFixed(3);
          } else { cr.setAttribute('width', '0'); dot.style.opacity = '0'; }
          foot.style.opacity = eo(l, 2.5, .7).toFixed(3);
        }
      };
    },

    /* 28 一次欢迎的接力赛（第 4 期 · 第 3 课）：屏幕 / 喇叭 / 彩灯 三路在 0→2.6 秒同时跑
       SVG 原生动画：走马灯 x 属性平移（clipPath 窗口裁切）+ 声波竖线 y1/y2 随播放头起伏
       + 彩灯按 180ms 翻转（r/fill-opacity）+ 方波被播放头 clipPath 宽度画亮
       props: head / lanes[{t,s,note}] / foot / dur / flip */
    relay(p_) {
      const T = p_.dur || 2.6, FLIP = p_.flip || 0.18;
      const X0 = 360, X1 = 1540, TX = t => X0 + (X1 - X0) * t / T;
      const lanes = (p_.lanes || []).slice(0, 3);
      const LY = [150, 330, 510];
      const uid = ++__uid;
      const nBar = 42, barX = i => X0 + 14 + (X1 - X0 - 28) * i / (nBar - 1);
      const bars = Array.from({ length: nBar }, (_, i) =>
        `<line class="rl-bar" x1="${barX(i).toFixed(1)}" y1="${LY[1]}" x2="${barX(i).toFixed(1)}" y2="${LY[1]}"/>`).join('');
      const NL = 14, ledX = i => X0 + 46 + (X1 - X0 - 92) * i / (NL - 1);
      const leds = Array.from({ length: NL }, (_, i) =>
        `<circle class="rl-led" cx="${ledX(i).toFixed(1)}" cy="${LY[2] - 26}" r="11" fill="hsl(${Math.round(i * 360 / NL)},82%,55%)"/>`).join('');
      const WHI = LY[2] + 10, WLO = LY[2] + 46;
      let wv = `M${X0} ${WLO}`;
      for (let k = 1; k * FLIP <= T + 1e-6; k++) {
        wv += ` H${TX(k * FLIP).toFixed(1)} V${(k % 2 ? WHI : WLO)}`;
      }
      wv += ` H${X1}`;
      const GT = [0, .5, 1, 1.5, 2, T];
      const grids = GT.map(t => `<line class="rl-grid" x1="${TX(t).toFixed(1)}" y1="82" x2="${TX(t).toFixed(1)}" y2="592"/>`).join('');
      const ticks = GT.map(t => `<text class="rl-tick" x="${TX(t).toFixed(1)}" y="624">${t === 0 ? '0' : t + ' 秒'}</text>`).join('');
      const el = mk('div', 'rl', `
        <div class="rl-head">${p_.head || ''}</div>
        <svg class="rl-svg" viewBox="0 0 1600 640">
          <defs>
            <clipPath id="rl-cp-${uid}"><rect class="rl-clipr" x="${X0}" y="${WHI - 14}" width="0" height="${WLO - WHI + 28}"/></clipPath>
            <clipPath id="rl-win-${uid}"><rect x="${X0}" y="${LY[0] - 46}" width="${X1 - X0}" height="92" rx="14"/></clipPath>
          </defs>
          ${grids}${ticks}
          <g class="rl-lane">
            ${lanes.map((ln, i) => `
              <text class="rl-t" x="20" y="${LY[i] - 12}">${ln.t || ''}</text>
              <text class="rl-s" x="20" y="${LY[i] + 24}">${ln.s || ''}</text>
              <text class="rl-n" x="20" y="${LY[i] + 56}">${ln.note || ''}</text>`).join('')}
            <rect class="rl-win" x="${X0}" y="${LY[0] - 46}" width="${X1 - X0}" height="92" rx="14"/>
            <g clip-path="url(#rl-win-${uid})"><text class="rl-mq" x="${X1 - 4}" y="${LY[0] + 21}">W e l c o m e</text></g>
            ${bars}
            ${leds}
            <path class="rl-wave" d="${wv}"/>
            <path class="rl-wave-lit" d="${wv}" clip-path="url(#rl-cp-${uid})"/>
          </g>
          <line class="rl-ph" x1="${X0}" y1="76" x2="${X0}" y2="596" opacity="0"/>
          <circle class="rl-phd" cx="${X0}" cy="68" r="9" opacity="0"/>
          <text class="rl-done" x="${X1}" y="60" text-anchor="end">声音送完 · 灯灭 · 恢复站岗</text>
        </svg>
        <div class="rl-foot">${p_.foot || ''}</div>`);
      const q = s => el.querySelector(s), qa = s => [...el.querySelectorAll(s)];
      const head = q('.rl-head'), foot = q('.rl-foot'), laneEl = qa('.rl-lane');
      const gridEls = qa('.rl-grid'), tickEls = qa('.rl-tick');
      const mq = q('.rl-mq'), barsEl = qa('.rl-bar'), ledEls = qa('.rl-led');
      const ph = q('.rl-ph'), phd = q('.rl-phd'), done = q('.rl-done'), clipR = q('.rl-clipr');
      const T0 = 1.5, PAUSE = 1.5, CYC = T + PAUSE;
      let twCache = 0;
      const mqW = () => { if (!twCache) { try { twCache = mq.getComputedTextLength() || 470; } catch (e) { twCache = 470; } } return twCache; };
      return {
        el, update(l) {
          rise(head, eo(l, 0, .55), 16);
          laneEl.forEach(n => n.style.opacity = eo(l, .3, .6).toFixed(3));
          gridEls.forEach(n => n.style.opacity = eo(l, .5, .5).toFixed(3));
          tickEls.forEach(n => n.style.opacity = eo(l, .55, .5).toFixed(3));
          foot.style.opacity = eo(l, 3.4, .7).toFixed(3);
          const c0 = l - T0;
          if (c0 < 0) {
            ph.style.opacity = '0'; phd.style.opacity = '0'; done.style.opacity = '0';
            clipR.setAttribute('width', '0');
            barsEl.forEach(b => { b.setAttribute('y1', (LY[1] - 3).toFixed(1)); b.setAttribute('y2', (LY[1] + 3).toFixed(1)); });
            ledEls.forEach(d => { d.style.fillOpacity = '.14'; d.setAttribute('r', '11'); });
            mq.setAttribute('x', (X1 - 4).toFixed(1)); mq.style.opacity = '0';
            return;
          }
          const m = c0 % CYC, tt = Math.min(m, T), playing = m <= T;
          const show = eo(c0, 0, .35);
          ph.style.opacity = show.toFixed(3); phd.style.opacity = show.toFixed(3);
          const px = TX(tt);
          ph.setAttribute('x1', px.toFixed(1)); ph.setAttribute('x2', px.toFixed(1));
          phd.setAttribute('cx', px.toFixed(1));
          /* ① 屏幕：走马灯从右往左滚 2.6 秒，滚完正好停在窗口正中间（停顿期保持） */
          mq.style.opacity = show.toFixed(3);
          const mqX0 = X1 - 4, mqC = X0 + ((X1 - X0) - mqW()) / 2;
          mq.setAttribute('x', (mqX0 - (tt / T) * (mqX0 - mqC)).toFixed(1));
          /* ② 喇叭：声波竖线只在播放头走到之后才起伏 */
          barsEl.forEach((b, i) => {
            const ti = (i / (nBar - 1)) * T;
            const live = playing && tt >= ti;
            const amp = live ? 30 * (.28 + .72 * Math.abs(Math.sin(tt * 12.5 + i * .55))) : 0;
            b.setAttribute('y1', (LY[1] - 3 - amp).toFixed(1));
            b.setAttribute('y2', (LY[1] + 3 + amp).toFixed(1));
            b.classList.toggle('on', live);
          });
          /* ③ 彩灯：每 180 毫秒翻一次（亮 / 灭） */
          const onLed = playing && (Math.floor(tt / FLIP) % 2 === 0);
          ledEls.forEach(d => {
            d.style.fillOpacity = onLed ? '1' : '.14';
            d.setAttribute('r', onLed ? '13' : '11');
          });
          clipR.setAttribute('width', Math.max(0, px - X0).toFixed(1));
          done.style.opacity = (!playing ? eo(m - T, 0, .4) : 0).toFixed(3);
        }
      };
    },

    /* 29 网页刷机（第 5 期 · 第 4 课）：4 块固件依次写入 + 进度条 + 烧录完成
       SVG 原生动画：进度条 rect 的 width 属性 + 4 块固件 fill-opacity 依次亮
       + 对勾 pathLength 描边 + 完成圈 r/opacity 循环脉冲
       props: head / html{name[2],meta,bullets[2]} / blocks[4] / log[3] / done / foot */
    flash(p_) {
      const H = Object.assign({
        name: ['AlphaPi_Xiaozhi_', 'Flasher_V2.4.16.html'],
        meta: '≈ 8 MB · 刷机工具 + 固件都在里面',
        bullets: ['Chrome / Edge 双击打开（file://）', '第一次打开要联网加载小工具']
      }, p_.html || {});
      const blocks = (p_.blocks || ['固件块 1', '固件块 2', '固件块 3', '固件块 4']).slice(0, 4);
      const log = (p_.log || []).slice(0, 3);
      const BX = 560, BW = 1000, BY = 100, BH = 76, GAP = 24;
      const bw = (BW - 3 * GAP) / 4;
      const metaParts = String(H.meta).split(' · ');
      const el = mk('div', 'fs', `
        <div class="fs-head">${p_.head || ''}</div>
        <svg class="fs-svg" viewBox="0 0 1600 620">
          <g class="fs-card">
            <rect class="fs-bg" x="30" y="90" width="470" height="440" rx="26"/>
            <rect class="fs-tab" x="60" y="118" width="86" height="36" rx="10"/>
            <text class="fs-tabt" x="103" y="143" text-anchor="middle">HTML</text>
            <text class="fs-file" x="60" y="200">${H.name[0] || ''}</text>
            <text class="fs-file" x="60" y="234">${H.name[1] || ''}</text>
            <text class="fs-big" x="60" y="302">${metaParts[0] || ''}</text>
            <text class="fs-meta" x="60" y="342">${metaParts.slice(1).join(' · ')}</text>
            <text class="fs-bul" x="60" y="406">· ${H.bullets[0] || ''}</text>
            <text class="fs-bul" x="60" y="442">· ${H.bullets[1] || ''}</text>
            <rect class="fs-pill" x="60" y="472" width="310" height="42" rx="21"/>
            <text class="fs-pillt" x="215" y="500" text-anchor="middle">波特率固定 115200</text>
          </g>
          ${blocks.map((b, i) => {
            const bx = (BX + i * (bw + GAP)).toFixed(1);
            return `<g class="fs-blk">
              <rect class="fs-blkb" x="${bx}" y="${BY}" width="${bw.toFixed(1)}" height="${BH}" rx="16"/>
              <rect class="fs-blkf" x="${bx}" y="${BY}" width="${bw.toFixed(1)}" height="${BH}" rx="16"/>
              <text class="fs-blkt" x="${(BX + i * (bw + GAP) + bw / 2).toFixed(1)}" y="${BY + 48}" text-anchor="middle">${b}</text>
            </g>`;
          }).join('')}
          <rect class="fs-bar" x="${BX}" y="220" width="${BW}" height="46" rx="23"/>
          <rect class="fs-barfill" x="${BX}" y="220" width="0" height="46" rx="23"/>
          <text class="fs-stat" x="${BX}" y="206"></text>
          <text class="fs-pct" x="${BX + BW}" y="206" text-anchor="end">0%</text>
          ${log.map((t, i) => `<text class="fs-log" x="${BX}" y="${376 + i * 46}">${t}</text>`).join('')}
          <g class="fs-ok">
            <circle class="fs-okring" cx="1420" cy="440" r="62"/>
            <circle class="fs-okc" cx="1420" cy="440" r="62"/>
            <path class="fs-oktick" d="M1390 440 l20 22 l40 -46" pathLength="1"/>
            <text class="fs-okt" x="1420" y="544" text-anchor="middle">${p_.done || '烧录完成'}</text>
          </g>
        </svg>
        <div class="fs-foot">${p_.foot || ''}</div>`);
      const q = s => el.querySelector(s), qa = s => [...el.querySelectorAll(s)];
      const head = q('.fs-head'), foot = q('.fs-foot'), card = q('.fs-card');
      const blks = qa('.fs-blk'), fills = qa('.fs-blkf');
      const barfill = q('.fs-barfill'), stat = q('.fs-stat'), pct = q('.fs-pct');
      const logs = qa('.fs-log'), ok = q('.fs-ok'), okring = q('.fs-okring'), oktick = q('.fs-oktick'), okt = q('.fs-okt');
      const T0 = .9, CH = 1.2, GAP2 = .28, STEP = CH + GAP2, TOTAL = 4 * STEP;
      return {
        el, update(l) {
          rise(head, eo(l, 0, .55), 16);
          rise(card, eo(l, .25, .6), 16);
          const t = l - T0;
          let p = 0, cur = -1;
          if (t > 0) {
            const k = Math.min(3, Math.floor(t / STEP));
            const c = Math.min(CH, t - k * STEP);
            p = Math.min(1, (k + clamp01(c / CH)) / 4);
            cur = p >= 1 ? -1 : k;
          }
          barfill.setAttribute('width', (BW * p).toFixed(1));
          pct.textContent = Math.round(p * 100) + '%';
          stat.textContent = t <= 0 ? '等待开始…' : (p >= 1 ? '烧录完成' : `正在写第 ${cur + 1} 块 / 4`);
          blks.forEach((g, i) => {
            const bp = clamp01(p * 4 - i);
            g.style.opacity = eo(l, .5 + i * .1, .5).toFixed(3);
            fills[i].style.opacity = (bp * .92).toFixed(3);
            g.classList.toggle('done', bp >= 1);
            g.classList.toggle('cur', i === cur);
          });
          logs.forEach((n, i) => {
            n.style.opacity = i === 2 ? eo(t, TOTAL + .05, .5).toFixed(3) : eo(l, .6 + i * .45, .5).toFixed(3);
          });
          const dT = t - TOTAL;
          const okOn = dT > 0 ? eo(dT, 0, .45) : 0;
          ok.style.opacity = okOn.toFixed(3);
          oktick.style.strokeDashoffset = (1 - clamp01(dT / .5)).toFixed(3);
          okt.style.opacity = eo(dT, .35, .5).toFixed(3);
          if (dT > 0) {
            const ph = frac(dT / 1.8);
            okring.setAttribute('r', (62 + ph * 28).toFixed(1));
            okring.style.opacity = (.55 * (1 - ph)).toFixed(3);
          } else okring.style.opacity = '0';
          foot.style.opacity = eo(l, 3.0, .7).toFixed(3);
        }
      };
    },

    /* 30 配网四跳（第 5 期 · 第 4 课）：板子热点 → 手机 → 浏览器 192.168.4.1 → 家里 Wi-Fi
       SVG 原生动画：三道弧线描边生长 + 数据包圆点沿线跑（getPointAtLength）
       + 到站节点高亮（class 切换）+ 热点雷达圈 r/opacity 循环
       props: head / nodes[{icon,t,s}] / chips[] / foot */
    wifi(p_) {
      const nodes = (p_.nodes || []).slice(0, 4);
      const NX = [190, 600, 1010, 1420], NY = 258;
      const COL = ['#E8604C', '#2E8BF0', '#0E9C79', '#7C5CD6'];
      const ICON = {
        board: `<rect x="-36" y="-46" width="72" height="92" rx="12"/><circle cx="-18" cy="28" r="5"/><circle cx="0" cy="28" r="5"/><circle cx="18" cy="28" r="5"/><circle cx="-14" cy="-22" r="4"/><circle cx="0" cy="-22" r="4"/><circle cx="14" cy="-22" r="4"/><circle cx="-14" cy="-6" r="4"/><circle cx="0" cy="-6" r="4"/><circle cx="14" cy="-6" r="4"/>`,
        phone: `<rect x="-28" y="-48" width="56" height="96" rx="12"/><line x1="-9" y1="36" x2="9" y2="36"/><line x1="-14" y1="-34" x2="14" y2="-34"/>`,
        browser: `<rect x="-46" y="-38" width="92" height="76" rx="10"/><line x1="-46" y1="-16" x2="46" y2="-16"/><circle cx="-34" cy="-27" r="3"/><circle cx="-24" cy="-27" r="3"/><circle cx="-14" cy="-27" r="3"/><path d="M-26 6 H26 M-26 20 H10"/>`,
        wifi: `<path d="M-40 -6 A56 56 0 0 1 40 -6"/><path d="M-26 10 A36 36 0 0 1 26 10"/><circle cx="0" cy="28" r="8"/>`
      };
      const arcs = [0, 1, 2].map(i => {
        const x0 = NX[i] + 92, x1 = NX[i + 1] - 92, mx = (NX[i] + NX[i + 1]) / 2;
        return `M${x0} ${NY} Q ${mx} ${NY - 150} ${x1} ${NY}`;
      });
      const el = mk('div', 'wf', `
        <div class="wf-head">${p_.head || ''}</div>
        <svg class="wf-svg" viewBox="0 0 1600 620">
          ${arcs.map((d, i) => `<path class="wf-arc" d="${d}" pathLength="1" stroke="${COL[i]}"/>`).join('')}
          ${nodes.map((n, i) => {
            const ss = String(n.s || '').split('\n');
            return `<g class="wf-node" style="color:${COL[i]};--c:${COL[i]}">
              ${i === 0 ? `<circle class="wf-rip" cx="${NX[i]}" cy="${NY}" r="90"/><circle class="wf-rip" cx="${NX[i]}" cy="${NY}" r="90"/>` : ''}
              <circle class="wf-ring" cx="${NX[i]}" cy="${NY}" r="88"/>
              <g transform="translate(${NX[i]} ${NY})"><g class="wf-ico" fill="none" stroke="currentColor" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round">${ICON[n.icon] || ICON.board}</g></g>
              <text class="wf-t" x="${NX[i]}" y="${NY + 156}" text-anchor="middle">${n.t || ''}</text>
              <text class="wf-s" x="${NX[i]}" y="${NY + 196}" text-anchor="middle">${ss[0] || ''}</text>
              <text class="wf-s" x="${NX[i]}" y="${NY + 228}" text-anchor="middle">${ss[1] || ''}</text>
            </g>`;
          }).join('')}
          <circle class="wf-dot" cx="0" cy="0" r="12" opacity="0"/>
        </svg>
        <div class="wf-chips">${(p_.chips || []).map(c => `<span class="wf-chip">${c}</span>`).join('')}</div>
        <div class="wf-foot">${p_.foot || ''}</div>`);
      const q = s => el.querySelector(s), qa = s => [...el.querySelectorAll(s)];
      const head = q('.wf-head'), foot = q('.wf-foot');
      const nodesEl = qa('.wf-node'), arcsEl = qa('.wf-arc'), dot = q('.wf-dot');
      const rips = qa('.wf-rip'), chipsEl = qa('.wf-chip');
      const al = arcsEl.map(a => a.getTotalLength());
      const T0 = 1.3, HOP = 1.0, PAUSE = 1.8, CYC = 3 * HOP + PAUSE;
      return {
        el, update(l) {
          rise(head, eo(l, 0, .55), 16);
          nodesEl.forEach((g, i) => rise(g, eo(l, .3 + i * .2, .6), 18));
          rips.forEach((r, k) => {
            const on = eo(l, .8, .5);
            const ph = frac(l / 2.2 + k / 2);
            r.setAttribute('r', (92 + ph * 52).toFixed(1));
            r.style.opacity = (on * .38 * (1 - ph)).toFixed(3);
          });
          const ts = l - T0;
          let hop = -1, u = 0, pause = false;
          if (ts > 0) {
            const m = ts % CYC;
            if (m < 3 * HOP) { hop = Math.floor(m / HOP); u = (m - hop * HOP) / HOP; }
            else { hop = 3; u = 1; pause = true; }
          }
          arcsEl.forEach((a, i) => {
            const pr = ts <= 0 ? 0 : ((pause || hop > i) ? 1 : (hop === i ? u : 0));
            a.style.strokeDashoffset = (1 - pr).toFixed(3);
          });
          nodesEl.forEach((g, i) => {
            const lit = ts > 0 && (pause || i <= hop || (i === hop + 1 && u > .86));
            g.classList.toggle('on', lit);
          });
          if (ts <= 0 || pause) dot.style.opacity = '0';
          else {
            const pt = arcsEl[hop].getPointAtLength(u * al[hop]);
            dot.setAttribute('cx', pt.x.toFixed(1));
            dot.setAttribute('cy', pt.y.toFixed(1));
            dot.style.fill = COL[hop];
            dot.style.opacity = '1';
          }
          chipsEl.forEach((c, i) => {
            const cp = eo(l, 2.0 + i * .4, .6);
            c.style.opacity = cp.toFixed(3);
            c.style.transform = `translateY(${((1 - cp) * 10).toFixed(1)}px)`;
          });
          foot.style.opacity = eo(l, 3.4, .7).toFixed(3);
        }
      };
    },

    /* 31 媒体中心架构（AlphaPi 第 6 期）：左侧 AlphaPi / R1，中间 NAS 服务，右侧三个数据源
       SVG 原生动画：5 条链路描边生长 + 双色数据包沿 getPointAtLength 往返 + 服务端呼吸光环
       + 机架 LED 循环闪烁 + 节点依次上浮
       props: head / foot */
    arch(p_) {
      const LK = [
        { d: 'M330 180 C420 180 470 205 560 240', k: 0 },   // AlphaPi → 服务
        { d: 'M330 450 C420 450 470 410 560 390', k: 0 },   // R1 → 服务
        { d: 'M1040 230 C1110 230 1150 112 1220 112', k: 1 }, // 服务 → 在线音乐
        { d: 'M1040 310 C1110 310 1150 280 1220 280', k: 1 }, // 服务 → 本地音乐
        { d: 'M1040 390 C1110 390 1150 478 1220 478', k: 1 }  // 服务 → 有声书
      ];
      const SRC = [
        { y: 58, h: 112, bar: '#2E8BF0', t: '在线音乐 · 可选', s1: 'lxserver:9527', s2: '容器名访问 · 可整段删除' },
        { y: 202, h: 152, bar: '#2E6B63', t: '本地音乐', s1: '/volume1/music', s2: '102 首 MP3 · 72 歌手 / 98 专辑' },
        { y: 390, h: 164, bar: '#A93226', t: '本地有声书', s1: '/volume1/web/audiobooks', s2: 'metadata.json + 章节 MP3' }
      ];
      const boardIcon = `<g transform="translate(177 132)" fill="none" stroke="#2E6B63" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">
        <rect x="-44" y="-34" width="88" height="68" rx="11"/>
        <circle cx="-20" cy="13" r="5.5" fill="#2E6B63"/>
        <circle cx="0" cy="13" r="5.5" fill="#2E6B63"/>
        <circle cx="20" cy="13" r="5.5" fill="#2E6B63"/>
        <circle cx="-24" cy="-10" r="4" fill="#A93226" stroke="none"/>
        <circle cx="-8" cy="-10" r="4" fill="#A93226" stroke="none"/>
        <circle cx="8" cy="-10" r="4" fill="#A93226" stroke="none"/>
        <circle cx="24" cy="-10" r="4" fill="#A93226" stroke="none"/></g>`;
      const speakerIcon = `<g transform="translate(177 398)" fill="none" stroke="#A93226" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">
        <rect x="-42" y="-30" width="84" height="60" rx="11"/>
        <circle cx="-10" cy="0" r="13"/><circle cx="-10" cy="0" r="3.5" fill="#A93226" stroke="none"/>
        <path d="M20 -12 Q32 0 20 12 M33 -22 Q52 0 33 22"/></g>`;
      const el = mk('div', 'ar', `
        <div class="ar-head">${p_.head || ''}</div>
        <svg class="ar-svg" viewBox="0 0 1600 620">
          <g class="ar-links">
            ${LK.map((k, i) => `
              <path class="ar-path ar-link" d="${k.d}" pathLength="1"/>
              <path class="ar-on ar-link-on" d="${k.d}" pathLength="1"/>
              <circle class="ar-pkt ar-req" data-i="${i}" r="7" cx="0" cy="0" opacity="0"/>
              <circle class="ar-pkt ar-res" data-i="${i}" r="7" cx="0" cy="0" opacity="0"/>`).join('')}
          </g>
          <g class="ar-c ar-c1">
            <rect class="ar-card" x="24" y="64" width="306" height="222" rx="22"/>
            ${boardIcon}
            <text class="ar-ct" x="177" y="222" text-anchor="middle">AlphaPi STEM</text>
            <text class="ar-cs" x="177" y="254" text-anchor="middle">小智 AI · 8bit PCM</text>
          </g>
          <g class="ar-c ar-c2">
            <rect class="ar-card" x="24" y="330" width="306" height="222" rx="22"/>
            ${speakerIcon}
            <text class="ar-ct" x="177" y="488" text-anchor="middle">R1 音箱</text>
            <text class="ar-cs" x="177" y="520" text-anchor="middle">小智客户端 · 直出 MP3</text>
          </g>
          <text class="ar-lb" x="445" y="156" text-anchor="middle">/ap/play</text>
          <text class="ar-lb" x="445" y="352" text-anchor="middle">:8100</text>
          <text class="ar-tag ar-tt1" x="445" y="136" text-anchor="middle">请求</text>
          <text class="ar-tag ar-tt2" x="445" y="332" text-anchor="middle">请求</text>
          <g class="ar-srv">
            <rect class="ar-halo" x="542" y="110" width="516" height="400" rx="34"/>
            <rect class="ar-halo ar-halo2" x="542" y="110" width="516" height="400" rx="34"/>
            <rect class="ar-srv-bg" x="560" y="128" width="480" height="364" rx="26"/>
            <text class="ar-srv-tag" x="800" y="104" text-anchor="middle">NAS · 192.168.50.60</text>
            <text class="ar-srv-t" x="800" y="184" text-anchor="middle">MyXiaoZhi_MediaServer</text>
            <text class="ar-srv-s" x="800" y="218" text-anchor="middle">Docker 容器 · 端口 8100</text>
            <circle class="ar-live" cx="1004" cy="158" r="6"/>
            ${[0, 1, 2].map(r => `
              <g class="ar-rack">
                <rect x="604" y="${240 + r * 36}" width="392" height="26" rx="8"/>
                ${[0, 1, 2].map(k => `<circle class="ar-led" cx="${628 + k * 24}" cy="${253 + r * 36}" r="4.5" fill="${['#4FD1B0', '#FFC53D', '#8FC7FF'][k]}"/>`).join('')}
                <line x1="706" y1="${253 + r * 36}" x2="974" y2="${253 + r * 36}"/>
              </g>`).join('')}
            <line class="ar-div" x1="604" y1="358" x2="996" y2="358"/>
            <rect class="ar-pill" x="604" y="378" width="392" height="42" rx="21"/>
            <text class="ar-pillt" x="800" y="405" text-anchor="middle">ffmpeg 实时转码 → 8bit PCM</text>
            <text class="ar-srv-f" x="800" y="456" text-anchor="middle">板子请求 /ap/play · 服务端按需转码</text>
          </g>
          <g class="ar-srcs">
            ${SRC.map((s, i) => `
              <g class="ar-src" data-i="${i}">
                <rect class="ar-src-bg" x="1220" y="${s.y}" width="356" height="${s.h}" rx="20"/>
                <rect x="1220" y="${s.y + 18}" width="7" height="${s.h - 36}" rx="3.5" fill="${s.bar}"/>
                <text class="ar-sc-t" x="1250" y="${s.y + 42}">${s.t}</text>
                <text class="ar-sc-p" x="1250" y="${s.y + (i === 0 ? 76 : 82)}">${s.s1}</text>
                <text class="ar-sc-s" x="1250" y="${s.y + (i === 0 ? 100 : s.h - 24)}">${s.s2}</text>
              </g>`).join('')}
          </g>
        </svg>
        <div class="ar-foot">${p_.foot || ''}</div>`);
      const q = s => el.querySelector(s), qa = s => [...el.querySelectorAll(s)];
      const head = q('.ar-head'), foot = q('.ar-foot');
      const cs = qa('.ar-c'), sources = qa('.ar-src'), srv = q('.ar-srv');
      const bas = qa('.ar-link-on'), baseP = qa('.ar-path');
      const reqDots = qa('.ar-req'), resDots = qa('.ar-res');
      const leds = qa('.ar-led'), halos = qa('.ar-halo'), live = q('.ar-live');
      const tags = [q('.ar-tt1'), q('.ar-tt2')];
      const plen = baseP.map(b => { try { return b.getTotalLength(); } catch (e) { return 0; } });
      const T0 = .55, T1 = 1.35, LOOP = 2.2;
      return {
        el, update(l) {
          rise(head, eo(l, 0, .55), 16);
          cs.forEach((g, i) => {
            const pr = eo(l, .2 + i * .14, .6);
            g.style.opacity = pr.toFixed(3);
            g.setAttribute('transform', `translate(0 ${((1 - pr) * 16).toFixed(1)})`);
          });
          /* 中间服务端：先浮起，再轻微呼吸缩放 */
          const sp = eo(l, .45, .65);
          const breathe = 1 + .012 * Math.sin(l * 1.9) * eo(l, 1.1, .6);
          srv.style.opacity = sp.toFixed(3);
          srv.setAttribute('transform', `translate(800 310) scale(${breathe.toFixed(4)}) translate(-800 -310)`);
          sources.forEach((g, i) => {
            const pr = eo(l, .95 + i * .16, .6);
            g.style.opacity = pr.toFixed(3);
            g.setAttribute('transform', `translate(${((1 - pr) * 20).toFixed(1)} 0)`);
          });
          /* 链路描边生长 */
          bas.forEach((p, i) => {
            const pr = ei(l, .72 + i * .11, .62);
            p.style.strokeDashoffset = (1 - pr).toFixed(3);
            baseP[i].style.opacity = eo(l, .6 + i * .1, .5).toFixed(3);
          });
          /* 数据包：橙=请求，青=音频返回，沿路径往返循环 */
          for (let i = 0; i < LK.length; i++) {
            const on = l - T1 - i * .12;
            if (on <= 0 || !plen[i]) {
              reqDots[i].style.opacity = '0'; resDots[i].style.opacity = '0';
              continue;
            }
            const u = frac(on / LOOP);
            const pt1 = baseP[i].getPointAtLength(u * plen[i]);
            const pt2 = baseP[i].getPointAtLength((1 - frac(u + .5)) * plen[i]);
            reqDots[i].setAttribute('cx', pt1.x.toFixed(1));
            reqDots[i].setAttribute('cy', pt1.y.toFixed(1));
            resDots[i].setAttribute('cx', pt2.x.toFixed(1));
            resDots[i].setAttribute('cy', pt2.y.toFixed(1));
            reqDots[i].style.opacity = (Math.pow(Math.sin(Math.PI * u), .55) * .95).toFixed(3);
            resDots[i].style.opacity = (Math.pow(Math.sin(Math.PI * frac(u + .5)), .55) * .95).toFixed(3);
          }
          /* 服务端呼吸光环 */
          halos.forEach((h, k) => {
            const on = eo(l, 1.0, .5);
            const ph = frac(l / 2.2 + k * .5);
            h.style.opacity = (on * .42 * (1 - ph)).toFixed(3);
            h.setAttribute('transform', `translate(800 310) scale(${(1 + ph * .06).toFixed(3)}) translate(-800 -310)`);
          });
          /* 机架 LED 轮流闪 */
          leds.forEach((d, i) => {
            const on = (Math.floor(l * 4.2 + i * .63) % 3) !== 0;
            d.style.opacity = (eo(l, .9 + i * .03, .4) * (on ? 1 : .22)).toFixed(3);
            d.setAttribute('r', on ? '5' : '3.6');
          });
          live.setAttribute('r', (5 + 1.8 * Math.sin(l * 4.6)).toFixed(2));
          live.style.opacity = eo(l, .9, .4).toFixed(3);
          tags.forEach((t, i) => { t.style.opacity = (eo(l, 1.05 + i * .15, .5) * .8).toFixed(3); });
          foot.style.opacity = eo(l, 2.3, .7).toFixed(3);
        }
      };
    },

    /* 32 实时转码（AlphaPi 第 6 期）：44.1k 原始波形 → ffmpeg → 8bit 量化阶梯波形
       SVG 原生动画：左侧波形竖条高度随播放头扫亮 + 中间转码环持续旋转 + 三行规格逐项点亮
       + 右侧量化竖条按 1/7 台阶跳动 + 面板间数据方块循环流动
       props: head / foot */
    transcode(p_) {
      const NB = 44, NX0 = 56, NSTEP = 8.9;
      const lbars = Array.from({ length: NB }, (_, i) =>
        `<rect class="tc-lbar" x="${(NX0 + i * NSTEP).toFixed(1)}" y="312" width="5.6" height="10" rx="2.8"/>`).join('');
      const NQ = 36, QX0 = 1128, QSTEP = 11.8;
      const qbars = Array.from({ length: NQ }, (_, i) =>
        `<rect class="tc-qbar" x="${(QX0 + i * QSTEP).toFixed(1)}" y="312" width="7" height="10" rx="2.2"/>`).join('');
      const qgrid = Array.from({ length: 8 }, (_, k) =>
        `<line class="tc-qgrid" x1="1120" y1="${(264 + k * 13.714).toFixed(1)}" x2="1552" y2="${(264 + k * 13.714).toFixed(1)}"/>`).join('');
      const specs = [
        { l: '采样率', o: '44100', n: '24000', u: 'Hz' },
        { l: '位深', o: '16bit', n: '8bit', u: '' },
        { l: '声道', o: '2', n: '1', u: '单声道' }
      ];
      const el = mk('div', 'tc', `
        <div class="tc-head">${p_.head || ''}</div>
        <svg class="tc-svg" viewBox="0 0 1600 604">
          <g class="tc-panel tc-p1">
            <rect class="tc-bg" x="24" y="64" width="476" height="456" rx="24"/>
            <text class="tc-pt" x="56" y="114">原始音频 · MP3 / M4A</text>
            <text class="tc-ps" x="56" y="148">44.1 kHz · 立体声 · 16-bit</text>
            <line class="tc-div" x1="56" y1="170" x2="468" y2="170"/>
            <line class="tc-mid" x1="56" y1="312" x2="468" y2="312"/>
            ${lbars}
            <line class="tc-play" x1="56" y1="196" x2="56" y2="428" opacity="0"/>
            <circle class="tc-playd" cx="56" cy="188" r="6" opacity="0"/>
            <rect class="tc-chip" x="56" y="452" width="412" height="40" rx="20"/>
            <text class="tc-chipt" x="262" y="479" text-anchor="middle">sample.mp3 · 44.1kHz / 16bit / stereo</text>
          </g>
          <path class="tc-flow" d="M508 292 H554" pathLength="1"/>
          <path class="tc-flow tc-flow2" d="M1040 292 H1092" pathLength="1"/>
          <circle class="tc-pk" cx="0" cy="292" r="6" fill="#E8604C"/>
          <circle class="tc-pk tc-pk2" cx="0" cy="292" r="6" fill="#2E6B63"/>
          <g class="tc-panel tc-p2">
            <rect class="tc-dark" x="560" y="64" width="480" height="456" rx="24"/>
            <text class="tc-dt" x="800" y="114" text-anchor="middle">MyXiaoZhi_MediaServer</text>
            <text class="tc-ds" x="800" y="146" text-anchor="middle">NAS 服务端 · ffmpeg 实时转码</text>
            <circle class="tc-ringb" cx="800" cy="212" r="36"/>
            <circle class="tc-ring tc-ring-a" cx="800" cy="212" r="36"/>
            <circle class="tc-ring tc-ring-b" cx="800" cy="212" r="36"/>
            <text class="tc-ff" x="800" y="219" text-anchor="middle">ffmpeg</text>
            ${specs.map((s, i) => `
              <g class="tc-spec" data-i="${i}">
                <rect class="tc-specbg" x="584" y="${268 + i * 52}" width="432" height="42" rx="10"/>
                <text class="tc-sl" x="602" y="${296 + i * 52}">${s.l}</text>
                <text class="tc-so" x="722" y="${296 + i * 52}">${s.o}</text>
                <text class="tc-sa" x="812" y="${296 + i * 52}">→</text>
                <text class="tc-sn" x="852" y="${296 + i * 52}">${s.n}</text>
                <text class="tc-su" x="940" y="${296 + i * 52}">${s.u}</text>
              </g>`).join('')}
            <text class="tc-p2f" x="800" y="470" text-anchor="middle">8bit · 24000Hz · 单声道 → /ap/play</text>
          </g>
          <g class="tc-panel tc-p3">
            <rect class="tc-bg tc-bg3" x="1096" y="64" width="480" height="456" rx="24"/>
            <text class="tc-pt" x="1128" y="114">AlphaPi 拿到的 PCM</text>
            <text class="tc-ps" x="1128" y="148">8-bit · 24000 Hz · 单声道</text>
            <line class="tc-div" x1="1128" y1="170" x2="1544" y2="170"/>
            ${qgrid}
            ${qbars}
            <text class="tc-qnote" x="1128" y="432">量化到 8 个台阶：看着粗，板子却正合适</text>
            <rect class="tc-pill" x="1128" y="448" width="416" height="42" rx="21"/>
            <text class="tc-pillt" x="1336" y="476" text-anchor="middle">24 kHz · 8-bit · 单声道 PCM</text>
          </g>
        </svg>
        <div class="tc-foot">${p_.foot || ''}</div>`);
      const q = s => el.querySelector(s), qa = s => [...el.querySelectorAll(s)];
      const head = q('.tc-head'), foot = q('.tc-foot');
      const panels = qa('.tc-panel'), lb = qa('.tc-lbar'), qb = qa('.tc-qbar');
      const play = q('.tc-play'), playd = q('.tc-playd');
      const ringA = q('.tc-ring-a'), ringB = q('.tc-ring-b');
      const specsEl = qa('.tc-spec'), flows = qa('.tc-flow'), pk = q('.tc-pk'), pk2 = q('.tc-pk2');
      return {
        el, update(l) {
          rise(head, eo(l, 0, .55), 16);
          panels.forEach((g, i) => {
            const pr = eo(l, .22 + i * .16, .6);
            g.style.opacity = pr.toFixed(3);
            g.setAttribute('transform', `translate(0 ${((1 - pr) * 18).toFixed(1)})`);
          });
          /* 左侧原始波形：播放头往返扫亮，波形竖条平滑起伏 */
          const T0 = 1.0, SW = 2.8;
          const ts = l - T0;
          const ph = ts <= 0 ? 0 : frac(ts / SW);
          const px = NX0 + ph * (NB - 1) * NSTEP;
          if (ts > 0) {
            play.setAttribute('x1', px.toFixed(1)); play.setAttribute('x2', px.toFixed(1));
            playd.setAttribute('cx', px.toFixed(1));
            play.style.opacity = '.7'; playd.style.opacity = '1';
          } else { play.style.opacity = '0'; playd.style.opacity = '0'; }
          lb.forEach((b, i) => {
            const amp = Math.min(1, .22 + .5 * Math.abs(Math.sin(i * .42 + .3)) + .28 * Math.abs(Math.sin(i * .93 + 1.7)));
            const breathe = .9 + .1 * Math.sin(l * 3.4 + i * .45);
            const h = 12 + 88 * amp * breathe;
            b.setAttribute('y', (312 - h / 2).toFixed(1));
            b.setAttribute('height', h.toFixed(1));
            b.classList.toggle('on', ts > 0 && b.getAttribute('x') * 1 <= px);
          });
          /* 中间转码环持续旋转 */
          const spin = l * 150;
          ringA.setAttribute('transform', `rotate(${(spin % 360).toFixed(1)} 800 212)`);
          ringB.setAttribute('transform', `rotate(${(-(spin * 1.35) % 360).toFixed(1)} 800 212)`);
          ringA.style.opacity = eo(l, .55, .5).toFixed(3);
          ringB.style.opacity = eo(l, .7, .5).toFixed(3);
          /* 三行规格逐个点亮 */
          specsEl.forEach((g, i) => {
            const pr = eo(l, .95 + i * .28, .55);
            g.style.opacity = pr.toFixed(3);
            g.classList.toggle('on', l >= 1.1 + i * .28);
          });
          /* 中间短链路 + 数据方块 */
          flows.forEach((f, i) => {
            f.style.strokeDashoffset = (1 - ei(l, .85 + i * .15, .5)).toFixed(3);
            f.style.opacity = eo(l, .75, .4).toFixed(3);
          });
          if (ts > 0) {
            const f1 = frac(ts / 1.35), f2 = frac(ts / 1.35 + .5);
            pk.setAttribute('cx', (512 + 40 * f1).toFixed(1));
            pk.style.opacity = (.35 + .65 * Math.sin(Math.PI * f1)).toFixed(3);
            pk2.setAttribute('cx', (1044 + 44 * f2).toFixed(1));
            pk2.style.opacity = (.35 + .65 * Math.sin(Math.PI * f2)).toFixed(3);
          } else { pk.style.opacity = '0'; pk2.style.opacity = '0'; }
          /* 右侧 8bit 量化阶梯波：幅度只落在 8 个台阶上 */
          qb.forEach((b, i) => {
            const raw = .5 + .5 * Math.sin(i * .53 + l * 3.1) * Math.cos(i * .17 - l * 1.4);
            const lv = Math.round(clamp01(Math.abs(raw)) * 7) / 7;
            const h = 8 + 88 * lv;
            b.setAttribute('y', (312 - h / 2).toFixed(1));
            b.setAttribute('height', h.toFixed(1));
            b.style.opacity = (eo(l, .8 + i * .015, .4) * (.5 + .5 * (.35 + .65 * lv))).toFixed(3);
          });
          foot.style.opacity = eo(l, 2.5, .7).toFixed(3);
        }
      };
    },

    /* 33 有声书生产线（AlphaPi 第 6 期）：六站流水线 找书→分析→转写稿→配音→章节 MP3→发布
       SVG 原生动画：轨道描边推进 + 数据包逐站传递 + 当前站高亮放大 + 完成站打勾
       + 书页轻摆 / 声波起伏 / 唱片旋转 / 上传箭头上下浮动
       props: head / foot */
    bookforge(p_) {
      const ST = [
        { t: '找书', s1: 'NAS / Kavita', s2: 'epub · pdf 扫描入库', c: '#2E6B63', status: '找书：从 NAS / Kavita 扫描书目' },
        { t: '分析', s1: 'Ollama', s2: 'qwen2.5:7b · 抽人物情节', c: '#7C5CD6', status: '分析：本地 LLM 抽人物、情节、分段' },
        { t: '转写稿', s1: 'role · voice', s2: 'speed · text', c: '#2E8BF0', status: '转写稿：每行 role / voice / speed / text' },
        { t: '配音', s1: 'TTS Gateway', s2: '30 个音色 · 逐行试听', c: '#D9772B', status: '配音：TTS 逐行生成，整章复用旧片段' },
        { t: '章节 MP3', s1: '24kHz · 单声道', s2: '64k MP3', c: '#A93226', status: '章节 MP3：24kHz 单声道 64k 合并完成' },
        { t: '发布 NAS', s1: '/volume1/web/', s2: 'audiobooks/<书名>/', c: '#1D8A6B', status: '发布：写入 /volume1/web/audiobooks/<书名>/' }
      ];
      const W = 238, GAP = 18, X0 = 41, CY = 108, CH = 300;
      const cx = i => X0 + i * (W + GAP) + W / 2;
      const ICO = {
        book: `<path d="M-30 -22 Q-15 -30 0 -22 Q15 -30 30 -22 V24 Q15 16 0 24 Q-15 16 -30 24 Z"/><line x1="0" y1="-22" x2="0" y2="24"/><line x1="-20" y1="-8" x2="-8" y2="-10"/><line x1="-20" y1="2" x2="-8" y2="0"/><line x1="8" y1="-10" x2="20" y2="-8"/><line x1="8" y1="0" x2="20" y2="2"/>`,
        spark: `<path d="M0 -30 L8 -8 L30 0 L8 8 L0 30 L-8 8 L-30 0 L-8 -8 Z"/>`,
        lines: `<rect x="-30" y="-27" width="60" height="54" rx="9"/><line x1="-18" y1="-12" x2="18" y2="-12"/><line x1="-18" y1="0" x2="18" y2="0"/><line x1="-18" y1="12" x2="6" y2="12"/>`,
        wave: `<line x1="-27" y1="0" x2="-27" y2="0"/><line x1="-18" y1="0" x2="-18" y2="0"/><line x1="-9" y1="0" x2="-9" y2="0"/><line x1="0" y1="0" x2="0" y2="0"/><line x1="9" y1="0" x2="9" y2="0"/><line x1="18" y1="0" x2="18" y2="0"/><line x1="27" y1="0" x2="27" y2="0"/>`,
        disc: `<circle r="29"/><circle r="8"/><path d="M-16 -24 A29 29 0 0 1 22 -19"/>`,
        upload: `<path d="M-30 -24 H-12 L-4 -16 H30 V26 H-30 Z"/><path d="M0 16 V-8 M-10 -2 L0 -12 L10 -2"/>`
      };
      const el = mk('div', 'bf', `
        <div class="bf-head">${p_.head || ''}</div>
        <svg class="bf-svg" viewBox="0 0 1600 600">
          <text class="bf-sub" x="800" y="48" text-anchor="middle">Mac Mini · Audio MediaServer :8765 → NAS Web 目录</text>
          <line class="bf-track" x1="70" y1="436" x2="1530" y2="436"/>
          <path class="bf-rail" d="M70 436 H1530" pathLength="1"/>
          ${ST.map((s, i) => `
            <g class="bf-card" data-i="${i}">
              <rect class="bf-bg" x="${X0 + i * (W + GAP)}" y="${CY}" width="${W}" height="${CH}" rx="20"/>
              <text class="bf-no" x="${cx(i) + 96}" y="${CY + 34}" text-anchor="end">0${i + 1}</text>
              <g class="bf-check" data-i="${i}">
                <circle cx="${cx(i) - 96}" cy="${CY + 28}" r="12"/>
                <path d="M${cx(i) - 102} ${CY + 28} l4.5 5.5 l8 -10" pathLength="1"/>
              </g>
              <g class="bf-ico" data-i="${i}" transform="translate(${cx(i)} 190)" fill="none" stroke="${s.c}" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round">${ICO[Object.keys(ICO)[i]]}</g>
              <text class="bf-t" x="${cx(i)}" y="${CY + 168}" text-anchor="middle">${s.t}</text>
              <text class="bf-s1" x="${cx(i)}" y="${CY + 204}" text-anchor="middle">${s.s1}</text>
              <text class="bf-s2" x="${cx(i)}" y="${CY + 232}" text-anchor="middle">${s.s2}</text>
            </g>`).join('')}
          <circle class="bf-pk" cx="70" cy="436" r="8" opacity="0"/>
          <text class="bf-status" x="800" y="472" text-anchor="middle"></text>
          <text class="bf-hint" x="800" y="506" text-anchor="middle">每站都有输入、输出和参数；当前站高亮，完成站打勾</text>
        </svg>
        <div class="bf-foot">${p_.foot || ''}</div>`);
      const q = s => el.querySelector(s), qa = s => [...el.querySelectorAll(s)];
      const head = q('.bf-head'), foot = q('.bf-foot'), sub = q('.bf-sub');
      const cards = qa('.bf-card'), checks = qa('.bf-check'), ticks = qa('.bf-check path');
      const icos = qa('.bf-ico'), rail = q('.bf-rail'), pk = q('.bf-pk');
      const status = q('.bf-status'), hint = q('.bf-hint');
      const waveLines = icos[3] ? [...icos[3].querySelectorAll('line')] : [];
      const T0 = .7, STEP = .56, N = ST.length;
      return {
        el, update(l) {
          rise(head, eo(l, 0, .55), 16);
          sub.style.opacity = eo(l, .15, .5).toFixed(3);
          const raw = (l - T0) / STEP;
          const fin = raw >= N;
          const cur = raw < 0 ? -1 : (fin ? -1 : Math.floor(raw));
          const prog = clamp01(raw / N);
          rail.style.strokeDashoffset = (1 - prog).toFixed(3);
          cards.forEach((g, i) => {
            const app = eo(l, .25 + i * .08, .55);
            const done = raw >= i + 1;
            const active = i === cur;
            const s = active ? 1.04 : 1;
            g.style.opacity = app.toFixed(3);
            g.setAttribute('transform', `translate(${cx(i)} 258) scale(${s.toFixed(3)}) translate(${-cx(i)} -258)`);
            g.classList.toggle('on', active);
            g.classList.toggle('done', done);
          });
          checks.forEach((c, i) => {
            const dp = raw >= i + 1 ? eo(l, T0 + (i + 1) * STEP, .28) : 0;
            c.style.opacity = dp.toFixed(3);
            ticks[i].style.strokeDashoffset = (1 - clamp01(dp * 1.2)).toFixed(3);
          });
          /* 图标小动作：书页轻摆 / 声波竖条起伏 / 唱片旋转 / 上传箭头上下浮动 */
          if (icos[0]) {
            const a = (raw >= 0 ? Math.sin(l * 7.5) * 5 : 0);
            icos[0].setAttribute('transform', `translate(${cx(0)} 190) rotate(${a.toFixed(2)})`);
          }
          if (icos[3]) {
            waveLines.forEach((ln, k) => {
              const live = raw >= 2;
              const amp = live ? 10 + 12 * Math.abs(Math.sin(l * 9 + k * .9)) : 5;
              ln.setAttribute('y1', (-amp).toFixed(1));
              ln.setAttribute('y2', amp.toFixed(1));
            });
          }
          if (icos[4]) {
            const ang = (raw >= 3 ? (l - (T0 + 3 * STEP)) * 190 : 0) % 360;
            icos[4].setAttribute('transform', `translate(${cx(4)} 190) rotate(${ang.toFixed(1)})`);
          }
          if (icos[5]) {
            const dy = (raw >= 4 ? Math.sin(l * 5.2) * 4 : 0);
            icos[5].setAttribute('transform', `translate(${cx(5)} ${(190 + dy).toFixed(1)})`);
          }
          if (raw < 0) {
            pk.style.opacity = '0';
            status.textContent = '等待开始…';
          } else {
            const px = 70 + (1530 - 70) * prog;
            pk.setAttribute('cx', px.toFixed(1));
            pk.style.opacity = fin ? (.45 * Math.max(0, 1 - (l - (T0 + N * STEP)) * .5)).toFixed(3) : '1';
            pk.style.fill = fin ? '#1D8A6B' : ST[Math.max(0, Math.min(N - 1, cur))].c;
            status.textContent = fin ? '流水线完成：板子打开列表，就能看到这本书' : ST[Math.max(0, cur)].status;
          }
          status.style.opacity = eo(l, .35, .5).toFixed(3);
          hint.style.opacity = (eo(l, 4.1, .6) * .8).toFixed(3);
          foot.style.opacity = eo(l, 4.2, .7).toFixed(3);
        }
      };
    },

/* ============================================================
       34 科举等级阶梯（S07 第 1 期）：童试→生员→乡试→举人→会试→贡士→殿试→进士
       props: head / foot / focus = lower | upper | kejia
       SVG 原生动画：阶梯逐级升起 + 科甲双阶描红呼吸 + 公式卡翻入 +
       生员侧梯沿底边描边生长；全部由 local 纯函数驱动
       ============================================================ */
    /* ============================================================
       33b/40 生员：科举的最低一层（S07 第 1 期）
       左侧四层小阶梯（生员高亮为底），右侧定义卡 + 廪膳/增广/附学生三类
       SVG 原生动画：阶梯自下而上落位 + 上升路径描边/光点 + 分支描边 + 卡片轮转高亮
       props: head / foot
       ============================================================ */
    /* 40a shengyuan_base：生员是科举基础（单独一屏） */
    shengyuan_base(p_) {
      const UP = [
        { x: 150, y: 92, w: 130, h: 46, label: '进士' },
        { x: 120, y: 150, w: 190, h: 46, label: '贡士' },
        { x: 90, y: 208, w: 250, h: 46, label: '举人' }
      ];
      const PTS = [
        { seal: '底', name: '最低一层', l1: '科举四层里的第一级', l2: '不是官，是功名身份' },
        { seal: '考', name: '往上考的起点', l1: '有生员资格才能应乡试', l2: '中举，才升到下一层' },
        { seal: '贡', name: '五贡从这里选', l1: '岁、恩、拔、副、优都从生员里挑', l2: '例贡也主要出自生员' }
      ];
      const STUBS = [
        'M608 254 V322', 'M989 254 V322', 'M1370 254 V322'
      ];
      const el = mk('div', 'kj-wrap', `
        <div class="kj-head">${p_.head || ''}</div>
        <svg class="kj-svg" viewBox="0 0 1600 604">
          <path class="sy-spine" d="M215 278 V96"/>
          <path class="sy-spine-on" d="M215 278 V96" pathLength="1"/>
          <polygon class="sy-arrow" points="215,78 208,92 222,92"/>
          <circle class="sy-spark" cx="215" cy="278" r="5.4"/>
          <text class="sy-lad-k" x="215" y="62" text-anchor="middle">科举四层 · 生员是最低一层</text>
          ${UP.map((s, i) => `
            <g class="sy-lad-u" data-i="${i}">
              <rect class="sy-lad-bg" x="${s.x}" y="${s.y}" width="${s.w}" height="${s.h}" rx="12"/>
              <text class="sy-lad-t" x="215" y="${s.y + 30}" text-anchor="middle">${s.label}</text>
            </g>`).join('')}
          <g class="sy-lad-base">
            <rect class="sy-lad-bg" x="52" y="278" width="326" height="142" rx="18"/>
            <rect class="sy-lad-on" x="54" y="280" width="322" height="138" rx="16"/>
            <text class="sy-lad-tag" x="356" y="304" text-anchor="end">最低一层</text>
            <text class="sy-lad-base-t" x="82" y="352">生员</text>
            <text class="sy-lad-base-s" x="184" y="348">秀才</text>
            <text class="sy-lad-base-m" x="82" y="382">童试录取 · 入府、州、县学</text>
            <text class="sy-lad-base-m" x="82" y="408">不是官，却是功名起点</text>
          </g>
          <g class="sy-def-g">
            <rect class="sy-def" x="430" y="48" width="1120" height="136" rx="18"/>
            <text class="sy-def-k" x="464" y="88">科举最低一层功名</text>
            <text class="sy-def-t" x="464" y="144">生员 = 秀才</text>
            <line class="xl-rule" x1="742" y1="74" x2="742" y2="158"/>
            <text class="sy-def-s" x="772" y="100">童试三级：县试 → 府试 → 院试</text>
            <text class="sy-def-s" x="772" y="138">录取后入府、州、县学读书</text>
            <rect class="sy-def-tag" x="1396" y="70" width="122" height="38" rx="19"/>
            <text class="sy-def-tagt" x="1457" y="95" text-anchor="middle">最低一层</text>
          </g>
          <path class="sy-branch-base" d="M608 254 H1370"/>
          ${STUBS.map(d => `<path class="sy-branch-base" d="${d}"/>`).join('')}
          ${STUBS.map(d => `<path class="sy-branch" d="${d}" pathLength="1"/>`).join('')}
          ${PTS.map((s, i) => {
            const x = 430 + i * 381, y = 322, w = 357, h = 204;
            return `
            <g class="sy-card" data-i="${i}">
              <rect class="sy-card-bg" x="${x}" y="${y}" width="${w}" height="${h}" rx="16"/>
              <rect class="sy-card-hi" x="${x + 2}" y="${y + 2}" width="${w - 4}" height="${h - 4}" rx="14"/>
              <circle class="sy-seal" cx="${x + 48}" cy="${y + 48}" r="25"/>
              <text class="sy-seal-t" x="${x + 48}" y="${y + 57}" text-anchor="middle">${s.seal}</text>
              <text class="sy-pt-t" x="${x + 86}" y="${y + 58}">${s.name}</text>
              <line class="xl-rule" x1="${x + 26}" y1="${y + 88}" x2="${x + w - 26}" y2="${y + 88}"/>
              <text class="sy-pt-l1" x="${x + 26}" y="${y + 124}">${s.l1}</text>
              <text class="sy-pt-l2" x="${x + 26}" y="${y + 160}">${s.l2}</text>
            </g>`;
          }).join('')}
        </svg>
        <div class="kj-foot">${p_.foot || ''}</div>`);
      const q = s => el.querySelector(s), qa = s => [...el.querySelectorAll(s)];
      const head = q('.kj-head'), foot = q('.kj-foot');
      const ups = qa('.sy-lad-u');
      const baseLad = q('.sy-lad-base'), baseHi = q('.sy-lad-on');
      const spineOn = q('.sy-spine-on'), arrow = q('.sy-arrow'), spark = q('.sy-spark');
      const spineLen = spineOn.getTotalLength();
      const defG = q('.sy-def-g');
      const branches = qa('.sy-branch');
      const cards = qa('.sy-card'), his = qa('.sy-card-hi');
      return {
        el, update(l) {
          rise(head, eo(l, 0, .55), 16);
          const sp = ei(l, .45, .95);
          spineOn.style.strokeDashoffset = (1 - sp).toFixed(3);
          arrow.style.opacity = eo(l, 1.3, .3).toFixed(3);
          const sf = ((l - .45) / 2.4) % 1;
          const sOn = l >= .45;
          spark.style.opacity = sOn ? (.55 + .45 * Math.sin(l * 5.2)).toFixed(3) : '0';
          if (sOn) {
            const pt = spineOn.getPointAtLength(spineLen * Math.max(0, Math.min(1, sf)));
            spark.setAttribute('cx', pt.x.toFixed(1));
            spark.setAttribute('cy', pt.y.toFixed(1));
          }
          ups.forEach((g, i) => {
            const pr = eo(l, .25 + (2 - i) * .16, .5);
            g.style.opacity = (pr * .66).toFixed(3);
            g.setAttribute('transform', `translate(0 ${((1 - pr) * 18).toFixed(1)})`);
          });
          const bp = eo(l, .1, .55);
          baseLad.style.opacity = bp.toFixed(3);
          baseLad.setAttribute('transform', `translate(0 ${((1 - bp) * 22).toFixed(1)})`);
          const hp = eo(l, .85, .6);
          baseHi.style.opacity = (hp * (.58 + .42 * Math.sin(l * 3.2))).toFixed(3);
          const dp = eo(l, .4, .6);
          defG.style.opacity = dp.toFixed(3);
          defG.setAttribute('transform', `translate(0 ${((1 - dp) * 16).toFixed(1)})`);
          branches.forEach((p, i) => {
            const pr = ei(l, .95 + i * .14, .45);
            p.style.strokeDashoffset = (1 - pr).toFixed(3);
            p.style.opacity = (.15 + .85 * pr).toFixed(3);
          });
          const rawAct = l >= 3.2 ? Math.floor((l - 3.2) / 1.25) % 3 : -1;
          cards.forEach((g, i) => {
            const cx = 430 + i * 381 + 178.5, cy = 322 + 102;
            const pr = eo(l, 1.25 + i * .28, .55);
            const act = i === rawAct;
            g.style.opacity = pr.toFixed(3);
            const sc = .90 + .10 * pr + (act ? .028 + .008 * Math.sin(l * 4.0) : 0);
            g.setAttribute('transform', `translate(${cx} ${cy}) scale(${sc.toFixed(4)}) translate(${-cx} ${-cy})`);
            his[i].style.opacity = act ? (.72 + .28 * Math.sin(l * 4.0)).toFixed(3) : '0';
          });
          foot.style.opacity = eo(l, 2.7, .8).toFixed(3);
        }
      };
    },

    /* 40b shengyuan：生员三等（附学生初入学→增广生→廪膳生） */
    shengyuan(p_) {
      const TYPES = [
        { seal: '附', name: '附学生', chip: '初入学', l1: '初入学者，附于廪、增之后', l2: '人数最多，是最常见的生员' },
        { seal: '增', name: '增广生', chip: '增额', l1: '在廪膳生定额之外增广', l2: '同样有定额，按岁科两试等第补入' },
        { seal: '廪', name: '廪膳生', chip: '食廪', l1: '食廪米，享廪饩', l2: '廪、增均有定额，岁科两试优等者补入' }
      ];
      const BR = [
        'M800 194 V246 H307 V330',
        'M800 246 V330',
        'M800 246 H1329 V330'
      ];
      const el = mk('div', 'kj-wrap', `
        <div class="kj-head">${p_.head || ''}</div>
        <svg class="kj-svg" viewBox="0 0 1600 604">
          <g class="sy-def-g">
            <rect class="sy-def" x="150" y="48" width="1300" height="136" rx="18"/>
            <text class="sy-def-k" x="184" y="88">生员三等 · 按入学先后与岁科等第递补</text>
            <text class="sy-def-t sy-def-t3" x="184" y="144">附学生 → 增广生 → 廪膳生</text>
            <line class="xl-rule" x1="1020" y1="74" x2="1020" y2="158"/>
            <text class="sy-def-s" x="1050" y="100">初入学 · 附于廪、增之后</text>
            <text class="sy-def-s" x="1050" y="138">廪膳、增广各有定额，依次补充</text>
            <rect class="sy-def-tag" x="1300" y="70" width="118" height="38" rx="19"/>
            <text class="sy-def-tagt" x="1359" y="95" text-anchor="middle">三等</text>
          </g>
          ${BR.map(d => `<path class="sy-branch-base" d="${d}"/>`).join('')}
          ${BR.map(d => `<path class="sy-branch" d="${d}" pathLength="1"/>`).join('')}
          ${TYPES.map((s, i) => {
            const x = 70 + i * 510, y = 330, w = 474, h = 212;
            return `
            <g class="sy-card" data-i="${i}">
              <rect class="sy-card-bg" x="${x}" y="${y}" width="${w}" height="${h}" rx="16"/>
              <rect class="sy-card-hi" x="${x + 2}" y="${y + 2}" width="${w - 4}" height="${h - 4}" rx="14"/>
              <circle class="sy-seal" cx="${x + 52}" cy="${y + 50}" r="26"/>
              <text class="sy-seal-t" x="${x + 52}" y="${y + 59}" text-anchor="middle">${s.seal}</text>
              <text class="sy-name" x="${x + 94}" y="${y + 61}">${s.name}</text>
              <rect class="sy-chip" x="${x + w - 128}" y="${y + 24}" width="104" height="32" rx="16"/>
              <text class="sy-chip-t" x="${x + w - 76}" y="${y + 45}" text-anchor="middle">${s.chip}</text>
              <line class="xl-rule" x1="${x + 28}" y1="${y + 92}" x2="${x + w - 28}" y2="${y + 92}"/>
              <text class="sy-l1" x="${x + 28}" y="${y + 130}">${s.l1}</text>
              <text class="sy-l2" x="${x + 28}" y="${y + 168}">${s.l2}</text>
            </g>`;
          }).join('')}
        </svg>
        <div class="kj-foot">${p_.foot || ''}</div>`);
      const q = s => el.querySelector(s), qa = s => [...el.querySelectorAll(s)];
      const head = q('.kj-head'), foot = q('.kj-foot');
      const defG = q('.sy-def-g');
      const branches = qa('.sy-branch');
      const cards = qa('.sy-card'), his = qa('.sy-card-hi');
      return {
        el, update(l) {
          rise(head, eo(l, 0, .55), 16);
          const dp = eo(l, .2, .55);
          defG.style.opacity = dp.toFixed(3);
          defG.setAttribute('transform', `translate(0 ${((1 - dp) * 16).toFixed(1)})`);
          branches.forEach((p, i) => {
            const pr = ei(l, .8 + i * .15, .5);
            p.style.strokeDashoffset = (1 - pr).toFixed(3);
            p.style.opacity = (.15 + .85 * pr).toFixed(3);
          });
          const rawAct = l >= 2.8 ? Math.floor((l - 2.8) / 1.4) % 3 : -1;
          cards.forEach((g, i) => {
            const x = 70 + i * 510, y = 330, w = 474, h = 212;
            const cx = x + w / 2, cy = y + h / 2;
            const pr = eo(l, 1.1 + i * .3, .55);
            const act = i === rawAct;
            g.style.opacity = pr.toFixed(3);
            const sc = .90 + .10 * pr + (act ? .028 + .008 * Math.sin(l * 4.0) : 0);
            g.setAttribute('transform', `translate(${cx} ${cy}) scale(${sc.toFixed(4)}) translate(${-cx} ${-cy})`);
            his[i].style.opacity = act ? (.72 + .28 * Math.sin(l * 4.0)).toFixed(3) : '0';
          });
          foot.style.opacity = eo(l, 2.4, .8).toFixed(3);
        }
      };
    },

    exam_ladder(p_) {
      const focus = p_.focus || 'all';
      const ST = [
        { x: 30, y: 420, w: 248, h: 140, no: '01', exam: '童试', title: '生员',
          lines: ['最低一层 · 俗称秀才', '廪生 · 增生 · 附生'], c: '#2E6B63' },
        { x: 292, y: 335, w: 248, h: 225, no: '02', exam: '乡试', title: '举人',
          lines: ['三年一科 · 秋闱', '子、午、卯、酉年', '第一名称解元'], c: '#2E6B63' },
        { x: 554, y: 245, w: 248, h: 315, no: '03', exam: '会试', title: '贡士',
          lines: ['次年春天 · 京师', '礼部主持'], c: '#2E6B63' },
        { x: 816, y: 150, w: 268, h: 410, no: '04', exam: '殿试', title: '进士',
          lines: ['皇帝主持 · 只排等级'], c: '#A93226' }
      ];
      const block = (s, i) => `
        <g class="xl-b" data-i="${i}">
          <rect class="xl-bg" x="${s.x}" y="${s.y}" width="${s.w}" height="${s.h}" rx="16"/>
          <rect class="xl-hi" x="${s.x + 2}" y="${s.y + 2}" width="${s.w - 4}" height="${s.h - 4}" rx="14"/>
          <rect class="xl-top" x="${s.x + 18}" y="${s.y}" width="${s.w - 36}" height="6" rx="3" fill="${s.c}"/>
          <text class="xl-no" x="${s.x + s.w - 16}" y="${s.y + 30}" text-anchor="end">${s.no}</text>
          <text class="xl-exam" x="${s.x + 22}" y="${s.y + 38}">${s.exam}</text>
          <text class="xl-title${i === 3 ? ' xl-title-big' : ''}" x="${s.x + 22}" y="${s.y + (i === 3 ? 84 : 80)}">${s.title}</text>
          ${s.lines.map((t, k) => `<text class="xl-s" x="${s.x + 22}" y="${s.y + (i === 3 ? 122 : 108) + k * 24}">${t}</text>`).join('')}
          ${i === 3 ? `
            <rect class="xl-tier" x="${s.x + 16}" y="${s.y + 150}" width="${s.w - 32}" height="58" rx="10"/>
            <text class="xl-tier-b" x="${s.x + 28}" y="${s.y + 176}">一甲·3名</text>
            <text class="xl-tier-t" x="${s.x + 122}" y="${s.y + 172}">状元·榜眼·探花</text>
            <text class="xl-m" x="${s.x + 126}" y="${s.y + 194}">赐进士及第</text>
            <rect class="xl-tier" x="${s.x + 16}" y="${s.y + 216}" width="${s.w - 32}" height="40" rx="10"/>
            <text class="xl-tier-b" x="${s.x + 28}" y="${s.y + 242}">二甲</text>
            <text class="xl-tier-t" x="${s.x + 126}" y="${s.y + 242}">赐进士出身</text>
            <rect class="xl-tier" x="${s.x + 16}" y="${s.y + 264}" width="${s.w - 32}" height="40" rx="10"/>
            <text class="xl-tier-b" x="${s.x + 28}" y="${s.y + 290}">三甲</text>
            <text class="xl-tier-t" x="${s.x + 126}" y="${s.y + 290}">赐同进士出身</text>
            <text class="xl-m" x="${s.x + 24}" y="${s.y + 342}">殿试本身不淘汰，只排等级</text>` : ''}
        </g>`;
      const chips = ['恩', '拔', '副', '岁', '优'];
      const el = mk('div', 'kj-wrap', `
        <div class="kj-head">${p_.head || ''}</div>
        <svg class="kj-svg" viewBox="0 0 1600 604">
          <path class="xl-branch" d="M154 560 V586 H1345 V560"/>
          <path class="xl-branch-on" d="M154 560 V586 H1345 V560" pathLength="1"/>
          <text class="xl-m xl-branch-lbl" x="760" y="578" text-anchor="middle" display="none">生员 → 五贡：另一条正途</text>
          <circle class="xl-onb xl-bdot" cx="1345" cy="560" r="6"/>
          ${ST.map(block).join('')}
          <g class="xl-formula-card">
            <rect class="xl-panel xl-panel-hi" x="1115" y="46" width="460" height="200" rx="18"/>
            <text class="xl-kicker" x="1142" y="82">科甲出身</text>
            <text class="xl-formula" x="1142" y="136">文举人 + 文进士</text>
            <line class="xl-rule" x1="1142" y1="158" x2="1548" y2="158"/>
            <text class="xl-formula-s" x="1142" y="188">光绪《大清会典》卷一〇五</text>
            <text class="xl-formula-s" x="1142" y="216">只算文科举人、进士；不含五贡</text>
          </g>
          <g class="xl-wg-card">
            <rect class="xl-panel" x="1115" y="322" width="460" height="238" rx="18" stroke-dasharray="7 6"/>
            <text class="xl-kicker" x="1142" y="358">五贡侧梯</text>
            <text class="xl-formula-s" x="1142" y="386">生员 → 国子监 · 就职 · 继续考</text>
            ${chips.map((c, i) => `
              <rect class="xl-chip" x="${1142 + i * 74}" y="408" width="64" height="48" rx="12"/>
              <text class="xl-chip-t" x="${1174 + i * 74}" y="440" text-anchor="middle">${c}</text>`).join('')}
            <text class="xl-m" x="1142" y="492">恩贡 · 拔贡 · 副贡 · 岁贡 · 优贡</text>
            <text class="xl-m" x="1142" y="522">不是科甲，但属于正途</text>
          </g>
        </svg>
        <div class="kj-foot">${p_.foot || ''}</div>`);
      const q = s => el.querySelector(s), qa = s => [...el.querySelectorAll(s)];
      const head = q('.kj-head'), foot = q('.kj-foot');
      const blocks = qa('.xl-b'), his = qa('.xl-hi');
      const formula = q('.xl-formula-card'), wg = q('.xl-wg-card');
      const branchBase = q('.xl-branch'), branchOn = q('.xl-branch-on');
      const bdot = q('.xl-bdot'), branchLbl = q('.xl-branch-lbl');
      const isKejia = focus === 'kejia';
      return {
        el, update(l) {
          rise(head, eo(l, 0, .55), 16);
          blocks.forEach((g, i) => {
            let t0, ghost = 0, full = 1;
            if (focus === 'lower') {
              t0 = i < 2 ? .22 + i * .26 : .95;
              if (i >= 2) ghost = .42;
            } else if (focus === 'upper') {
              t0 = i < 2 ? .14 + i * .08 : .24 + (i - 2) * .3;
              if (i < 2) ghost = .40;
            } else {
              t0 = i * .07;
              if (i === 0 || i === 2) ghost = .46;
            }
            const pr = eo(l, t0, .55);
            g.style.opacity = (pr * (ghost || 1)).toFixed(3);
            g.setAttribute('transform', `translate(0 ${((1 - pr) * 26).toFixed(1)})`);
            if (isKejia && (i === 1 || i === 3)) {
              const hp = eo(l, .82 + (i === 3 ? .24 : 0), .5);
              his[i].style.opacity = (hp * (.72 + .28 * Math.sin(l * 3.6))).toFixed(3);
              his[i].setAttribute('stroke-width', (3.2 + .6 * Math.sin(l * 3.6)).toFixed(2));
            } else {
              his[i].style.opacity = '0';
            }
          });
          const fp = isKejia ? eo(l, .92, .6) : 0;
          formula.style.opacity = fp.toFixed(3);
          formula.setAttribute('transform', `translate(0 ${((1 - fp) * 16).toFixed(1)})`);
          const wp = isKejia ? eo(l, 1.55, .6) : 0;
          wg.style.opacity = wp.toFixed(3);
          wg.setAttribute('transform', `translate(0 ${((1 - wp) * 16).toFixed(1)})`);
          const bp = isKejia ? ei(l, 1.22, .75) : 0;
          branchBase.style.opacity = (bp * .45).toFixed(3);
          branchOn.style.opacity = bp.toFixed(3);
          branchOn.style.strokeDashoffset = (1 - bp).toFixed(3);
          branchLbl.style.opacity = (bp * .85).toFixed(3);
          const bd = isKejia ? eo(l, 1.95, .45) : 0;
          bdot.style.opacity = (bd * (.55 + .45 * Math.sin(l * 4.2))).toFixed(3);
          bdot.setAttribute('r', (5 + 1.5 * Math.sin(l * 4.2)).toFixed(2));
          foot.style.opacity = eo(l, isKejia ? 2.5 : 2.1, .7).toFixed(3);
        }
      };
    },

    /* ============================================================
       35 五贡组成图（S07 第 1 期）：中央「五贡·正途出身」印章 +
       恩→拔→副→岁→优五张节点卡绕心排布 + 例贡（捐纳）≠ 五贡
       SVG 原生动画：轮盘虚线旋转 + 连接线描边生长 + 卡片翻入/轮转高亮
       props: head / foot
       ============================================================ */
    wugong_hub(p_) {
      const ND = [
        { x: 655, y: 30, w: 290, h: 116, seal: '恩', name: '恩贡', l1: '恩诏加贡', l2: '登极 · 大婚 · 庆典' },
        { x: 1185, y: 168, w: 290, h: 116, seal: '拔', name: '拔贡', l1: '学政考选 · 最珍贵', l2: '十二年一次 · 名额极少' },
        { x: 1015, y: 408, w: 290, h: 116, seal: '副', name: '副贡', l1: '乡试副榜', l2: '准作贡生 · 不是举人' },
        { x: 295, y: 408, w: 290, h: 116, seal: '岁', name: '岁贡', l1: '廪生挨序', l2: '俗称“挨贡” · 多授训导' },
        { x: 125, y: 168, w: 290, h: 116, seal: '优', name: '优贡', l1: '学政考选 · 与拔贡并重', l2: '三年一次 · 大省 5–6 名' }
      ];
      const SP = [
        'M800 212 L800 146',
        'M884 278 L1185 232',
        'M874 344 L1015 456',
        'M726 344 L585 456',
        'M716 278 L415 232'
      ];
      const el = mk('div', 'kj-wrap', `
        <div class="kj-head">${p_.head || ''}</div>
        <svg class="kj-svg" viewBox="0 0 1600 604">
          <g class="wg-bases">
            ${SP.map(d => `<path class="wg-base" d="${d}"/>`).join('')}
            ${SP.map(d => `<path class="wg-path" d="${d}" pathLength="1"/>`).join('')}
          </g>
          <g class="wg-hub-g">
            <circle class="wg-ring" cx="800" cy="302" r="126"/>
            <circle class="wg-hub-r" cx="800" cy="302" r="110"/>
            <circle class="wg-hub" cx="800" cy="302" r="88"/>
            <text class="wg-hub-t" x="800" y="300" text-anchor="middle">五贡</text>
            <text class="wg-hub-s" x="800" y="334" text-anchor="middle">正途出身</text>
          </g>
          ${ND.map((s, i) => `
            <g class="wg-card" data-i="${i}">
              <rect class="wg-bg" x="${s.x}" y="${s.y}" width="${s.w}" height="${s.h}" rx="16"/>
              <rect class="wg-hi" x="${s.x + 2}" y="${s.y + 2}" width="${s.w - 4}" height="${s.h - 4}" rx="14"/>
              <circle class="wg-seal" cx="${s.x + 42}" cy="${s.y + 42}" r="22"/>
              <text class="wg-seal-t" x="${s.x + 42}" y="${s.y + 50}" text-anchor="middle">${s.seal}</text>
              <text class="wg-name" x="${s.x + 76}" y="${s.y + 51}">${s.name}</text>
              <text class="wg-l1" x="${s.x + 22}" y="${s.y + 86}">${s.l1}</text>
              <text class="wg-l2" x="${s.x + 22}" y="${s.y + 108}">${s.l2}</text>
            </g>`).join('')}
          <g class="wg-eg-g">
            <rect class="wg-eg" x="615" y="468" width="370" height="96" rx="16"/>
            <text class="wg-eg-t" x="638" y="506">例贡（捐纳）</text>
            <text class="wg-eg-s" x="638" y="538">不算五贡 · 属于异途</text>
            <text class="wg-eg-x" x="936" y="532" text-anchor="middle">×</text>
          </g>
        </svg>
        <div class="kj-foot">${p_.foot || ''}</div>`);
      const q = s => el.querySelector(s), qa = s => [...el.querySelectorAll(s)];
      const head = q('.kj-head'), foot = q('.kj-foot');
      const hub = q('.wg-hub-g'), ring = q('.wg-ring');
      const cards = qa('.wg-card'), his = qa('.wg-hi'), paths = qa('.wg-path');
      const eg = q('.wg-eg-g');
      const T0 = .85, STEP = .78;
      return {
        el, update(l) {
          rise(head, eo(l, 0, .55), 16);
          const hp = eo(l, .12, .6);
          const hb = 1 + .018 * Math.sin(l * 2.3);
          hub.style.opacity = hp.toFixed(3);
          hub.setAttribute('transform', `translate(800 302) scale(${(hb).toFixed(4)}) translate(-800 -302)`);
          ring.style.opacity = (hp * .6).toFixed(3);
          ring.setAttribute('transform', `rotate(${(l * 18 % 360).toFixed(1)} 800 302)`);
          paths.forEach((p, i) => {
            const pr = ei(l, .42 + i * .34, .55);
            p.style.strokeDashoffset = (1 - pr).toFixed(3);
            p.style.opacity = (.15 + .85 * pr).toFixed(3);
          });
          const rawAct = l >= 5.1 ? Math.floor((l - 5.1) / 1.55) % 5 : -1;
          cards.forEach((g, i) => {
            const s = ND[i], cx = s.x + s.w / 2, cy = s.y + s.h / 2;
            const pr = eo(l, T0 + i * STEP, .58);
            const act = i === rawAct;
            g.style.opacity = pr.toFixed(3);
            const sc = .86 + .14 * pr + (act ? .035 + .008 * Math.sin(l * 4.2) : 0);
            g.setAttribute('transform', `translate(${cx} ${cy}) scale(${sc.toFixed(4)}) translate(${-cx} ${-cy})`);
            his[i].style.opacity = act ? (.72 + .28 * Math.sin(l * 4.2)).toFixed(3) : '0';
          });
          const ep = eo(l, 10.0, .6);
          eg.style.opacity = ep.toFixed(3);
          eg.setAttribute('transform', `translate(800 516) scale(${(.92 + .08 * ep).toFixed(3)}) translate(-800 -516)`);
          foot.style.opacity = eo(l, 2.7, .8).toFixed(3);
        }
      };
    },

    /* ============================================================
       36 五贡细目表（S07 第 1 期）：五行四列，按讲述顺序逐行高亮
       props: head / cols[4] / rows[{cells[4], hot, star}] / order / foot
       ============================================================ */
    /* 42 gongyuan：为什么会有贡生（国子监要人 + 生员找出路 + 岁贡最老） */
    gongyuan(p_) {
      const OUT = [
        { k: '读', t: '入监读书', l1: '读经、习吏事', l2: '等候拨历选用' },
        { k: '教', t: '就职任教', l1: '可授教谕、训导', l2: '补充地方教职' },
        { k: '考', t: '继续应考', l1: '仍可回籍应乡试', l2: '中了照样做举人' }
      ];
      const el = mk('div', 'kj-wrap', `
        <div class="kj-head">${p_.head || ''}</div>
        <svg class="kj-svg" viewBox="0 0 1600 604">
          <g class="gy-left">
            <rect class="gy-bg" x="40" y="140" width="390" height="300" rx="18"/>
            <text class="gy-k" x="68" y="180">地方 · 府、州、县学</text>
            <text class="gy-t" x="68" y="228">生员越积越多</text>
            <g class="gy-chips">
              <rect class="gy-chip" x="68" y="250" width="102" height="34" rx="17"/>
              <text class="gy-chipt" x="119" y="273" text-anchor="middle">廪膳生</text>
              <rect class="gy-chip" x="180" y="250" width="102" height="34" rx="17"/>
              <text class="gy-chipt" x="231" y="273" text-anchor="middle">增广生</text>
              <rect class="gy-chip" x="292" y="250" width="102" height="34" rx="17"/>
              <text class="gy-chipt" x="343" y="273" text-anchor="middle">附学生</text>
            </g>
            <line class="xl-rule" x1="68" y1="310" x2="402" y2="310"/>
            <text class="gy-s" x="68" y="348">中举名额有限，能中的人少</text>
            <text class="gy-s" x="68" y="382">考到白头，总得有一条出路</text>
          </g>
          <path class="gy-arrow" d="M444 292 H512" pathLength="1"/>
          <polygon class="gy-arrowhead" points="520,292 504,284 504,300"/>
          <g class="gy-core">
            <circle class="gy-ring" cx="596" cy="286" r="62"/>
            <circle class="gy-ring2" cx="596" cy="286" r="72"/>
            <text class="gy-big" x="596" y="309" text-anchor="middle">贡</text>
            <text class="gy-core-t" x="596" y="384" text-anchor="middle">贡<tspan class="gy-q">“</tspan>士<tspan class="gy-q">”</tspan>于京师</text>
            <text class="gy-core-s" x="596" y="410" text-anchor="middle">把生员选送国子监</text>
          </g>
          <path class="gy-arrow" d="M662 292 H730" pathLength="1"/>
          <polygon class="gy-arrowhead" points="738,292 722,284 722,300"/>
          <g class="gy-right">
            <rect class="gy-bg" x="744" y="64" width="816" height="376" rx="18"/>
            <text class="gy-k" x="774" y="104">去处 · 国子监</text>
            <text class="gy-t" x="774" y="150">最高学府，也是候选用人的储才处</text>
            ${OUT.map((o, i) => {
              const x = 774 + i * 256, y = 184, w = 240, h = 222;
              return `
              <g class="gy-out" data-i="${i}">
                <rect class="gy-out-bg" x="${x}" y="${y}" width="${w}" height="${h}" rx="14"/>
                <circle class="gy-out-k" cx="${x + 38}" cy="${y + 42}" r="22"/>
                <text class="gy-out-kt" x="${x + 38}" y="${y + 50}" text-anchor="middle">${o.k}</text>
                <text class="gy-out-t" x="${x + 70}" y="${y + 51}">${o.t}</text>
                <line class="xl-rule" x1="${x + 20}" y1="${y + 82}" x2="${x + w - 20}" y2="${y + 82}"/>
                <text class="gy-out-s" x="${x + 20}" y="${y + 122}">${o.l1}</text>
                <text class="gy-out-s" x="${x + 20}" y="${y + 158}">${o.l2}</text>
              </g>`;
            }).join('')}
          </g>
          <g class="gy-old">
            <rect class="gy-old-bg" x="40" y="462" width="1520" height="112" rx="16"/>
            <rect class="gy-old-tag" x="64" y="484" width="92" height="34" rx="17"/>
            <text class="gy-old-tagt" x="110" y="507" text-anchor="middle">最早</text>
            <text class="gy-old-t" x="176" y="504">岁贡：五贡里最老的一支</text>
            <text class="gy-old-s" x="176" y="538">明洪武年间，府、州、县学按年送生员入监；清顺治二年沿明制重定岁贡名额</text>
          </g>
        </svg>
        <div class="kj-foot">${p_.foot || ''}</div>`);
      const q = s => el.querySelector(s), qa = s => [...el.querySelectorAll(s)];
      const head = q('.kj-head'), foot = q('.kj-foot');
      const left = q('.gy-left'), core = q('.gy-core'), ring2 = q('.gy-ring2');
      const right = q('.gy-right'), outs = qa('.gy-out'), old = q('.gy-old');
      const arrs = qa('.gy-arrow'), heads = qa('.gy-arrowhead');
      return {
        el, update(l) {
          rise(head, eo(l, 0, .55), 16);
          const lp = eo(l, .15, .6);
          left.style.opacity = lp.toFixed(3);
          left.setAttribute('transform', `translate(0 ${((1 - lp) * 18).toFixed(1)})`);
          const a1 = ei(l, .55, .45), a2 = ei(l, 1.55, .45);
          arrs.forEach((p, i) => { const pr = i === 0 ? a1 : a2; p.style.strokeDashoffset = (1 - pr).toFixed(3); });
          heads.forEach((p, i) => { p.style.opacity = (i === 0 ? a1 : a2).toFixed(3); });
          const cp = eo(l, .85, .55);
          core.style.opacity = cp.toFixed(3);
          core.setAttribute('transform', `translate(596 286) scale(${(.72 + .28 * cp + .02 * Math.sin(l * 3.6)).toFixed(4)}) translate(-596 -286)`);
          ring2.style.opacity = (.28 + .22 * Math.sin(l * 3.0)).toFixed(3);
          const rp = eo(l, 1.75, .6);
          right.style.opacity = rp.toFixed(3);
          right.setAttribute('transform', `translate(0 ${((1 - rp) * 18).toFixed(1)})`);
          outs.forEach((g, i) => {
            const pr = eo(l, 1.95 + i * .24, .5);
            g.style.opacity = pr.toFixed(3);
            g.setAttribute('transform', `translate(0 ${((1 - pr) * 16).toFixed(1)})`);
          });
          const op = eo(l, 2.75, .6);
          old.style.opacity = op.toFixed(3);
          old.setAttribute('transform', `translate(0 ${((1 - op) * 18).toFixed(1)})`);
          foot.style.opacity = eo(l, 3.3, .8).toFixed(3);
        }
      };
    },

    /* 43 wugong_timeline：五贡来历与演变（岁→恩→拔→副→优） */
    wugong_timeline(p_) {
      const W = [
        { n: '岁', name: '岁贡', era: '明初', tag: '主干 · 最老',
          o1: '明洪武年间定各学岁贡', o2: '生员按年选送国子监', o3: '清顺治二年重定名额',
          r1: '按食廪年资挨次升贡', r2: '给久考生员一条出路' },
        { n: '恩', name: '恩贡', era: '明·恩诏', tag: '恩典 · 加额',
          o1: '明制：遇登极、庆典加贡', o2: '以当年正贡充恩贡', o3: '清顺治元年沿明制',
          r1: '在岁贡之外多贡一次', r2: '普施皇恩，增加名额' },
        { n: '拔', name: '拔贡', era: '明选贡', tag: '择优 · 不熬年资',
          o1: '明弘治、嘉靖行选贡', o2: '清顺治元年行拔贡', o3: '乾隆七年定十二年一次',
          r1: '考选年轻、文行兼优者', r2: '补岁贡挨次而升的不足' },
        { n: '副', name: '副贡', era: '明末·副榜', tag: '副榜 · 准贡',
          o1: '乡试正榜之外取副榜', o2: '明末已有副榜准贡', o3: '康熙元年停，十一年复',
          r1: '给差一点中举的人出路', r2: '可入监、继续考、就职' },
        { n: '优', name: '优贡', era: '清·新增', tag: '清代新设 · 最晚定型',
          o1: '清顺治二年选文行兼优', o2: '雍正定名，乾隆四年定额', o3: '同治二年始廷试授官',
          r1: '学政考选，与拔贡并重', r2: '五贡里最晚补齐的一路' }
      ];
      const CX = [180, 490, 800, 1110, 1420];
      const el = mk('div', 'kj-wrap', `
        <div class="kj-head">${p_.head || ''}</div>
        <svg class="kj-svg" viewBox="0 0 1600 604">
          <path class="wt-axis" d="M70 76 H1534"/>
          <path class="wt-axis-on" d="M70 76 H1534" pathLength="1"/>
          ${W.map((w, i) => `<text class="wt-era" x="${CX[i]}" y="30" text-anchor="middle">${w.era}</text>`).join('')}
          ${W.map((w, i) => `
            <g class="wt-node" data-i="${i}">
              <circle class="wt-node-bg" cx="${CX[i]}" cy="76" r="27"/>
              <circle class="wt-node-hi" cx="${CX[i]}" cy="76" r="31"/>
              <text class="wt-node-t" x="${CX[i]}" y="86" text-anchor="middle">${w.n}</text>
            </g>`).join('')}
          ${W.map((w, i) => {
            const x = CX[i] - 148, y = 120, cw = 296, ch = 318;
            return `
            <g class="wt-card" data-i="${i}">
              <rect class="wt-card-bg" x="${x}" y="${y}" width="${cw}" height="${ch}" rx="15"/>
              <rect class="wt-card-hi" x="${x + 2}" y="${y + 2}" width="${cw - 4}" height="${ch - 4}" rx="13"/>
              <text class="wt-name" x="${x + 24}" y="${y + 43}">${w.name}</text>
              <text class="wt-tag" x="${x + cw - 20}" y="${y + 41}" text-anchor="end">${w.tag}</text>
              <line class="xl-rule" x1="${x + 22}" y1="${y + 60}" x2="${x + cw - 22}" y2="${y + 60}"/>
              <text class="wt-lab" x="${x + 24}" y="${y + 86}">来历</text>
              <text class="wt-o" x="${x + 24}" y="${y + 112}">${w.o1}</text>
              <text class="wt-o" x="${x + 24}" y="${y + 137}">${w.o2}</text>
              <text class="wt-o" x="${x + 24}" y="${y + 162}">${w.o3}</text>
              <text class="wt-lab" x="${x + 24}" y="${y + 194}">作用</text>
              <text class="wt-r" x="${x + 24}" y="${y + 220}">${w.r1}</text>
              <text class="wt-r" x="${x + 24}" y="${y + 245}">${w.r2}</text>
            </g>`;
          }).join('')}
          <g class="wt-quote">
            <rect class="wt-quote-bg" x="40" y="458" width="1520" height="118" rx="16"/>
            <rect class="wt-quote-tag" x="64" y="486" width="92" height="34" rx="17"/>
            <text class="wt-quote-tagt" x="110" y="509" text-anchor="middle">定名</text>
            <text class="wt-quote-t" x="176" y="510">“恩、拔、副、岁、优，时称五贡。科目之外，由此者谓之正途。”</text>
            <text class="wt-quote-s" x="176" y="548">——《清史稿·选举志一》　｜　图中按出现先后排；通常顺序是恩、拔、副、岁、优</text>
          </g>
        </svg>
        <div class="kj-foot">${p_.foot || ''}</div>`);
      const q = s => el.querySelector(s), qa = s => [...el.querySelectorAll(s)];
      const head = q('.kj-head'), foot = q('.kj-foot');
      const axis = q('.wt-axis-on');
      const nodes = qa('.wt-node'), nodeHis = qa('.wt-node-hi');
      const cards = qa('.wt-card'), cardHis = qa('.wt-card-hi');
      const quote = q('.wt-quote');
      const axisLen = axis.getTotalLength();
      return {
        el, update(l) {
          rise(head, eo(l, 0, .55), 16);
          const ap = ei(l, .15, .9);
          axis.style.strokeDashoffset = (1 - ap).toFixed(3);
          nodes.forEach((g, i) => {
            const pr = eo(l, .55 + i * .34, .42);
            g.style.opacity = pr.toFixed(3);
            const cx = CX[i], cy = 76;
            g.setAttribute('transform', `translate(${cx} ${cy}) scale(${(.6 + .4 * pr).toFixed(3)}) translate(${-cx} ${-cy})`);
          });
          const rawAct = l >= 4.6 ? Math.floor((l - 4.6) / 2.0) % 5 : -1;
          nodes.forEach((g, i) => {
            const act = i === rawAct;
            nodeHis[i].style.opacity = act ? (0.35 + 0.25 * Math.sin(l * 4.2)).toFixed(3) : '0';
          });
          cards.forEach((g, i) => {
            const pr = eo(l, .8 + i * .38, .55);
            const act = i === rawAct;
            const cx = CX[i], cy = 120 + 159;
            g.style.opacity = pr.toFixed(3);
            const sc = .94 + .06 * pr + (act ? .018 + .004 * Math.sin(l * 4.0) : 0);
            g.setAttribute('transform', `translate(${cx} ${cy}) scale(${sc.toFixed(4)}) translate(${-cx} ${-cy})`);
            cardHis[i].style.opacity = act ? (.75 + .25 * Math.sin(l * 4.0)).toFixed(3) : '0';
          });
          const qp = eo(l, 3.0, .6);
          quote.style.opacity = qp.toFixed(3);
          quote.setAttribute('transform', `translate(0 ${((1 - qp) * 14).toFixed(1)})`);
          foot.style.opacity = eo(l, 3.5, .8).toFixed(3);
        }
      };
    },

    wugong_table(p_) {
      const rows = p_.rows || [];
      const order = p_.order || rows.map((_, i) => i);
      const el = mk('div', 'kj-wrap', `
        <div class="kj-head">${p_.head || ''}</div>
        <div class="wt-grid">
          ${(p_.cols || []).map(c => `<div class="wt-cell wt-h">${c}</div>`).join('')}
          ${rows.map((r, i) => `
            <div class="wt-row" style="display:contents">
              ${r.cells.map((c, j) => `
                <div class="wt-cell wt-body${j === 0 ? ' wt-name' + (r.hot ? ' hot' : '') : ''}" data-row="${i}">
                  ${j === 0 ? `<span>${c}</span>${r.hot ? `<span class="wt-star">${r.star || '最珍贵'}</span>` : ''}` : c}
                </div>`).join('')}
            </div>`).join('')}
        </div>
        <div class="kj-foot">${p_.foot || ''}</div>`);
      const q = s => el.querySelector(s), qa = s => [...el.querySelectorAll(s)];
      const head = q('.kj-head'), foot = q('.kj-foot'), grid = q('.wt-grid');
      const rowsEl = qa('.wt-row'), cells = qa('.wt-body');
      const n = rows.length;
      const T0 = 1.0;
      return {
        el, update(l, dur) {
          const span = Math.max(6.0, dur - 3.4), STEP = span / Math.max(1, n);
          rise(head, eo(l, 0, .55), 16);
          grid.style.opacity = eo(l, .15, .6).toFixed(3);
          const activePos = l < T0 ? -1 : Math.min(n - 1, Math.floor((l - T0) / STEP));
          const activeRow = activePos >= 0 ? order[activePos] : -1;
          rowsEl.forEach((r, i) => {
            const pr = eo(l, .32 + i * .12, .55);
            [...r.querySelectorAll('.wt-cell')].forEach(c => {
              c.style.opacity = pr.toFixed(3);
              c.style.transform = `translateY(${((1 - pr) * 12).toFixed(1)}px)`;
            });
          });
          cells.forEach(c => c.classList.toggle('on', (+c.dataset.row) === activeRow));
          foot.style.opacity = eo(l, T0 + n * STEP + .25, .75).toFixed(3);
        }
      };
    },

    /* ============================================================
       37 正途 / 异途分流图 + 清要职位天花板（S07 第 1 期）
       props: head / focus = both | ceiling / foot
       SVG 原生动画：路径描边 + 光点沿路径流动 + 天花板锁扣落下 +
       五贡向上虚线被 X 拦停
       ============================================================ */
    zheng_tu(p_) {
      const focus = p_.focus || 'both';
      const el = mk('div', 'kj-wrap', `
        <div class="kj-head">${p_.head || ''}</div>
        <svg class="kj-svg" viewBox="0 0 1600 604">
          <g class="zt-left-g">
            <rect class="zt-bg zt-teal" x="24" y="150" width="486" height="312" rx="18"/>
            <text class="zt-title" x="48" y="186">正途</text>
            <text class="zt-m" x="132" y="186">科甲 + 五贡 + 荫生</text>
            <g class="zt-k">
              <rect class="zt-card zt-card-red" x="44" y="202" width="446" height="76" rx="12"/>
              <text class="zt-card-t" x="64" y="236">科甲</text>
              <text class="zt-s" x="64" y="262">文进士 + 文举人</text>
              <rect class="zt-badge" x="422" y="216" width="52" height="26" rx="13"/>
              <text class="zt-badge-t" x="448" y="234" text-anchor="middle">塔尖</text>
            </g>
            <g class="zt-w">
              <rect class="zt-card zt-card-teal" x="44" y="288" width="446" height="76" rx="12"/>
              <text class="zt-card-t" x="64" y="322">五贡</text>
              <text class="zt-s" x="64" y="348">恩 · 拔 · 副 · 岁 · 优</text>
              <rect class="zt-badge" x="422" y="302" width="52" height="26" rx="13" fill="#2E6B63"/>
              <text class="zt-badge-t" x="448" y="320" text-anchor="middle">正途</text>
            </g>
            <g class="zt-yin">
              <rect class="zt-card" x="44" y="374" width="446" height="56" rx="12"/>
              <text class="zt-card-t" x="64" y="409">荫生</text>
              <text class="zt-s" x="180" y="409">父祖官爵荫庇</text>
            </g>
            <text class="zt-m zt-quote-line" x="46" y="452">由科甲及恩、拔、副、岁、优贡生、荫生出身者，为正途</text>
          </g>
          <g class="zt-yitu">
            <rect class="zt-bg zt-gray" x="24" y="480" width="486" height="94" rx="18"/>
            <text class="zt-title" x="48" y="516">异途</text>
            <text class="zt-s" x="132" y="516">捐纳 · 杂流 · 吏员</text>
            <text class="zt-m" x="48" y="548">余为异途；升迁与授官多受限制</text>
          </g>
          <g class="zt-ceil-g">
            <rect class="zt-bg zt-red zt-ceil" x="1020" y="28" width="556" height="130" rx="18"/>
            <text class="zt-title" x="1044" y="64">清朝重要职位 · 天花板</text>
            <text class="zt-card-t" x="1044" y="100">翰林院 · 詹事府 · 吏部 · 礼部</text>
            <text class="zt-quote" x="1044" y="133">非科甲正途，不为翰、詹及吏、礼二部官。</text>
            <text class="zt-flag" x="1044" y="152">原文续：“惟旗员不拘此例”</text>
          </g>
          <g class="zt-wout">
            <rect class="zt-bg zt-teal" x="1020" y="300" width="556" height="108" rx="18"/>
            <text class="zt-title" x="1044" y="334">五贡的主要去路</text>
            <text class="zt-s" x="1044" y="364">地方教职 · 佐贰 · 基层正印官</text>
            <text class="zt-m" x="1044" y="392">想进翰林、吏礼二部？继续考举人、中进士</text>
          </g>
          <g class="zt-ylim">
            <rect class="zt-bg zt-gray" x="1020" y="468" width="556" height="106" rx="18"/>
            <text class="zt-title" x="1044" y="502">异途的限制</text>
            <text class="zt-s" x="1044" y="532">汉人非保举：不授京官及正印官</text>
            <text class="zt-m" x="1044" y="558">升迁也常受限制</text>
          </g>
          <g class="zt-links">
            <path class="zt-path-bg" d="M490 240 C690 240 760 104 1020 102"/>
            <path class="zt-path-bg" d="M490 326 C700 326 800 352 1020 352"/>
            <path class="zt-path-bg" d="M510 527 C710 527 820 520 1020 520"/>
            <path class="zt-path zt-pk" d="M490 240 C690 240 760 104 1020 102" pathLength="1" stroke="#A93226"/>
            <path class="zt-path zt-pw" d="M490 326 C700 326 800 352 1020 352" pathLength="1" stroke="#2E6B63"/>
            <path class="zt-path zt-py" d="M510 527 C710 527 820 520 1020 520" pathLength="1" stroke="#7D766B"/>
            <path class="zt-arrow zt-ak" d="M1009 91 L1022 102 L1009 113" pathLength="1" stroke="#A93226"/>
            <path class="zt-arrow zt-aw" d="M1009 341 L1022 352 L1009 363" pathLength="1" stroke="#2E6B63"/>
            <path class="zt-arrow zt-ay" d="M1009 509 L1022 520 L1009 531" pathLength="1" stroke="#7D766B"/>
            <circle class="zt-dot-k" r="7" cx="0" cy="0" opacity="0"/>
            <circle class="zt-dot-w" r="7" cx="0" cy="0" opacity="0"/>
            <circle class="zt-dot-y" r="7" cx="0" cy="0" opacity="0"/>
            <path class="zt-block-base" d="M490 326 C640 326 740 252 852 252"/>
            <path class="zt-block-on" d="M490 326 C640 326 740 252 852 252" pathLength="1"/>
            <g class="zt-x-g">
              <line class="zt-x" x1="828" y1="238" x2="852" y2="262"/>
              <line class="zt-x" x1="852" y1="238" x2="828" y2="262"/>
            </g>
          </g>
          <g class="zt-barrier-g">
            <path class="zt-barrier" d="M860 162 V254" pathLength="1"/>
            <rect class="zt-lock-body" x="844" y="206" width="32" height="28" rx="5"/>
            <path class="zt-lock-arc" d="M849 206 V196 A11 11 0 0 1 871 196 V206"/>
            <text class="zt-lbl" x="872" y="184" fill="#A93226">非科甲正途</text>
          </g>
          <text class="zt-lbl zt-lk" x="700" y="228" text-anchor="middle">科甲正途</text>
          <text class="zt-lbl zt-lw" x="755" y="308" text-anchor="middle">正途，但不是科甲</text>
          <text class="zt-lbl zt-ly" x="770" y="508" text-anchor="middle">受限</text>
        </svg>
        <div class="kj-foot">${p_.foot || ''}</div>`);
      const q = s => el.querySelector(s), qa = s => [...el.querySelectorAll(s)];
      const head = q('.kj-head'), foot = q('.kj-foot');
      const ceil = q('.zt-ceil-g'), quote = q('.zt-quote'), flag = q('.zt-flag');
      const yitu = q('.zt-yitu'), yin = q('.zt-yin'), ylim = q('.zt-ylim'), wout = q('.zt-wout');
      const pK = q('.zt-pk'), pW = q('.zt-pw'), pY = q('.zt-py');
      const aK = q('.zt-ak'), aW = q('.zt-aw'), aY = q('.zt-ay');
      const dK = q('.zt-dot-k'), dW = q('.zt-dot-w'), dY = q('.zt-dot-y');
      const blkBase = q('.zt-block-base'), blkOn = q('.zt-block-on'), xg = q('.zt-x-g');
      const bar = q('.zt-barrier-g'), lK = q('.zt-lk'), lW = q('.zt-lw'), lY = q('.zt-ly');
      const plen = p => { try { return p.getTotalLength(); } catch (e) { return 0; } };
      const LK = plen(pK), LW = plen(pW), LY = plen(pY);
      const isCeil = focus === 'ceiling';
      return {
        el, update(l) {
          const setDot = (d, path, len, on, phase) => {
            if (!on || !len) { d.style.opacity = '0'; return; }
            const f = frac((l - 1.8) / 2.8 + phase);
            const pt = path.getPointAtLength(f * len);
            d.setAttribute('cx', pt.x.toFixed(1));
            d.setAttribute('cy', pt.y.toFixed(1));
            d.style.opacity = (.35 + .65 * Math.sin(Math.PI * f)).toFixed(3);
          };
          rise(head, eo(l, 0, .55), 16);
          const ap = eo(l, .12, .55);
          ceil.style.opacity = ap.toFixed(3);
          ceil.setAttribute('transform', `translate(0 ${((1 - ap) * 16).toFixed(1)})`);
          [yitu, yin, ylim, wout].forEach((g, i) => {
            const pr = eo(l, .18 + i * .07, .55);
            const dim = isCeil ? [.28, .35, .24, 1][i] : 1;
            g.style.opacity = (pr * dim).toFixed(3);
          });
          const qp = isCeil ? eo(l, .78, .6) : 0;
          quote.style.opacity = qp.toFixed(3);
          if (flag) flag.style.opacity = (qp * .9).toFixed(3);
          const qK = ei(l, isCeil ? .5 : .58, .8);
          const qW = ei(l, isCeil ? .62 : .8, .8);
          const qY = isCeil ? 0 : ei(l, .98, .8);
          pK.style.strokeDashoffset = (1 - qK).toFixed(3);
          pW.style.strokeDashoffset = (1 - qW).toFixed(3);
          pY.style.strokeDashoffset = (1 - qY).toFixed(3);
          pY.style.opacity = isCeil ? '.18' : '1';
          aK.style.strokeDashoffset = (1 - clamp01((qK - .88) / .12)).toFixed(3);
          aW.style.strokeDashoffset = (1 - clamp01((qW - .88) / .12)).toFixed(3);
          aY.style.strokeDashoffset = (1 - clamp01((qY - .88) / .12)).toFixed(3);
          aY.style.opacity = isCeil ? '.2' : '1';
          setDot(dK, pK, LK, qK >= .98, 0);
          setDot(dW, pW, LW, qW >= .98, .34);
          setDot(dY, pY, LY, qY >= .98, .67);
          lK.style.opacity = eo(l, isCeil ? 1.15 : 1.3, .5).toFixed(3);
          lW.style.opacity = eo(l, 1.35, .5).toFixed(3);
          lY.style.opacity = (eo(l, 1.55, .5) * (isCeil ? .2 : 1)).toFixed(3);
          /* 天花板锁扣 + 五贡向上被拦停 */
          const bp = isCeil ? eo(l, 1.02, .55) : 0;
          bar.style.opacity = bp.toFixed(3);
          bar.setAttribute('transform', `translate(0 ${((1 - bp) * -24).toFixed(1)})`);
          const bq = isCeil ? ei(l, 1.28, .65) : 0;
          blkBase.style.opacity = (bq * .5).toFixed(3);
          blkOn.style.opacity = bq.toFixed(3);
          blkOn.style.strokeDashoffset = (1 - bq).toFixed(3);
          const xp = isCeil ? eo(l, 1.98, .4) : 0;
          xg.style.opacity = xp.toFixed(3);
          xg.setAttribute('transform', `translate(840 250) scale(${(.6 + .4 * xp).toFixed(3)}) translate(-840 -250)`);
          foot.style.opacity = eo(l, isCeil ? 2.6 : 2.2, .75).toFixed(3);
        }
      };
    },

    /* ============================================================
       44 juren：举人（S07 增补）：规模 / 科甲身份 / 出路
       HTML 卡片 + 数字滚动 + 错峰上浮 + 标签轮转高亮
       props: head / foot
       ============================================================ */
    juren(p_) {
      const el = mk('div', 'kj-wrap jr', `
        <div class="kj-head">${p_.head || ''}</div>
        <div class="jr-grid">
          <div class="jr-card jr-c1">
            <div class="jr-k">规模 · 乡试中式</div>
            <div class="jr-big"><b class="jr-n" data-n="1290">0</b><span>名 / 每科中额</span></div>
            <div class="jr-bar"><i class="jr-bar-in"></i><span>112 科 · 约 14.4 万人</span></div>
            <div class="jr-big2"><b class="jr-n" data-n="144480">0</b><span>清代举人总数（约）</span></div>
            <div class="jr-note">乾隆上谕：每科中额一千二百九十名，统十年而计，加以恩科，多至五千余人</div>
          </div>
          <div class="jr-card jr-c2">
            <div class="jr-k">身份 · 科甲出身</div>
            <div class="jr-badge">与进士同列科甲</div>
            <ul class="jr-list">
              <li>礼部堂官，一般必须有举人功名</li>
              <li>举人功名不许捐纳</li>
              <li>特赏举人只是“异数”</li>
            </ul>
            <div class="jr-note">光绪十六年浙江廪贡生庞元济捐赈银三万两，才特赏举人；绝非普通富商可企及</div>
          </div>
          <div class="jr-card jr-c3">
            <div class="jr-k">出路 · 拥挤的窄门</div>
            <div class="jr-zuo"><img src="assets/images/zuo-zongtang.png" alt="左宗棠像"><span>左宗棠<br>举人出身</span></div>
            <div class="jr-line">候补知县，往往要等 <b>三十年</b></div>
            <div class="jr-chips"><span>大挑</span><span>截取</span><span>教职</span></div>
            <ul class="jr-list">
              <li>左宗棠：清代唯一举人出身的大学士</li>
              <li>汉人尚书、侍郎、总督、巡抚：94 人</li>
            </ul>
            <div class="jr-note">举人有出仕机会，但并非人人能做官；到了清末，连教职也难</div>
          </div>
        </div>
        <div class="kj-foot">${p_.foot || ''}</div>`);
      const q = s => el.querySelector(s), qa = s => [...el.querySelectorAll(s)];
      const head = q('.kj-head'), foot = q('.kj-foot');
      const cards = qa('.jr-card'), nums = qa('.jr-n'), badge = q('.jr-badge');
      const chips = qa('.jr-chips span'), bar = q('.jr-bar-in'), zuo = q('.jr-zuo');
      return {
        el, update(l) {
          rise(head, eo(l, 0, .55), 16);
          cards.forEach((c, i) => rise(c, eo(l, .22 + i * .25, .65), 26));
          nums.forEach((n, i) => {
            const pr = eo(l, .55 + i * .28, .9);
            const v = Math.round(+n.dataset.n * pr);
            n.textContent = v.toLocaleString('en-US');
          });
          const bp = eo(l, .95, .5);
          badge.style.opacity = bp.toFixed(3);
          badge.style.transform = `scale(${(1.18 - .18 * bp).toFixed(3)})`;
          bar.style.width = (eo(l, .75, .95) * 100).toFixed(1) + '%';
          const now = Math.floor(l * 1.6) % 3;
          chips.forEach((c, i) => {
            const on = l > 1.5 && i === now;
            c.classList.toggle('on', on);
          });
          const zp = eo(l, 2.05, .55);
          zuo.style.opacity = zp.toFixed(3);
          zuo.style.transform = `scale(${(.9 + .1 * zp).toFixed(3)})`;
          foot.style.opacity = eo(l, 2.45, .75).toFixed(3);
        }
      };
    },

    /* ============================================================
       45 jinshi：进士（S07 增补）：规模 / 甲科授官 / 三鼎甲与翰林
       ============================================================ */
    jinshi(p_) {
      const el = mk('div', 'kj-wrap js', `
        <div class="kj-head">${p_.head || ''}</div>
        <div class="js-stats">
          <div class="js-stat"><b>112</b><span>科会试</span></div>
          <div class="js-stat"><b class="js-n" data-n="26391">0</b><span>名进士</span></div>
          <div class="js-stat"><b>≈100%</b><span>出仕机会</span></div>
          <div class="js-stat"><b>300+</b><span>三鼎甲</span></div>
        </div>
        <div class="js-grid">
          <div class="js-card">
            <div class="js-k">甲科 · 授官</div>
            <div class="js-row"><span class="js-tag">一甲</span>状元授修撰；榜眼、探花授编修</div>
            <div class="js-row"><span class="js-tag">二三甲</span>庶吉士、主事、中书、知县等</div>
            <div class="js-note">进士有“甲科”“甲榜”之称；清代文官万余人，进士出仕机会几乎百分之百</div>
          </div>
          <div class="js-card">
            <div class="js-k">会试 · 地域</div>
            <div class="js-big">会试在北京 · 分省取中</div>
            <div class="js-row"><span class="js-tag">1713</span>康熙五十二年前，各省无固定名额</div>
            <div class="js-row"><span class="js-tag">江浙</span>举人基数大，取中进士最多</div>
            <div class="js-note">文化水平之外，也有举人基数的“以量取胜”因素</div>
          </div>
          <div class="js-card">
            <div class="js-k">三鼎甲 · 翰林</div>
            <div class="js-quote">非进士不入翰林，<br>非翰林不入内阁。</div>
            <div class="js-row"><span class="js-tag">14 / 119</span>汉族大学士中，状元出身 14 人（11% 以上）</div>
            <div class="js-note">全部 26391 名进士，平均 200 多人才出一位大学士；所以人们重视鼎甲</div>
          </div>
        </div>
        <div class="kj-foot">${p_.foot || ''}</div>`);
      const q = s => el.querySelector(s), qa = s => [...el.querySelectorAll(s)];
      const head = q('.kj-head'), foot = q('.kj-foot');
      const stats = qa('.js-stat'), cards = qa('.js-card'), num = q('.js-n'), quotes = qa('.js-row');
      return {
        el, update(l) {
          rise(head, eo(l, 0, .55), 16);
          stats.forEach((s, i) => rise(s, eo(l, .18 + i * .14, .55), 20));
          num.textContent = Math.round(26391 * eo(l, .45, 1.0)).toLocaleString('en-US');
          cards.forEach((c, i) => rise(c, eo(l, .55 + i * .24, .65), 26));
          quotes.forEach((r, i) => {
            const pr = eo(l, 1.05 + i * .13, .45);
            r.style.opacity = (.35 + .65 * pr).toFixed(3);
            r.classList.toggle('on', l > 1.3 && (Math.floor(l * 1.3) % 5) === (i % 5));
          });
          foot.style.opacity = eo(l, 2.55, .75).toFixed(3);
        }
      };
    },

    /* ============================================================
       46 keju_pyramid：科举功名金字塔（S07 v5，去掉家族视角）
       六层：童生→生员→五贡→举人→进士→鼎甲；自底向上描出 + 轮转高亮
       props: head / foot
       ============================================================ */
    keju_pyramid(p_) {
      const CX = 600, Y0 = 56, Y1 = 560, H0 = 84, HW0 = 386;
      const hw = y => H0 + (y - Y0) / (Y1 - Y0) * HW0;
      const LV = [
        { t: '鼎甲', s: '状元 · 榜眼 · 探花', y1: 56, y2: 140, cls: 'jp-a' },
        { t: '进士', s: '甲科 · 甲榜', y1: 140, y2: 224, cls: 'jp-b' },
        { t: '举人', s: '乡试中式', y1: 224, y2: 308, cls: 'jp-c' },
        { t: '五贡', s: '恩 · 拔 · 副 · 岁 · 优', y1: 308, y2: 392, cls: 'jp-d' },
        { t: '生员', s: '秀才 · 最低一层', y1: 392, y2: 476, cls: 'jp-e' },
        { t: '童生', s: '童试未中 · 未进学', y1: 476, y2: 560, cls: 'jp-f' }
      ];
      const layers = LV.map((v, i) => {
        const a = hw(v.y1), b = hw(v.y2);
        const d = `M${CX - a} ${v.y1} L${CX + a} ${v.y1} L${CX + b} ${v.y2} L${CX - b} ${v.y2} Z`;
        const my = (v.y1 + v.y2) / 2;
        return `<g class="jp-layer ${v.cls}" data-i="${i}">
          <path class="jp-shape" d="${d}"/>
          <text class="jp-t" x="${CX}" y="${my + 2}">${v.t}</text>
          <text class="jp-s" x="${CX}" y="${my + 26}">${v.s}</text>
        </g>`;
      }).join('');
      const CARDS = [
        { y: 78, k: '五贡也是一层', t: '五贡是正途，也是一条侧梯', l1: '岁、恩、拔、副、优，从生员里选', l2: '五贡不必经乡会试，也可就职、就教' },
        { y: 268, k: '多数人停在中下层', t: '并非人人都能考到塔顶', l1: '越往上，名额越少，竞争越烈', l2: '生员、五贡，是多数读书人的功名' },
        { y: 458, k: '越往上，人越少', t: '名额一层比一层少', l1: '举人每科约 1290 名，进士更少', l2: '三鼎甲 112 科合计不过 300 多人' }
      ];
      const cards = CARDS.map((c, i) => `<g class="jp-card" data-i="${i}">
          <rect class="jp-cbg" x="1100" y="${c.y}" width="470" height="158" rx="16"/>
          <rect class="jp-cbar" x="1100" y="${c.y}" width="7" height="158" rx="3"/>
          <text class="jp-ck" x="1130" y="${c.y + 36}">${c.k}</text>
          <text class="jp-ct" x="1130" y="${c.y + 72}">${c.t}</text>
          <text class="jp-cl" x="1130" y="${c.y + 104}">${c.l1}</text>
          <text class="jp-cl" x="1130" y="${c.y + 132}">${c.l2}</text>
        </g>`).join('');
      const el = mk('div', 'kj-wrap jp', `
        <div class="kj-head">${p_.head || ''}</div>
        <svg class="kj-svg" viewBox="0 0 1600 604">
          <g class="jp-arrow">
            <line class="jp-axis" x1="98" y1="546" x2="98" y2="86"/>
            <path class="jp-ahead" d="M84 102 L98 78 L112 102 Z"/>
            <text class="jp-alab" x="70" y="320" transform="rotate(-90 70 320)" text-anchor="middle">越往上，人越少</text>
          </g>
          ${layers}
          ${cards}
        </svg>
        <div class="kj-foot">${p_.foot || ''}</div>`);
      const q = s => el.querySelector(s), qa = s => [...el.querySelectorAll(s)];
      const head = q('.kj-head'), foot = q('.kj-foot');
      const glayers = qa('.jp-layer'), gcards = qa('.jp-card'), arrow = q('.jp-arrow');
      return {
        el, update(l) {
          rise(head, eo(l, 0, .55), 16);
          arrow.style.opacity = eo(l, .2, .6).toFixed(3);
          glayers.forEach((g, i) => {
            const idx = 5 - i; // bottom first
            const pr = eo(l, .25 + idx * .28, .55);
            g.style.opacity = pr.toFixed(3);
            g.setAttribute('transform', `translate(0 ${((1 - pr) * 26).toFixed(1)})`);
            g.classList.remove('on');
          });
          // 从下往上轮转高亮
          if (l > 2.35) {
            const k = Math.floor((l - 2.35) / .52) % 6;
            glayers[5 - k].classList.add('on');
          }
          gcards.forEach((g, i) => {
            const pr = eo(l, 1.35 + i * .28, .6);
            g.style.opacity = pr.toFixed(3);
            g.setAttribute('transform', `translate(${((1 - pr) * 26).toFixed(1)} 0)`);
          });
          foot.style.opacity = eo(l, 2.75, .75).toFixed(3);
        }
      };
    },

    /* ============================================================
       47 school_system：生员在哪注册、如何选拔；县学与太学的关系（S07 v5）
       左：地方府/州/县学（生员名籍、岁科两试）；中：五贡考选→贡生；右：国子监（太学）
       底：重点辨析 贡生 ≠ 贡士
       props: head / foot
       ============================================================ */
    school_system(p_) {
      const CH = ['岁贡', '恩贡', '拔贡', '副贡', '优贡'];
      const el = mk('div', 'kj-wrap sc', `
        <div class="kj-head">${p_.head || ''}</div>
        <svg class="kj-svg" viewBox="0 0 1600 604">
          <g class="sc-left">
            <rect class="sc-bg" x="24" y="54" width="474" height="330" rx="18"/>
            <rect class="sc-bar" x="24" y="54" width="8" height="330" rx="4"/>
            <text class="sc-k" x="56" y="102">注册 · 管理</text>
            <text class="sc-t" x="56" y="152">地方学：府学 · 州学 · 县学</text>
            <text class="sc-s" x="56" y="194">生员名籍挂在各学，归学官管理</text>
            <g class="sc-chips">
              ${['廪膳生', '增广生', '附学生'].map((c, i) => `<g class="sc-chip" data-i="${i}">
                <rect x="${56 + i * 142}" y="218" width="128" height="42" rx="21"/>
                <text x="${56 + i * 142 + 64}" y="246" text-anchor="middle">${c}</text></g>`).join('')}
            </g>
            <text class="sc-s" x="56" y="302">在学读书，应岁试、科试</text>
            <text class="sc-s" x="56" y="338">学政按等第考核，择优选拔</text>
          </g>
          <path class="sc-arr" pathLength="1" d="M506 220 H600"/>
          <path class="sc-head" d="M600 208 L618 220 L600 232 Z"/>
          <g class="sc-mid">
            <rect class="sc-mbg" x="624" y="70" width="310" height="300" rx="18"/>
            <text class="sc-k" x="650" y="108" text-anchor="middle" style="text-anchor:middle">选贡 · 五贡</text>
            ${CH.map((c, i) => `<g class="sc-g" data-i="${i}">
              <rect x="${648 + i * 56}" y="132" width="48" height="58" rx="10"/>
              <text x="${672 + i * 56}" y="170" text-anchor="middle">${c[0]}</text></g>`).join('')}
            <text class="sc-mt" x="779" y="252" text-anchor="middle">选中者称「贡生」</text>
            <text class="sc-s" x="779" y="292" text-anchor="middle">由学政考选 / 按年资挨序</text>
            <text class="sc-red" x="779" y="338" text-anchor="middle">贡生 = 生员出身</text>
          </g>
          <path class="sc-arr2" pathLength="1" d="M940 220 H1034"/>
          <path class="sc-head2" d="M1034 208 L1052 220 L1034 232 Z"/>
          <g class="sc-right">
            <rect class="sc-bg" x="1060" y="54" width="516" height="330" rx="18"/>
            <rect class="sc-bar2" x="1060" y="54" width="8" height="330" rx="4"/>
            <text class="sc-k" x="1092" y="102">出路 · 入监</text>
            <text class="sc-t" x="1092" y="152">国子监，也就是太学</text>
            <text class="sc-s" x="1092" y="194">朝廷最高学府，也是候选用人的储才处</text>
            <g class="sc-out">
              <rect x="1092" y="218" width="452" height="52" rx="12"/>
              <text x="1114" y="252">入监读书：成为太学生 · 贡监</text>
              <rect x="1092" y="282" width="452" height="52" rx="12"/>
              <text x="1114" y="316">就职任教：教谕、训导等地方教职</text>
            </g>
          </g>
          <g class="sc-warn">
            <rect class="sc-wbg" x="24" y="430" width="1552" height="146" rx="18"/>
            <rect class="sc-wtag" x="48" y="456" width="92" height="40" rx="20"/>
            <text class="sc-wtagt" x="94" y="484" text-anchor="middle">辨析</text>
            <text class="sc-wbig" x="164" y="512">贡生 ≠ 贡士</text>
            <line x1="610" y1="458" x2="610" y2="550" stroke="rgba(27,26,23,.16)" stroke-width="2"/>
            <text class="sc-wl" x="648" y="486">贡生</text>
            <text class="sc-ws" x="744" y="486">生员里选出来，入国子监（五贡）</text>
            <text class="sc-wl2" x="648" y="536">贡士</text>
            <text class="sc-ws" x="744" y="536">会试中式，殿试之前的称呼</text>
          </g>
        </svg>
        <div class="kj-foot">${p_.foot || ''}</div>`);
      const q = s => el.querySelector(s), qa = s => [...el.querySelectorAll(s)];
      const head = q('.kj-head'), foot = q('.kj-foot');
      const left = q('.sc-left'), right = q('.sc-right'), mid = q('.sc-mid');
      const arr = q('.sc-arr'), arr2 = q('.sc-arr2'), h1 = q('.sc-head'), h2 = q('.sc-head2');
      const chips = qa('.sc-chip'), gs = qa('.sc-g'), outs = qa('.sc-out'), warn = q('.sc-warn');
      return {
        el, update(l) {
          rise(head, eo(l, 0, .55), 16);
          rise(left, eo(l, .18, .55), 22);
          chips.forEach((g, i) => {
            const pr = eo(l, .35 + i * .12, .4);
            g.style.opacity = pr.toFixed(3);
            g.setAttribute('transform', `translate(0 ${((1 - pr) * 10).toFixed(1)})`);
          });
          arr.style.strokeDashoffset = (1 - ei(l, .85, .55)).toFixed(3);
          h1.style.opacity = ei(l, 1.28, .25).toFixed(3);
          rise(mid, eo(l, 1.05, .5), 18);
          gs.forEach((g, i) => {
            const pr = eo(l, 1.25 + i * .1, .36);
            g.style.opacity = pr.toFixed(3);
            g.setAttribute('transform', `translate(0 ${((1 - pr) * 10).toFixed(1)})`);
          });
          arr2.style.strokeDashoffset = (1 - ei(l, 1.75, .55)).toFixed(3);
          h2.style.opacity = ei(l, 2.18, .25).toFixed(3);
          rise(right, eo(l, 1.95, .55), 18);
          outs.forEach((g, i) => rise(g, eo(l, 2.25 + i * .14, .45), 12));
          rise(warn, eo(l, 2.55, .6), 22);
          foot.style.opacity = eo(l, 3.0, .75).toFixed(3);
        }
      };
    },

    /* ============================================================
       38 榜、录、碑（S07 第 1 期）：乡试录 / 会试录 / 登科录题名录 / 朱卷 + 进士题名碑
       SVG 原生动画：档案卡依次落位 + 题名碑升起 + 碑文刻字逐行显形 +
       朱卷纸页轻摆 + 碑额印章呼吸
       props: head / foot
       ============================================================ */
    record_board(p_) {
      const RC = [
        { x: 26, y: 48, w: 462, h: 162, t: '《乡试录》', l1: '乡试中式者 · 名次与籍贯', l2: '各省乡试放榜后刊刻', tag: '榜', ico: 'list' },
        { x: 510, y: 48, w: 462, h: 162, t: '《会试录》', l1: '会试中式者 · 考官与名次', l2: '礼部会试后刊刻', tag: '录', ico: 'book' },
        { x: 26, y: 232, w: 462, h: 162, t: '《登科录》《题名录》', l1: '进士登科 · 一甲至三甲', l2: '姓名、籍贯、甲第、考官', tag: '科', ico: 'roll' },
        { x: 510, y: 232, w: 462, h: 162, t: '朱卷', l1: '考中者刊刻试卷', l2: '卷首列家世、功名与师承', tag: '卷', ico: 'scroll' }
      ];
      const icoSvg = k => {
        if (k === 'list') return '<rect x="-21" y="-28" width="42" height="56" rx="5"/><line x1="-11" y1="-12" x2="11" y2="-12"/><line x1="-11" y1="0" x2="11" y2="0"/><line x1="-11" y1="12" x2="6" y2="12"/>';
        if (k === 'book') return '<path d="M-24 -24 Q-12 -30 0 -23 Q12 -30 24 -24 V24 Q12 18 0 24 Q-12 18 -24 24 Z"/><line x1="0" y1="-23" x2="0" y2="24"/>';
        if (k === 'roll') return '<rect x="-23" y="-26" width="46" height="52" rx="5"/><path d="M-23 -14 H23 M-23 0 H23 M-23 14 H23"/>';
        return '<path d="M-20 -26 H14 L24 -16 V26 H-20 Z"/><path d="M14 -26 V-16 H24"/><line x1="-10" y1="-4" x2="12" y2="-4"/><line x1="-10" y1="7" x2="12" y2="7"/><line x1="-10" y1="18" x2="4" y2="18"/>';
      };
      const carved = Array.from({ length: 9 }, (_, r) => `
        <rect class="rb-row" data-r="${r}" x="1102" y="${196 + r * 32}" width="${72 + (r % 3) * 10}" height="8" rx="3"/>
        <rect class="rb-row" data-r="${r}" x="1210" y="${196 + r * 32}" width="${86 + (r % 2) * 12}" height="8" rx="3"/>
        <rect class="rb-row" data-r="${r}" x="1338" y="${196 + r * 32}" width="${58 + (r % 4) * 6}" height="8" rx="3"/>`).join('');
      const el = mk('div', 'kj-wrap', `
        <div class="kj-head">${p_.head || ''}</div>
        <svg class="kj-svg" viewBox="0 0 1600 604">
          ${RC.map((c, i) => `
            <g class="rb-card" data-i="${i}">
              <rect class="rb-bg" x="${c.x}" y="${c.y}" width="${c.w}" height="${c.h}" rx="16"/>
              <rect class="rb-tag" x="${c.x + c.w - 62}" y="${c.y + 18}" width="42" height="26" rx="13"/>
              <text class="rb-tag-t" x="${c.x + c.w - 41}" y="${c.y + 36}" text-anchor="middle">${c.tag}</text>
              <g class="rb-ico" transform="translate(${c.x + 48} ${c.y + 86})">${icoSvg(c.ico)}</g>
              <text class="rb-t" x="${c.x + 92}" y="${c.y + 62}">${c.t}</text>
              <text class="rb-l1" x="${c.x + 92}" y="${c.y + 100}">${c.l1}</text>
              <text class="rb-l2" x="${c.x + 92}" y="${c.y + 128}">${c.l2}</text>
            </g>`).join('')}
          <g class="rb-stele-g">
            <path class="rb-stele" d="M1060 562 V104 Q1060 30 1298 30 Q1536 30 1536 104 V562 Z"/>
            <rect class="rb-stele-in" x="1078" y="74" width="440" height="458" rx="8"/>
            <text class="rb-stele-t" x="1298" y="122" text-anchor="middle">进士题名碑</text>
            <line x1="1110" y1="142" x2="1486" y2="142" stroke="rgba(91,81,68,.45)" stroke-width="1.5"/>
            <text class="rb-stele-s" x="1298" y="170" text-anchor="middle">姓名 · 籍贯 · 甲第</text>
            <text class="rb-stele-s" x="1102" y="190" font-size="14">姓名</text>
            <text class="rb-stele-s" x="1210" y="190" font-size="14">籍贯</text>
            <text class="rb-stele-s" x="1338" y="190" font-size="14">甲第</text>
            ${carved}
            <text class="rb-note" x="1298" y="514" text-anchor="middle">北京国子监 · 碑刻信息示意</text>
          </g>
          <text class="rb-note" x="1298" y="590" text-anchor="middle">把“榜”变成可查验的石刻档案</text>
        </svg>
        <div class="kj-foot">${p_.foot || ''}</div>`);
      const q = s => el.querySelector(s), qa = s => [...el.querySelectorAll(s)];
      const head = q('.kj-head'), foot = q('.kj-foot');
      const cards = qa('.rb-card'), stele = q('.rb-stele-g'), rows = qa('.rb-row');
      return {
        el, update(l) {
          rise(head, eo(l, 0, .55), 16);
          cards.forEach((g, i) => {
            const c = RC[i], cx = c.x + c.w / 2, cy = c.y + c.h / 2;
            const t0 = i === 3 ? 1.72 : .28 + i * .36;
            const pr = eo(l, t0, .6);
            const rot = (i === 3 && l > 1.9) ? Math.sin(l * 2.4) * .7 : 0;
            g.style.opacity = pr.toFixed(3);
            g.setAttribute('transform', `translate(0 ${((1 - pr) * 22).toFixed(1)}) rotate(${rot.toFixed(2)} ${cx} ${cy})`);
          });
          const sp = eo(l, 1.22, .7);
          stele.style.opacity = sp.toFixed(3);
          stele.setAttribute('transform', `translate(0 ${((1 - sp) * 24).toFixed(1)})`);
          rows.forEach((r, i) => {
            const row = +r.dataset.r;
            const pr = eo(l, 1.62 + row * .085 + (i % 3) * .025, .42);
            r.style.opacity = (pr * .78).toFixed(3);
          });
          foot.style.opacity = eo(l, 2.65, .75).toFixed(3);
        }
      };
    },

    /* ============================================================
       39 片尾「资料来源」屏（S07 第 1 期）：两栏文献清单，错峰上浮
       props: kicker / title / seal / left[{no,t,u}] / right[{no,t,u}] / foot
       ============================================================ */
    references(p_) {
      const li = it => `<div class="rf-item"><span class="rf-no">${it.no || ''}</span><span><div class="rf-it">${it.t || ''}</div>${it.u ? `<div class="rf-iu">${it.u}</div>` : ''}</span></div>`;
      const el = mk('div', 'rf', `
        <div class="rf-kicker">${p_.kicker || ''}</div>
        <div class="rf-title">${p_.title || '资料来源'}</div>
        <div class="rf-rule"></div>
        <div class="rf-cols">
          <div class="rf-col">
            <div class="rf-colh">${p_.left_title || '古籍原文'}</div>
            ${(p_.left || []).map(li).join('')}
          </div>
          <div class="rf-col">
            <div class="rf-colh">${p_.right_title || '研究论文与资料'}</div>
            ${(p_.right || []).map(li).join('')}
          </div>
        </div>
        <div class="rf-foot">${p_.foot || ''}</div>
        <div class="rf-seal seal">${p_.seal || '考'}</div>`);
      const q = s => el.querySelector(s), qa = s => [...el.querySelectorAll(s)];
      const kicker = q('.rf-kicker'), title = q('.rf-title'), rule = q('.rf-rule');
      const cols = qa('.rf-col'), colhs = qa('.rf-colh'), items = qa('.rf-item');
      const foot = q('.rf-foot'), seal = q('.rf-seal');
      const nL = (p_.left || []).length;
      return {
        el, update(l) {
          rise(kicker, eo(l, 0, .55), 12);
          rise(title, eo(l, .12, .7), 20);
          const rp = ei(l, .45, .7);
          rule.style.width = (rp * 100).toFixed(1) + '%';
          rule.style.opacity = (rp * .35).toFixed(3);
          cols.forEach((c, i) => rise(c, eo(l, .35 + i * .12, .5), 14));
          colhs.forEach((h, i) => { h.style.opacity = eo(l, .5 + i * .12, .55).toFixed(3); });
          items.forEach((n, i) => {
            const col = i < nL ? 0 : 1, idx = i < nL ? i : i - nL;
            rise(n, eo(l, .72 + col * .28 + idx * .16, .6), 16);
          });
          const sp = eo(l, 2.25, .6);
          seal.style.opacity = (sp * .9).toFixed(3);
          seal.style.transform = `scale(${(1.25 - .25 * sp).toFixed(3)}) rotate(${(-7 + 7 * sp).toFixed(2)}deg)`;
          foot.style.opacity = eo(l, 2.55, .8).toFixed(3);
        }
      };
    },

    /* 24 圭表：Three.js 互动网页「播放公转」逐帧动画 */
    guibiao_clip(p_) {
      const N = p_.count || 360, FPS = p_.fps || 30;
      let imgs = '';
      for (let i = 0; i < N; i++) {
        imgs += `<img class="${i === 0 ? 'on' : ''}" src="assets/clip/f_${String(i).padStart(4, '0')}.webp" alt="">`;
      }
      const el = mk('div', 'gbclip', `
        <div class="gbc-head">${p_.head || '地球转一圈，影子走一年'}</div>
        <div class="gbc-frame">${imgs}</div>
        <div class="gbc-cap">${p_.caption || '左：地球公转与黄道 ｜ 右：北京正午圭表测影'}</div>`);
      const nodes = [...el.querySelectorAll('.gbc-frame img')];
      const head = el.querySelector('.gbc-head'), cap = el.querySelector('.gbc-cap');
      const frame = el.querySelector('.gbc-frame');
      let cur = 0;
      return {
        el, update(l) {
          const idx = Math.min(N - 1, Math.max(0, Math.floor(l * FPS)));
          if (idx !== cur) {
            nodes[cur].classList.remove('on');
            nodes[idx].classList.add('on');
            cur = idx;
          }
          const pr = eo(l, 0, .7);
          frame.style.opacity = pr.toFixed(3);
          frame.style.transform = `translateY(${(1 - pr) * 18}px)`;
          head.style.opacity = eo(l, 0, .55).toFixed(3);
          cap.style.opacity = eo(l, .4, .7).toFixed(3);
        }
      };
    },

    /* 10 结尾 */

    outro(p_) {
      const lines = p_.lines || [];
      const el = mk('div', 'out', `
        ${lines.map((t, i) => `<div class="out-line${i === lines.length - 1 ? ' big' : ''}">${t}</div>`).join('')}
        <div class="out-seal seal" style="width:82px;height:118px;">${p_.tag || ''}</div>`);
      const ls = [...el.querySelectorAll('.out-line')];
      const seal = el.querySelector('.out-seal');
      return {
        el, update(l) {
          ls.forEach((n, i) => rise(n, eo(l, .15 + i * .6, .85), 30));
          const sp = eo(l, 2.35, .7);
          seal.style.opacity = sp.toFixed(3);
          seal.style.transform = `scale(${(1.3 - .3 * sp).toFixed(3)}) rotate(${(-8 + 8 * sp).toFixed(2)}deg)`;
        }
      };
    }
  };
})();
