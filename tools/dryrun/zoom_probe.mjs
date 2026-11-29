// 本地干跑·看立绘放大：render.mjs 出的 页面.html 开起来，把对话框头像、同行页立绘的放大层打开各截一张，
// 再量放大的那张图看得见几成（被队友浮栏、页的淡出遮住的都算看不见）。
// 11-29：玩家截图，手机上立绘放大以后队友浮栏那一排头像压在图上。
// 用法：node tools/dryrun/zoom_probe.mjs <页面.html> <输出目录> [css=加在后头的样式.css] [sizes=390x844m,1920x1080]
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { spawn } from 'node:child_process';
import { pathToFileURL } from 'node:url';

const [htmlPath, outDir, ...rest] = process.argv.slice(2);
const opt = Object.fromEntries(rest.map((a) => { const i = a.indexOf('='); return [a.slice(0, i), a.slice(i + 1)]; }));
const SIZES = (opt.sizes || '390x844m,1920x1080').split(',').map((s) => { const m = /^(\d+)x(\d+)(m?)$/.exec(s.trim()); return { w: +m[1], h: +m[2], mobile: !!m[3], tag: s.trim() }; });
const extra = opt.css ? fs.readFileSync(opt.css, 'utf8') : '';
fs.mkdirSync(outDir, { recursive: true });
const chrome = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', '/usr/bin/google-chrome', '/usr/bin/chromium'].find((p) => fs.existsSync(p));
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'zoomprobe_'));
const proc = spawn(chrome, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files', '--no-first-run', '--remote-debugging-port=0', `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let port = null;
for (let i = 0; i < 200 && !port; i++) { await sleep(100); try { port = fs.readFileSync(path.join(prof, 'DevToolsActivePort'), 'utf8').split(/\s+/)[0].trim(); } catch {} }
const target = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find((t) => t.type === 'page');
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((r) => { ws.onopen = r; });
let seq = 0;
const pending = new Map(), waiters = [];
ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); return; } for (const w of waiters) if (w.ev === m.method) w.fn(m); };
const send = (method, params = {}) => new Promise((r) => { const id = ++seq; pending.set(id, r); ws.send(JSON.stringify({ id, method, params })); });
const evalJs = async (expression) => { const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600)); return r.result?.result?.value; };
const shot = async (name) => { const r = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false }); fs.writeFileSync(path.join(outDir, name), Buffer.from(r.result.data, 'base64')); };
await send('Page.enable');
await send('Runtime.enable');
const FINISH = `document.getAnimations().forEach((a)=>{try{if(a.timeline instanceof DocumentTimeline&&a.effect&&a.effect.getTiming().iterations!==Infinity)a.finish()}catch(e){}});`;
// 放大的图是 summary::after（固定在屏幕正中，宽高照样式算）：照它该在的那一块取点，看点到的是不是那个 summary
const SEEN = `(z) => { const s = z.querySelector('summary'); const cs = getComputedStyle(s, '::after'); const w = parseFloat(cs.width), h = parseFloat(cs.height); if (!w || !h) return { seen: -1 };
  const l = (innerWidth - w) / 2, t = (innerHeight - h) / 2; let seen = 0, all = 0; const cover = {};
  for (let a = 0; a < 9; a++) for (let b = 0; b < 15; b++) { const x = l + (a + .5) * w / 9, y = t + (b + .5) * h / 15; all++; const el = document.elementFromPoint(x, y);
    if (el === s) seen++; else if (el) { const k = (el.className && String(el.className).split(' ')[0]) || el.tagName; cover[k] = (cover[k] || 0) + 1; } }
  return { seen: seen / all, w: Math.round(w), h: Math.round(h), cover }; }`;
const out = [];
for (const sz of SIZES) {
  await send('Emulation.setDeviceMetricsOverride', { width: sz.w, height: sz.h, deviceScaleFactor: 1, mobile: sz.mobile });
  const loaded = new Promise((r) => waiters.push({ ev: 'Page.loadEventFired', fn: r }));
  await send('Page.navigate', { url: pathToFileURL(path.resolve(htmlPath)).href });
  await loaded;
  await sleep(2200);
  if (extra) await evalJs(`(()=>{const s=document.createElement('style');s.textContent=${JSON.stringify(extra)};document.body.appendChild(s);return 1})()`);
  await evalJs(`${FINISH}window.lay(),window.place('latest'),1`);
  // 一、对话框头像
  const a = await evalJs(`(async()=>{const last=[...document.querySelectorAll('.rili-markdown-renderer')].pop();const z=last.querySelector('.sz-say .sz-zoom');if(!z)return null;z.scrollIntoView({block:'center'});z.open=true;await new Promise((r)=>setTimeout(r,500));${FINISH}return (${SEEN})(z)})()`);
  await shot(`${sz.tag}_对话头像放大.png`);
  out.push(`${sz.tag} 对话头像放大：` + (a ? `图 ${a.w}×${a.h}，看得见 ${(a.seen * 100).toFixed(0)}%，压在上头的 ${JSON.stringify(a.cover)}` : '这一条没有对话框'));
  await evalJs(`(()=>{document.querySelectorAll('.sz-zoom[open]').forEach((z)=>{z.open=false});return 1})()`);
  // 二、同行页立绘
  const b = await evalJs(`(async()=>{const last=[...document.querySelectorAll('.rili-markdown-renderer')].pop();const tab=last.querySelector('.sz-tab.t-party input');if(!tab)return null;tab.click();await new Promise((r)=>setTimeout(r,800));${FINISH}window.lay();const z=last.querySelector('.p-party .sz-por .sz-zoom');if(!z)return null;const card=z.closest('.sz-npc');const d=card&&card.closest('details');if(d)d.open=true;z.open=true;await new Promise((r)=>setTimeout(r,500));${FINISH}return (${SEEN})(z)})()`);
  await shot(`${sz.tag}_同行立绘放大.png`);
  out.push(`${sz.tag} 同行立绘放大：` + (b ? `图 ${b.w}×${b.h}，看得见 ${(b.seen * 100).toFixed(0)}%，压在上头的 ${JSON.stringify(b.cover)}` : '同行页没有立绘'));
}
fs.writeFileSync(path.join(outDir, '放大.txt'), out.join('\n') + '\n');
console.log(out.join('\n'));
ws.close();
try { proc.kill(); } catch {}
