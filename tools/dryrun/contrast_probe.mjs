// 本地干跑·量字跟底的反差（11-29，玩家苍青：“深棕色的UI配黑色的字，很多细节描述根本看不清”）。
// render.mjs 出的 页面.html 开起来，一页一页点开，把每一处直接带字的元素的字色、它底下最近一层不透明的底色算出反差（WCAG 的比值），
// 低于 min 的列出来。底是图（渐变、贴图）的算不准，只当提示：这种的另列“底是图”，字色暗（亮度 < 0.2）的才报。
// 用法：node tools/dryrun/contrast_probe.mjs <页面.html> <输出目录> [min=3.5] [sizes=390x844m,1920x1080] [tips=1 小卡也一格一格点开量] [css=加在后头的样式.css]
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { spawn } from 'node:child_process';
import { pathToFileURL } from 'node:url';

const [htmlPath, outDir, ...rest] = process.argv.slice(2);
const opt = Object.fromEntries(rest.map((a) => { const i = a.indexOf('='); return [a.slice(0, i), a.slice(i + 1)]; }));
const MIN = Number(opt.min || 3.5);
const SIZES = (opt.sizes || '390x844m,1920x1080').split(',').map((s) => { const m = /^(\d+)x(\d+)(m?)$/.exec(s.trim()); return { w: +m[1], h: +m[2], mobile: !!m[3], tag: s.trim() }; });
const extra = opt.css ? opt.css.split(',').map((f) => fs.readFileSync(f, 'utf8')).join('\n') : '';
fs.mkdirSync(outDir, { recursive: true });
const chrome = opt.chrome || ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find((p) => fs.existsSync(p));
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'cprobe_'));
const proc = spawn(chrome, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files', '--no-first-run', '--remote-debugging-port=0', `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });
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
const evalJs = async (expression) => { const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 900)); return r.result?.result?.value; };
const shot = async (name) => { const r = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false }); fs.writeFileSync(path.join(outDir, name), Buffer.from(r.result.data, 'base64')); };
await send('Page.enable');
await send('Runtime.enable');
const FINISH = `document.getAnimations().forEach((a)=>{try{if(a.timeline instanceof DocumentTimeline&&a.effect&&a.effect.getTiming().iterations!==Infinity)a.finish()}catch(e){}});`;

const SCAN = `((MIN) => {
  const last = [...document.querySelectorAll('.rili-markdown-renderer')].pop();
  const rgb = (s) => { const m = /rgba?\\(([^)]+)\\)/.exec(s); if (!m) return null; const p = m[1].split(/[ ,\\/]+/).filter(Boolean).map(Number); return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 }; };
  const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); };
  const out = [];
  const seen = new Set();
  const walk = document.createTreeWalker(last, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = walk.nextNode())) {
    const txt = n.nodeValue.trim();
    if (txt.length < 2) continue;
    const el = n.parentElement;
    if (!el || seen.has(el)) continue;
    seen.add(el);
    const r = el.getBoundingClientRect();
    if (r.width < 4 || r.height < 4) continue;
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none' || +cs.opacity < 0.05) continue;
    // 真看得见：中心那一点点得到它或它里头
    const cx = r.left + Math.min(r.width / 2, 40), cy = r.top + Math.min(r.height / 2, 10);
    if (cx < 0 || cy < 0 || cx >= innerWidth || cy >= innerHeight) continue;
    const hit = document.elementFromPoint(cx, cy);
    if (!hit || !(hit === el || el.contains(hit) || hit.contains(el))) continue;
    const fg = rgb(cs.color);
    if (!fg) continue;
    let op = 1;
    for (let p = el; p && p !== document.body; p = p.parentElement) op *= +getComputedStyle(p).opacity;
    // 底：往上找头一层不透明的底色；路上碰见底图记一笔
    let bg = null, img = false;
    for (let p = el; p; p = p.parentElement) {
      const s = getComputedStyle(p);
      if (s.backgroundImage && s.backgroundImage !== 'none') img = true;
      const c = rgb(s.backgroundColor);
      if (c && c.a > 0.6) { bg = c; break; }
    }
    if (!bg) bg = { r: 20, g: 18, b: 16, a: 1 };
    const mix = { r: fg.r * fg.a * op + bg.r * (1 - fg.a * op), g: fg.g * fg.a * op + bg.g * (1 - fg.a * op), b: fg.b * fg.a * op + bg.b * (1 - fg.a * op) };
    const l1 = lum(mix), l2 = lum(bg);
    const ratio = (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
    const dark = lum(fg) < 0.2;
    if (ratio >= MIN && !(img && dark)) continue;
    const pathOf = (e) => { const a = []; for (let p = e, i = 0; p && p !== last && i < 4; p = p.parentElement, i++) a.unshift(p.tagName.toLowerCase() + (p.classList.length ? '.' + [...p.classList].slice(0, 3).join('.') : '')); return a.join(' > '); };
    out.push({ sel: pathOf(el), txt: txt.slice(0, 24), fg: cs.color, op: Math.round(op * 100) / 100, bg: 'rgb(' + bg.r + ',' + bg.g + ',' + bg.b + ')', img, ratio: Math.round(ratio * 10) / 10, size: cs.fontSize });
  }
  return out;
})(${MIN})`;

