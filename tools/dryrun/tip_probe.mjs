// 本地干跑·量小卡：render.mjs 出的 页面.html 开起来，点开一页，把那一页里带小卡的格子（面板的装备格、背包格、伟业的能力牌）一个一个点亮，
// 量小卡看得见的那一部分占多少（照点取 elementFromPoint，伸出页外被裁掉的、被别的东西盖住的、掉出屏幕的都算看不见）。
// 11-29：玩家说“角色面板在屏幕右侧的装备介绍会被屏幕和对话框遮住一多半”。11-28i 各页封顶以后页的身子成了滚动框，伸出去的小卡被裁了，
//   那一回只把六维的数、状态的小标强行亮着看过，样本的装备格又是空的，没量出来。往后动各页的高度、小卡的位置，拿这一支量一遍。
// 用法：node tools/dryrun/tip_probe.mjs <页面.html> <输出目录> [tab=panel] [sel=.sz-sl] [css=加在后头的样式.css] [sizes=1920x1080,1536x730,1366x650,390x844m]
//        [shot=配饰,主手 这几格各截一张；shot=all 都截] [scroll=1 量以前先把那一格滚进页里看得见的地方]
//   出：每个尺寸一行行「格子名｜小卡宽高｜看得见几成」，末了一行最差的。
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { spawn } from 'node:child_process';
import { pathToFileURL } from 'node:url';

const [htmlPath, outDir, ...rest] = process.argv.slice(2);
if (!htmlPath || !outDir) { console.log('用法：node tools/dryrun/tip_probe.mjs <页面.html> <输出目录> [tab=panel] [sel=.sz-sl] [css=] [sizes=] [shot=]'); process.exit(1); }
const opt = Object.fromEntries(rest.map((a) => { const i = a.indexOf('='); return [a.slice(0, i), a.slice(i + 1)]; }));
const TAB = opt.tab || 'panel', SEL = opt.sel || '.sz-sl';
const SIZES = (opt.sizes || '1920x1080,1536x730,1366x650,390x844m').split(',').map((s) => { const m = /^(\d+)x(\d+)(m?)$/.exec(s.trim()); return { w: +m[1], h: +m[2], mobile: !!m[3], tag: s.trim() }; });
const SHOT = opt.shot ? opt.shot.split(',') : [];
const extra = opt.css ? fs.readFileSync(opt.css, 'utf8') : '';
fs.mkdirSync(outDir, { recursive: true });

const chrome = opt.chrome || ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', '/usr/bin/google-chrome', '/usr/bin/chromium'].find((p) => fs.existsSync(p));
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'tipprobe_'));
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
const evalJs = async (expression) => { const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600)); return r.result?.result?.value; };
const shot = async (name) => { const r = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false }); fs.writeFileSync(path.join(outDir, name), Buffer.from(r.result.data, 'base64')); };
await send('Page.enable');
await send('Runtime.enable');
const FINISH = `document.getAnimations().forEach((a)=>{try{if(a.timeline instanceof DocumentTimeline&&a.effect&&a.effect.getTiming().iterations!==Infinity)a.finish()}catch(e){}});`;

// 页里的量法：点亮第 i 格，量它的小卡
const MEASURE = `async (i, doScroll) => {
  const last = [...document.querySelectorAll('.rili-markdown-renderer')].pop();
  const page = last.querySelector('.sz-page.p-${TAB}') || last.querySelector('.p-${TAB}');
  const cells = [...page.querySelectorAll(${JSON.stringify(SEL)})].filter((c) => c.querySelector('.sz-tip') && (c.offsetParent || (c.querySelector('.sz-face') || {}).offsetParent));
  for (const c of cells) for (const inp of c.querySelectorAll('.sz-face input')) inp.checked = false;
  if (i >= cells.length) return null;
  const c = cells[i];
  const body = page.querySelector('.sz-pane-body');
  if (body) body.scrollTop = 0;
  if (doScroll && body) { const r = (c.offsetParent ? c : c.querySelector('.sz-face') || c).getBoundingClientRect(), b = body.getBoundingClientRect(); if (r.bottom > b.bottom - 4 || r.top < b.top) body.scrollTop += r.top - b.top - 40; }
  const inp = c.querySelector('.sz-face input');
  if (inp) inp.checked = true;
  await new Promise((r) => setTimeout(r, 420));
  ${FINISH}
  const tip = c.querySelector('.sz-tip');
  const r = tip.getBoundingClientRect();
  const cr = (c.offsetParent ? c : c.querySelector('.sz-face') || c).getBoundingClientRect();
  let seen = 0, all = 0;
  const NX = 9, NY = 21;
  for (let a = 0; a < NX; a++) for (let b2 = 0; b2 < NY; b2++) {
    const x = r.left + (a + .5) * r.width / NX, y = r.top + (b2 + .5) * r.height / NY;
    all++;
    if (x < 0 || y < 0 || x >= innerWidth || y >= innerHeight) continue;
    const el = document.elementFromPoint(x, y);
    if (el && (el === tip || tip.contains(el))) seen++;
  }
  const br = body ? body.getBoundingClientRect() : null;
  const cs = getComputedStyle(tip);
  return { n: cells.length, name: c.getAttribute('data-s') || c.getAttribute('data-n') || (c.querySelector('b') || {}).innerText || String(i), disp: cs.display,
    tip: [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)], cell: [Math.round(cr.left), Math.round(cr.top)],
    body: br ? [Math.round(br.left), Math.round(br.top), Math.round(br.width), Math.round(br.height), body.scrollHeight, Math.round(body.scrollTop)] : null,
    seen: all ? seen / all : 0, vw: innerWidth, vh: innerHeight };
}`;

