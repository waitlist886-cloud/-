// 测速页的虚拟列表：照日里平台，行 absolute 定位、contain: layout style，只挂视口上下各 ov 像素以内的行。
// 参数（地址 ? 后面）：rules=显示正则（默认 rules.json）｜pc=电脑那一份（有它就插两个带 media 的 link，css= 是手机那一份）｜css=样式文件名（/css/ 下）｜mode=virtual|all｜ov=上下多挂几像素｜onelink=1 回复里的 link 拿掉、头里挂一份｜norx=1 不在浏览器里套正则（先在页里套好缓存）
(async () => {
  const P = new URLSearchParams(location.search);
  const CSS = P.get('css') || 'base.css';
  const MODE = P.get('mode') || 'virtual';
  const OV = Number(P.get('ov') || 2500);
  const ONELINK = P.get('onelink') === '1';
  const NOPANE = P.get('nopane') === '1';
  const dropPanes = (el) => { if (NOPANE) el.querySelectorAll('section.sz-pane').forEach((x) => x.remove()); };
  const T = { start: performance.now() };
  const [texts, rules] = await Promise.all([fetch('msgs.json').then((r) => r.json()), fetch(P.get('rules') || 'rules.json').then((r) => r.json())]);
  T.fetched = performance.now();
  const comp = rules.map((r) => { const m = r.regex.startsWith('/') ? r.regex.match(/^\/([\s\S]*)\/([^/]*)$/) : null; return m ? { re: new RegExp(m[1], [...m[2]].filter((f) => 'imsg'.includes(f)).join('')), rep: r.rep } : { s: r.regex, rep: r.rep }; });
  const rx = (t) => { for (const r of comp) t = r.re ? t.replace(r.re, r.rep) : t.split(r.s).join(r.rep); return t; };
  const PCCSS = P.get('pc');
  const GATE = P.get('gate') === '1';
  const ASIS = P.get('asis') === '1';          // 12-05：回复里的 link 照文件名认 css/ 下本地那一份，media 照留（prep_card.mjs 备的料）
  const fixLink = (h) => ASIS ? h.replace(/(<link\b[^>]*href=")[^"]*\/([^"\/]+)(")/g, '$1' + (P.get('dir') || 'css') + '/$2$3') : ONELINK ?h.replace(/<link\b[^>]*>/g, '') : PCCSS ? h.replace(/<link\b[^>]*>/g, '<link rel="stylesheet" media="(min-width:640px) and (min-height:521px)" href="css/' + PCCSS + '"><link rel="stylesheet" media="(max-width:639px),(max-height:520px)" href="css/' + CSS + '">') : h.replace(/(<link\b[^>]*href=")[^"]+(")/g, '$1css/' + CSS + '$2');
  if (ONELINK) { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = 'css/' + CSS; document.querySelector('div.custom-styles').prepend(l); }
  const list = document.getElementById('list');
  const conv = document.getElementById('conversation');
  const tools = '<div class="msg-tools"><span class="cnt">324 912</span></div>';
  const rows = [];
  texts.forEach((t, i) => {
    rows.push({ kind: 'user', h: 72, html: `<div class="w-full max-w-2xl mx-auto my-3 px-4 pb-4"><div class="w-full h-full flex group"><div class="group flex flex-col gap-2 w-fit is-user ml-auto"><div class="bubble"><div class="space-y-3"><div class="text-sm">（玩家输入 ${i}）</div></div></div>${tools}</div></div></div>` });
    rows.push({ kind: 'ai', h: 1600, text: t, i });
  });
  const stats = { mounts: [], rxMs: 0 };
  function render(r) {
    if (r.kind === 'user') return r.html;
    const a = performance.now();
    const h = fixLink(rx(r.text));
    const b = performance.now();
    stats.rxMs += b - a; r.lastRx = b - a;
    r.inner = h;
    return `<div class="w-full max-w-2xl mx-auto my-3 px-4 pb-4"><div class="w-full h-full flex group"><div class="group flex flex-col gap-2 w-fit is-assistant"><div class="bubble"><div class="space-y-3"><div class="text-sm rili-markdown-renderer break-words"></div></div></div>${tools}</div></div></div>`;
  }
  function tops() { let y = 0; for (const r of rows) { r.top = y; y += r.h; } list.style.height = y + 'px'; return y; }
  function mount(r) {
    const a = performance.now();
    const el = document.createElement('div');
    el.setAttribute('style', `contain: layout style; position: absolute; width: 100%; left: 0; top: ${r.top}px`);
    el.innerHTML = render(r);
    if (r.kind === 'ai') { el.querySelector('.rili-markdown-renderer').innerHTML = r.inner; dropPanes(el); }
    list.appendChild(el);
    r.el = el;
    const hh = el.getBoundingClientRect().height;   // 平台的列表也要量高（ResizeObserver），这里同步量，样式和排版在这一步算
    const b = performance.now();
    stats.mounts.push({ kind: r.kind, ms: b - a, rx: r.kind === 'ai' ? r.lastRx : 0 });
    return hh;
  }
  function unmount(r) { r.el.remove(); r.el = null; }
  let busy = false;
  function remeasure() {
    // 照平台的 ResizeObserver：挂着的行高变了就重排（量高要排版）
    const st0 = conv.scrollTop; let shift = 0, ch = false;
    for (const r of rows) if (r.el) { const hh = r.el.getBoundingClientRect().height; if (Math.abs(hh - r.h) > 1) { if (r.top + r.h <= st0) shift += hh - r.h; r.h = hh; ch = true; } }
    if (ch) { tops(); rows.forEach((r) => { if (r.el) r.el.style.top = r.top + 'px'; }); if (shift) conv.scrollTop = st0 + shift; }
  }
  function update() {
    remeasure();
    const st = conv.scrollTop, vh = conv.clientHeight;
    const lo = st - OV, hi = st + vh + OV;
    // 次序照平台：行按先后排在 DOM 里，先卸后挂
    for (const r of rows) if (r.el && (r.top + r.h < lo || r.top > hi) && MODE === 'virtual') unmount(r);
    let shift = 0;
    for (const r of rows) {
      const want = MODE === 'all' || !(r.top + r.h < lo || r.top > hi);
      if (want && !r.el) {
        const hh = mount(r);
        if (Math.abs(hh - r.h) > 1) { if (r.top + r.h <= st) shift += hh - r.h; r.h = hh; tops(); }
      }
    }
    // 行按 DOM 先后排好
    const mounted = rows.filter((r) => r.el);
    mounted.forEach((r) => { r.el.style.top = r.top + 'px'; });
    for (let k = 0; k < mounted.length - 1; k++) if (mounted[k].el.nextSibling !== mounted[k + 1].el) list.insertBefore(mounted[k + 1].el, mounted[k].el.nextSibling);
    if (shift) conv.scrollTop = st + shift;
  }
  conv.addEventListener('scroll', () => { if (busy) return; busy = true; requestAnimationFrame(() => { busy = false; update(); }); }, { passive: true });
  const raf2 = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  // 头一屏：滚到底，挂最后几行，量完再滚到底（照平台开对话的样子）
  const total = tops();
  conv.scrollTop = total;
  update(); tops(); update();
  conv.scrollTop = list.offsetHeight; update();
  T.firstMount = performance.now();
  // 等样式载完（每条回复的 link 都要 load）
  const links = [...document.querySelectorAll('link[rel=stylesheet]')];
  await Promise.all(links.map((l) => l.sheet ? 1 : new Promise((r) => { l.addEventListener('load', r); l.addEventListener('error', r); })));
  T.cssLoaded = performance.now();
  for (let k = 0; k < 3; k++) { remeasure(); conv.scrollTop = list.offsetHeight; update(); }
  await raf2();
  T.ready = performance.now();
  const lastAi = () => [...list.querySelectorAll('.rili-markdown-renderer')].pop();
  window.API = {
    T, stats,
    nodes: () => document.getElementsByTagName('*').length,
    mounted: () => rows.filter((r) => r.el).length,
    perMsgNodes: () => [...list.querySelectorAll('.rili-markdown-renderer')].map((e) => e.getElementsByTagName('*').length),
    tabs: () => { const l = lastAi(); return l ? [...l.querySelectorAll('.sz-tab')].map((t) => ([...t.classList].find((x) => /^t-/.test(x)) || '').slice(2)).filter(Boolean) : []; },
    async clickTab(k) {
      const l = lastAi(); const inp = l && l.querySelector('.sz-tab.t-' + k + ' input');
      if (!inp) return null;
      const a = performance.now(); inp.click();
      const s = performance.now();
      await raf2();
      return { sync: s - a, toFrame: performance.now() - a };
    },
    // 从底往上滚 dist 像素，每帧 step 像素；记每帧间隔
    async scroll(dist, step, dir = -1) {
      const gaps = []; let last = performance.now(); let moved = 0;
      stats.mounts.length = 0;
      await new Promise((res) => {
        const f = (t) => { gaps.push(t - last); last = t; conv.scrollTop += dir * step; moved += step; if (moved >= dist) res(); else requestAnimationFrame(f); };
        requestAnimationFrame(f);
      });
      await raf2();
      return { gaps, mounts: stats.mounts.slice() };
    },
    // 模拟流式输出：最新一条从一成长到十成，每一步重套正则、整条换掉，记每一步到下一帧的时间
    async stream(steps = 10) {
      const r = rows[rows.length - 1]; if (!r.el) return null;
      const full = r.text; const out = [];
      for (let k = 1; k <= steps; k++) {
        const a = performance.now();
        let part = full.slice(0, Math.round(full.length * k / steps));
        if (P.get('lite') === '1' && !/\n§预载/.test(part)) {          // 12-05 试：没写完以前只出正文和台词的素样子
          const m = part.split(/\n§正文[^\n]*\n/); const body = (m[1] || '').split(/\n§分支/)[0];
          part = m.length < 2 ? '（推演中）' : body.split('\n').map((l) => l.startsWith('§话｜') ? '「' + (l.split('｜').pop() || '') + '」' : /^§/.test(l) ? '' : l).join('\n');
        } else if (GATE && !/\n§预载/.test(part)) part = part.replace(/\n§(?!底座|环境|骰|推演|正文|技|判|话|分支)[^\n]*[\s\S]*$/, '\n\n（状态栏整理中）');          // 12-05 试：没写完以前不展开状态栏
        const h = fixLink(rx(part));
        const b = performance.now();
        r.el.querySelector('.rili-markdown-renderer').innerHTML = h; dropPanes(r.el);
        r.el.getBoundingClientRect();
        const c = performance.now();
        await raf2();
        out.push({ rx: Math.round(b - a), dom: Math.round(c - b), frame: Math.round(performance.now() - a) });
      }
      return out;
    },
    toBottom: async () => { conv.scrollTop = list.offsetHeight; await raf2(); update(); await raf2(); },
  };
  window.__ready = true;
})();
