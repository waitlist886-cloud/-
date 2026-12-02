// 规则之书的走查和截图（12-03）：牌桌上的入口 → 点开 → 扉页、入门（速览八节）、规矩一章、一组、点名词、搜、名词表、器物、真相的门、两道开关 → 合上牌桌还在。
//   node act_rulebook.mjs [宽=1920] [高=945] [截图目录=../第二轮/规则之书/截图]
// 本地服务：.claude/launch.json 的 front-utf8b（8776，根是 底稿/门面）；地址可拿环境变量 SHELL_URL 换。
// 无头 Chrome 的调试端口认环境变量 CDP_PORT（默认 9377）：
//   chrome --headless=new --remote-debugging-port=9377 --user-data-dir=<临时目录> about:blank
// 脚手架（连调试端口、点、截图）照 act_quickref.mjs。末一行“对不上的 N 处”，退出码非 0 就是有对不上的。
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const [W, H] = [+(process.argv[2] || 1920), +(process.argv[3] || 945)];
const OUT = process.argv[4] || path.join(HERE, '..', '第二轮', '规则之书', '截图');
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

// 这一页量一遍：有没有横着溢出去的、最小的字多大
const MEASURE = `const main = document.querySelector('#rb .rb-main'), mr = main.getBoundingClientRect();
  const out = []; let minF = 99; const small = [];
  const walk = document.createTreeWalker(main, NodeFilter.SHOW_TEXT);
  let n; while ((n = walk.nextNode())) { const t = n.nodeValue.trim(); if (!t) continue; const p = n.parentElement; if (!p || !p.offsetParent) continue; const f = parseFloat(getComputedStyle(p).fontSize); if (f < minF) minF = f; if (f < 12) small.push(f + ':' + t.slice(0, 8)); }
  for (const e of main.querySelectorAll('.rb-page *')) { if (e.closest('svg') || e.closest('.rb-tw') || e.closest('.rb-chips.idx') || e.closest('.rb-qtabs') || e.closest('#qr')) continue; const b = e.getBoundingClientRect(); if (!b.width || !b.height) continue; if (b.right > mr.right + 1) out.push((e.className || e.tagName) + ':' + (e.textContent || '').trim().slice(0, 8)); }
  return JSON.stringify({ sx: main.scrollWidth - main.clientWidth, minF, small: small.slice(0, 6), out: out.slice(0, 6), doc: document.documentElement.scrollWidth - innerWidth })`;
const check = async (what) => { const m = JSON.parse(await ev(MEASURE)); want(m.sx <= 1 && m.doc <= 1 && !m.out.length, what + '：没有横着溢出去的' + (m.out.length ? ' ' + m.out.join('，') : '') + '，最小的字 ' + m.minF + 'px' + (m.small.length ? '（' + m.small.join('，') + '）' : '')); };

await send('Page.enable'); await send('Runtime.enable'); await send('Network.enable');
await metrics();
await send('Emulation.setTouchEmulationEnabled', { enabled: MOB, maxTouchPoints: 5 });
const loaded = new Promise((r) => waiters.push({ ev: 'Page.loadEventFired', fn: r }));
await send('Page.navigate', { url: ADDR + (ADDR.includes('?') ? '&' : '?') + 't=' + Date.now() });
await Promise.race([loaded, sleep(15000)]);
say(`== 规则之书 ${W}×${H}（${MOB ? '手指' : '鼠标'}）`);
want(await until('window.__tb && window.Shell && window.Library && window.RuleBook && window.QuickRef', 40000), '牌桌、外壳、大图书馆、规则之书都载上了');
await until(`!document.getElementById('gate')`, 20000);
await sleep(1500);
await ev(`__tb.skip(); return 1`);
want(await until(`__tb.stage === 'choose'`, 15000), '牌桌到了挑纪元那一步');
await sleep(5000);
want(await ev(`const b = document.querySelector('#qrBtn'); return !!b && /规则之书/.test(b.textContent) && !document.querySelector('#qr')`), '入口那一枚写着规则之书，速览自己那一层没建');
await shot('00_牌桌入口');

want(await tap('#qrBtn'), '点得着入口');
want(await until(`RuleBook.isOpen() && RuleBook.data() && document.querySelector('#rb .rb-hero')`, 15000), '开了，落在扉页');
await sleep(1200);
const D = JSON.parse(await ev(`const d = RuleBook.data(); return JSON.stringify({ n: d.ents.length, w: d.ents.filter((e) => e.w).length, g: d.gloss.length, chaps: d.chaps.map((c) => c.id), art: d.art })`));
say('   条 ' + D.n + '，写了 ' + D.w + '，名词 ' + D.g + '，图 ' + Object.keys(D.art).join(' '));
want(await ev(`return document.querySelectorAll('#rb .rb-card').length === 8`), '扉页八张章牌（七章加名词表）');
await check('扉页'); await shot('01_扉页');

