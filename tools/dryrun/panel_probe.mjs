// 本地干跑·量面板页（11-29 手机真机上的四处，底稿/状态栏/大框/固定栏高/备注.md 第八节）：render.mjs 出的 页面.html 开起来，点开面板页，一样一样量：
//   页头（标题几行、两行隔多少、返回钮几行）；页顶（垫在底下的手札还看不看得见、比这一页高出多少）；
//   装备格跟骨架格对不对得上（对不上格名就印成两层）；装备小卡一格一格点亮（看得见几成、左右上下各裁掉多少）；
//   状态小签一颗一颗点亮（说明卡压住数值条多少、压住别的签几个、裁掉多少）。
// 用法：node tools/dryrun/panel_probe.mjs <页面.html> <输出目录> [css=加在后头的样式.css[,又一份]] [sizes=320x568m,360x740m,…] [shot=1 各样都截一张] [tag=文件名前缀]
//        [scroll=1 小卡量以前把那一格滚进页里；scroll=2 一律把那一格滚到页的身子顶上] [bufftop=150 状态小签滚到离页的身子顶上多远]
//   样本要装备格穿满、带 §状态 那一行的：底稿/状态栏/大框/固定栏高/make_moon_sample.py（月银纪，长标题）。
//   尺寸带 m 的照手机算。320 宽是放大显示的 iPhone 和老的小屏机，别漏。
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { spawn } from 'node:child_process';
import { pathToFileURL } from 'node:url';

const [htmlPath, outDir, ...rest] = process.argv.slice(2);
const opt = Object.fromEntries(rest.map((a) => { const i = a.indexOf('='); return [a.slice(0, i), a.slice(i + 1)]; }));
const SIZES = (opt.sizes || '320x568m,360x740m,375x667m,390x844m,393x852m,412x915m,430x932m,1366x650,1920x1080').split(',').map((s) => { const m = /^(\d+)x(\d+)(m?)$/.exec(s.trim()); return { w: +m[1], h: +m[2], mobile: !!m[3], tag: s.trim() }; });
const extra = opt.css ? opt.css.split(',').map((f) => fs.readFileSync(f, 'utf8')).join('\n') : '';
const TAG = opt.tag || '';
fs.mkdirSync(outDir, { recursive: true });

const chrome = opt.chrome || ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find((p) => fs.existsSync(p));
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'mprobe_'));
const proc = spawn(chrome, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files', '--no-first-run', '--remote-debugging-port=0', `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let port = null;
for (let i = 0; i < 200 && !port; i++) { await sleep(100); try { port = fs.readFileSync(path.join(prof, 'DevToolsActivePort'), 'utf8').split(/\s+/)[0].trim(); } catch {} }
const target = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find((t) => t.type === 'page');
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((r) => { ws.onopen = r; });
let seq = 0;
const pending = new Map(), waiters = [];
ws.onmessage = (e) => {
  const m = JSON.parse(e.data);
  if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); return; }
  for (const w of waiters) if (w.ev === m.method) w.fn(m);
};
const send = (method, params = {}) => new Promise((r) => { const id = ++seq; pending.set(id, r); ws.send(JSON.stringify({ id, method, params })); });
const evalJs = async (expression) => { const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 900)); return r.result?.result?.value; };
const shot = async (name) => { const r = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false }); fs.writeFileSync(path.join(outDir, name), Buffer.from(r.result.data, 'base64')); };
await send('Page.enable');
await send('Runtime.enable');
const FINISH = `document.getAnimations().forEach((a)=>{try{if(a.timeline instanceof DocumentTimeline&&a.effect&&a.effect.getTiming().iterations!==Infinity)a.finish()}catch(e){}});`;

