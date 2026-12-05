// 两份样式逐个元素比算出来的样式（手机那一份跟整份比“样子变没变”）。
// 用法：node tools/dryrun/mobile/csscmp.mjs <样本1,样本2,…|@清单.txt> <样式甲.css> <样式乙.css> [w=390] [h=844] [tabs=1] [card=全本卡.json] [out=报告.txt]
//   不显示的元素（没有框的）只比 display；伪元素 content 是 none 的只比 content。tabs=1 点全部页签，tabs=panel,map 只点这几个。
//   每份样本套卡里的显示正则，全挂在一页上（不走虚拟列表）；甲、乙各开一回，每个元素连 ::before、::after 取全部标准属性和样式里出现过的变量，
//   tabs=1 时再把每个页签挨个点开（所有回复一起点）各比一回。动画那几样属性（animation-*）不比（乙关了无限循环的动画）。
//   出：每个状态下不一样的元素数，前几十处写明哪条回复、哪个元素、哪一项、甲乙各是什么。
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { spawn } from 'node:child_process';
import { pathToFileURL } from 'node:url';
import { CARD_FULL, ROOT, loadCard, readText, applyRules } from '../lib.mjs';

const [list, cssA, cssB, ...rest] = process.argv.slice(2);
const opt = Object.fromEntries(rest.map((a) => { const i = a.indexOf('='); return [a.slice(0, i), a.slice(i + 1)]; }));
const W = Number(opt.w || 390), H = Number(opt.h || 844);
const files = list.startsWith('@') ? fs.readFileSync(list.slice(1), 'utf8').split(/\r?\n/).filter(Boolean) : list.split(',');
const card = loadCard(opt.card || CARD_FULL);
const rules = card.assistantRegexReplace || [];
const msgs = files.map((f) => applyRules(readText(f), rules, 'front-end').replace(/<link\b[^>]*>/g, ''));
const bench = path.join(ROOT, 'tools', 'rili_bench');
// 平台外壳那几条（卡的样式格）照平台加作用域：借 render.mjs 那个小解析器的做法，这里只要个大概，两边一样就行
const own = (card.injectStyles || '').replace(/\/\*[\s\S]*?\*\//g, '');
const varNames = (css) => [...new Set(css.match(/--[\w-]+(?=\s*:)/g) || [])];
const A = fs.readFileSync(cssA, 'utf8'), B = fs.readFileSync(cssB, 'utf8');
const VARS = [...new Set([...varNames(A), ...varNames(B)])];
const rowsHtml = msgs.map((h, i) => `<div style="contain: layout style; position: relative; width: 100%"><div class="w-full max-w-2xl mx-auto my-3 px-4 pb-4"><div class="w-full h-full flex group"><div class="group flex flex-col gap-2 w-fit is-assistant"><div class="bubble"><div class="space-y-3"><div class="text-sm rili-markdown-renderer break-words" data-cmpm="${i}"></div></div></div></div></div></div></div>`).join('');
const pageFor = (css) => `<!doctype html><html lang="zh" class="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><style>*,::after,::before{box-sizing:border-box;margin:0;padding:0;border:0 solid}</style><style>${fs.readFileSync(path.join(bench, 'shell.css'), 'utf8')}</style></head><body><div id="root"><div class="sidebar-wrapper"><div class="flex-1"><main><div class="w-full h-full relative bg-background custom-styles"><style>${css.split('</style').join('<\\/style')}</style><div class="flex flex-col items-center"><div id="conversation"><div class="conv-inner"><div id="list">${rowsHtml}</div></div></div></div></div></main></div></div></div>
<script>const M=${JSON.stringify(msgs).split('<').join('\\u003c')};for(const el of document.querySelectorAll('[data-cmpm]')){el.innerHTML=M[el.dataset.cmpm];for(const r of el.querySelectorAll('input[type=radio][name]'))r.name+='_'+el.dataset.cmpm}</script></body></html>`;
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'csscmp_'));
fs.writeFileSync(path.join(tmp, 'a.html'), pageFor(A));
fs.writeFileSync(path.join(tmp, 'b.html'), pageFor(B));