// 入门：速览八节并在头上
if (MOB) { want(await tap('#rb .rb-menu'), '点得着目录钮'); await sleep(450); await shot('01b_抽屉'); }
want(await tap('#rb .rb-tc[data-v="chap"][data-c="0"]'), '目录里点入门');
want(await until(`document.querySelector('#rb #qr.qr-embed .qr-sec')`, 8000), '入门那一章头上有速览');
await sleep(700); await check('入门'); await shot('02_入门_速览');
await ev(`document.querySelector('#rb .rb-qtab[data-q="4"]').scrollIntoView({ block: 'center', inline: 'center' }); return 1`); await sleep(200);
want(await tap('#rb .rb-qtab[data-q="4"]'), '速览点第五节');
await sleep(400);
want(await ev(`return /一件事成不成/.test(document.querySelector('#rb #qr .qr-sec h2').textContent)`), '换到了“一件事成不成”');
await check('速览第五节'); await shot('02b_入门_速览第五节');
await ev(`document.querySelector('#rb .rb-main').scrollTop = document.querySelector('#rb .rb-gl').offsetTop - 80; return 1`); await sleep(300); await shot('02c_入门_各组');

// 规矩一章、角色那一组
await ev(`RuleBook.open('rule'); return 1`);
want(await until(`RuleBook.view().k === 'chap' && RuleBook.view().c === 1 && document.querySelectorAll('#rb .rb-g').length >= 10`, 8000), '规矩那一章十组');
await sleep(900); await check('规矩'); await shot('03_规矩');
want(await tap('#rb .rb-gh[data-c="1"][data-g="0"]'), '点角色那一组');
want(await until(`document.querySelector('#rb .rb-e .rb-body p')`, 10000), '角色那一组的正文出来了');
await sleep(600); await check('规矩·角色'); await shot('04_一组_角色');
want(await ev(`return document.querySelectorAll('#rb u.rb-term').length > 3`), '正文里的名词带了下划线');
await ev(`const u = document.querySelector('#rb .rb-e:nth-of-type(2) u.rb-term') || document.querySelector('#rb u.rb-term'); u.scrollIntoView({ block: 'center' }); u.setAttribute('data-probe', '1'); return 1`);
await sleep(300);
want(await tap('#rb u.rb-term[data-probe]'), '点得着一个名词');
await sleep(300);
want(await ev(`const p = document.querySelector('#rb .rb-pop'); if (p.hidden) return false; const b = p.getBoundingClientRect(); return b.left >= 0 && b.right <= innerWidth && b.top >= 0 && b.bottom <= innerHeight && p.textContent.trim().length > 4`), '名词的小卡出来了，没出屏');
await shot('05_点名词');
await key('Escape');
want(await ev(`return document.querySelector('#rb .rb-pop').hidden && RuleBook.isOpen()`), 'Esc 先收小卡，书还开着');
// 组里往下：表、例子、相关
await ev(`const t = document.querySelector('#rb .rb-tw'); if (t) document.querySelector('#rb .rb-main').scrollTop = t.closest('.rb-e').offsetTop - 10; return 1`); await sleep(300); await shot('04b_一组_表');
want(await ev(`const r = document.querySelector('#rb .rb-rel .rb-chip'); if (!r) return false; r.click(); return true`), '点一枚“相关”');
await sleep(900);
want(await ev(`return RuleBook.view().k === 'group' && !!document.querySelector('#rb .rb-e.hit')`), '跳到了那一条');
want(await tap('#rb .rb-bk'), '点返回');
await sleep(500);
want(await ev(`const v = RuleBook.view(); return v.k === 'group' && v.c === 1 && v.g === 0`), '回到了角色那一组');

// 检索
await ev(`const i = document.querySelector('#rb .rb-search input'); i.focus(); i.value = 'PV'; i.dispatchEvent(new Event('input', { bubbles: true })); return 1`);
want(await until(`RuleBook.view().k === 'search' && document.querySelectorAll('#rb .rb-sri').length > 0`, 12000), '搜 PV 有结果');
await sleep(1500); await check('检索'); await shot('06_搜PV');
say('   头一条：' + await ev(`const b = document.querySelector('#rb .rb-sri b'); return b ? b.textContent : ''`));
await ev(`const i = document.querySelector('#rb .rb-search input'); i.value = '凝名'; i.dispatchEvent(new Event('input', { bubbles: true })); return 1`);
await sleep(900); await shot('06b_搜凝名');
want(await ev(`const b = document.querySelector('#rb .rb-sri'); if (!b) return false; b.click(); return true`), '点头一条结果');
await sleep(900);
want(await ev(`return RuleBook.view().k === 'group' && !!document.querySelector('#rb .rb-e.hit') && document.querySelector('#rb .rb-search input').value === ''`), '跳到那一条，搜索框清了');

