// 常规建档 11-30：门口三张牌、这一步交给她、第几步共几步、身份牌点回去、世界设置。 CDP_PORT=9482 node herwalk.mjs W H 前缀 [书]
import { open, sleep, BASE } from './cdp.mjs';
import fs from 'node:fs';
const [W, H] = [+(process.argv[2] || 1920), +(process.argv[3] || 945)];
const OUT = process.argv[4] || 'h/h'; const book = process.argv[5] || 'bronze';
const MS = { bronze: { book: 'bronze', era: '山铜纪', at: 'p1', title: '犁的年月', line: '犁的年月·雨城清查', year: '2' }, strife: { book: 'strife', era: '纷争纪', at: 'free', title: '第二十二张', line: '', year: '' } };
const M = MS[book];
fs.mkdirSync(OUT.replace(/\/[^/]*$/, ''), { recursive: true });
const P = await open(W, H, { mobile: W < 861, url: BASE + '?t=' + Date.now() });
await P.until('window.__tb && window.Shell', 30000);
await P.ev('__tb.skip(); return 1'); await sleep(1200);
await P.ev(`await Shell.startBuild(${JSON.stringify(M)}); return 1`);
const idle = async () => { await sleep(150); await P.until('window.__bd && !__bd.busy', 12000); await sleep(300); };
const cl = (sel, i = 0) => P.ev(`const e = document.querySelectorAll(${JSON.stringify('#sh-build ' + sel)})[${i}]; if (!e) return 'no:' + ${JSON.stringify(sel)}; e.click(); return 'ok'`);
const txt = (sel) => P.ev(`const e = document.querySelector(${JSON.stringify('#sh-build ' + sel)}); return e ? e.textContent.trim() : null`);
const vis = (sel) => P.ev(`const e = document.querySelector(${JSON.stringify('#sh-build ' + sel)}); if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== 'hidden'`);
const nx = () => P.ev(`document.querySelector('#sh-build .bx-ctl [data-a="next"]').click(); return 1`);
const OV = `const out = []; const els = []; const w = document.createTreeWalker(document.querySelector('#sh-build .bx'), NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) { if (!n.nodeValue.trim()) continue; const el = n.parentElement; if (!el || el.closest('.bx-hand,.bx-say,svg,.bx-lay .bx-race .face.a')) continue; const cs = getComputedStyle(el); if (cs.visibility === 'hidden' || cs.opacity === '0') continue;
    const rg = document.createRange(); rg.selectNodeContents(n); for (const r of rg.getClientRects()) if (r.width > 2 && r.height > 2 && r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth) { const t = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); if (t && (t === el || el.contains(t) || t.contains(el))) els.push([r, n.nodeValue.trim().slice(0, 8), el]); } }
  for (let i = 0; i < els.length; i++) for (let j = i + 1; j < els.length; j++) { const [a, ta, ea] = els[i], [b, tb, eb] = els[j]; if (ea === eb) continue;
    const x = Math.min(a.right, b.right) - Math.max(a.left, b.left), y = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top); if (x > 3 && y > 3) out.push(ta + '×' + tb); }
  return out.slice(0, 12);`;