// 页里的家什
const LIB = `
window.__last = () => [...document.querySelectorAll('.rili-markdown-renderer')].pop();
window.__page = () => __last().querySelector('.sz-page.p-panel');
window.__body = () => __page().querySelector('.sz-pane-body');
window.__R = (el) => { const r = el.getBoundingClientRect(); return [Math.round(r.left * 10) / 10, Math.round(r.top * 10) / 10, Math.round(r.width * 10) / 10, Math.round(r.height * 10) / 10]; };
window.__seen = (el, NX = 11, NY = 21) => { const r = el.getBoundingClientRect(); let seen = 0, all = 0; for (let a = 0; a < NX; a++) for (let b = 0; b < NY; b++) { const x = r.left + (a + .5) * r.width / NX, y = r.top + (b + .5) * r.height / NY; all++; if (x < 0 || y < 0 || x >= innerWidth || y >= innerHeight) continue; const e = document.elementFromPoint(x, y); if (e && (e === el || el.contains(e))) seen++; } return all ? seen / all : 0; };
window.__lines = (el) => { const range = document.createRange(); range.selectNodeContents(el); const tops = new Set(); for (const r of range.getClientRects()) if (r.width > 1) tops.add(Math.round(r.top)); return [...tops].sort((a, b) => a - b); };
window.__clear = () => { for (const i of __page().querySelectorAll('.sz-face input')) i.checked = false; if (document.activeElement) document.activeElement.blur(); };
`;
const HEAD = `(() => {
  const p = __page(), h = p.querySelector('.sz-pane-head'), b = h.querySelector('b'), x = h.querySelector('.sz-x');
  const cs = getComputedStyle(b), cx = getComputedStyle(x);
  const bl = __lines(b), xl = __lines(x);
  const lh = cs.lineHeight === 'normal' ? null : parseFloat(cs.lineHeight);
  const pr = __last().querySelector('.sz-page.sz-prose'), pf = __last().querySelector('.sz-pf');
  const pp = p.getBoundingClientRect(), rr = pr ? pr.getBoundingClientRect() : null;
  return { head: __R(h), title: __R(b), fs: parseFloat(cs.fontSize), lh, tlines: bl.length, gap: bl.length > 1 ? bl[1] - bl[0] : null, x: __R(x), xlines: xl.length, xfs: parseFloat(cx.fontSize),
    body: __R(__body()), bodyClient: __body().clientWidth, pane: __R(p), prose: rr ? [Math.round(rr.top), Math.round(rr.height)] : null, strip: rr ? Math.round(pp.top - rr.top) : null,
    proseOp: pr ? getComputedStyle(pr).opacity : null, pfVis: pf ? getComputedStyle(pf).visibility + '/' + getComputedStyle(pf).opacity + '/' + getComputedStyle(pf).display : null, pfR: pf ? __R(pf) : null, vw: innerWidth, vh: innerHeight };
})()`;
const SLOTS = `(() => {
  const p = __page(); const out = [];
  for (const sl of p.querySelectorAll('.sz-sl')) { if (!sl.offsetParent) continue; const s = sl.getAttribute('data-s'); const sk = p.querySelector('.sz-sk[data-s="' + s + '"]');
    const a = sl.getBoundingClientRect(), k = sk && sk.offsetParent ? sk.getBoundingClientRect() : null; const cs = getComputedStyle(sl);
    const lab = sl.querySelector('.sz-part'), kl = sk ? sk.querySelector('small') : null;
    out.push({ s, x: cs.getPropertyValue('--x').trim(), y: cs.getPropertyValue('--y').trim(), sl: [Math.round(a.left * 10) / 10, Math.round(a.top * 10) / 10], dx: k ? Math.round((a.left - k.left) * 10) / 10 : null, dy: k ? Math.round((a.top - k.top) * 10) / 10 : null,
      skLabShown: kl && k ? getComputedStyle(kl).visibility !== 'hidden' && getComputedStyle(kl).display !== 'none' && getComputedStyle(kl).opacity !== '0' : false, right: Math.round((a.right - __body().getBoundingClientRect().right) * 10) / 10 }); }
  return out;
})()`;
const TIP = `async (i, doScroll) => {
  const p = __page(), body = __body();
  const cells = [...p.querySelectorAll('.sz-sl')].filter((c) => c.querySelector('.sz-tip') && c.offsetParent);
  __clear();
  if (i >= cells.length) return null;
  const c = cells[i];
  body.scrollTop = 0;
  if (doScroll) { const r = c.getBoundingClientRect(), b = body.getBoundingClientRect(); if (doScroll === 2 || r.bottom > b.bottom - 4 || r.top < b.top) body.scrollTop += r.top - b.top - (doScroll === 2 ? 2 : 40); }
  c.querySelector('.sz-face input').checked = true;
  await new Promise((r) => setTimeout(r, 380));
  ${FINISH}
  const tip = c.querySelector('.sz-tip'), r = tip.getBoundingClientRect(), b = body.getBoundingClientRect();
  return { name: c.getAttribute('data-s'), tip: __R(tip), clipL: Math.max(0, Math.round((b.left - r.left) * 10) / 10), clipR: Math.max(0, Math.round((r.right - b.right) * 10) / 10), clipB: Math.max(0, Math.round(r.bottom - b.bottom)), clipT: Math.max(0, Math.round(b.top - r.top)), seen: __seen(tip), scrolled: Math.round(body.scrollTop) };
}`;
const BUFF = `async (i) => {
  const p = __page(), body = __body();
  __clear(); body.scrollTop = 0;
  const bs = [...p.querySelectorAll('.sz-buff')].filter((c) => c.offsetParent);
  if (i >= bs.length) return null;
  const c = bs[i];
  { const r = c.getBoundingClientRect(), b = body.getBoundingClientRect(); if (r.bottom > b.bottom - 30 || r.top < b.top) body.scrollTop += r.top - b.top - ${Number(opt.bufftop || 150)}; }
  c.focus();
  await new Promise((r) => setTimeout(r, 200));
  ${FINISH}
  const tip = c.querySelector('.sz-btip'), r = tip.getBoundingClientRect(), b = body.getBoundingClientRect();
  const bars = p.querySelector('.sz-res-bars'), br = bars.getBoundingClientRect();
  const ov = Math.max(0, Math.min(r.bottom, br.bottom) - Math.max(r.top, br.top)) * Math.max(0, Math.min(r.right, br.right) - Math.max(r.left, br.left));
  // 压住了几个别的小签
  let hit = 0; for (const o of bs) { if (o === c) continue; const q = o.getBoundingClientRect(); if (Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 2 && Math.min(r.right, q.right) - Math.max(r.left, q.left) > 2) hit++; }
  return { name: c.getAttribute('data-n'), disp: getComputedStyle(tip).display, chip: __R(c), tip: __R(tip), barsOv: Math.round(ov), hit, clipL: Math.max(0, Math.round(b.left - r.left)), clipR: Math.max(0, Math.round(r.right - b.right)), clipT: Math.max(0, Math.round(b.top - r.top)), clipB: Math.max(0, Math.round(r.bottom - b.bottom)), seen: __seen(tip, 11, 9), scrolled: Math.round(body.scrollTop) };
}`;

