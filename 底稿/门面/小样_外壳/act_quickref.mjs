// 世界观速览的走查和截图（11-29）：牌桌上的入口 → 点开 → 八节一节一节过（真鼠标、真手指点页签）→ Esc、关上、上一节下一节 → 关了牌桌还在原处。
//   node act_quickref.mjs [宽=1920] [高=945] [截图目录=../速览/截图]
// 电脑（760 以上）拿鼠标点，手机拿手指点。截图：<目录>/<pc|m>_00_牌桌入口.jpg、<pc|m>_01_三句话.jpg … _08_手边的按钮.jpg；
// 哪一节比一屏长（手机上要往下滑的），另存一张 <…>_全长.jpg（把视口临时拉高截的，只为看全内容）。
// 本地服务：.claude/launch.json 的 front-cors（8773，根是 底稿/门面，带跨域头）；地址可拿环境变量 SHELL_URL 换。
// 无头 Chrome 的调试端口认环境变量 CDP_PORT（默认 9335，跟 act_shell.mjs 一样；别跟别的走查同时用一个）。
// 末一行“对不上的 N 处”，退出码非 0 就是有对不上的。
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const [W, H] = [+(process.argv[2] || 1920), +(process.argv[3] || 945)];
const OUT = process.argv[4] || path.join(HERE, '..', '速览', '截图');
const PORT = +(process.env.CDP_PORT || 9335);
const ADDR = process.env.SHELL_URL || 'http://localhost:8773/' + encodeURIComponent('小样_外壳') + '/local.html?nogate=1';
const MOB = W < 760, PRE = MOB ? 'm' : 'pc';
const NAMES = ['三句话', '怎么开始', '世界', '人怎么变强', '一件事成不成', '人与人', '冒险者的日子', '手边的按钮'];
fs.mkdirSync(OUT, { recursive: true });