const chrome = ['C:/Program Files/Google/Chrome/Application/chrome.exe', '/usr/bin/google-chrome'].find((p) => fs.existsSync(p));
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'csscmp_prof_'));
const proc = spawn(chrome, ['--headless=new', '--hide-scrollbars', '--no-first-run', '--remote-debugging-port=0', `--user-data-dir=${prof}`, '--blink-settings=imagesEnabled=false', 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let port = null;
for (let i = 0; i < 300 && !port; i++) { await sleep(100); try { port = fs.readFileSync(path.join(prof, 'DevToolsActivePort'), 'utf8').split(/\s+/)[0].trim(); } catch {} }
const target = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find((t) => t.type === 'page');
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((r) => { ws.onopen = r; });
let seq = 0; const pending = new Map(); const waiters = [];
ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } for (const w of waiters) if (w.ev === m.method) w.fn(m); };
const send = (method, params = {}) => new Promise((r) => { const id = ++seq; pending.set(id, r); ws.send(JSON.stringify({ id, method, params })); });
const ev = async (expression) => { const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 500)); return r.result?.result?.value; };
await send('Page.enable'); await send('Runtime.enable');
await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: W < 900 });

// 页里用的：取一个元素（连两个伪元素）的全部值
const SNAP = `window.__snap=(full)=>{const V=${JSON.stringify(VARS)};const P=[...getComputedStyle(document.body)].filter(p=>!/^animation/.test(p));
const EQ=${opt.eq?1:0},GEO=${opt.geo?1:0};const nz=(p,x)=>!EQ?x:(p==='transform'&&/^(none|matrix\(1, 0, 0, 1, 0, 0\)|matrix3d\(1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, -?[\d.]+, 0, 0, 0, 1\))$/.test(x))?'none':(p==='translate'&&/^(none|0px( 0px)*)$/.test(x))?'none':(p==='scale'&&/^(none|1( 1)*)$/.test(x))?'none':x;
const geo=(e)=>{if(!GEO)return '';const r=e.getBoundingClientRect();return '|框'+[r.left,r.top,r.width,r.height].map(v=>Math.round(v*2)/2).join(',')};
const val=(cs)=>P.map(p=>nz(p,cs.getPropertyValue(p))).join('\\u0001')+'\\u0002'+V.map(v=>{const x=cs.getPropertyValue(v);return /\\binfinite\\b/.test(x)?(x.split(/,(?![^(]*\\))/).filter(t=>!/\\binfinite\\b/.test(t)).join(',').trim()||'none'):x}).join('\\u0001');
const h=(s)=>{let x=2166136261;for(let i=0;i<s.length;i++){x^=s.charCodeAt(i);x=Math.imul(x,16777619)}return x>>>0};
const out=[];for(const m of document.querySelectorAll('[data-cmpm]')){const els=[m,...m.getElementsByTagName('*')];
const pv=(e,ps)=>{const cs=getComputedStyle(e,ps);const c=cs.getPropertyValue('content');return c==='none'||c==='normal'?c:val(cs)};
out.push(els.map(e=>{const cs=getComputedStyle(e);const s=e.getClientRects().length?val(cs)+'|'+pv(e,'::before')+'|'+pv(e,'::after')+geo(e):'不显示 '+cs.display;return full?s:h(s)}))}return out};
window.__detail=(mi,ei)=>{const m=document.querySelectorAll('[data-cmpm]')[mi];const e=[m,...m.getElementsByTagName('*')][ei];const V=${JSON.stringify(VARS)};const P=[...getComputedStyle(document.body)].filter(p=>!/^animation/.test(p)).concat(V);
const r={};for(const ps of ['','::before','::after']){const cs=getComputedStyle(e,ps||null);for(const p of P)r[ps+p]=cs.getPropertyValue(p)}if(${opt.geo?1:0}){const q=e.getBoundingClientRect();r['框']=[q.left,q.top,q.width,q.height].map(v=>Math.round(v*2)/2).join(',')}
const path=[];let x=e;while(x&&x!==m){path.unshift(x.tagName.toLowerCase()+(x.className&&typeof x.className==='string'?'.'+x.className.trim().split(/\\s+/).join('.'):''));x=x.parentElement}return {path:path.slice(-4).join(' > '),r}};1`;
async function load(f) {
  const loaded = new Promise((r) => waiters.push({ ev: 'Page.loadEventFired', fn: r }));
  await send('Page.navigate', { url: pathToFileURL(f).href });
  await loaded; await sleep(400);
  await ev(SNAP);
  if (opt.natural) await sleep(Number(opt.natural)); else await ev(SETTLE);          // natural=毫秒：不跳到结尾，自然播完
}
// 动画定格：有限次的跳到末尾，无限循环的撤掉（乙那一份本来就关了），两边比的是不动的样子
const SETTLE = `(async()=>{for(const a of document.getAnimations()){try{if(a.effect&&a.effect.getTiming().iterations===Infinity)a.cancel();else a.finish()}catch(e){}}await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));return 1})()`;
const tabs = ['', ...(opt.tabs ? (opt.tabs === '1' ? ['panel', 'deed', 'bag', 'estate', 'party', 'news', 'mod', 'map', 'mem', 'war', 'prose'] : opt.tabs.split(',')) : [])];
const click = (k) => `(async()=>{if(${JSON.stringify(k)})for(const m of document.querySelectorAll('[data-cmpm]')){const i=m.querySelector('.sz-tab.t-${k} input');if(i)i.click()}await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));if(${opt.natural ? 0 : 1}&&${JSON.stringify(k)})for(const a of document.getAnimations()){try{if(a.effect&&a.effect.getTiming().iterations===Infinity)a.cancel();else a.finish()}catch(e){}}await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));return 1})()`;
if (opt.probe) {          // 12-05：probe=选择器，两边各读这几个元素（连伪元素）的几项样式，props=逗号隔开
  const PR = (opt.props || 'filter,opacity,transform,background-image,color').split(',');
  for (const k of tabs) for (const ab of ['a', 'b']) {
    await load(path.join(tmp, ab + '.html')); await ev(click(k));
    const r = await ev(`[...document.querySelectorAll(${JSON.stringify(opt.probe)})].slice(0, 6).map(e => ['', '::before', '::after'].map(ps => { const cs = getComputedStyle(e, ps || null); return ps + ' ' + ${JSON.stringify(PR)}.map(p => p + '=' + cs.getPropertyValue(p).slice(0, 90)).join(' ｜ '); }).join(' ¶ '))`);
    console.log(`[${k || '初始'} ${ab}]`); for (const x of r) console.log('    ' + x);
  }
  process.exit(0);
}
const report = [];
let totalBad = 0, totalEls = 0;
for (const k of tabs) {
  await load(path.join(tmp, 'a.html')); await ev(click(k)); const ha = await ev('__snap(false)');
  await load(path.join(tmp, 'b.html')); await ev(click(k)); const hb = await ev('__snap(false)');
  if (opt.shot) {          // 12-05：两边各截一张整页图（动画都播完以后），拿去逐像素比
    for (const ab of ['a', 'b', 'a', 'b']) {          // 头两遍先把图载进缓存
      await load(path.join(tmp, ab + '.html')); await ev(click(k)); await sleep(1500);
      const m = (await send('Page.getLayoutMetrics')).result; const hh = Math.min(16000, Math.ceil(m.cssContentSize.height));
      const sh = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true, clip: { x: 0, y: 0, width: W, height: hh, scale: 1 } });
      fs.mkdirSync(opt.shot, { recursive: true }); fs.writeFileSync(path.join(opt.shot, `${k || 'init'}_${ab}.png`), Buffer.from(sh.result.data, 'base64'));
    }
  }
  const bad = [];
  ha.forEach((row, mi) => row.forEach((x, ei) => { if (hb[mi][ei] !== x) bad.push([mi, ei]); }));
  const n = ha.reduce((s, r) => s + r.length, 0);
  totalEls += n; totalBad += bad.length;
  report.push(`状态 ${k || '初始'}：元素 ${n}，不一样 ${bad.length}`);
  for (const [mi, ei] of bad.slice(0, Number(opt.show || 12))) {
    await load(path.join(tmp, 'a.html')); await ev(click(k)); const da = await ev(`__detail(${mi},${ei})`);
    await load(path.join(tmp, 'b.html')); await ev(click(k)); const db = await ev(`__detail(${mi},${ei})`);
    const props = Object.keys(da.r).filter((p) => da.r[p] !== db.r[p]);
    report.push(`  ${path.basename(files[mi])} #${ei} ${da.path}\n` + props.slice(0, 8).map((p) => `    ${p}：${String(da.r[p]).slice(0, 120)} ｜ ${String(db.r[p]).slice(0, 120)}`).join('\n'));
  }
}
report.unshift(`样本 ${files.length} 份，${W}×${H}，状态 ${tabs.length} 个；合计元素 ${totalEls}，不一样 ${totalBad}`);
console.log(report.join('\n'));
if (opt.out) fs.writeFileSync(opt.out, report.join('\n') + '\n');
ws.close(); proc.kill();
await sleep(300);
try { fs.rmSync(prof, { recursive: true, force: true }); fs.rmSync(tmp, { recursive: true, force: true }); } catch {}
