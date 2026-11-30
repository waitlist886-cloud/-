// 本地干跑·地图页认地点：render.mjs 出的 页面.html 开起来，把地图页 .sz-map 的 data-loc 换成一串串地点，
// 量「你在这里」落在地图的百分之几、标签写的什么，和 loc_table、map_data 里的坐标对一对。
// 11-30 用户：“迷宫纪的卡内地图我觉得可以改成就是根据玩家当前在地图上的实际坐标对照显示？”
// 用法：node tools/dryrun/map_probe.mjs <页面.html> <地点1｜地点2｜…> [shot=输出目录]（shot 给了就每个地点截一张地图）
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { spawn } from 'node:child_process';
import { pathToFileURL } from 'node:url';

const [htmlPath, locs, ...rest] = process.argv.slice(2);
const opt = Object.fromEntries(rest.map((a) => { const i = a.indexOf('='); return [a.slice(0, i), a.slice(i + 1)]; }));
const chrome = ['C:/Program Files/Google/Chrome/Application/chrome.exe', '/usr/bin/google-chrome'].find((p) => fs.existsSync(p));
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'mapprobe_'));
const proc = spawn(chrome, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files', '--no-first-run', '--remote-debugging-port=0', `--user-data-dir=${prof}`, '--window-size=1920,1080', 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let port = null;
for (let i = 0; i < 200 && !port; i++) { await sleep(100); try { port = fs.readFileSync(path.join(prof, 'DevToolsActivePort'), 'utf8').split(/\s+/)[0].trim(); } catch {} }
const target = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find((t) => t.type === 'page');
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((r) => { ws.onopen = r; });
let seq = 0;
const pending = new Map();
ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } };
const send = (method, params = {}) => new Promise((r) => { const id = ++seq; pending.set(id, r); ws.send(JSON.stringify({ id, method, params })); });
const evalJs = async (expression) => { const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600)); return r.result?.result?.value; };
await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
await send('Page.navigate', { url: pathToFileURL(path.resolve(htmlPath)).href });
await sleep(3000);
// 打开地图页签（render 出的页面里页签是单选钮）
await evalJs(`(async () => { const last = [...document.querySelectorAll('.rili-markdown-renderer')].pop(); const tab = last.querySelector('.sz-tab.t-map input'); if (tab) tab.click(); await new Promise((r) => setTimeout(r, 700)); if (window.lay) window.lay(); const p = last.querySelector('.p-map'); const c = document.getElementById('conversation'); if (p && c) c.scrollTop = p.getBoundingClientRect().top - c.getBoundingClientRect().top + c.scrollTop - 112; return !!tab; })()`);
if (opt.shot) fs.mkdirSync(opt.shot, { recursive: true });
let n = 0;
for (const loc of locs.split('｜')) {
  const v = await evalJs(`(() => { const m = [...document.querySelectorAll('.sz-map')].pop(); m.dataset.loc = ${JSON.stringify(loc)}; m.querySelector('.mwhere b').textContent = ${JSON.stringify(loc)};
    document.getAnimations().forEach((a) => { try { a.finish(); } catch (e) {} });
    const h = m.querySelector('.mhere'), mi = m.querySelector('.mi'); const cs = getComputedStyle(h);
    const lab = getComputedStyle(h.querySelector('b'), '::after').content;
    return { show: cs.display, x: (parseFloat(cs.left) / mi.offsetWidth * 100).toFixed(2), y: (parseFloat(cs.top) / mi.offsetHeight * 100).toFixed(2), lab, z: getComputedStyle(m).getPropertyValue('--z').trim() }; })()`);
  console.log(`${loc}\t${v.show === 'none' ? '不显示' : `(${v.x}, ${v.y})`}\t${v.lab === 'none' || v.lab === '""' ? '' : v.lab}\tz=${v.z}`);
  if (opt.shot) {
    await sleep(700);
    const box = await evalJs(`(() => { const mm = [...document.querySelectorAll('.sz-map')].pop(); mm.scrollIntoView({ block: 'start' }); const q = mm.getBoundingClientRect(); return { x: q.left, y: q.top, w: q.width, h: Math.min(q.height, 420) }; })()`);
    await sleep(300);
    const r = await send('Page.captureScreenshot', { format: 'png', clip: { x: Math.max(0, box.x), y: Math.max(0, box.y), width: box.w, height: box.h, scale: 1 } });
    if (!r.result) { console.log('截图没取到', JSON.stringify(box)); continue; }
    fs.writeFileSync(path.join(opt.shot, `${String(++n).padStart(2, '0')}.png`), Buffer.from(r.result.data, 'base64'));
  }
}
ws.close(); proc.kill();
