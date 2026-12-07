// 本地干跑·照元素截图：render.mjs 出的 页面.html 开起来，把最新一条回复里的某几样东西（照选择器）一样截一张，整块截全，不管它比一屏高多少。
// 12-07 做模组「结算」时写的（结算卡在正文底下，比一屏高，render.mjs 的整屏截图只截得到一截）。
// 用法：node tools/dryrun/el_shot.mjs <页面.html> <输出目录> sel=.js-box,.js-gear [sizes=1920x1080,390x844m] [wait=毫秒] [pad=像素] [mid=1 动画播到一半也截一张]
//   出：<输出目录>/<尺寸>_<第几个选择器>_<第几个>.png，另印每一样的宽高。
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { spawn } from 'node:child_process';
import { pathToFileURL } from 'node:url';

const [htmlPath, outDir, ...rest] = process.argv.slice(2);
if (!htmlPath || !outDir) { console.log('用法：node tools/dryrun/el_shot.mjs <页面.html> <输出目录> sel=.a,.b [sizes=] [wait=] [pad=]'); process.exit(1); }
const opt = Object.fromEntries(rest.map((a) => { const i = a.indexOf('='); return [a.slice(0, i), a.slice(i + 1)]; }));
const SELS = (opt.sel || '.js-box').split(',');
const PAD = Number(opt.pad || 14), WAIT = Number(opt.wait || 5000);
const SIZES = (opt.sizes || '1920x1080,390x844m').split(',').map((s) => { const m = /^(\d+)x(\d+)(m?)$/.exec(s.trim()); return { w: +m[1], h: +m[2], mobile: !!m[3], tag: s.trim() }; });
fs.mkdirSync(outDir, { recursive: true });

const chrome = opt.chrome || ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', '/usr/bin/google-chrome', '/usr/bin/chromium'].find((p) => fs.existsSync(p));
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'elshot_'));
const proc = spawn(chrome, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files', '--no-first-run', '--remote-debugging-port=0', `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let port = null;
for (let i = 0; i < 200 && !port; i++) { await sleep(100); try { port = fs.readFileSync(path.join(prof, 'DevToolsActivePort'), 'utf8').split(/\s+/)[0].trim(); } catch {} }
const target = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find((t) => t.type === 'page');
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((r) => { ws.onopen = r; });
let seq = 0;
const pending = new Map();
let inflight = 0, lastNet = Date.now();
ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); return; }
  if (m.method === 'Network.requestWillBeSent') { inflight++; lastNet = Date.now(); } else if (m.method === 'Network.loadingFinished' || m.method === 'Network.loadingFailed') { inflight = Math.max(0, inflight - 1); lastNet = Date.now(); } };
// 等网络静下来（样式里的图是图床上的，新开的浏览器没有缓存）：没有在途的请求、静了 1.2 秒，或者等满 25 秒
const idle = async () => { const t0 = Date.now(); while (Date.now() - t0 < 25000) { if (!inflight && Date.now() - lastNet > 1200) return; await sleep(200); } };
const send = (method, params = {}) => new Promise((r) => { const id = ++seq; pending.set(id, r); ws.send(JSON.stringify({ id, method, params })); });
const evalJs = async (expression) => { const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600)); return r.result?.result?.value; };
await send('Page.enable');
await send('Runtime.enable');
await send('Network.enable');

for (const sz of SIZES) {
  await send('Emulation.setDeviceMetricsOverride', { width: sz.w, height: sz.h, deviceScaleFactor: sz.mobile ? 2 : 1, mobile: sz.mobile });
  await send('Page.navigate', { url: pathToFileURL(path.resolve(htmlPath)).href });
  await sleep(opt.mid ? 700 : WAIT);
  for (let si = 0; si < SELS.length; si++) {
    const n = await evalJs(`(() => { const last = [...document.querySelectorAll('.rili-markdown-renderer')].pop(); return last.querySelectorAll(${JSON.stringify(SELS[si])}).length; })()`);
    if (!n) { console.log(`${sz.tag}｜${SELS[si]}｜没有`); continue; }
    for (let k = 0; k < n; k++) {
      // 滚到眼前（懒加载的图要进了视口才取），再量它在整页里的位置
      const box = await evalJs(`(async () => { const last = [...document.querySelectorAll('.rili-markdown-renderer')].pop(); const el = last.querySelectorAll(${JSON.stringify(SELS[si])})[${k}];
        el.scrollIntoView({ block: 'center' }); await new Promise((r) => setTimeout(r, ${opt.mid ? 350 : 900}));
        const r = el.getBoundingClientRect(); return { x: r.left + window.scrollX, y: r.top + window.scrollY, w: r.width, h: r.height, vis: getComputedStyle(el).visibility, disp: !!el.offsetParent }; })()`);
      if (!box.disp || box.w < 2) { console.log(`${sz.tag}｜${SELS[si]}#${k}｜看不见（${box.vis}）`); continue; }
      // 整块比一屏高的时候把视口拉高到装得下（聊天页是里头一层在滚，照整页截的办法截不全），滚到正中再照视口里的位置截
      const tall = Math.max(sz.h, Math.ceil(box.h) + 520);
      await send('Emulation.setDeviceMetricsOverride', { width: sz.w, height: tall, deviceScaleFactor: sz.mobile ? 2 : 1, mobile: sz.mobile });
      const b2 = await evalJs(`(async () => { const last = [...document.querySelectorAll('.rili-markdown-renderer')].pop(); const el = last.querySelectorAll(${JSON.stringify(SELS[si])})[${k}];
        el.scrollIntoView({ block: 'center' }); await new Promise((r) => setTimeout(r, 700));
        const r = el.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height }; })()`);
      await idle();
      const clip = { x: Math.max(0, b2.x - PAD), y: Math.max(0, b2.y - PAD), width: b2.w + PAD * 2, height: b2.h + PAD * 2, scale: 1 };
      const r = await send('Page.captureScreenshot', { format: 'png', clip, captureBeyondViewport: false });
      await send('Emulation.setDeviceMetricsOverride', { width: sz.w, height: sz.h, deviceScaleFactor: sz.mobile ? 2 : 1, mobile: sz.mobile });
      const name = `${sz.tag}_${si + 1}_${k + 1}.png`;
      fs.writeFileSync(path.join(outDir, name), Buffer.from(r.result.data, 'base64'));
      console.log(`${sz.tag}｜${SELS[si]}#${k}｜${Math.round(box.w)}×${Math.round(box.h)}｜${name}`);
    }
  }
}
ws.close();
try { proc.kill(); } catch {}
