// 量：node perf.mjs <配置.json> <输出.json>
// 配置是一组 {label, css, w, h, mobile, cpu, mode, onelink, ov, scroll, tabs}
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import os from 'node:os';
import { spawn } from 'node:child_process';
const here = path.dirname(new URL(import.meta.url).pathname).replace(/^\/([A-Z]:)/, '$1');
const [cfgFile, outFile] = process.argv.slice(2);
const cfgs = JSON.parse(fs.readFileSync(cfgFile, 'utf8'));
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
const proc = spawn(chrome, ['--headless=new', '--hide-scrollbars', '--no-first-run', '--remote-debugging-port=0', `--user-data-dir=${prof}`, '--blink-settings=imagesEnabled=false', 'about:blank'], { stdio: 'ignore' });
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
const metrics = async () => Object.fromEntries((await send('Performance.getMetrics')).result.metrics.map((m) => [m.name, m.value]));
const dm = (a, b) => ({ style: Math.round((b.RecalcStyleDuration - a.RecalcStyleDuration) * 1000), layout: Math.round((b.LayoutDuration - a.LayoutDuration) * 1000), script: Math.round((b.ScriptDuration - a.ScriptDuration) * 1000), task: Math.round((b.TaskDuration - a.TaskDuration) * 1000), styleN: b.RecalcStyleCount - a.RecalcStyleCount, layoutN: b.LayoutCount - a.LayoutCount });
await send('Page.enable'); await send('Runtime.enable'); await send('Performance.enable', { timeDomain: 'timeTicks' }); await send('Network.enable');
const out = [];
for (const c of cfgs) {
  for (let rep = 0; rep < (c.reps || 1); rep++) {
    await send('Emulation.setDeviceMetricsOverride', { width: c.w, height: c.h, deviceScaleFactor: c.mobile ? 3 : 1, mobile: !!c.mobile });
    await send('Emulation.setTouchEmulationEnabled', { enabled: !!c.mobile, maxTouchPoints: c.mobile ? 5 : 1 });
    await send('Emulation.setCPUThrottlingRate', { rate: 1 });
    await send('Network.clearBrowserCache');
    await send('Page.navigate', { url: 'about:blank' }); await sleep(300);
    await send('Emulation.setCPUThrottlingRate', { rate: c.cpu || 1 });
    const m0 = await metrics();
    const q = new URLSearchParams({ css: c.css, mode: c.mode || 'virtual', ov: String(c.ov ?? 2500), onelink: c.onelink ? '1' : '0', nopane: c.nopane ? '1' : '0', ...(c.pc ? { pc: c.pc } : {}), ...(c.asis ? { asis: '1' } : {}), ...(c.gate ? { gate: '1' } : {}), ...(c.dir ? { dir: c.dir } : {}), ...(c.lite ? { lite: '1' } : {}), ...(c.rules ? { rules: c.rules } : {}) });
    const tNav = Date.now();
    await send('Page.navigate', { url: `http://127.0.0.1:${port}/${c.page || 'page.html'}?${q}` });
    let ok = false;
    for (let i = 0; i < 1200 && !ok; i++) { await sleep(100); try { ok = await ev('!!window.__ready'); } catch {} }
    const wall = Date.now() - tNav;
    const m1 = await metrics();
    const info = await ev(`({T:API.T,nodes:API.nodes(),mounted:API.mounted(),per:API.perMsgNodes(),rx:API.stats.rxMs,mounts:API.stats.mounts,tabs:API.tabs()})`);
    if (c.dbgFile) c.dbg = fs.readFileSync(path.join(here, c.dbgFile), "utf8");
    if (c.dbg) console.log("DBG", JSON.stringify(await ev(c.dbg)));
    const res = { label: c.label, rep, wallToReady: wall, T: Object.fromEntries(Object.entries(info.T).map(([k, v]) => [k, Math.round(v)])), load: dm(m0, m1), nodes: info.nodes, mounted: info.mounted, perMsgNodes: info.per, rxMs: Math.round(info.rx), firstMounts: info.mounts.map((x) => Math.round(x.ms)), tabs: info.tabs };
    await sleep(1500);
    { const a = await metrics(); await sleep(3000); const b = await metrics(); res.idle = dm(a, b); }
    // 12-05 打字：照平台输入框那一侧的改动（字数、自动长高、有字没字的类）每敲一个字动一下 DOM，量样式重算和敲字到下一帧画出来的延迟。c.type＝敲几个字，c.noanim＝先把一直循环的动画停掉
    if (c.type) {
      if (c.noanim) await ev(`(()=>{for(const a of document.getAnimations()){const t=a.effect&&a.effect.getTiming();if(t&&t.iterations===Infinity)a.cancel();}return 1})()`);
      await ev(`(()=>{const t=document.querySelector('#chat-input');t.focus();window.__lat=[];const cnt=document.createElement('span');cnt.id='__cnt';t.parentNode.appendChild(cnt);
        const M=${JSON.stringify(c.mut ?? 'tsc')};
        t.addEventListener('input',()=>{const s=performance.now();if(M.includes('t'))cnt.textContent=t.value.length;if(M.includes('s')){t.style.height='auto';t.style.height=t.scrollHeight+'px';}if(M.includes('c'))t.parentNode.classList.toggle('has-text',t.value.length%2===1);
          requestAnimationFrame(()=>requestAnimationFrame(()=>window.__lat.push(performance.now()-s)));});return 1})()`);
      const a = await metrics();
      for (let i = 0; i < c.type; i++) { await send('Input.insertText', { text: '字' }); await sleep(c.gap || 60); }
      await sleep(600);
      const b = await metrics();
      const lat = (await ev('window.__lat')).sort((x, y) => x - y);
      const d = dm(a, b);
      res.type = { n: c.type, ...d, stylePerKey: +(d.style / c.type).toFixed(1), p50: Math.round(lat[Math.floor(lat.length * 0.5)]), p95: Math.round(lat[Math.floor(lat.length * 0.95)]), max: Math.round(lat[lat.length - 1]) };
      console.log('TYPE', JSON.stringify({ label: c.label, ...res.type }));
    }
    // 页签
    if (c.tabs !== false) {
      res.tabSw = [];
      const want = (c.tabList || ['panel', 'deed', 'bag', 'party', 'map', 'prose']).filter((k) => info.tabs.includes(k));
      for (const k of want) {
        const a = await metrics();
        const r = await ev(`API.clickTab(${JSON.stringify(k)})`);
        const b = await metrics();
        res.tabSw.push({ k, ms: r && Math.round(r.toFrame), ...dm(a, b) });
        await sleep(300);
      }
    }
    if (c.stream) { await ev('API.toBottom()'); await sleep(300); const a = await metrics(); const st = await ev('API.stream(10)'); const b = await metrics(); res.stream = { steps: st, ...dm(a, b) }; await ev('API.toBottom()'); await sleep(500); }
    // 滚动：从底往上滚六屏
    if (c.scroll !== false) {
      await ev('API.toBottom()'); await sleep(500);
      const a = await metrics();
      const r = await ev(`API.scroll(${c.h * 6}, ${Math.round(c.h / 30)})`);
      const b = await metrics();
      const g = r.gaps.slice(1).sort((x, y) => x - y);
      const sum = r.gaps.reduce((x, y) => x + y, 0);
      res.scroll = { frames: r.gaps.length, totalMs: Math.round(sum), fps: +(r.gaps.length / sum * 1000).toFixed(1), p50: Math.round(g[Math.floor(g.length * 0.5)]), p95: Math.round(g[Math.floor(g.length * 0.95)]), max: Math.round(g[g.length - 1]), over50: g.filter((x) => x > 50).length, over100: g.filter((x) => x > 100).length, mounts: r.mounts.length, mountAvg: r.mounts.length ? Math.round(r.mounts.filter((x) => x.kind === 'ai').reduce((x, y) => x + y.ms, 0) / Math.max(1, r.mounts.filter((x) => x.kind === 'ai').length)) : 0, mountRxAvg: r.mounts.length ? Math.round(r.mounts.filter((x) => x.kind === 'ai').reduce((x, y) => x + y.rx, 0) / Math.max(1, r.mounts.filter((x) => x.kind === 'ai').length)) : 0, ...dm(a, b) };
    }
    out.push(res);
    console.log(JSON.stringify({ label: res.label, rep, wall: res.wallToReady, idle: res.idle, T: res.T, load: res.load, nodes: res.nodes, mounted: res.mounted, rx: res.rxMs, fm: res.firstMounts, tabSw: res.tabSw, stream: res.stream, scroll: res.scroll }));
    fs.writeFileSync(outFile, JSON.stringify(out, null, 1));
  }
}
ws.close(); proc.kill(); srv.close();
await sleep(500);
try { fs.rmSync(prof, { recursive: true, force: true }); } catch {}