const out = [];
for (const sz of SIZES) {
  await send('Emulation.setDeviceMetricsOverride', { width: sz.w, height: sz.h, deviceScaleFactor: sz.mobile ? 2 : 1, mobile: sz.mobile });
  await send('Emulation.setFocusEmulationEnabled', { enabled: true });
  const loaded = new Promise((r) => waiters.push({ ev: 'Page.loadEventFired', fn: r }));
  await send('Page.navigate', { url: pathToFileURL(path.resolve(htmlPath)).href });
  await loaded;
  await sleep(Number(opt.wait || 2000));
  if (extra) await evalJs(`(()=>{const s=document.createElement('style');s.textContent=${JSON.stringify(extra)};document.body.appendChild(s);return 1})()`);
  await evalJs(LIB + `${FINISH}window.lay(),window.place('latest'),1`);
  const ok = await evalJs(`(async()=>{const last=__last();const tab=last.querySelector('.sz-tab.t-panel input');if(!tab)return 0;tab.click();await new Promise((r)=>setTimeout(r,700));${FINISH}window.lay();const p=__page();const c=document.getElementById('conversation');c.scrollTop=p.getBoundingClientRect().top-c.getBoundingClientRect().top+c.scrollTop-${Number(opt.top || 112)};await new Promise((r)=>setTimeout(r,350));return 1})()`);
  if (!ok) { out.push(`${sz.tag}：点不到面板页签`); continue; }
  const h = await evalJs(HEAD);
  out.push(`\n== ${sz.tag}（视口 ${h.vw}×${h.vh}）页 ${h.pane[2]} 宽，页的身子 ${h.body[2]}×${h.body[3]}（里宽 ${h.bodyClient}；左边空 ${Math.round(h.body[0] - h.pane[0])}，右边空 ${Math.round(h.pane[0] + h.pane[2] - h.body[0] - h.body[2])}）`);
  out.push(`  页头：标题字 ${h.fs}px 行高 ${h.lh ?? 'normal'}，${h.tlines} 行${h.gap != null ? `（两行隔 ${h.gap}px${h.gap < h.fs * 1.15 ? '，叠字' : ''}）` : ''}，返回钮 ${h.xlines} 行 ${h.x[2]}×${h.x[3]}；页头高 ${h.head[3]}`);
  out.push(`  页顶：手札比这一页高出 ${h.strip}px，手札不透明度 ${h.proseOp}，浮栏 ${h.pfVis}${h.pfR ? ` 在 y=${h.pfR[1]} 高 ${h.pfR[3]}` : ''}，这一页顶 y=${h.pane[1]}`);
  if (opt.shot) await shot(`${TAG}${sz.tag}_页头.png`);
  const sl = await evalJs(SLOTS);
  const offs = sl.filter((s) => s.dx);
  out.push(`  格子：${sl.map((s) => `${s.s}(${s.x},${s.y})${s.dx ? `偏${s.dx}` : ''}${s.right > 0 ? `出页${s.right}` : ''}`).join(' ')}｜跟骨架格对不上的 ${offs.length} 个`);
  const tips = [];
  for (let i = 0; i < 20; i++) { const m = await evalJs(`(${TIP})(${i}, ${opt.scroll === '2' ? 2 : opt.scroll ? 'true' : 'false'})`); if (!m) break; tips.push(m); if (opt.shot) { await sleep(100); await shot(`${TAG}${sz.tag}_装备_${m.name}.png`); } }
  for (const m of tips) out.push(`  装备小卡 ${m.name.padEnd(2, '　')}｜${m.tip[2]}×${m.tip[3]} 在 (${m.tip[0]},${m.tip[1]})｜左裁 ${m.clipL} 右裁 ${m.clipR} 上裁 ${m.clipT} 下裁 ${m.clipB}｜看得见 ${(m.seen * 100).toFixed(0)}%`);
  if (tips.length) { const w = tips.reduce((a, x) => (x.seen < a.seen ? x : a)); out.push(`  装备小卡最差：${w.name} ${(w.seen * 100).toFixed(0)}%；≥97% 的 ${tips.filter((x) => x.seen >= 0.97).length}／${tips.length}`); }
  const buffs = [];
  for (let i = 0; i < 8; i++) { const m = await evalJs(`(${BUFF})(${i})`); if (!m) break; buffs.push(m); if (opt.shot) { await sleep(100); await shot(`${TAG}${sz.tag}_状态_${i + 1}${m.name}.png`); } }
  for (const m of buffs) out.push(`  状态小卡 ${m.name}｜签在 (${m.chip[0]},${m.chip[1]}) ${m.chip[2]}×${m.chip[3]}｜卡 ${m.tip[2]}×${m.tip[3]} 在 (${m.tip[0]},${m.tip[1]})｜压住数值条 ${m.barsOv}px²，压住别的签 ${m.hit} 个｜左裁 ${m.clipL} 右裁 ${m.clipR} 上裁 ${m.clipT} 下裁 ${m.clipB}｜看得见 ${(m.seen * 100).toFixed(0)}%${m.scrolled ? `｜页里滚了 ${m.scrolled}` : ''}`);
  await evalJs(`__clear(),1`);
}
fs.writeFileSync(path.join(outDir, `${TAG}量.txt`), out.join('\n') + '\n');
console.log(out.join('\n'));
ws.close();
try { proc.kill(); } catch {}