// 名词表
want(await ev(`const b = document.querySelector('#rb .rb-tc[data-v="gloss"]'); b.click(); return true`), '目录里点名词表');
want(await until(`document.querySelectorAll('#rb .rb-gs dt').length > 50`, 8000), '名词表排出来了');
await sleep(600); await check('名词表'); await shot('07_名词表');

// 器物：先收着，点开一件
await ev(`RuleBook.open('relic'); return 1`);
await until(`RuleBook.view().k === 'chap' && RuleBook.view().c === 5`, 8000); await sleep(700); await shot('08_器物');
await ev(`const g = RuleBook.data().chaps[5].g.findIndex((x) => x.e.some((n) => RuleBook.data().ents[n].w)); document.querySelector('#rb .rb-gh[data-c="5"][data-g="' + g + '"]').click(); return 1`);
want(await until(`document.querySelectorAll('#rb .rb-e.fold').length > 3 && document.querySelector('#rb .rb-e.fold .rb-body')`, 10000), '器物那一组收着排');
await sleep(700);
await ev(`const a = [...document.querySelectorAll('#rb .rb-e.fold')].find((x) => x.querySelector('.rb-body')); if (a) { a.querySelector('.rb-eh').setAttribute('data-probe', '1'); a.scrollIntoView({ block: 'start' }); } return 1`);
await sleep(300);
want(await tap('#rb .rb-eh[data-probe]'), '点开一件器物');
await sleep(400);
want(await ev(`const a = document.querySelector('#rb .rb-eh[data-probe]').closest('.rb-e'); return a.classList.contains('open') && a.querySelector('.rb-eb').offsetHeight > 60`), '展开了');
await check('器物一组'); await shot('08b_器物_展开一件');

// 剧透：头一道开关
const spBefore = await ev(`return document.querySelectorAll('#rb .rb-sp.off, #rb .rb-lock').length`);
if (MOB) { await ev(`document.querySelector('#rb').classList.add('rb-drawer'); return 1`); await sleep(450); }
want(await tap('#rb .rb-tog:not(.tr)'), '点剧透开关');
await sleep(500);
want(await ev(`return document.querySelector('#rb .rb-tog:not(.tr)').classList.contains('on')`), '剧透开了（原来收着 ' + spBefore + ' 处）');
if (MOB) await shot('09a_抽屉里的开关');
await ev(`document.querySelector('#rb').classList.remove('rb-drawer'); return 1`); await sleep(350);
await shot('09_剧透开着');

// 真相：门，问两回
await ev(`RuleBook.open('truth'); return 1`);
want(await until(`document.querySelector('#rb .rb-gate')`, 8000), '真相那一章是一道门');
await sleep(700); await shot('10_真相的门');
want(await ev(`return !RuleBook.data().ents.some((e) => e.t === 2 && e.s)`), '真相档的条一句话没提前给');
want(await tap('#rb .rb-gate [data-a="truth-ask"]'), '点打开这一章');
await sleep(300);
want(await ev(`return !!document.querySelector('#rb .rb-gate [data-a="truth-yes"]')`), '要再问一回');
await shot('10b_真相_再问一回');
want(await tap('#rb .rb-gate [data-a="truth-yes"]'), '点我想好了');
want(await until(`!document.querySelector('#rb .rb-gate') && document.querySelector('#rb .rb-g')`, 8000), '真相那一章开了');
await sleep(600); await shot('10c_真相_开了');

// 合上
await ev(`RuleBook.open('intro'); return 1`); await sleep(500);
want(await tap('#rb .rb-x'), '点合上');
await sleep(600);
want(await ev(`return !RuleBook.isOpen() && document.querySelector('#rb').hidden && __tb.stage === 'choose' && !window.__tbPause`), '合上了，牌桌还在挑纪元那一步、接着动');
await ev(`RuleBook.open(); return 1`); await sleep(500);
await key('Escape'); await sleep(500);
want(await ev(`return !RuleBook.isOpen()`), 'Esc 合得上');

const real = errs.filter((e) => !/favicon|ERR_ABORTED/.test(e));
want(!real.length, '没有报错' + (real.length ? '：' + real.slice(0, 6).join('｜') : ''));
say(`对不上的 ${bad} 处`);
ws.close();
process.exit(bad ? 1 : 0);
