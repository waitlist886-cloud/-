// 更新日记的走查和截图（12-07）：牌桌上的入口（看得见、写着最新那一天、不压别的入口）→ 点开 → 最新一天摊开、别的收着 → 筛选 → 点开一天 → 全部摊开 → 往下滚 → 合上、Esc → 牌桌还在。
//   node act_changelog.mjs [宽=1920] [高=945] [截图目录=../更新日记/截图]
// 本地服务：.claude/launch.json 的 front-utf8b（8776，根是 底稿/门面）；地址可拿环境变量 SHELL_URL 换。
// 无头 Chrome 的调试端口认环境变量 CDP_PORT（默认 9377，跟 act_rulebook.mjs 一样；别跟别的走查同时用一个）：
//   chrome --headless=new --remote-debugging-port=9377 --user-data-dir=<临时目录> about:blank
// 脚手架照 act_rulebook.mjs。末一行“对不上的 N 处”，退出码非 0 就是有对不上的。
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const [W, H] = [+(process.argv[2] || 1920), +(process.argv[3] || 945)];
const OUT = process.argv[4] || path.join(HERE, '..', '更新日记', '截图');
const PORT = +(process.env.CDP_PORT || 9377);
const ADDR = process.env.SHELL_URL || 'http://localhost:8776/' + encodeURIComponent('小样_外壳') + '/local.html?nogate=1';
const MOB = W < 760, PRE = MOB ? 'm' : 'pc';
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
const key = async (k) => { await send('Input.dispatchKeyEvent', { type: 'keyDown', key: k, code: k, windowsVirtualKeyCode: k === 'Escape' ? 27 : 0 }); await send('Input.dispatchKeyEvent', { type: 'keyUp', key: k, code: k }); };

// 这一层量一遍：横着溢出去的、字出框的、最小的字多大
const MEASURE = `const main = document.querySelector('#cl .cl-main'), wrap = document.querySelector('#cl .cl-wrap'), mr = main.getBoundingClientRect(), wr = wrap.getBoundingClientRect();
  const out = []; let minF = 99; const small = [];
  const walk = document.createTreeWalker(document.querySelector('#cl'), NodeFilter.SHOW_TEXT);
  let n; while ((n = walk.nextNode())) { const t = n.nodeValue.trim(); if (!t) continue; const p = n.parentElement; if (!p || !p.offsetParent) continue; const f = parseFloat(getComputedStyle(p).fontSize); if (f < minF) minF = f; if (f < 12) small.push(f + ':' + t.slice(0, 8)); }
  for (const e of document.querySelectorAll('#cl .cl-top *, #cl .cl-main *')) { if (e.closest('svg')) continue; const b = e.getBoundingClientRect(); if (!b.width || !b.height) continue; if (b.right > wr.right + 1 || b.left < wr.left - 1) out.push((e.className && e.className.baseVal == null ? e.className : e.tagName) + ':' + (e.textContent || '').trim().slice(0, 8)); }
  for (const e of document.querySelectorAll('#cl .cl-items p')) { if (!e.offsetParent) continue; if (e.scrollWidth > e.clientWidth + 1) out.push('p 横着出框:' + e.textContent.slice(0, 8)); }
  return JSON.stringify({ sx: main.scrollWidth - main.clientWidth, minF, small: small.slice(0, 6), out: out.slice(0, 6), doc: document.documentElement.scrollWidth - innerWidth })`;
const check = async (what) => { const m = JSON.parse(await ev(MEASURE)); want(m.sx <= 1 && m.doc <= 1 && !m.out.length, what + '：没有横着溢出去的、字不出框' + (m.out.length ? ' ' + m.out.join('，') : '') + '，最小的字 ' + m.minF + 'px' + (m.small.length ? '（' + m.small.join('，') + '）' : '')); };

await send('Page.enable'); await send('Runtime.enable'); await send('Network.enable');
await metrics();
await send('Emulation.setTouchEmulationEnabled', { enabled: MOB, maxTouchPoints: 5 });
const loaded = new Promise((r) => waiters.push({ ev: 'Page.loadEventFired', fn: r }));
await send('Page.navigate', { url: ADDR + (ADDR.includes('?') ? '&' : '?') + 't=' + Date.now() });
await Promise.race([loaded, sleep(15000)]);
say(`== 更新日记 ${W}×${H}（${MOB ? '手指' : '鼠标'}）`);
want(await until('window.__tb && window.Shell && window.ChangeLog && window.RuleBook', 40000), '牌桌、外壳、规则之书、更新日记都载上了');
await until(`!document.getElementById('gate')`, 20000);
await sleep(1500);
await ev(`__tb.skip(); return 1`);
want(await until(`__tb.stage === 'choose'`, 15000), '牌桌到了挑纪元那一步');
await sleep(5000);