const out = [];
for (const sz of SIZES) {
  await send('Emulation.setDeviceMetricsOverride', { width: sz.w, height: sz.h, deviceScaleFactor: 1, mobile: sz.mobile });
  await send('Emulation.setFocusEmulationEnabled', { enabled: true });
  const loaded = new Promise((r) => waiters.push({ ev: 'Page.loadEventFired', fn: r }));
  await send('Page.navigate', { url: pathToFileURL(path.resolve(htmlPath)).href });
  await loaded;
  await sleep(Number(opt.wait || 2200));
  if (extra) await evalJs(`(()=>{const s=document.createElement('style');s.textContent=${JSON.stringify(extra)};document.body.appendChild(s);return 1})()`);
  await evalJs(`${FINISH}window.lay(),window.place('latest'),1`);
  const ok = await evalJs(`(async()=>{const last=[...document.querySelectorAll('.rili-markdown-renderer')].pop();const tab=last.querySelector('.sz-tab.t-${TAB} input');if(!tab)return 0;tab.click();await new Promise((r)=>setTimeout(r,700));${FINISH}window.lay();const p=last.querySelector('.sz-page.p-${TAB}')||last.querySelector('.p-${TAB}');const c=document.getElementById('conversation');if(p)c.scrollTop=p.getBoundingClientRect().top-c.getBoundingClientRect().top+c.scrollTop-112;await new Promise((r)=>setTimeout(r,350));return 1})()`);
  if (!ok) { out.push(`${sz.tag}：点不到页签 ${TAB}`); continue; }
  const rows = [];
  for (let i = 0; i < 60; i++) {
    const m = await evalJs(`(${MEASURE})(${i}, ${opt.scroll ? 'true' : 'false'})`);
    if (!m) break;
    rows.push(m);
    if (SHOT.includes('all') || SHOT.includes(m.name)) { await sleep(120); await shot(`${sz.tag}_${TAB}_${m.name}.png`); }
  }
  await evalJs(`(${MEASURE})(999, false)`);
  if (!rows.length) { out.push(`${sz.tag}：这一页没有带小卡的 ${SEL}`); continue; }
  const b = rows[0].body;
  out.push(`\n== ${sz.tag}（视口 ${rows[0].vw}×${rows[0].vh}）页的身子 ${b ? `${b[2]}×${b[3]}，里头的东西高 ${b[4]}` : '没有'}，带小卡的格子 ${rows.length} 个`);
  for (const m of rows) out.push(`  ${String(m.name).padEnd(4, '　')}｜格子在 (${m.cell[0]},${m.cell[1]})｜小卡 ${m.tip[2]}×${m.tip[3]} 在 (${m.tip[0]},${m.tip[1]})${m.body && m.body[5] ? `｜页里滚了 ${m.body[5]}` : ''}｜看得见 ${(m.seen * 100).toFixed(0)}%${m.disp === 'none' ? '（没显出来）' : ''}`);
  const worst = rows.reduce((a, x) => (x.seen < a.seen ? x : a));
  out.push(`  最差：${worst.name} ${(worst.seen * 100).toFixed(0)}%；全看得见（≥97%）的 ${rows.filter((x) => x.seen >= 0.97).length}／${rows.length}`);
}
fs.writeFileSync(path.join(outDir, '小卡.txt'), out.join('\n') + '\n');
console.log(out.join('\n'));
ws.close();
try { proc.kill(); } catch {}
