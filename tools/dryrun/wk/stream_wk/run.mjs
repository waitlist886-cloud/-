// 跑：ENGINE=webkit|chrome node run.mjs <出结果.json> [step=40 每步多少字] [prev=0] [mode=react|html] [from=0] [imgs=1 让图照常取] [w=390 h=844] [nolink=1] [dir=css]
// 逐步把最新一条回复从头喂到尾（照平台流式），记每一步：正则、React、排版各多久，页面增删了多少节点，link 重挂了几回，内核有没有崩。
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import { execSync } from 'node:child_process';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const pw = require('playwright');
const here = path.dirname(new URL(import.meta.url).pathname).replace(/^\/([A-Z]:)/, '$1');
const [outFile, ...rest] = process.argv.slice(2);
const opt = Object.fromEntries(rest.map((a) => { const i = a.indexOf('='); return [a.slice(0, i), a.slice(i + 1)]; }));
const ENGINE = process.env.ENGINE || 'webkit';
const STEP = Number(opt.step || 40), W = Number(opt.w || 390), H = Number(opt.h || 844);
const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.json': 'application/json', '.css': 'text/css' };
const srv = http.createServer((q, s) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  const f = path.join(here, u.slice(1));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { s.writeHead(404); s.end(); return; }
  s.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream', 'cache-control': u.startsWith('/css') ? 'max-age=31536000' : 'no-store', 'access-control-allow-origin': '*' });
  fs.createReadStream(f).pipe(s);
});
await new Promise((r) => srv.listen(0, '127.0.0.1', r));
const port = srv.address().port;
const browser = ENGINE === 'webkit' ? await pw.webkit.launch() : await pw.chromium.launch({ channel: 'chrome', args: ['--hide-scrollbars'] });
const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: opt.dpr ? Number(opt.dpr) : (W < 640 ? 3 : 1), isMobile: W < 640, hasTouch: W < 640, userAgent: W < 640 ? 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1' : undefined });
const page = await ctx.newPage();
let crashed = false; const logs = [];
page.on('crash', () => { crashed = true; console.log('!!! 页面崩了'); });
page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') logs.push(m.type() + ' ' + m.text().slice(0, 200)); });
page.on('pageerror', (e) => logs.push('pageerror ' + String(e).slice(0, 300)));
if (opt.imgs !== '1') await page.route(/\.(webp|png|jpe?g|gif|avif)(\?|$)/i, (r) => r.abort());
const q = new URLSearchParams({ prev: opt.prev || '0', mode: opt.mode || 'react', ...(opt.nolink ? { nolink: '1' } : {}), ...(opt.dir ? { dir: opt.dir } : {}), ...(opt.rules ? { rules: opt.rules } : {}), ...(opt.xcss ? { xcss: opt.xcss } : {}), ...(opt.gate ? { gate: opt.gate } : {}), ...(opt.reorder ? { reorder: opt.reorder } : {}), ...(opt.nomap ? { nomap: opt.nomap } : {}) });
await page.goto(`http://127.0.0.1:${port}/page.html?${q}`);
await page.waitForFunction('window.__ready', null, { timeout: 120000 });
const info = await page.evaluate('({bad:API.bad,len:API.len,nrules:API.nrules})');
console.log(ENGINE, browser.version(), JSON.stringify(info), 'step', STEP);
const full = JSON.parse(fs.readFileSync(path.join(here, 'msgs.json'), 'utf8')).pop();
const secOf = (n) => { const s = full.slice(0, n); const i = s.lastIndexOf('\n§'); const j = i < 0 ? (s.startsWith('§') ? 0 : -1) : i + 1; if (j < 0) return '(头)'; const m = s.slice(j).match(/^§[^｜\n]*/); const base = m ? m[0] : '§?'; return base; };
const mem = () => {
  if (ENGINE !== 'webkit') return null;
  try {
    const out = execSync('tasklist /FI "IMAGENAME eq WebKitWebProcess.exe" /FO CSV /NH', { encoding: 'utf8' });
    return out.split('\n').filter((l) => l.includes('WebKitWebProcess')).map((l) => Number((l.split('","')[4] || '').replace(/[^0-9]/g, '')) / 1024).map((x) => Math.round(x));
  } catch { return null; }
};
await page.evaluate('API.timed(true)');
const rows = []; const t0 = Date.now();
const FROM = Number(opt.from || 0);
for (let n = Math.max(STEP, FROM); ; n += STEP) {
  const nn = Math.min(n, info.len);
  let r;
  try { r = await page.evaluate((k) => API.step(k), nn); } catch (e) { console.log('这一步出错', nn, String(e).slice(0, 200)); break; }
  r.sec = secOf(nn);
  if (rows.length % Number(opt.memEvery || 25) === 0) r.mem = mem();
  rows.push(r);
  if (crashed) break;
  if (nn >= info.len || (opt.to && nn >= Number(opt.to))) break;
}
const wall = Date.now() - t0;
const slow = crashed ? [] : await page.evaluate('API.slowRules(10)');
const vis = crashed ? [] : await page.evaluate('API.visible()');
const imgs = crashed ? [] : await page.evaluate('API.imgs()');
fs.writeFileSync(outFile, JSON.stringify({ engine: ENGINE, version: browser.version(), opt, info, wall, crashed, rows, slow, vis, imgs, logs: [...new Set(logs)].slice(0, 30) }, null, 1));
// 摘要：按记录段合计
const by = new Map();
for (const r of rows) { const k = r.sec; const o = by.get(k) || { n: 0, rx: 0, react: 0, layout: 0, frame: 0, maxFrame: 0, add: 0, rem: 0, linkAdd: 0, loads: 0, nodes: 0 }; o.n++; o.rx += r.rx; o.react += r.react; o.layout += r.layout; o.frame += r.frame; o.maxFrame = Math.max(o.maxFrame, r.frame); o.add += r.add; o.rem += r.rem; o.linkAdd += r.linkAdd; o.loads += r.loads; o.nodes = r.nodes; by.set(k, o); }
console.log('段\t步数\t正则均\tReact均\t排版均\t一步均\t一步最慢\t增节点\t删节点\tlink重挂\t样式载入\t末了节点');
for (const [k, o] of by) console.log([k, o.n, (o.rx / o.n).toFixed(0), (o.react / o.n).toFixed(0), (o.layout / o.n).toFixed(0), (o.frame / o.n).toFixed(0), o.maxFrame.toFixed(0), o.add, o.rem, o.linkAdd, o.loads, o.nodes].join('\t'));
const tot = rows.reduce((a, r) => ({ frame: a.frame + r.frame, add: a.add + r.add, rem: a.rem + r.rem, linkAdd: a.linkAdd + r.linkAdd, loads: a.loads + r.loads }), { frame: 0, add: 0, rem: 0, linkAdd: 0, loads: 0 });
console.log(`合计 ${rows.length} 步，墙上 ${(wall / 1000).toFixed(1)} 秒，页内 ${(tot.frame / 1000).toFixed(1)} 秒；增 ${tot.add} 删 ${tot.rem} 节点；link 重挂 ${tot.linkAdd} 回，样式载入 ${tot.loads} 回；崩了 ${crashed}`);
const mm = rows.filter((r) => r.mem && r.mem.length).map((r) => Math.max(...r.mem)); console.log('内存（WebKit 网页进程，MB）：最高', Math.max(0, ...mm), '末了', mm[mm.length - 1], '｜', rows.filter((r) => r.mem).map((r) => r.n + ':' + JSON.stringify(r.mem)).join(' '));
console.log('最慢的规则：', slow.slice(0, 6).map((s) => `#${s.i} ${s.ms}ms ${s.name}`).join('｜'));
if (logs.length) console.log('控制台：', [...new Set(logs)].slice(0, 8).join('\n'));
await browser.close(); srv.close();