// 入口
const D = JSON.parse(await ev(`const d = ChangeLog.data(); return JSON.stringify(d ? { latest: d.latest, days: d.days.map((x) => ({ d: x.d, n: x.items.length, t: x.items.map((i) => i.t) })) } : null)`) || 'null');
want(!!D && D.days.length > 0, '数据取到了' + (D ? '：' + D.days.length + ' 天，' + D.days.reduce((a, x) => a + x.n, 0) + ' 条，最新 ' + D.latest : ''));
const ent = JSON.parse(await ev(`const b = document.querySelector('#clBtn'); if (!b) return 'null'; const r = b.getBoundingClientRect(), cs = getComputedStyle(b);
  const others = ['#qrBtn', '#qkBtn', '#wbBtn', '#oldBtn', '#liteBtn'].concat([...document.querySelectorAll('body > button, body > a, body > div[id$="Btn"], body > [class*="bgm"], #note')].filter((e) => e !== b).map((e) => e.id ? '#' + e.id : '.' + String(e.className).split(' ')[0]));
  const hits = []; const seen = new Set();
  for (const s of others) { if (seen.has(s)) continue; seen.add(s); const e = document.querySelector(s); if (!e || e === b) continue; const q = e.getBoundingClientRect(); const st = getComputedStyle(e); if (!q.width || !q.height || st.visibility === 'hidden' || st.display === 'none' || +st.opacity < .05) continue; if (q.left < r.right && q.right > r.left && q.top < r.bottom && q.bottom > r.top) hits.push(s); }
  return JSON.stringify({ r: [r.left, r.top, r.width, r.height], op: +cs.opacity, txt: b.textContent, inView: r.left >= 0 && r.top >= 0 && r.right <= innerWidth && r.bottom <= innerHeight, hits })`) || 'null');
want(!!ent, '入口那一枚建出来了');
if (ent) {
  want(ent.op > .9 && ent.inView, '入口看得见、整枚在屏幕里（' + ent.r.map(Math.round).join(',') + '）');
  want(/更新日记/.test(ent.txt) && D && ent.txt.includes(D.latest.slice(5, 7) + '·' + D.latest.slice(8, 10)), '入口写着“更新日记”和最新那一天（' + ent.txt + '）');
  want(!ent.hits.length, '入口不压别的入口' + (ent.hits.length ? '：压着 ' + ent.hits.join('，') : ''));
}
const nb = JSON.parse(await ev(`return JSON.stringify(['#qrBtn', '#qkBtn', '#clBtn'].map((s) => { const e = document.querySelector(s); if (!e) return null; const b = e.getBoundingClientRect(); return [s, Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height)]; }))`));
say('   入口那一列：' + nb.map((x) => x && x.join(' ')).join('｜'));
await shot('00_牌桌入口');

// 点开
want(await tap('#clBtn'), '点得着入口');
want(await until(`ChangeLog.isOpen() && document.querySelectorAll('#cl .cl-day').length`, 10000), '开了，时间轴排出来了');
await sleep(700);
const st0 = JSON.parse(await ev(`const s = [...document.querySelectorAll('#cl .cl-day')]; return JSON.stringify({ n: s.length, open: s.filter((x) => x.classList.contains('open')).map((x) => x.dataset.d), first: s[0] && s[0].dataset.d, items0: s[0] ? s[0].querySelectorAll('.cl-items li').length : 0, sum1: s[1] ? s[1].querySelector('.cl-sum').textContent : '' })`));
want(D && st0.n === D.days.length, '天数对得上（' + st0.n + '）');
want(D && st0.first === D.latest && st0.open.length === 1 && st0.open[0] === D.latest, '最新一天在最上头、默认只摊开它（' + st0.open.join(',') + '）');
want(D && st0.items0 === D.days[0].n, '最新一天 ' + st0.items0 + ' 条全出来了');
want(D && st0.sum1 && st0.sum1.length > 4, '收着的那几天一行写着头一条（' + (st0.sum1 || '').slice(0, 20) + '…）');
want(await ev(`return window.__tbPause === true`), '开着的时候牌桌停画');
await check('打开'); await shot('01_打开');

