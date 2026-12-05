// 12-05 电脑端打字卡顿：录一段打字的 trace，看每敲一个字是什么让整页的样式要重算。
//   开 invalidationTracking（谁、为什么被标成要重算）和 blink.debug 的 SelectorStats（重算时每条选择器花了多少）。
//   每个字照平台输入框那一侧的改动动一下 DOM（字数那一格的字换掉）。
// 用法：node type_trace.mjs [样式目录=css] [页面=page.html] [敲几个字=6] [降速=4]
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import { spawn } from 'node:child_process';
const here = path.dirname(new URL(import.meta.url).pathname).replace(/^\/([A-Z]:)/, '$1');
const [dir = 'css', page = 'page.html', nArg = '6', cpuArg = '4'] = process.argv.slice(2);
const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.json': 'application/json', '.css': 'text/css' };
const srv = http.createServer((q, s) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  const f = path.join(here, u.slice(1));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { s.writeHead(404); s.end(); return; }
  s.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream', 'cache-control': 'no-store' });
  fs.createReadStream(f).pipe(s);
});
await new Promise((r) => srv.listen(0, '127.0.0.1', r));
const port = srv.address().port;
const prof = fs.mkdtempSync(path.join(here, 'prof_'));
const proc = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe', ['--headless=new', '--hide-scrollbars', '--no-first-run', '--remote-debugging-port=0', `--user-data-dir=${prof}`, '--blink-settings=imagesEnabled=false', 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let cport = null;
for (let i = 0; i < 300 && !cport; i++) { await sleep(100); try { cport = fs.readFileSync(path.join(prof, 'DevToolsActivePort'), 'utf8').split(/\s+/)[0].trim(); } catch {} }
const target = (await (await fetch(`http://127.0.0.1:${cport}/json/list`)).json()).find((t) => t.type === 'page');
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((r) => { ws.onopen = r; });
let seq = 0; const pending = new Map(); const events = []; let traceDone = null;
ws.onmessage = (e) => {
  const m = JSON.parse(e.data);
  if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
  if (m.method === 'Tracing.dataCollected') events.push(...m.params.value);
  if (m.method === 'Tracing.tracingComplete' && traceDone) traceDone();
};
const send = (method, params = {}) => new Promise((r) => { const id = ++seq; pending.set(id, r); ws.send(JSON.stringify({ id, method, params })); });
const ev = async (expression) => { const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); return r.result?.result?.value; };
await send('Page.enable'); await send('Runtime.enable');
await send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 945, deviceScaleFactor: 1, mobile: false });
await send('Page.navigate', { url: `http://127.0.0.1:${port}/${page}?css=x&asis=1&dir=${dir}&mode=virtual&ov=2500` });
for (let i = 0; i < 1200; i++) { await sleep(100); try { if (await ev('!!window.__ready')) break; } catch {} }
console.log('ready'); await sleep(2500);
await ev(`(()=>{const t=document.querySelector('#chat-input');t.focus();const cnt=document.createElement('span');cnt.id='__cnt';t.parentNode.appendChild(cnt);t.addEventListener('input',()=>{cnt.textContent=t.value.length;});return 1})()`);
await send('Emulation.setCPUThrottlingRate', { rate: Number(cpuArg) });
await send('Tracing.start', { transferMode: 'ReportEvents', traceConfig: { includedCategories: ['devtools.timeline', ...(process.env.INV ? ['disabled-by-default-devtools.timeline.invalidationTracking'] : []), ...(process.env.SS ? ['disabled-by-default-blink.debug'] : [])] } });
console.log('tracing'); await sleep(300);
for (let i = 0; i < Number(nArg); i++) { if (process.env.JSMUT) await ev(`document.getElementById('__cnt').textContent='n'+${'${i}'};1`); else await send('Input.insertText', { text: '字' }); await sleep(150); }
console.log('typed'); await sleep(400);
await new Promise((r) => { traceDone = r; send('Tracing.end'); });
console.log('trace events', events.length);
// 样式重算
const rec = events.filter((e) => e.name === 'UpdateLayoutTree' && e.ph === 'X');
console.log('样式重算', rec.length, '次，合计', Math.round(rec.reduce((a, e) => a + (e.dur || 0), 0) / 1000), 'ms；元素', rec.map((e) => e.args?.elementCount ?? e.args?.data?.elementCount).join(','));
// 失效的原因
const cnt = (arr) => { const m = new Map(); for (const k of arr) m.set(k, (m.get(k) || 0) + 1); return [...m.entries()].sort((a, b) => b[1] - a[1]); };
const inv = events.filter((e) => /Invalidation/.test(e.name));
console.log('失效事件', cnt(inv.map((e) => e.name)).slice(0, 10));
const reasons = inv.map((e) => { const d = e.args?.data || {}; return [e.name, d.reason || '', d.changedClass || d.changedId || d.changedAttribute || d.changedPseudo || '', d.nodeName || ''].join(' | '); });
console.log('原因（前 30）'); for (const [k, v] of cnt(reasons).slice(0, 30)) console.log(String(v).padStart(6), k);
const sels = inv.flatMap((e) => (e.args?.data?.invalidationList || []).flatMap((x) => (x.selectors || []).map((s) => (s.selector || s).toString())));
if (sels.length) { console.log('失效集里的选择器（前 20）'); for (const [k, v] of cnt(sels).slice(0, 20)) console.log(String(v).padStart(6), k.slice(0, 160)); }
const recalcReasons = events.filter((e) => e.name === 'StyleRecalcInvalidationTracking').map((e) => e.args?.data?.reason || '');
console.log('标成要重算的原因', cnt(recalcReasons).slice(0, 10));
// 选择器统计
const ss = events.filter((e) => e.name === 'SelectorStats');
const agg = new Map();
for (const e of ss) for (const r of (e.args?.selector_stats?.selector_timings || [])) {
  const k = r.selector; const o = agg.get(k) || { t: 0, att: 0, mat: 0 }; o.t += r.elapsed || r['elapsed (us)'] || 0; o.att += r.match_attempts || 0; o.mat += r.match_count || 0; agg.set(k, o);
}
if (agg.size) {
  console.log('选择器统计（按耗时，前 25）');
  for (const [k, o] of [...agg.entries()].sort((a, b) => b[1].t - a[1].t).slice(0, 25)) console.log(String(Math.round(o.t)).padStart(8), 'us', String(o.att).padStart(8), '次试', String(o.mat).padStart(6), '中', k.slice(0, 150));
}
fs.writeFileSync(path.join(here, 'type_trace.json'), JSON.stringify(events.filter((e) => /Invalidation|UpdateLayoutTree|SelectorStats/.test(e.name))));
ws.close(); proc.kill(); srv.close();
await sleep(400);
try { fs.rmSync(prof, { recursive: true, force: true }); } catch {}