const bad = []; const must = (c, t) => { if (!c) bad.push(t); };
const shot = async (n) => { await idle(); await P.shot(`${OUT}_${n}.jpg`); const o = await P.ev(OV); if (o && o.length) console.log('叠字', n, JSON.stringify(o)); };
const step = () => P.ev('return __bd.step');
await sleep(2400); await shot('00gate');
console.log('门口的牌', await P.ev(`return [...document.querySelectorAll('#sh-build .bx-way')].map((b) => b.querySelector('b').textContent + '｜' + b.querySelector('small').textContent).join('　')`), '｜主钮', await txt('.bx-ctl [data-a="next"]'));
must((await txt('.bx-ctl [data-a="next"]')) === '常规建档', '门口主钮不是常规建档');
must(!(await vis('.bx-ctl [data-a="toher"]')), '门口不该有交给她');
await nx(); await idle();
must((await P.ev('return __bd.mode + "|" + __bd.F.lifeOn')) === 'step|false', '门口主钮没走常规建档');
must(!(await vis('.bx-ctl [data-a="toher"]')), '第一步不该有交给她');
console.log('第一步', await txt('.bx-hd small'), '｜顶上那一枚', await P.ev(`return document.querySelector('#sh-build .bx-rt').textContent`));
await cl('.bx-soul', 0); await idle(); await nx(); await idle();
if (M.at === 'free') await P.ev(`const i = document.querySelector('#b2-year'); i.value = '1150'; i.dispatchEvent(new Event('input', { bubbles: true })); return 1`);
console.log('第二步', await txt('.bx-hd small'), '｜钮', await txt('.bx-ctl [data-a="toher"]'));
must((await txt('.bx-hd small')).startsWith('第二步，共十一步'), '第二步的计数不对');
await shot('02');
for (let n = 2; n <= 10; n++) {
  const s = await step(); must(s === n, `该在第 ${n} 步，眼下 ${s}`);
  if (n === 5) { await cl('.bx-tier', 3); await idle(); await nx(); await idle(); continue; }
  must(await vis('.bx-ctl [data-a="toher"]'), `第 ${n} 步没有交给她`);
  if (n === 6) await shot('06');
  await cl('.bx-ctl [data-a="toher"]'); await idle();
}
must((await step()) === 11, '交给她一路没走到第十一步');
must(!(await vis('.bx-ctl [data-a="toher"]')), '第十一步不该有交给她');
console.log('十一步', await txt('.bx-hd small'), '｜标记', await P.ev('return JSON.stringify(__bd.F._ai)'), '｜金血', await P.ev('return __bd.F.goldN'), '｜六维', await P.ev('return __bd.F.statMode'));
await shot('11');
console.log('身份牌底下', await txt('.bx-first'), '｜', await txt('.bx-wsb'));
if (W < 861) { await cl('.bx-mn'); await sleep(400); await shot('11menu'); await cl('.bx-mp [data-a="wset"]'); } else await cl('.bx-aside [data-a="wset"]');
await sleep(500); await shot('11wset');
await cl('.bx-wset [data-a="opt"][data-v="diff|困难"]'); await sleep(200);
must((await P.ev(`return document.querySelector('#sh-build .b2-final [data-a="opt"][data-v="diff|困难"]').getAttribute('aria-pressed')`)) === 'true', '铸印那一块没跟着翻');
await cl('.bx-wset .acts [data-a="wclose"]'); await sleep(300);
const cred = await P.ev('return __bd.cred()');
fs.writeFileSync(`${OUT}_cred.txt`, cred);
for (const k of ['姓名：未填写（由 AI 照这一纪起一个名字，开场一句话说明）', '未选择（由 AI 照这一纪寻常的人定一族，开场说明）', '【难度：困难】', '金血：黄金裔，神亲未挑', '六维：未分配', 'Art/Active：未选择', '入局：先补前半生']) must(cred.includes(k), '凭证缺：' + k);
const T = [['.nm', 2], ['.l1', 3], ['.l2', 7], ['.sx', 6], ['.sS', 8]];
for (const [sel, n] of T) {
  if (W < 861) { await cl('.bx-idm'); await sleep(400); if (n === 2) await shot('idopen'); }
  await cl('.bx-id ' + sel); await idle();
  must((await step()) === n, `身份牌 ${sel} 该回第 ${n} 步，眼下 ${await step()}`);
  if (n === 3) { await shot('03back'); must(!!(await txt('.bx-hd .b2-her')), '回到交给她的那一步没写明'); }
}
await P.ev(`document.querySelector('#sh-build .bx-st[data-v="3"]').click(); return 1`); await idle();
await cl('.bx-race', 2); await idle(); await sleep(700);
must(!(await P.ev('return !!(__bd.F._ai || {})[3]')), '自己挑了种族，标记还在');
await P.ev(`__bd.go(1); return 1`); await idle();
await cl('.bx-soul', 2); await idle(); await nx(); await idle();
await P.ev(`__bd.go(5); return 1`); await idle();
const s5 = await txt('.bx-hd small'); console.log('身穿第五步', s5); must(s5.startsWith('第四步，共十步'), '身穿的计数不对');
await shot('isk05');
console.log(bad.length ? '对不上 ' + bad.length + '：' + bad.join('；') : '对不上 0', '｜控制台报错', JSON.stringify(P.errs.filter((e) => !/favicon/.test(e)).slice(0, 8)));
await P.close();
