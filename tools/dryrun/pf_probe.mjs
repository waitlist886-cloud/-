// 本地干跑·量手机上的队友浮栏：render.mjs 出的 页面.html 按手机尺寸开起来，量浮栏占几行、多高、压住正文多少，
// 再把每一位的小牌点开，量弹出来的小卡看得见几成（照点取 elementFromPoint）。
// 11-29：玩家截图里七位同行的浮栏折成三排，跟着滚的时候压在正文上。往后动浮栏在窄屏上的样子，拿这一支量一遍。
// 用法：node tools/dryrun/pf_probe.mjs <页面.html> <输出目录> [css=加在后头的样式.css] [sizes=390x844,360x740,430x932] [scroll=400 先往下滚这么多再量]
//   出：每个尺寸一段，浮栏的宽高和行数、正文头一行离浮栏底多远，每一位小卡看得见几成；截图 pf_<尺寸>.png、pf_<尺寸>_<名字>.png。
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { spawn } from 'node:child_process';
import { pathToFileURL } from 'node:url';

const [htmlPath, outDir, ...rest] = process.argv.slice(2);
if (!htmlPath || !outDir) { console.log('用法：node tools/dryrun/pf_probe.mjs <页面.html> <输出目录> [css=] [sizes=] [scroll=]'); process.exit(1); }
const opt = Object.fromEntries(rest.map((a) => { const i = a.indexOf('='); return [a.slice(0, i), a.slice(i + 1)]; }));
const SIZES = (opt.sizes || '390x844,360x740,430x932').split(',').map((s) => { const m = /^(\d+)x(\d+)$/.exec(s.trim()); return { w: +m[1], h: +m[2], tag: s.trim() }; });
const extra = opt.css ? fs.readFileSync(opt.css, 'utf8') : '';
fs.mkdirSync(outDir, { recursive: true });

const chrome = opt.chrome || ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', '/usr/bin/google-chrome', '/usr/bin/chromium'].find((p) => fs.existsSync(p));
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'pfprobe_'));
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

// 浮栏本身：宽高、几行（照小牌的 top 数）、看得见的小牌几个
const BAR = `(() => {
  const last = [...document.querySelectorAll('.rili-markdown-renderer')].pop();
  const pf = last.querySelector('.sz-pf'), box = last.querySelector('.sz-pf-in');
  if (!pf || getComputedStyle(pf).display === 'none') return null;
  const chips = [...pf.querySelectorAll('.sz-pfc')].filter((c) => c.offsetParent);
  const tops = [...new Set(chips.map((c) => Math.round(c.getBoundingClientRect().top)))];
  const r = box.getBoundingClientRect();
  const inView = chips.filter((c) => { const q = c.getBoundingClientRect(); return q.left >= r.left - 1 && q.right <= r.right + 1; }).length;
  return { n: chips.length, rows: tops.length, bar: [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)], inView, scrollW: box.scrollWidth, clientW: box.clientWidth, pos: getComputedStyle(pf).position, vw: innerWidth };
})()`;
// 第 i 位：点开，量小卡
const CARD = `(async (i) => {
  const last = [...document.querySelectorAll('.rili-markdown-renderer')].pop();
  const chips = [...last.querySelectorAll('.sz-pf .sz-pfc')].filter((c) => c.offsetParent);
  for (const c of chips) { const x = c.querySelector(':scope>input'); if (x) x.checked = false; }
  const c = chips[i];
  if (!c) return null;
  c.scrollIntoView({ block: 'nearest', inline: 'center' });
  c.querySelector(':scope>input').checked = true;
  await new Promise((r) => setTimeout(r, 250));
  const k = c.querySelector('.sz-pfk');
  const cs = getComputedStyle(k), r = k.getBoundingClientRect();
  let all = 0, seen = 0;
  for (let x = r.left + 3; x < r.right; x += 12) for (let y = r.top + 3; y < r.bottom; y += 12) {
    all++;
    if (x < 0 || y < 0 || x >= innerWidth || y >= innerHeight) continue;
    const e = document.elementFromPoint(x, y);
    if (e && (e === k || k.contains(e))) seen++;
  }
  return { name: (c.querySelector('.sz-pfa') || {}).dataset?.n || String(i), disp: cs.display, card: [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)], seen: all ? seen / all : 0 };
})`;

const out = [];
for (const sz of SIZES) {
  await send('Emulation.setDeviceMetricsOverride', { width: sz.w, height: sz.h, deviceScaleFactor: 1, mobile: true });
  await send('Emulation.setFocusEmulationEnabled', { enabled: true });
  const loaded = new Promise((r) => waiters.push({ ev: 'Page.loadEventFired', fn: r }));
  await send('Page.navigate', { url: pathToFileURL(path.resolve(htmlPath)).href });
  await loaded;
  await sleep(Number(opt.wait || 2200));
  if (extra) await evalJs(`(()=>{const s=document.createElement('style');s.textContent=${JSON.stringify(extra)};document.body.appendChild(s);return 1})()`);
  await evalJs(`${FINISH}window.lay(),window.place('latest'),1`);
  if (opt.scroll) await evalJs(`(()=>{const c=document.getElementById('conversation');c.scrollTop+=${Number(opt.scroll)};return 1})()`);
  await sleep(300);
  const b = await evalJs(BAR);
  if (!b) { out.push(`${sz.tag}：这一条回复没有浮栏（没有同行的人）`); continue; }
  await shot(`pf_${sz.tag}.png`);
  out.push(`\n== ${sz.tag}（视口宽 ${b.vw}）浮栏 ${b.pos}，${b.n} 位，排成 ${b.rows} 行，${b.bar[2]}×${b.bar[3]} 在 (${b.bar[0]},${b.bar[1]})，一眼看得全的 ${b.inView} 位${b.scrollW > b.clientW + 1 ? `（别的横着划，里头宽 ${b.scrollW}）` : ''}`);
  let worst = 1;
  for (let i = 0; i < b.n; i++) {
    const m = await evalJs(`(${CARD})(${i})`);
    if (!m) break;
    worst = Math.min(worst, m.seen);
    out.push(`  ${String(m.name).padEnd(8, '　')}｜小卡 ${m.card[2]}×${m.card[3]} 在 (${m.card[0]},${m.card[1]})｜看得见 ${(m.seen * 100).toFixed(0)}%${m.disp === 'none' ? '（没显出来）' : ''}`);
    if (i === 1 || i === b.n - 1) { await sleep(120); await shot(`pf_${sz.tag}_${m.name}.png`); }
  }
  out.push(`  最差 ${(worst * 100).toFixed(0)}%`);
}
fs.writeFileSync(path.join(outDir, '浮栏.txt'), out.join('\n') + '\n');
console.log(out.join('\n'));
ws.close();
try { proc.kill(); } catch {}
try { fs.rmSync(prof, { recursive: true, force: true }); } catch {}