const report = [];
for (const z of SIZES) {
  await send('Emulation.setDeviceMetricsOverride', { width: z.w, height: z.h, deviceScaleFactor: 1, mobile: z.mobile });
  await send('Page.navigate', { url: pathToFileURL(path.resolve(htmlPath)).href });
  await sleep(2500);
  if (extra) await evalJs(`(()=>{const s=document.createElement('style');s.textContent=${JSON.stringify(extra)};document.querySelector('.custom-styles').appendChild(s);return 1})()`);
  await evalJs(`(async()=>{${FINISH}if(window.lay)window.lay();await new Promise((r)=>setTimeout(r,400));return 1})()`);
  const tabs = await evalJs(`(()=>{const last=[...document.querySelectorAll('.rili-markdown-renderer')].pop();return [...last.querySelectorAll('.sz-tab')].map((t)=>{const c=[...t.classList].find((x)=>/^t-/.test(x));const s=getComputedStyle(t);return {k:c?c.slice(2):'',shown:s.display!=='none'}}).filter((t)=>t.k&&t.shown)})()`);
  report.push(`\n══ ${z.tag}`);
  for (const t of [{ k: 'prose' }, ...tabs.filter((x) => x.k !== 'prose')]) {
    await evalJs(`(async()=>{const last=[...document.querySelectorAll('.rili-markdown-renderer')].pop();const tab=last.querySelector('.sz-tab.t-${t.k} input');if(tab)tab.click();await new Promise((r)=>setTimeout(r,700));${FINISH}if(window.lay)window.lay();const p=last.querySelector('.sz-page.p-${t.k}')||last.querySelector('.p-${t.k}');const c=document.getElementById('conversation');if(p&&c)c.scrollTop=p.getBoundingClientRect().top-c.getBoundingClientRect().top+c.scrollTop-112;await new Promise((r)=>setTimeout(r,300));return 1})()`);
    let rows = await evalJs(SCAN);
    // 页里再往下滚两屏
    for (let i = 0; i < 2; i++) {
      const moved = await evalJs(`(()=>{const last=[...document.querySelectorAll('.rili-markdown-renderer')].pop();const b=[...last.querySelectorAll('.sz-pane>.sz-pane-body')].find((x)=>x.offsetParent);if(!b||b.scrollTop+b.clientHeight>=b.scrollHeight-4)return 0;b.scrollTop+=b.clientHeight-40;return 1})()`);
      if (!moved) break;
      await sleep(200);
      rows = rows.concat(await evalJs(SCAN));
    }
    const key = (r) => r.sel + '|' + r.fg + '|' + r.bg;
    const uniq = [...new Map(rows.map((r) => [key(r), r])).values()].sort((a, b) => a.ratio - b.ratio);
    report.push(`\n━━ 页 ${t.k}：反差不够的 ${uniq.length} 种`);
    for (const r of uniq) report.push(`  ${String(r.ratio).padStart(4)}  字 ${r.fg}${r.op < 1 ? ' ×' + r.op : ''}  底 ${r.bg}${r.img ? '（上头有底图）' : ''}  ${r.size}  ${r.sel}  「${r.txt}」`);
    if (uniq.length && opt.shot) await shot(`${z.tag}_${t.k}.png`);
  }
}
fs.writeFileSync(path.join(outDir, '反差.txt'), report.join('\n'));
console.log(report.join('\n'));
ws.close();
proc.kill();
try { fs.rmSync(prof, { recursive: true, force: true }); } catch {}