// 筛选：模组
want(await tap('#cl .cl-f[data-f="模组"]'), '点得着“模组”');
await sleep(400);
const fm = JSON.parse(await ev(`const tags = [...document.querySelectorAll('#cl .cl-tag')].filter((e) => e.offsetParent).map((e) => e.textContent); return JSON.stringify({ tags, days: document.querySelectorAll('#cl .cl-day').length, on: document.querySelector('#cl .cl-f.on').dataset.f })`));
const wantDays = D ? D.days.filter((x) => x.t.includes('模组')).length : -1;
want(fm.on === '模组' && fm.tags.length > 0 && fm.tags.every((t) => t === '模组'), '筛到模组，露出来的标签全是模组（' + fm.tags.length + ' 枚）');
want(fm.days === wantDays, '只剩有模组的那几天（' + fm.days + '／' + wantDays + '）');
await check('筛选·模组'); await shot('02_筛选_模组');
want(await tap('#cl .cl-f[data-f="修复"]'), '点得着“修复”');
await sleep(300);
want(await ev(`return [...document.querySelectorAll('#cl .cl-tag')].filter((e) => e.offsetParent).every((e) => e.textContent === '修复')`), '筛到修复');
want(await tap('#cl .cl-f[data-f="all"]'), '点“全部”回来');
await sleep(300);
want(await ev(`return document.querySelectorAll('#cl .cl-day').length === ${D ? D.days.length : -1}`), '全部的天数回来了');

// 点开更早的一天
const d2 = D && D.days[2] ? D.days[2].d : '';
await ev(`const h = document.querySelector('#cl .cl-day[data-d="${d2}"] .cl-dh'); h.scrollIntoView({ block: 'center' }); return 1`); await sleep(300);
want(await tap(`#cl .cl-day[data-d="${d2}"] .cl-dh`), '点得着 ' + d2 + ' 那一天');
await sleep(500);
const o2 = JSON.parse(await ev(`const s = document.querySelector('#cl .cl-day[data-d="${d2}"]'); const li = [...s.querySelectorAll('.cl-items li')]; return JSON.stringify({ open: s.classList.contains('open'), n: li.length, vis: li.every((x) => x.getBoundingClientRect().height > 10), exp: s.querySelector('.cl-dh').getAttribute('aria-expanded') })`));
want(o2.open && o2.exp === 'true' && o2.n === D.days[2].n && o2.vis, d2 + ' 摊开了，' + o2.n + ' 条都看得见全文');
await check('点开一天'); await shot('03_点开一天');
want(await tap(`#cl .cl-day[data-d="${d2}"] .cl-dh`), '再点一下收起');
await sleep(300);
want(await ev(`return !document.querySelector('#cl .cl-day[data-d="${d2}"]').classList.contains('open')`), '收起来了');

// 全部摊开、往下滚
want(await tap('#cl .cl-all'), '点“全部摊开”');
await sleep(500);
want(await ev(`return [...document.querySelectorAll('#cl .cl-day')].every((s) => s.classList.contains('open')) && /收起/.test(document.querySelector('#cl .cl-all').textContent)`), '每一天都摊开了，钮换成“全部收起”');
await check('全部摊开');
const sc = JSON.parse(await ev(`const m = document.querySelector('#cl .cl-main'); const h = m.scrollHeight, c = m.clientHeight; m.scrollTop = h; return JSON.stringify({ h, c, top: m.scrollTop })`));
await sleep(400);
want(sc.h > sc.c && sc.top > 0, '比一屏长，往下滚得动（' + sc.h + ' / ' + sc.c + '）');
await shot('04_全部摊开_滚到底');
if (MOB) { // 手指往上划，滚得动
  await ev(`document.querySelector('#cl .cl-main').scrollTop = 0; return 1`); await sleep(200);
  const y0 = Math.round(H * 0.75), y1 = Math.round(H * 0.3), x = Math.round(W / 2);
  await send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y: y0 }] });
  for (let i = 1; i <= 8; i++) { await send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x, y: Math.round(y0 + (y1 - y0) * i / 8) }] }); await sleep(16); }
  await send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  await sleep(500);
  want(await ev(`return document.querySelector('#cl .cl-main').scrollTop > 40`), '手指划得动');
}
await ev(`document.querySelector('#cl .cl-main').scrollTop = 0; return 1`);
want(await tap('#cl .cl-all'), '点“全部收起”');
await sleep(300);

// 合上、Esc
want(await tap('#cl .cl-x'), '点合上');
await sleep(600);
want(await ev(`return !ChangeLog.isOpen() && document.querySelector('#cl').hidden && __tb.stage === 'choose' && !window.__tbPause`), '合上了，牌桌还在挑纪元那一步、接着动');
want(await tap('#clBtn'), '再点开');
await sleep(500);
await key('Escape'); await sleep(500);
want(await ev(`return !ChangeLog.isOpen()`), 'Esc 合得上');
want(await ev(`const b = document.querySelector('#qrBtn'); return !!b && getComputedStyle(b).opacity > .9`), '规则之书那一枚还在');

const real = errs.filter((e) => !/favicon|ERR_ABORTED/.test(e));
want(!real.length, '没有报错' + (real.length ? '：' + real.slice(0, 6).join('｜') : ''));
say(`对不上的 ${bad} 处`);
ws.close();
process.exit(bad ? 1 : 0);
