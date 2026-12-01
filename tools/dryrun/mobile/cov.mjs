// 样式覆盖：手机尺寸（不降速）把三十条回复一条条滚过去，每条把各页签、details、勾选框都点一遍，记哪些规则用上了；
// 出 css/used.css（只留用上的规则和 @keyframes、@font-face），当“照手机重写一份小样式”的下限估计
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import { spawn } from 'node:child_process';
import { flat, join } from './cssparse.mjs';
const here = path.dirname(new URL(import.meta.url).pathname).replace(/^\/([A-Z]:)/, '$1');
const W = Number(process.argv[2] || 390), H = Number(process.argv[3] || 844);
const srv = http.createServer((q, s) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  const f = path.join(here, u.startsWith('/css/') ? 'css' : '', u.startsWith('/css/') ? u.slice(5) : u.slice(1));
  if (!fs.existsSync(f)) { s.writeHead(404); s.end(); return; }
  s.writeHead(200, { 'content-type': f.endsWith('.css') ? 'text/css' : f.endsWith('.js') ? 'text/javascript' : f.endsWith('.json') ? 'application/json' : 'text/html; charset=utf-8' });
  fs.createReadStream(f).pipe(s);
});
await new Promise((r) => srv.listen(0, '127.0.0.1', r));
const port = srv.address().port;
const prof = fs.mkdtempSync(path.join(here, 'prof_'));
const proc = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe', ['--headless=new', '--no-first-run', '--remote-debugging-port=0', `--user-data-dir=${prof}`, '--blink-settings=imagesEnabled=false', 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let cport = null;
for (let i = 0; i < 300 && !cport; i++) { await sleep(100); try { cport = fs.readFileSync(path.join(prof, 'DevToolsActivePort'), 'utf8').split(/\s+/)[0].trim(); } catch {} }
const target = (await (await fetch(`http://127.0.0.1:${cport}/json/list`)).json()).find((t) => t.type === 'page');
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((r) => { ws.onopen = r; });
let seq = 0; const pending = new Map(); const sheets = [];
ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } if (m.method === 'CSS.styleSheetAdded') sheets.push(m.params.header); };
const send = (method, params = {}) => new Promise((r) => { const id = ++seq; pending.set(id, r); ws.send(JSON.stringify({ id, method, params })); });
const ev = async (expression) => (await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true })).result?.result?.value;
await send('Page.enable'); await send('Runtime.enable'); await send('DOM.enable'); await send('CSS.enable');
await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 2, mobile: W < 900 });
await send('CSS.startRuleUsageTracking');
await send('Page.navigate', { url: `http://127.0.0.1:${port}/page.html?css=base.css&ov=900` });
for (let i = 0; i < 600; i++) { await sleep(100); if (await ev('!!window.__ready')) break; }
// 从底往上一屏一屏滚，每屏把挂着的回复里能点的都点一遍
const POKE = `(async()=>{const fr=()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));let n=0;
window.__seen=window.__seen||new Set();for(const m of document.querySelectorAll('.rili-markdown-renderer')){const key=m.textContent.slice(0,300);if(window.__seen.has(key))continue;window.__seen.add(key);
  for(const d of m.querySelectorAll('details')){d.open=!d.open;await fr();n++}
  for(const t of m.querySelectorAll('.sz-tab input')){t.click();await fr();n++;
    let cc=0;for(const c of m.querySelectorAll('input[type=checkbox],input[type=radio]:not([name=sz-tab])')){if(cc<6&&c.closest('.sz-page')&&c.offsetParent!==null){cc++;c.click();await fr();n++;c.click();}}
  }
  const p=m.querySelector('.sz-tab.t-prose input');if(p)p.click();
  for(const c of m.querySelectorAll('.sz-pf input')){c.click();await fr();c.click();n++}
}return n})()`;
let pokes = 0;
const total = await ev('document.getElementById("list").offsetHeight');
for (let y = total; y > -H; y -= H * 0.8) {
  await ev(`document.getElementById('conversation').scrollTop=${y};1`);
  await sleep(250);
  pokes += await ev(POKE);
}
const usage = (await send('CSS.stopRuleUsageTracking')).result.ruleUsage;
const base = fs.readFileSync(path.join(here, 'base.css'), 'utf8');
const ids = new Set(sheets.filter((h) => /base\.css/.test(h.sourceURL)).map((h) => h.styleSheetId));
const usedTxt = new Set();
for (const u of usage) if (u.used && ids.has(u.styleSheetId)) usedTxt.add(base.slice(u.startOffset, u.endOffset).replace(/\s+/g, ' ').trim());
const R = flat(base);
const keep = R.filter((r) => r.at || usedTxt.has(r.text.replace(/\s+/g, ' ').trim()));
const css = join(keep);
fs.writeFileSync(path.join(here, 'css', `used_${W}.css`), css);
console.log('pokes', pokes, 'usage entries', usage.length, 'used', usedTxt.size, 'rules kept', keep.length, '/', R.length, (css.length / 1024).toFixed(0) + 'KB');
ws.close(); proc.kill(); srv.close();
