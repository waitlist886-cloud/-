// 本地干跑·量页签和扩展页：render.mjs 出的 页面.html 开起来，看最新一条回复上哪几枚页签看得见、扩展页里还剩什么、
// 有没有“页里有东西、页签却藏着”的页（点不到的字），模组的那几块各落在哪一页。
// 12-07 整体检查：各模组把自己的块挪进正文以后会把「扩展」页签藏起来，原来只看扩展页里还有没有别的模组的块，
//   相遇日记留在扩展页（没有同行页的回复）、模组的行后头跟着一段话时，页签藏了，那些字就点不到了。往后动这一类样式拿它量。
// 用法：node tools/dryrun/tab_probe.mjs <页面.html> [w=1920] [h=1080]
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { spawn } from 'node:child_process';
import { pathToFileURL } from 'node:url';

const [htmlPath, ...rest] = process.argv.slice(2);
if (!htmlPath) { console.log('用法：node tools/dryrun/tab_probe.mjs <页面.html> [w=] [h=]'); process.exit(1); }
const opt = Object.fromEntries(rest.map((a) => { const i = a.indexOf('='); return [a.slice(0, i), a.slice(i + 1)]; }));
const W = Number(opt.w || 1920), H = Number(opt.h || 1080);
const chrome = opt.chrome || ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', '/usr/bin/google-chrome', '/usr/bin/chromium'].find((p) => fs.existsSync(p));
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'tabprobe_'));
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
const evalJs = async (expression) => { const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600)); return r.result.result.value; };
await send('Page.enable');
await send('Runtime.enable');
await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: W < 700 });
await send('Page.navigate', { url: pathToFileURL(path.resolve(htmlPath)).href });
// 等页面载完（大的页面两三秒不够）：等到回复出来、样式表都载完，再多等一拍
for (let i = 0; i < 100; i++) { await sleep(300); try { if (await evalJs(`document.readyState === 'complete' && !!document.querySelector('.rili-markdown-renderer .sz-tab')`)) break; } catch {} }
await sleep(800);
const out = await evalJs(`(() => {
  const last = [...document.querySelectorAll('.rili-markdown-renderer')].pop();
  const vis = (el) => { if (!el) return false; const s = getComputedStyle(el); return s.display !== 'none' && s.visibility !== 'hidden'; };
  const tabs = [...last.querySelectorAll('.sz-tab')].map((t) => ({ k: (t.className.match(/t-[a-z]+/) || ['?'])[0], on: vis(t), tx: t.textContent.trim().slice(0, 6) }));
  const pages = [...last.querySelectorAll('.sz-pane')].map((p) => {
    const k = (p.className.match(/p-[a-z]+/) || ['?'])[0];
    const body = p.querySelector('.sz-pane-body');
    const kids = body ? [...body.children].filter((c) => getComputedStyle(c).display !== 'none' || c.matches('.sz-mods,.jd-book,p')) : [];
    const tab = tabs.find((t) => t.k === k.replace('p-', 't-'));
    return { k, kids: kids.length, tx: body ? body.textContent.replace(/\\s+/g, '').length : 0, tab: tab ? tab.on : null, what: kids.slice(0, 6).map((c) => c.tagName.toLowerCase() + '.' + c.className.split(' ').slice(0, 2).join('.')).join(' ') };
  });
  const pageOf = (el) => { const p = el.closest('.sz-pane,.sz-prose'); return p ? (p.className.match(/p-[a-z]+|sz-prose/) || ['?'])[0] : '页外'; };
  const mods = ['.js-box', '.yc-box', '.sk-box', '.jd-book', '.sz-net.qf', '.sz-mods'].map((s) => ({ s, at: [...last.querySelectorAll(s)].map(pageOf) })).filter((x) => x.at.length);
  const choices = [...last.querySelectorAll('.sz-choices')].map(pageOf);
  // 本体垫在每一块模组记录末尾的记号（给模组认结尾的），应当一枚也看不见
  const me = [...last.querySelectorAll('.sz-me')];
  return { tabs, pages, mods, choices, me: me.length, meShown: me.filter((e) => getComputedStyle(e).display !== 'none').length };
})()`);
// click=t-party,t-mod：把这几枚页签挨个点一下，看点了以后哪一页看得见（页不存在的页签点了是一片空白）
const clicked = [];
for (const k of (opt.click || '').split(',').filter(Boolean)) {
  clicked.push(await evalJs(`(() => {
    const last = [...document.querySelectorAll('.rili-markdown-renderer')].pop();
    const inp = last.querySelector('.sz-tab.${k} input');
    if (!inp) return { k: '${k}', none: true };
    inp.click();
    const tab = inp.closest('.sz-tab'), ts = getComputedStyle(tab);
    const shown = [...last.querySelectorAll('.sz-pane,.sz-prose')].filter((p) => { const s = getComputedStyle(p); return s.display !== 'none' && s.visibility !== 'hidden' && p.getBoundingClientRect().height > 4; }).map((p) => (p.className.match(/p-[a-z]+|sz-prose/) || ['?'])[0]);
    return { k: '${k}', shown, dim: ts.pointerEvents === 'none' || Number(ts.opacity) < 0.6 };
  })()`));
}
ws.close(); proc.kill();
try { fs.rmSync(prof, { recursive: true, force: true }); } catch {}
for (const c of clicked) console.log('点', c.k, '：', c.none ? '没有这枚页签' : (c.dim ? '（这一枚是暗着的）' : '') + '看得见的页 ' + (c.shown.join('、') || '一页也没有（空白）'));
console.log('页签：', out.tabs.map((t) => t.k + (t.on ? '' : '（藏）')).join(' '));
console.log('分支在：', out.choices.join('、') || '没有');
console.log('模组的块：', out.mods.map((m) => m.s + ' → ' + m.at.join('、')).join('｜') || '没有');
let bad = 0;
for (const p of out.pages) {
  const hidden = p.tab === false && (p.kids > 0 || p.tx > 0);
  if (hidden) bad++;
  if (p.k === 'p-mod' || hidden) console.log((hidden ? '★ 页里有东西、页签藏着：' : '    ') + p.k, '｜里头', p.kids, '样、', p.tx, '个字｜页签', p.tab === null ? '没有' : p.tab ? '看得见' : '藏着', '｜', p.what);
}
if (out.me) console.log('块尾的记号', out.me, '枚，看得见的', out.meShown, out.meShown ? '★（样式里该藏着）' : '');
console.log('点不到的页', bad);
