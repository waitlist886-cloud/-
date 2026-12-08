// 照日里聊天页的做法：原文 → 显示正则 → react-markdown（remark-gfm、remark-breaks、rehype-raw）→ 挂进 .rili-markdown-renderer。
// 流式：每来一截字，整条重套正则、重新交给 ReactMarkdown，React 自己对比着改页面。这里数每一步页面动了多少。
// 地址参数：prev=前头再挂几条写完的回复｜mode=react|html（html 是整条 innerHTML 换掉，拿来对照）｜nolink=1 回复里的 link 拿掉、头里挂一份
import React from 'react';
import { createRoot } from 'react-dom/client';
import { flushSync } from 'react-dom';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import remarkBreaks from 'remark-breaks';
import rehypeRaw from 'rehype-raw';

const P = new URLSearchParams(location.search);
const MODE = P.get('mode') || 'react';
const PREV = Number(P.get('prev') || 0);
const NOLINK = P.get('nolink') === '1';

(async () => {
  const [texts, rules] = await Promise.all([fetch('msgs.json').then((r) => r.json()), fetch(P.get('rules') || 'rules.json').then((r) => r.json())]);
  const comp = rules.map((r) => {
    const m = r.regex.startsWith('/') ? r.regex.match(/^\/([\s\S]*)\/([^/]*)$/) : null;
    if (!m) return { s: r.regex, rep: r.rep };
    try { return { re: new RegExp(m[1], [...m[2]].filter((f) => 'imsgu'.includes(f)).join('')), rep: r.rep }; } catch (e) { return { bad: String(e) }; }
  });
  const bad = comp.filter((c) => c.bad).length;
  const rxTimes = new Float64Array(comp.length);
  let TIMED = false;
  const rx = (t) => {
    for (let i = 0; i < comp.length; i++) {
      const r = comp[i]; if (r.bad) continue;
      if (TIMED) { const a = performance.now(); t = r.re ? t.replace(r.re, r.rep) : t.split(r.s).join(r.rep); const d = performance.now() - a; if (d > rxTimes[i]) rxTimes[i] = d; }
      else t = r.re ? t.replace(r.re, r.rep) : t.split(r.s).join(r.rep);
    }
    return t;
  };
  const DIR = P.get('dir') || 'css';
  const fixLink = (h) => NOLINK ? h.replace(/<link\b[^>]*>/g, '') : h.replace(/(<link\b[^>]*href=")[^"]*\/([^"\/]+)(")/g, '$1' + DIR + '/$2$3');
  if (P.get('xcss')) { const st = document.createElement('style'); st.textContent = await fetch(P.get('xcss')).then((r) => r.text()); document.querySelector('div.custom-styles').appendChild(st); }
  const list = document.getElementById('list');
  const conv = document.getElementById('conversation');
  const mkRow = () => {
    const row = document.createElement('div');
    row.setAttribute('style', 'contain: layout style; position: relative; width: 100%;');
    row.innerHTML = '<div class="w-full max-w-2xl mx-auto my-3 px-4 pb-4"><div class="w-full h-full flex group"><div class="group flex flex-col gap-2 w-fit is-assistant"><div class="bubble"><div class="space-y-3"><div class="text-sm rili-markdown-renderer break-words"></div></div></div><div class="msg-tools"><span class="cnt">324 912</span></div></div></div></div>';
    list.appendChild(row);
    return row.querySelector('.rili-markdown-renderer');
  };
  list.style.contain = 'style'; list.style.height = 'auto';
  const MD = ({ t }) => <ReactMarkdown remarkPlugins={[remarkGfm, remarkBreaks]} rehypePlugins={[rehypeRaw]}>{t}</ReactMarkdown>;
  // 前头几条写完的回复（各带各的 link，跟平台一样）
  for (let k = 0; k < PREV; k++) {
    const host = mkRow();
    const h = fixLink(rx(texts[k % texts.length]));
    if (MODE === 'html') host.innerHTML = h; else flushSync(() => createRoot(host).render(<MD t={h} />));
  }
  const host = mkRow();
  let setT = null;
  function Msg() { const [t, st] = React.useState(''); setT = st; return <MD t={t} />; }
  if (MODE !== 'html') flushSync(() => createRoot(host).render(<Msg />));
  const full = texts[texts.length - 1];

  const mut = { add: 0, rem: 0, attr: 0, text: 0, linkAdd: 0, linkRem: 0, styleAdd: 0 };
  const countEl = (n) => (n.nodeType === 1 ? 1 + n.getElementsByTagName('*').length : 0);
  const linksIn = (n) => (n.nodeType !== 1 ? 0 : (n.tagName === 'LINK' ? 1 : 0) + n.getElementsByTagName('link').length);
  const tally = (recs) => {
    for (const r of recs) {
      if (r.type === 'childList') {
        for (const n of r.addedNodes) { mut.add += countEl(n); mut.linkAdd += linksIn(n); if (n.nodeType === 1 && n.tagName === 'STYLE') mut.styleAdd++; }
        for (const n of r.removedNodes) { mut.rem += countEl(n); mut.linkRem += linksIn(n); }
      } else if (r.type === 'attributes') mut.attr++;
      else mut.text++;
    }
  };
  const mo = new MutationObserver(tally);
  mo.observe(host, { childList: true, subtree: true, attributes: true, characterData: true });
  const raf2 = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  // 样式表载入的次数（link 重挂一回，浏览器就要重新接一回样式）
  let sheetLoads = 0;
  document.addEventListener('load', (e) => { if (e.target && e.target.tagName === 'LINK') sheetLoads++; }, true);

  window.API = {
    bad, len: full.length, nrules: comp.length,
    timed(on) { TIMED = !!on; rxTimes.fill(0); },
    slowRules(k = 8) { return [...rxTimes].map((ms, i) => ({ i, ms: +ms.toFixed(1), name: rules[i].name || '' })).sort((a, b) => b.ms - a.ms).slice(0, k); },
    async step(n) {
      let part = full.slice(0, n);
      // 试法一：写完以前不展开状态栏（gate=mem 等到 §记忆 冒头，gate=pre 等到 §预载）
      const GATE = P.get('gate');
      if (GATE && !(GATE === 'pre' ? /\n§预载/ : /\n§记忆｜/).test(part)) part = part.replace(/(\n§正文[^\n]*\n[\s\S]*?)\n§(?!底座|环境|骰|推演|正文|技|起手|咏唱|判|话|分支)[^\n]*[\s\S]*$/, '$1\n');
      for (const k in mut) mut[k] = 0;
      const l0 = sheetLoads;
      const a = performance.now();
      let h = fixLink(rx(part));
      // 试法二：状态页排到地图页、家业页、页签栏后头（新开一页只往后接，不挤前头的）
      if (P.get('nomap') === '1') { const M = h.indexOf('<section class="sz-page sz-pane p-map'); const E = h.indexOf('<section class="sz-page sz-pane p-estate'); if (M > 0 && E > M) h = h.slice(0, M) + h.slice(E); }
      if (P.get('reorder') === '1') {
        const M = h.indexOf('<section class="sz-page sz-pane p-map');
        const A = h.search(/<section class="sz-page sz-pane p-(?!map|estate)/);
        const N = h.indexOf('</nav>', M);
        if (M > 0 && A > 0 && A < M && N > M) { const L = N + 6; h = h.slice(0, A) + h.slice(M, L) + h.slice(A, M) + h.slice(L); }
      }
      const b = performance.now();
      if (MODE === 'html') host.innerHTML = h; else flushSync(() => setT(h));
      const c = performance.now();
      host.getBoundingClientRect();
      const d = performance.now();
      tally(mo.takeRecords());
      conv.scrollTop = conv.scrollHeight;
      await raf2();
      tally(mo.takeRecords());
      const e = performance.now();
      return { n, rx: +(b - a).toFixed(1), react: +(c - b).toFixed(1), layout: +(d - c).toFixed(1), frame: +(e - a).toFixed(1), html: h.length, nodes: host.getElementsByTagName('*').length, links: host.getElementsByTagName('link').length, sheets: document.styleSheets.length, loads: sheetLoads - l0, ...mut };
    },
    imgs() {
      return [...new Set(performance.getEntriesByType('resource').filter((e) => /\.(webp|png|jpe?g|gif|avif)(\?|$)/i.test(e.name)).map((e) => e.name))];
    },
    visible() {      // 这一刻真画着的页：哪几页不是 display:none
      return [...host.querySelectorAll('section.sz-pane')].map((s) => ({ c: s.className, d: getComputedStyle(s).display, v: getComputedStyle(s).visibility, h: Math.round(s.getBoundingClientRect().height) }));
    },
  };
  window.__ready = true;
})();