const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
const ws = new WebSocket(list.find((t) => t.type === 'page').webSocketDebuggerUrl);
await new Promise((r) => { ws.onopen = r; });
let seq = 0; const pending = new Map(), errs = [], waiters = [];
ws.onmessage = (e) => {
  const m = JSON.parse(e.data);
  if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); return; }
  if (m.method === 'Runtime.exceptionThrown') errs.push('异常 ' + JSON.stringify(m.params.exceptionDetails).slice(0, 400));
  if (m.method === 'Runtime.consoleAPICalled' && (m.params.type === 'error' || m.params.type === 'warning')) errs.push(m.params.type + ' ' + m.params.args.map((a) => a.value || a.description || '').join(' ').slice(0, 300));
  if (m.method === 'Network.responseReceived' && m.params.response.status >= 400 && !/favicon\.ico/.test(m.params.response.url)) errs.push(m.params.response.status + ' ' + decodeURIComponent(m.params.response.url).replace(/^https?:\/\/[^/]+\//, ''));
  if (m.method === 'Network.loadingFailed' && !m.params.canceled && m.params.errorText !== 'net::ERR_ABORTED') errs.push('载不下来 ' + (m.params.errorText || ''));
  for (const w of waiters) if (w.ev === m.method) w.fn(m);
};
const send = (method, params = {}) => new Promise((r) => { const id = ++seq; pending.set(id, r); ws.send(JSON.stringify({ id, method, params })); });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const ev = async (expr) => { const r = await send('Runtime.evaluate', { expression: `(async () => { ${expr} })()`, returnByValue: true, awaitPromise: true }); if (r.result && r.result.exceptionDetails) errs.push('脚本 ' + JSON.stringify(r.result.exceptionDetails).slice(0, 400)); return r.result && r.result.result ? r.result.result.value : undefined; };
const shot = async (name) => { const r = await send('Page.captureScreenshot', { format: 'jpeg', quality: 88 }); const f = path.join(OUT, `${PRE}_${name}.jpg`); fs.writeFileSync(f, Buffer.from(r.result.data, 'base64')); return f; };
const until = async (expr, ms = 20000, step = 200) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { if (await ev(`return !!(${expr})`)) return true; await sleep(step); } return false; };
const say = (...a) => console.log(...a);
let bad = 0;
const want = (ok, what) => { if (!ok) { bad++; say('   ✗ ' + what); } else say('   ✓ ' + what); };
const metrics = (h) => send('Emulation.setDeviceMetricsOverride', { width: W, height: h || H, deviceScaleFactor: 1, mobile: MOB });
// 照那一枚在屏幕上的位置发真的按下抬起：上头盖着什么、哪一层不接指针，都会点不着
const rectOf = (sel) => ev(`const e = document.querySelector(${JSON.stringify(sel)}); if (!e) return null; const b = e.getBoundingClientRect(); return [b.left, b.top, b.width, b.height]`);
const tap = async (sel) => {
  const r = await rectOf(sel);
  if (!r || !r[2] || !r[3]) return false;
  const x = Math.round(r[0] + r[2] / 2), y = Math.round(r[1] + r[3] / 2);
  const top = await ev(`const e = document.elementFromPoint(${x}, ${y}), w = document.querySelector(${JSON.stringify(sel)}); return !!(e && w && (e === w || w.contains(e)))`);
  if (!top) return false;
  if (MOB) {
    await send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y }] });
    await send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  } else {
    await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y });
    await send('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', clickCount: 1 });
    await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', clickCount: 1 });
  }
  return true;
};
const key = async (k, code) => { await send('Input.dispatchKeyEvent', { type: 'keyDown', key: k, code: code || k, windowsVirtualKeyCode: k === 'Escape' ? 27 : k === 'ArrowRight' ? 39 : k === 'ArrowLeft' ? 37 : 0 }); await send('Input.dispatchKeyEvent', { type: 'keyUp', key: k, code: code || k }); };
// 这一节量一遍：有没有横着溢出去的、最小的字多大、要不要往下滑
const MEASURE = `const main = document.querySelector('#qr .qr-main'), sec = document.querySelector('#qr .qr-sec:not([hidden])'), mr = main.getBoundingClientRect();
  const out = [], small = []; let minF = 99;
  const walk = document.createTreeWalker(document.querySelector('#qr'), NodeFilter.SHOW_TEXT);
  let n; while ((n = walk.nextNode())) { const t = n.nodeValue.trim(); if (!t) continue; const p = n.parentElement; if (!p || !p.offsetParent || p.closest('[hidden]')) continue; const cs = getComputedStyle(p); if (cs.visibility === 'hidden' || cs.display === 'none') continue; const f = parseFloat(cs.fontSize); if (f < minF) minF = f; if (f < ${MOB ? 14 : 13}) small.push(t.slice(0, 8) + '=' + f); }
  for (const e of sec.querySelectorAll('*')) { if (e.closest('svg') && e.tagName.toLowerCase() !== 'svg') continue; const b = e.getBoundingClientRect(); if (!b.width || !b.height) continue; if (b.right > mr.right + 1 || b.left < mr.left - 1) out.push((e.className && e.className.baseVal != null ? e.className.baseVal : e.className || e.tagName) + ' ' + Math.round(b.left) + '~' + Math.round(b.right)); }
  // 字有没有被自己的格子截掉（不换行的字比格子宽）
  const clip = []; for (const e of sec.querySelectorAll('b,span,em,small,h3,h4,p,i')) { if (e.scrollWidth > e.clientWidth + 1 && e.clientWidth > 0 && getComputedStyle(e).display !== 'inline') clip.push((e.className || e.tagName) + ':' + e.textContent.trim().slice(0, 8)); }
  return JSON.stringify({ sx: main.scrollWidth - main.clientWidth, sy: main.scrollHeight - main.clientHeight, secH: Math.round(sec.getBoundingClientRect().height), mainH: main.clientHeight, minF, small: small.slice(0, 8), out: out.slice(0, 8), clip: clip.slice(0, 8), doc: document.documentElement.scrollWidth - innerWidth })`;

await send('Page.enable'); await send('Runtime.enable'); await send('Network.enable');
await metrics();
await send('Emulation.setTouchEmulationEnabled', { enabled: MOB, maxTouchPoints: 5 });
const loaded = new Promise((r) => waiters.push({ ev: 'Page.loadEventFired', fn: r }));
await send('Page.navigate', { url: ADDR + (ADDR.includes('?') ? '&' : '?') + 't=' + Date.now() });
await Promise.race([loaded, sleep(15000)]);
say(`== 世界观速览 ${W}×${H}（${MOB ? '手指' : '鼠标'}）`);
want(await until('window.__tb && window.Shell && window.Library && window.QuickRef', 40000), '牌桌、外壳、大图书馆、速览都载上了');
await until(`!document.getElementById('gate')`, 20000);
await sleep(1500);
await ev(`__tb.skip(); return 1`);
want(await until(`__tb.stage === 'choose'`, 15000), '牌桌到了挑纪元那一步');
await until(`window.__now && __now.card.classList.contains('landed')`, 8000);
await sleep(4500);          // 四条画带和正中那张牌的图载齐了再截

