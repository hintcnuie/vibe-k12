/* ============================================================
   简笔画图标库（SVG 线稿）
   原则：单色线稿 + currentColor，由外部 CSS 上色；
   尺寸统一在 100×100 视口里画，用的时候按容器缩放。
   用法：window.ICONS.rabbit 取到一段 <svg> 字符串
   ============================================================ */
(function () {
  const wrap = inner => `<svg viewBox="0 0 100 100" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round">${inner}</svg>`;

  const ICONS = {
    /* 小兔：长耳朵 + 圆头 + 圆身子 + 短尾 */
    rabbit: wrap(`
      <ellipse cx="54" cy="66" rx="26" ry="18"/>
      <circle cx="54" cy="38" r="15"/>
      <ellipse cx="47" cy="17" rx="5.2" ry="12" transform="rotate(-14 47 17)"/>
      <ellipse cx="62" cy="16" rx="5.2" ry="12" transform="rotate(10 62 16)"/>
      <circle cx="26" cy="60" r="6.5"/>
      <circle cx="50" cy="38" r="1.6" fill="currentColor" stroke="none"/>
      <path d="M38 82 v7 M54 84 v5 M68 80 v7"/>`),

    /* 松鼠：大尾巴 + 竖耳 + 尖脸 */
    squirrel: wrap(`
      <path d="M70 62 q26 -6 24 -30 q-2 -18 -18 -16 q-12 2 -10 14"/>
      <ellipse cx="51" cy="62" rx="20" ry="17"/>
      <circle cx="53" cy="36" r="13"/>
      <path d="M48 24 l-3 -9 l9 4 Z"/>
      <circle cx="58" cy="35" r="1.6" fill="currentColor" stroke="none"/>
      <path d="M33 66 q-6 4 -2 10 M52 79 v8"/>`),

    /* 猴子：圆脸 + 两只大耳朵 + 卷尾巴 */
    monkey: wrap(`
      <circle cx="52" cy="38" r="15"/>
      <circle cx="33" cy="40" r="6.5"/>
      <circle cx="71" cy="40" r="6.5"/>
      <ellipse cx="52" cy="68" rx="17" ry="15"/>
      <path d="M69 74 q14 2 12 16 q-2 8 -8 6"/>
      <circle cx="56" cy="38" r="1.6" fill="currentColor" stroke="none"/>
      <path d="M40 86 v7 M60 86 v7"/>`),

    /* 人步行：圆头 + 迈步 + 摆臂 */
    walker: wrap(`
      <circle cx="48" cy="20" r="10"/>
      <path d="M48 30 v22"/>
      <path d="M48 38 l-14 10 M48 38 l13 8"/>
      <path d="M48 52 l-11 24 M48 52 l12 18 l8 6"/>`),

    /* 飞机：机身 + 后掠翼 */
    plane: wrap(`
      <path d="M18 56 q22 -6 52 -4 l16 -14 l6 2 -8 16 q14 2 18 6 q-16 6 -34 6 q-18 0 -32 -4 Z"/>
      <path d="M40 52 l-8 18 M30 62 h10"/>`),

    /* 声音：喇叭 + 声波 */
    sound: wrap(`
      <path d="M20 40 v18 h12 l16 12 V28 l-16 12 Z"/>
      <path d="M60 34 q10 12 0 24" stroke-dasharray="none"/>
      <path d="M72 28 q16 18 0 36"/>
      <path d="M84 20 q24 26 0 52"/>`),

    /* 光：闪电 */
    light: wrap(`
      <path d="M56 12 l-26 42 h18 l-8 34 30 -46 h-19 Z"/>`),

    /* 面包车 */
    van: wrap(`
      <path d="M16 66 V44 h34 l14 12 h14 v10"/>
      <path d="M16 66 h64"/>
      <circle cx="34" cy="70" r="7"/>
      <circle cx="66" cy="70" r="7"/>
      <path d="M30 44 v-8 h16 v8"/>`),

    /* 小汽车 */
    car: wrap(`
      <path d="M14 66 V54 l10 -2 l10 -12 h26 l12 12 l12 2 v12"/>
      <path d="M14 66 h64"/>
      <circle cx="32" cy="70" r="7"/>
      <circle cx="64" cy="70" r="7"/>`),

    /* 秒表（计时用） */
    clock: wrap(`
      <circle cx="50" cy="56" r="26"/>
      <path d="M50 40 v16 l11 7 M50 24 v-8 M42 16 h16"/>`),

    /* 雪人：头尾两球 + 胡萝卜鼻 + 树枝手臂 */
    snowman: wrap(`
      <circle cx="50" cy="68" r="22"/>
      <circle cx="50" cy="34" r="15"/>
      <path d="M63 35 L79 38 L63 40 Z"/>
      <circle cx="45" cy="32" r="1.6" fill="currentColor" stroke="none"/>
      <circle cx="55" cy="32" r="1.6" fill="currentColor" stroke="none"/>
      <path d="M28 64 L12 54 M72 64 L88 54"/>
      <circle cx="50" cy="62" r="1.6" fill="currentColor" stroke="none"/>
      <circle cx="50" cy="72" r="1.6" fill="currentColor" stroke="none"/>`),

    /* 糖葫芦：竹签串五颗红果 */
    tanghulu: wrap(`
      <line x1="30" y1="92" x2="66" y2="16"/>
      <circle cx="62" cy="24" r="9"/>
      <circle cx="56" cy="39" r="9"/>
      <circle cx="50" cy="54" r="9"/>
      <circle cx="44" cy="69" r="9"/>
      <circle cx="38" cy="84" r="9"/>`),

    /* 火焰：篝火 */
    fire: wrap(`
      <path d="M50 16 q15 17 9 30 q10 -5 10 -16 q13 13 6 27 q-5 13 -25 13 q-20 0 -25 -13 q-7 -14 11 -27 q-2 11 9 16 q-7 -13 5 -30 Z"/>
      <path d="M30 88 h40"/>`),

    /* 热粥：碗 + 热气 */
    porridge: wrap(`
      <path d="M20 54 h60 a4 4 0 0 1 -4 10 h-52 a4 4 0 0 1 -4 -10 Z"/>
      <path d="M28 66 q22 12 44 0"/>
      <path d="M36 42 q4 -6 0 -12 M50 42 q4 -6 0 -12 M64 42 q4 -6 0 -12"/>`),

    /* 冰鞋：靴筒 + 冰刀 */
    skate: wrap(`
      <path d="M18 66 h52 l14 8"/>
      <path d="M24 66 v-18 l22 -6 16 12 14 6"/>
      <path d="M30 48 l14 8 M40 44 l14 8"/>`),

    /* 寒江独钓：小船 + 斗笠老翁 + 钓竿 */
    fisherman: wrap(`
      <path d="M20 70 h60 l-10 12 h-40 Z"/>
      <circle cx="50" cy="38" r="9"/>
      <path d="M36 34 q14 -14 28 0"/>
      <path d="M50 47 v18"/>
      <path d="M60 52 l14 -10"/>`),

    /* 饺子：上沿捏褶 + 半圆肚子（冬至主角，形状要"看得出是饺子"） */
    dumpling: wrap(`
      <path d="M14 46 q9 -10 18 -2 q9 -10 18 -2 q9 -10 18 -1 q9 -9 18 -1"/>
      <path d="M14 46 q5 30 36 30 q31 0 36 -30"/>
      <path d="M40 60 q10 4 20 0"/>`),

    /* 耳朵：外轮廓 + 内折（讲"冻耳朵"和饺子像耳朵） */
    ear: wrap(`
      <path d="M62 26 q-26 -10 -34 18 q-6 22 14 26 q10 2 10 -10"/>
      <path d="M58 32 q-16 -5 -20 12 q-3 14 8 15"/>
      <path d="M50 48 q4 10 -2 16"/>`),

    /* 太阳 */
    sun: wrap(`
      <circle cx="50" cy="50" r="17"/>
      <path d="M50 12 v12 M50 76 v12 M12 50 h12 M76 50 h12
               M23 23 l8 8 M69 69 l8 8 M77 23 l-8 8 M31 69 l-8 8"/>`),

    /* 月亮 */
    moon: wrap(`
      <path d="M62 20 a34 34 0 1 0 0 60 a28 28 0 1 1 0 -60 Z"/>
      <path d="M74 34 l3 7 l7 3 l-7 3 l-3 7 l-3 -7 l-7 -3 l7 -3 Z"/>`),

    /* 碗（馄饨 / 热汤） */
    bowl: wrap(`
      <path d="M16 46 h68 q-6 32 -34 32 q-28 0 -34 -32 Z"/>
      <path d="M12 46 h76"/>
      <path d="M38 36 q4 -10 0 -18 M58 36 q4 -10 0 -18"/>`),
  };

  window.ICONS = ICONS;
})();
