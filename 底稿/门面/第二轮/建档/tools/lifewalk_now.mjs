// 沉浸人生·迷宫纪1001年（11-30）：门口点“沉浸人生”，魂、名字、胎骨，翻五章前半生（一章挑一张牌），往后一步一步走到铸印，出凭证。
// CDP_PORT=9482 node lifewalk_now.mjs W H 前缀 [种族 id] [五章各挑第几张，逗号隔开]
//   默认 elf、0,0,0,2,0：家那一张照精灵换说法（race），孩童那一张照出生地阿卡迪亚换说法（by），少年挑跑暗巷（认得、背着）。
// 核：牌上有图（lifenow_*）、写着收益、带着认得背着几行、换过的说法；顶上那张小画收起来；凭证里随身物、人脉、前半生留下的事；
//     命星倾向（tilt 字）：拿 __bd.tiltPick 在这一池抽四千回，比一比带字的星的占比；叠字、控制台报错。
import { open, sleep, BASE } from './cdp.mjs';
import fs from 'node:fs';
const [W, H] = [+(process.argv[2] || 1920), +(process.argv[3] || 945)];
const OUT = process.argv[4] || 'shots/ln'; const RACE = process.argv[5] || 'elf';
const PICK = (process.argv[6] || '0,0,0,2,0').split(',').map(Number);
const M = { book: 'maze', era: '迷宫纪', at: '1001', site: '阿卡迪亚·外环棚区', ti: '井口边的不眠之城', line: '迷宫纪1001年·阿卡迪亚·外环棚区', year: '1001' };
fs.mkdirSync(OUT.replace(/\/[^/]*$/, '') || '.', { recursive: true });
const LIFE = JSON.parse(fs.readFileSync(new URL('../../../小样_外壳/data/life.json', import.meta.url), 'utf8')).eras.now[0];
const P = await open(W, H, { mobile: W < 861, url: BASE + '?t=' + Date.now() });
await P.until('window.__tb && window.Shell', 30000);
await P.ev('__tb.skip(); return 1'); await sleep(1200);
await P.ev(`await Shell.startBuild(${JSON.stringify(M)}); return 1`);
const idle = async () => { await sleep(150); await P.until('window.__bd && !__bd.busy', 12000); await sleep(300); };
const cl = (sel, i = 0) => P.ev(`const e = document.querySelectorAll(${JSON.stringify('#sh-build ' + sel)})[${i}]; if (!e) return 'no:' + ${JSON.stringify(sel)}; e.scrollIntoView({ block: 'center' }); e.click(); return 'ok'`);
const nx = () => P.ev(`document.querySelector('#sh-build .bx-ctl [data-a="next"]').click(); return 1`);
const inp = (sel, v) => P.ev(`const i = document.querySelector(${JSON.stringify(sel)}); if (!i) return 'no'; i.value = ${JSON.stringify(v)}; i.dispatchEvent(new Event('input', { bubbles: true })); return 'ok'`);
const OV = `const out = []; const els = []; const w = document.createTreeWalker(document.querySelector('#sh-build .bx'), NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) { if (!n.nodeValue.trim()) continue; const el = n.parentElement; if (!el || el.closest('.bx-hand,.bx-say,svg,.bx-lay .bx-race .face.a')) continue; const cs = getComputedStyle(el); if (cs.visibility === 'hidden' || cs.opacity === '0') continue;
    const rg = document.createRange(); rg.selectNodeContents(n); for (const r of rg.getClientRects()) if (r.width > 2 && r.height > 2 && r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth) { const t = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); if (t && (t === el || el.contains(t) || t.contains(el))) els.push([r, n.nodeValue.trim().slice(0, 8), el]); } }
  for (let i = 0; i < els.length; i++) for (let j = i + 1; j < els.length; j++) { const [a, ta, ea] = els[i], [b, tb, eb] = els[j]; if (ea === eb) continue;
    const x = Math.min(a.right, b.right) - Math.max(a.left, b.left), y = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top); if (x > 3 && y > 3) out.push(ta + '×' + tb); }
  return out.slice(0, 12);`;