// 一、入口
const ent = JSON.parse(await ev(`const r = (s) => { const e = document.querySelector(s); if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height), +getComputedStyle(e).opacity]; }; return JSON.stringify({ qr: r('#qrBtn'), wb: r('#wbBtn'), bgm: r('#bgmBtn'), now: r('#nowCard'), lite: r('#liteBtn'), cap: r('#cap') })`));
say('   入口', JSON.stringify(ent));
const hit = (a, b) => a && b && a[0] < b[0] + b[2] && b[0] < a[0] + a[2] && a[1] < b[1] + b[3] && b[1] < a[1] + a[3];
want(ent.qr && ent.qr[4] > 0.9 && ent.qr[2] > 40 && ent.qr[3] >= (MOB ? 44 : 36), '入口在、看得见、够大（' + (ent.qr ? ent.qr[2] + '×' + ent.qr[3] : '没有') + '）');
want(ent.qr && ent.qr[0] >= 0 && ent.qr[0] + ent.qr[2] <= W + 1 && ent.qr[1] >= 0, '入口没出屏');
want(!hit(ent.qr, ent.wb) && !hit(ent.qr, ent.bgm) && !hit(ent.qr, ent.now) && !hit(ent.qr, ent.lite) && !hit(ent.qr, ent.cap), '入口不压大图书馆、喇叭、此刻那张牌、底下的字');
await shot('00_牌桌入口');

// 二、点开
want(await tap('#qrBtn'), '入口点得着（' + (MOB ? '手指' : '鼠标') + '）');
want(await until(`QuickRef.isOpen() && document.querySelector('#qr').classList.contains('qr-on')`, 4000), '速览开了');
await sleep(600);
want(await ev(`return window.__tbPause === true`), '开着的时候牌桌停画');
want(await ev(`return document.querySelectorAll('#qr .qr-tab').length === 8 && QuickRef.cur() === 0`), '八枚页签，落在头一节');
want(await ev(`const x = document.querySelector('#qr .qr-x'); const b = x.getBoundingClientRect(); return b.width >= 44 && b.height >= 40 && document.activeElement === x`), '关上那一枚够大，焦点落在它上头');

// 三、八节：点页签，一节一张
for (let i = 0; i < 8; i++) {
  if (i > 0) {
    const ok = await tap(`#qr .qr-tab[data-i="${i}"]`);
    if (!ok) { await ev(`document.querySelector('#qr .qr-tab[data-i="${i}"]').scrollIntoView({ inline: 'center', block: 'nearest' }); return 1`); await sleep(300); want(await tap(`#qr .qr-tab[data-i="${i}"]`), `第 ${i + 1} 枚页签滑出来以后点得着`); }
  }
  want(await until(`QuickRef.cur() === ${i} && !document.querySelector('#qr-s${i}').hidden`, 3000), `第 ${i + 1} 节 ${NAMES[i]} 出来了`);
  await sleep(700);
  const m = JSON.parse(await ev(MEASURE));
  say('     量', JSON.stringify(m));
  want(m.sx <= 0 && m.doc <= 0 && !m.out.length, '不用横着滚，没有伸出去的');
  want(!m.small.length, '字不小于 ' + (MOB ? 14 : 13) + 'px（最小 ' + m.minF + '）');
  want(!m.clip.length, '没有被格子截掉的字');
  if (!MOB && W >= 1900) want(m.sy <= 0, '一屏装得下（多出 ' + m.sy + 'px）');
  want(await ev(`const t = document.querySelector('#qr .qr-tab.on'); const b = t.getBoundingClientRect(), n = document.querySelector('#qr .qr-nav').getBoundingClientRect(); return b.left >= n.left - 1 && b.right <= n.right + 1 && b.height >= 44`), '亮着的页签在看得见的地方，够高');
  await shot(`0${i + 1}_${NAMES[i]}`);
  if (m.sy > 0) {          // 比一屏长：拉高视口另存一张全长的
    await metrics(H + m.sy + 8); await sleep(350);
    await shot(`0${i + 1}_${NAMES[i]}_全长`);
    await metrics(); await sleep(250);
    // 真往下滚到底，看末一行出得来
    want(await ev(`const m = document.querySelector('#qr .qr-main'); m.scrollTop = 99999; await new Promise(r => setTimeout(r, 120)); const l = document.querySelector('#qr .qr-sec:not([hidden])').lastElementChild.getBoundingClientRect(), f = document.querySelector('#qr .qr-ft').getBoundingClientRect(); const ok = l.bottom <= f.top + 1; m.scrollTop = 0; return ok`), '滑到底，末一行不被底栏压住');
  }
}

