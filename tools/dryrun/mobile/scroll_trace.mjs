// 12-05：滑动阅读掉帧量的是画和合成那一侧。载图、手机模拟、CPU 降速，在最新一条回复里用触摸手势往下划，
// 同时录 trace：主线程每帧间隔、样式、排版、绘制（Paint）、光栅化（RasterTask）、图片解码、合成层数。
// 用法：node scroll_trace.mjs <dir1,dir2,…> [降速=4] [划多远=3000] [宽=390] [高=844]
//   dir 是 css 目录（css、css_nofx …），vlist 的 dir= 认；页面照 build_page.mjs 先出好。
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import { spawn } from 'node:child_process';
const here = path.dirname(new URL(import.meta.url).pathname).replace(/^\/([A-Z]:)/, '$1');
const [dirArg = 'css', cpuArg = '4', distArg = '3000', W = '390', H = '844'] = process.argv.slice(2);
const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.json': 'application/json', '.css': 'text/css' };
const srv = http.createServer((q, s) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  const f = path.join(here, u.slice(1));
  if (!path.resolve(f).startsWith(path.resolve(here)) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { s.writeHead(404); s.end(); return; }
  s.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream', 'cache-control': 'no-store', 'access-control-allow-origin': '*' });
  fs.createReadStream(f).pipe(s);
}).listen(0);
const port = srv.address().port;
const chrome = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const prof = fs.mkdtempSync(path.join(here, 'prof_'));
const proc = spawn(chrome, ['--headless=new', '--no-first-run', '--remote-debugging-port=0', `--user-data-dir=${prof}`, '--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist', 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let cport = null;
for (let i = 0; i < 300 && !cport; i++) { await sleep(100); try { cport = fs.readFileSync(path.join(prof, 'DevToolsActivePort'), 'utf8').split(/\s+/)[0].trim(); } catch {} }
const target = (await (await fetch(`http://127.0.0.1:${cport}/json/list`)).json()).find((t) => t.type === 'page');
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((r) => { ws.onopen = r; });
let seq = 0; const pending = new Map(); const traceBuf = []; let traceDone = null; let layers = 0; let layerList = [];
ws.onmessage = (e) => {
  const m = JSON.parse(e.data);
  if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); return; }
  if (m.method === 'Tracing.dataCollected') traceBuf.push(...m.params.value);
  if (m.method === 'Tracing.tracingComplete' && traceDone) traceDone();
  if (m.method === 'LayerTree.layerTreeDidChange') { layerList = (m.params.layers || []).filter((l) => l.drawsContent); layers = layerList.length; }
};
const send = (method, params = {}) => new Promise((r) => { const id = ++seq; pending.set(id, r); ws.send(JSON.stringify({ id, method, params })); });
const ev = async (expression) => { const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 300)); return r.result?.result?.value; };
await send('Page.enable'); await send('Runtime.enable');
const gpu = (await send('SystemInfo.getInfo')).result?.gpu;
console.log('GPU', gpu?.devices?.[0]?.deviceString || '?', '｜合成', gpu?.featureStatus?.gpu_compositing, '｜光栅化', gpu?.featureStatus?.rasterization);
const mob = Number(W) < 640;
const NAMES = { Paint: '绘制', RasterTask: '光栅化', 'Decode Image': '解码', ImageDecodeTask: '解码', UpdateLayoutTree: '样式', Layout: '排版', Layerize: '分层', 'Commit': '提交', PrePaint: '预绘' };
for (const dir of dirArg.split(',')) {
  await send('Emulation.setCPUThrottlingRate', { rate: 1 });
  await send('Emulation.setDeviceMetricsOverride', { width: Number(W), height: Number(H), deviceScaleFactor: mob ? 3 : 1, mobile: mob });
  await send('Emulation.setTouchEmulationEnabled', { enabled: mob, maxTouchPoints: mob ? 5 : 1 });
  await send('Page.navigate', { url: `http://127.0.0.1:${port}/page.html?asis=1&css=x&dir=${dir}` });
  let ok = false;
  for (let i = 0; i < 600 && !ok; i++) { await sleep(100); try { ok = await ev('!!window.__ready'); } catch {} }
  if (!ok) { console.log('没就绪', await ev('JSON.stringify({h: location.href, t: document.body && document.body.innerText.slice(0, 200)})')); continue; }
  await ev('API.toBottom()'); await sleep(1500);
  // 划到最新一条的顶上，把图都等到
  await ev(`(async () => { const c = document.getElementById('conversation'); const els = [...document.querySelectorAll('#list > div')]; const last = els.sort((a, b) => a.offsetTop - b.offsetTop).pop(); c.scrollTop = last.offsetTop + 300; })()`);
  await sleep(6000);
  await send('LayerTree.enable'); await sleep(500);
  if (process.env.INV) {          // 12-05：点一个页签，样式失效追踪按原因、节点分组
    traceBuf.length = 0;
    await send('Tracing.start', { transferMode: 'ReportEvents', traceConfig: { includedCategories: ['devtools.timeline', 'disabled-by-default-devtools.timeline.invalidationTracking'] } });
    await ev(`API.clickTab(${JSON.stringify(process.env.INV)})`); await sleep(500);
    await new Promise((res) => { traceDone = res; send('Tracing.end'); });
    const by = {}, sel = {};
    for (const e of traceBuf) { if (!/InvalidationTracking/.test(e.name)) continue; const d = e.args?.data || {}; const k = e.name.replace('InvalidationTracking', '') + '｜' + (d.reason || d.changedPseudo || d.changedAttribute || d.changedClass || '') ; by[k] = (by[k] || 0) + 1; for (const s of (d.selectors || [])) { const t = String(s.selector || s).slice(0, 90); sel[t] = (sel[t] || 0) + 1; } }
    console.log(JSON.stringify(Object.entries(by).sort((a, b) => b[1] - a[1]).slice(0, 15)));
    console.log(JSON.stringify(Object.entries(sel).sort((a, b) => b[1] - a[1]).slice(0, 15)));
    continue;
  }
  if (process.env.EVAL) { console.log(JSON.stringify(await ev(process.env.EVAL), null, 1)); continue; }          // 12-05：读页面里随便什么（结构、数）
  if (process.env.TAB) {          // 点页签那一下：样式重算碰了多少个元素、各花多少
    await send('Emulation.setCPUThrottlingRate', { rate: Number(cpuArg) });
    for (const k of process.env.TAB.split(',')) {
      traceBuf.length = 0;
      await send('Tracing.start', { transferMode: 'ReportEvents', traceConfig: { includedCategories: ['devtools.timeline', 'disabled-by-default-devtools.timeline', 'blink'] } });
      const r = await ev(`API.clickTab(${JSON.stringify(k)})`); await sleep(400);
      await new Promise((res) => { traceDone = res; send('Tracing.end'); });
      let st = 0, el = 0, lay = 0, pa = 0, inv = 0;
      for (const e of traceBuf) { if (e.ph !== 'X') continue; if (e.name === 'UpdateLayoutTree') { st += e.dur / 1000; el += (e.args?.elementCount ?? e.args?.endData?.elementCount ?? 0); } if (e.name === 'Layout') lay += e.dur / 1000; if (e.name === 'Paint') pa += e.dur / 1000; }
      inv = traceBuf.filter((e) => /StyleInvalidator|ScheduleStyleInvalidationTracking|StyleRecalcInvalidationTracking/.test(e.name)).length;
      console.log(`[${dir}] 点 ${k}：到下一帧 ${Math.round(r?.toFrame || 0)} 毫秒｜样式 ${Math.round(st)} 毫秒，碰了 ${el} 个元素｜排版 ${Math.round(lay)}｜绘制 ${Math.round(pa)}`);
    }
    await send('Emulation.setCPUThrottlingRate', { rate: 1 });
    continue;
  }
  if (process.env.WHO) { await ev("document.getElementById('conversation').scrollTop += 2"); for (let i = 0; i < 80 && !layerList.length; i++) await sleep(100); }
  if (process.env.WHO) {          // 合成层都是谁：照节点的类名数，另记为什么升层
    await send('DOM.getDocument', { depth: 0 });
    const by = {}; let px = 0;
    for (const l of layerList) {
      px += l.width * l.height;
      let k = '(无节点)';
      if (l.backendNodeId) { const d = (await send('DOM.describeNode', { backendNodeId: l.backendNodeId })).result?.node; if (d) { const a = d.attributes || []; const ci = a.indexOf('class'); k = d.nodeName.toLowerCase() + (ci >= 0 ? '.' + a[ci + 1].trim().split(/\s+/).slice(0, 2).join('.') : '') + (d.pseudoType ? '::' + d.pseudoType : ''); } }
      const why = (await send('LayerTree.compositingReasons', { layerId: l.layerId })).result?.compositingReasonIds || [];
      const key = k + '  [' + why.join(',') + ']';
      by[key] = (by[key] || 0) + 1;
    }
    console.log('动画', JSON.stringify(await ev(`(() => { const by = {}; for (const a of document.getAnimations()) { const t = a.effect && a.effect.getComputedTiming ? a.effect.getComputedTiming() : {}; const el = a.effect && a.effect.target; const k = (a.animationName || '?') + '｜' + (t.iterations === Infinity ? '无限' : (t.iterations + '回')) + '｜' + a.playState + '｜' + (el ? el.tagName.toLowerCase() + '.' + String(el.className || '').split(' ')[0] : ''); by[k] = (by[k] || 0) + 1; } return Object.entries(by).sort((a, b) => b[1] - a[1]).slice(0, 30); })()`)));
    console.log('合成层', layerList.length, '个，合计面积约', Math.round(px / 1e6 * 10) / 10, '百万像素（CSS 像素，乘 DPR 平方是真像素）');
    for (const [k, v] of Object.entries(by).sort((a, b) => b[1] - a[1]).slice(0, 25)) console.log('  ', v, k);
  }
  await send('Emulation.setCPUThrottlingRate', { rate: Number(cpuArg) });
  traceBuf.length = 0;
  await send('Tracing.start', { transferMode: 'ReportEvents', traceConfig: { includedCategories: ['devtools.timeline', 'disabled-by-default-devtools.timeline', 'disabled-by-default-devtools.timeline.frame', 'cc', 'viz', 'blink'] } });
  await ev(`window.__gaps = []; (() => { let last = performance.now(); const f = (t) => { window.__gaps.push(t - last); last = t; if (!window.__stop) requestAnimationFrame(f); }; window.__stop = false; requestAnimationFrame(f); })()`);
  const t0 = Date.now();
  await send('Input.synthesizeScrollGesture', { x: Math.round(Number(W) / 2), y: Math.round(Number(H) * 0.75), yDistance: -Number(distArg), speed: 1500, gestureSourceType: mob ? 'touch' : 'mouse', repeatCount: 1 });
  const wall = Date.now() - t0;
  const gaps = await ev('window.__stop = true; window.__gaps.slice(1)');
  await new Promise((r) => { traceDone = r; send('Tracing.end'); });
  await send('Emulation.setCPUThrottlingRate', { rate: 1 });
  const sum = {}; const cnt = {};
  for (const e of traceBuf) { const k = NAMES[e.name]; if (!k || e.ph !== 'X' || !e.dur) continue; sum[k] = (sum[k] || 0) + e.dur / 1000; cnt[k] = (cnt[k] || 0) + 1; }
  const g = gaps.slice().sort((a, b) => a - b);
  const tot = gaps.reduce((a, b) => a + b, 0);
  console.log(`[${dir}] 划了 ${wall} 毫秒，主线程帧 ${gaps.length}，平均每秒 ${(gaps.length / tot * 1000).toFixed(0)} 帧，中位 ${Math.round(g[g.length >> 1])} 毫秒，最长 ${Math.round(g[g.length - 1])}，超过 33 毫秒的 ${gaps.filter((x) => x > 33).length} 帧，超过 50 的 ${gaps.filter((x) => x > 50).length}；画东西的合成层 ${layers}`);
  console.log('   ' + Object.entries(sum).map(([k, v]) => `${k} ${Math.round(v)} 毫秒（${cnt[k]} 回）`).join('，'));
}
ws.close(); proc.kill(); srv.close(); await sleep(500);
try { fs.rmSync(prof, { recursive: true, force: true }); } catch {}