const bad = []; const must = (c, t) => { if (!c) bad.push(t); };
const shot = async (n) => { await idle(); await P.shot(`${OUT}_${n}.jpg`); const o = await P.ev(OV); if (o && o.length) { console.log('叠字', n, JSON.stringify(o)); bad.push('叠字 ' + n); } };
await sleep(2400);
await cl('[data-a="way"][data-v="life"]'); await idle();
must((await P.ev('return __bd.F.lifeOn')) === true, '门口点沉浸人生没开前半生');
console.log(await cl('.bx-soul', 0)); await idle(); await nx(); await idle();
await inp('#b2-name', '米拉'); await cl('[data-a="sex"][data-v="女"]'); await inp('#b2-age', '18');
await nx(); await idle();
console.log('胎骨', await cl(`.bx-race[data-v="${RACE}"]`)); await idle(); console.log(await cl('.bx-focus .sb', 0)); await idle();
await nx(); await idle();
must((await P.ev('return __bd.mode')) === 'life', '胎骨以后没进前半生');
const L = await P.ev('return __bd.lifeList()');
let birthId = '';
for (let i = 0; i < L.length; i++) {
  const k = L[i], j = PICK[i] || 0, o = LIFE[k][j];
  await sleep(500);
  const info = await P.ev(`const cs = [...document.querySelectorAll('#sh-build .bx-lopt.rich')]; return { n: cs.length, pics: cs.filter((c) => /lifenow_/.test((c.querySelector('.pic') || {}).style?.backgroundImage || '')).length, nopic: cs.filter((c) => !c.querySelector('.pic')).length, gain: cs.filter((c) => c.querySelector('.gn')).length, lx: cs.reduce((a, c) => a + c.querySelectorAll('.lx > span').length, 0), vign: !!document.querySelector('#sh-build .bx-vign'), head: (document.querySelector('#sh-build .bx-hd h2') || {}).textContent }`);
  console.log(k, JSON.stringify(info));
  must(info.n === LIFE[k].length, `${k} 牌数 ${info.n}，该 ${LIFE[k].length}`);
  must(info.gain === LIFE[k].filter((x) => x.gain || x.st || x.sk).length, `${k} 写着收益的牌少了`);
  must(info.lx === LIFE[k].reduce((a, x) => a + ['item', 'contact', 'hook'].filter((f) => x[f]).length, 0), `${k} 带着认得背着的行数不对`);
  must(!info.vign, `${k} 顶上那张小画没收起来`);
  if (k === 'birth') await shot('l1birth_top');
  console.log(' 挑', o.id, await cl('.bx-lopt.rich', j)); await idle();
  const dd = await P.ev(`const c = document.querySelectorAll('#sh-build .bx-lopt.rich')[${j}]; return c ? c.querySelector('.dd').textContent : ''`);
  const want = (o.race && o.race[RACE]) || (k !== 'birth' && o.by && o.by[birthId]) || o.d;
  must(dd === want, `${k}.${o.id} 说法没照种族或出生地换：${dd}`);
  console.log(' 说法', dd === o.d ? '原样' : (o.race && o.race[RACE] === dd ? '照种族换' : '照出生地换'));
  if (k === 'birth') birthId = o.id;
  await shot(`l${i + 1}${k}`);
  await nx(); await idle();
}
console.log('翻完', await P.ev('return __bd.mode + " 第 " + __bd.step + " 步"'));
const tl = await P.ev('return __bd.tilt()');
console.log('倾向的字', tl.join(''), '｜随身物等', JSON.stringify(await P.ev('return __bd.carry()')));
for (const k of ['S', 'P', 'A']) {
  const r = await P.ev(`const pool = __bd.pool(${JSON.stringify(k)}), tl = __bd.tilt(); const hit = (s) => tl.some((c) => (s.name + s.brief + s.desc).includes(c));
    const base = pool.filter(hit).length / pool.length; let a = 0, b = 0; const N = 4000;
    for (let i = 0; i < N; i++) { if (hit(__bd.tiltPick(pool, tl))) a++; if (hit(__bd.tiltPick(pool, []))) b++; }
    return [pool.length, base.toFixed(3), (b / N).toFixed(3), (a / N).toFixed(3)]`);
  console.log(`命星 ${k}：池 ${r[0]} 颗，带字的占 ${r[1]}，不加倾向抽 ${r[2]}，加了倾向抽 ${r[3]}`);
  must(+r[3] > +r[2], `命星 ${k} 倾向没起作用`);
}
// 往下走到铸印：金血、起点、六维照前半生填的，命路挑一枚，命星留两颗，誓心照前半生，落在哪挑一处
for (let g = 0; g < 14 && (await P.ev('return __bd.step')) < 7; g++) { await nx(); await idle(); }
must((await P.ev('return __bd.step')) === 7, '没走到命路那一步');
console.log('命路', await cl('.bx-emb', 4)); await nx(); await sleep(900);
const faceUp = async () => { await P.until(`window.__bd && !__bd.busy && !document.querySelector('#sh-build .bx-slots .bx-star:not(.cus):not(.up)')`, 20000); await idle(); };
await faceUp(); await shot('08');
await cl('.bx-slots .bx-star', 0); await idle(); await nx(); await idle();
await cl('[data-a="pool"][data-v="A"]'); await faceUp(); await cl('.bx-slots .bx-star', 1); await idle(); await nx(); await idle();
for (let g = 0; g < 6 && (await P.ev('return __bd.step')) < 10; g++) { await nx(); await idle(); }
await shot('10');
await cl('.bx-map .pin.hot, .bx-map .pin', 0); await cl('.bx-wish .bx-tag', 0);
for (let g = 0; g < 4 && (await P.ev('return __bd.step')) < 11; g++) { await nx(); await idle(); }
must((await P.ev('return __bd.step')) === 11, '没走到铸印');
await shot('11');
const cred = await P.ev('return __bd.cred()');
fs.writeFileSync(`${OUT}_cred.txt`, cred || '');
const ls = cred.split('\n'), iSk = ls.findIndex((x) => x.startsWith('这一段的本事：'));
console.log(ls.slice(iSk, iSk + 4).join('\n'));
const carry = await P.ev('return __bd.carry()');
must(carry.length > 0, '凭证里没有前半生带出来的几行');
for (let i = 0; i < carry.length; i++) must(ls[iSk + 1 + i] === carry[i], '本事那一行后头不是 ' + carry[i]);
must(ls.some((x) => x.startsWith('前半生·家：')), '凭证没有前半生那几行');
console.log(bad.length ? '对不上 ' + bad.length + '：' + bad.join('；') : '对不上 0', '｜控制台报错', JSON.stringify(P.errs.filter((e) => !/favicon/.test(e)).slice(0, 8)));
await P.close();