// 四、键盘、上一节下一节、关上
await key('ArrowLeft'); await sleep(250);
want(await ev(`return QuickRef.cur() === 6`), '← 回到第七节');
await key('ArrowRight'); await sleep(250);
want(await ev(`return QuickRef.cur() === 7 && /关上/.test(document.querySelector('#qr .qr-nx').textContent)`), '→ 到第八节，末一节的钮写着关上');
want(await tap('#qr .qr-pv'), '“上一节”点得着'); await sleep(300);
want(await ev(`return QuickRef.cur() === 6`), '点了回到第七节');
want(await tap('#qr .qr-nx'), '“下一节”点得着'); await sleep(300);
want(await ev(`return QuickRef.cur() === 7`), '点了到第八节');
await key('Escape');
want(await until(`!QuickRef.isOpen() && document.querySelector('#qr').hidden`, 3000), 'Esc 关上了');
want(await ev(`return window.__tbPause === false && __tb.stage === 'choose' && document.activeElement === document.querySelector('#qrBtn')`), '关了牌桌接着画，还在挑纪元那一步，焦点回到入口');
want(await tap('#qrBtn'), '再点入口');
want(await until(`QuickRef.isOpen()`, 3000) && await ev(`return QuickRef.cur() === 7`), '再开还停在上回那一节');
await sleep(500);
want(await tap('#qr .qr-x'), '“关上”点得着（' + (MOB ? '手指' : '鼠标') + '）');
want(await until(`!QuickRef.isOpen() && document.querySelector('#qr').hidden`, 3000), '点“关上”关了');
// 末一节的“看完了，关上”
await ev(`QuickRef.open(7); return 1`); await sleep(500);
want(await tap('#qr .qr-nx'), '末一节“看完了，关上”点得着');
want(await until(`!QuickRef.isOpen()`, 3000), '点了就关');
await sleep(600);

// 五、没弄坏别的：此刻那张牌还在；大图书馆开得了、开着的时候入口收起；出馆以后入口回来
want(await ev(`return !!(window.__now && __now.wanted())`), '此刻那张牌还在等着翻');
want(await tap('#wbBtn'), '大图书馆的入口点得着');
want(await until(`Library.isOpen()`, 5000), '大图书馆开了');
await sleep(900);
want(await ev(`const q = document.querySelector('#qrBtn'); return getComputedStyle(q).pointerEvents === 'none'`), '馆开着的时候速览的入口收起');
await ev(`Library.close(true); return 1`); await sleep(700);
want(await ev(`const q = document.querySelector('#qrBtn'); return !Library.isOpen() && getComputedStyle(q).pointerEvents !== 'none' && window.__tbPause === false`), '出馆以后入口回来，牌桌接着画');
// 选定一纪：出了“翻开这一本”，入口还在、不压那几枚钮
await ev(`__tb.select(0); return 1`); await sleep(900); await ev(`__tb.pick(0); return 1`);
want(await until(`!document.querySelector('#acts').hidden`, 30000), '照常选得定一纪');
await sleep(1200);
const done = JSON.parse(await ev(`const r = (s) => { const e = document.querySelector(s); if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height)]; }; return JSON.stringify({ qr: r('#qrBtn'), acts: r('#acts'), cap: r('#cap'), wb: r('#wbBtn'), bgm: r('#bgmBtn') })`));
want(!hit(done.qr, done.acts) && !hit(done.qr, done.cap) && !hit(done.qr, done.wb) && !hit(done.qr, done.bgm), '选定以后入口不压“翻开这一本”那几枚');
await shot('09_选定一纪以后');
// 翻开一本：书开着的时候入口收起；回牌桌以后回来
await ev(`document.querySelector('#openBook').click(); return 1`);
const inBook = await until(`document.querySelector('#sh-frame') && document.querySelector('#sh-book .sh-veil').classList.contains('off')`, 45000);
want(inBook, '照常进得了书');
if (!inBook) say('     ', await ev(`const v = document.querySelector('#sh-book .sh-veil'); return JSON.stringify({ frame: !!document.querySelector('#sh-frame'), veil: v && v.className, body: document.body.className, state: Shell.state, book: document.querySelector('#sh-book').hidden })`));
await sleep(800);
want(await ev(`return getComputedStyle(document.querySelector('#qrBtn')).pointerEvents === 'none'`), '书开着的时候入口收起');
await ev(`const fw = document.querySelector('#sh-frame').contentWindow; const t = fw.document.querySelector('#toTable'); if (t) t.click(); else fw.SHELL.post({ t: 'table' }); return 1`);
want(await until(`!Shell.state.frame && document.querySelector('#sh-book').hidden`, 8000), '照常回得了牌桌');
await sleep(800);
want(await ev(`return getComputedStyle(document.querySelector('#qrBtn')).pointerEvents !== 'none'`), '回牌桌以后入口回来');

say('\n对不上的', bad, '处；报错和载不下来的', errs.length, '条');
for (const x of errs.slice(0, 30)) say('  ', x);
ws.close();
process.exit(bad || errs.length ? 1 : 0);
