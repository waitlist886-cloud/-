// 本地干跑·量各页的页头（11-29）：render.mjs 出的 页面.html 开起来，十页一页一页点开，量标题几行、两行隔多少（比字号的 1.15 倍小就是叠字）、
//   返回钮几行、标题和返回钮挤没挤出去、垫在底下的手札的不透明度。四纪的标题长短不一样，各纪的样本各跑一遍。
// 用法：node tools/dryrun/head_probe.mjs <页面.html> <输出目录> [css=加在后头的样式.css] [sizes=320x568m,360x740m,…] [shot=all 或 panel,deed 这几页各截一张] [tag=文件名前缀]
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


const ONE = `async (k) => {
  const last = [...document.querySelectorAll('.rili-markdown-renderer')].pop();
  const tab = last.querySelector('.sz-tab.t-' + k + ' input'); if (!tab) return null;
  tab.click(); await new Promise((r) => setTimeout(r, 650)); ${FINISH} window.lay();
  const p = last.querySelector('.sz-page.p-' + k) || last.querySelector('.p-' + k); if (!p || !p.offsetParent) return null;
  const c = document.getElementById('conversation'); c.scrollTop = p.getBoundingClientRect().top - c.getBoundingClientRect().top + c.scrollTop - 112;
  await new Promise((r) => setTimeout(r, 250));
  const h = p.querySelector('.sz-pane-head'), b = h.querySelector('b'), x = h.querySelector('.sz-x');
  const lines = (el) => { const range = document.createRange(); range.selectNodeContents(el); const tops = new Set(); for (const r of range.getClientRects()) if (r.width > 1) tops.add(Math.round(r.top)); return [...tops].sort((a, b) => a - b); };
  const bl = lines(b), xl = lines(x), cs = getComputedStyle(b), hr = h.getBoundingClientRect(), xr = x.getBoundingClientRect(), br = b.getBoundingClientRect();
  const pr = last.querySelector('.sz-page.sz-prose');
  return { t: b.innerText.trim(), fs: parseFloat(cs.fontSize), n: bl.length, gap: bl.length > 1 ? bl[1] - bl[0] : null, xn: xl.length, hh: Math.round(hr.height), over: Math.round(Math.max(0, xr.right - hr.right, br.right - xr.left)), op: pr ? getComputedStyle(pr).opacity : '-', strip: pr ? Math.round(p.getBoundingClientRect().top - pr.getBoundingClientRect().top) : 0 };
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
  await evalJs(`${FINISH}window.lay(),window.place('latest'),1`);
  out.push(`\n== ${sz.tag}`);
  for (const k of ['panel', 'deed', 'bag', 'estate', 'party', 'news', 'mod', 'map', 'mem', 'war']) {
    const m = await evalJs(`(${ONE})(${JSON.stringify(k)})`);
    if (!m) continue;
    const bad = (m.gap != null && m.gap < m.fs * 1.15) || m.xn > 1 || m.over > 0;
    out.push(`  ${k.padEnd(6)}「${m.t}」${m.fs}px ${m.n} 行${m.gap != null ? `隔 ${m.gap}` : ''}｜返回钮 ${m.xn} 行｜页头高 ${m.hh}${m.over ? `｜挤出 ${m.over}` : ''}｜手札 ${m.op}（高出 ${m.strip}）${bad ? '  ←不对' : ''}`);
    if (opt.shot && opt.shot.split(',').some((q) => q === 'all' || q === k)) await shot(`${TAG}${sz.tag}_头_${k}.png`);
  }
}
fs.writeFileSync(path.join(outDir, `${TAG}页头.txt`), out.join('\n') + '\n');
console.log(out.join('\n'));
ws.close();
try { proc.kill(); } catch {}
