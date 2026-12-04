// 12-05：手机上一屏回复点开几页以后，载了哪些图、解码以后各占多少内存（宽×高×4），连同 JS 堆和节点数
// 用法：node mem_probe.mjs [页签,页签…] [宽 高]
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import os from 'node:os';
import { spawn } from 'node:child_process';
const here = path.dirname(new URL(import.meta.url).pathname).replace(/^\/([A-Z]:)/, '$1');
const [tabArg, W = 390, H = 844] = process.argv.slice(2);

const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.json': 'application/json', '.css': 'text/css' };
const srv = http.createServer((q, s) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  const f = path.join(here, u.startsWith('/css/') ? 'css' : '', u.startsWith('/css/') ? u.slice(5) : u.slice(1));
  if (!fs.existsSync(f)) { s.writeHead(404); s.end(); return; }
  s.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream', 'cache-control': u.startsWith('/css/') ? 'max-age=31536000' : 'no-store', 'access-control-allow-origin': '*' });
  fs.createReadStream(f).pipe(s);
});
await new Promise((r) => srv.listen(0, '127.0.0.1', r));
const port = srv.address().port;
const chrome = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const prof = fs.mkdtempSync(path.join(here, 'prof_'));
const proc = spawn(chrome, ['--headless=new', '--hide-scrollbars', '--no-first-run', '--remote-debugging-port=0', `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let cport = null;
for (let i = 0; i < 300 && !cport; i++) { await sleep(100); try { cport = fs.readFileSync(path.join(prof, 'DevToolsActivePort'), 'utf8').split(/\s+/)[0].trim(); } catch {} }
const target = (await (await fetch(`http://127.0.0.1:${cport}/json/list`)).json()).find((t) => t.type === 'page');
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((r) => { ws.onopen = r; });
let seq = 0; const pending = new Map();
ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } };
const send = (method, params = {}) => new Promise((r) => { const id = ++seq; pending.set(id, r); ws.send(JSON.stringify({ id, method, params })); });
const ev = async (expression) => { const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 400)); return r.result?.result?.value; };
await send('Page.enable'); await send('Runtime.enable');
const mob = Number(W) < 640;
await send('Emulation.setDeviceMetricsOverride', { width: Number(W), height: Number(H), deviceScaleFactor: mob ? 3 : 1, mobile: mob });
await send('Page.navigate', { url: `http://127.0.0.1:${port}/page.html?asis=1&css=x` });
let ok = false;
for (let i = 0; i < 600 && !ok; i++) { await sleep(100); try { ok = await ev('!!window.__ready'); } catch {} }
await ev('API.toBottom()'); await sleep(4000);
const snap = async (tag) => {
  const r = await ev(`(async () => {
    const urls = [...new Set(performance.getEntriesByType('resource').filter((e) => /\\.(webp|png|jpe?g|gif|avif)(\\?|$)/i.test(e.name)).map((e) => e.name))];
    const out = [];
    for (const u of urls) { const im = new Image(); im.src = u; try { await im.decode(); } catch (e) {} out.push({ u: u.split('/').slice(-2).join('/'), w: im.naturalWidth, h: im.naturalHeight, kb: Math.round((performance.getEntriesByName(u)[0] || {}).encodedBodySize / 1024) }); }
    return { imgs: out, nodes: document.getElementsByTagName('*').length, heap: performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1048576) : null };
  })()`);
  const dec = r.imgs.reduce((a, x) => a + x.w * x.h * 4, 0);
  console.log(`${tag}：图 ${r.imgs.length} 张，下载 ${Math.round(r.imgs.reduce((a, x) => a + (x.kb || 0), 0) / 1024)} MB，解码约 ${Math.round(dec / 1048576)} MB；节点 ${r.nodes}；JS 堆 ${r.heap} MB`);
  return r;
};
await snap('只看正文');
let last;
for (const k of (tabArg || 'panel,deed,bag,party,map').split(',')) { await ev(`API.clickTab(${JSON.stringify(k)})`); await sleep(3500); last = await snap('点开 ' + k + ' 以后'); }
last.imgs.sort((a, b) => b.w * b.h - a.w * a.h);
console.log('解码最大的十二张：'); for (const x of last.imgs.slice(0, 12)) console.log(`  ${x.w}×${x.h}  ${Math.round(x.w * x.h * 4 / 1048576)} MB  (${x.kb} KB)  ${x.u}`);
ws.close(); proc.kill(); srv.close(); await sleep(500);
try { fs.rmSync(prof, { recursive: true, force: true }); } catch {}
