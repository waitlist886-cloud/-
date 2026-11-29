// 真点着走一遍建档，改前、改后两页各走一回，凭证逐字比（11-29 介绍页洗稿第一层）。
//   node walk_seeded.mjs <出目录> [只走哪几种，逗号隔开] [W=1280] [H=800]
// 两页先把 Math.random 换成同一颗种子的假随机（抽命星、抽赐物、掷骰子都从它来），再照同一串点法点：点牌、填字、点主钮，一步一步走到第十一步，
// 取一回凭证；按下去（铸印）以后在确认页点“复制”，把复制出去的那一份也拿来比。每一步核对走到了第几步，末了报控制台的错。
// 五种：山铜纪照主线（本地带金血）、迷宫纪照主线（身穿带赐物）、纷争纪自己报年份（胎穿，翻前半生，一章自己写、一章留白）、月银纪照主线（兵器与技艺）、此刻挑的起点。
import { open, sleep } from './cdp.mjs';
import fs from 'node:fs';
const OUT = process.argv[2] || 'walk_out', ONLY = (process.argv[3] || '').split(',').filter(Boolean);
const [W, H] = [+(process.argv[4] || 1280), +(process.argv[5] || 800)];
const NEW_BASE = process.env.NEW_BASE || 'http://localhost:8774/' + encodeURIComponent('小样_外壳') + '/local.html';
const OLD_BASE = process.env.OLD_BASE || 'http://localhost:8847/' + encodeURIComponent('小样_外壳') + '/local.html';
fs.mkdirSync(OUT, { recursive: true });
const MS = {
  bronze: { book: 'bronze', era: '山铜纪', at: 'p1', title: '犁的年月', line: '犁的年月·雨城清查', year: '2' },
  maze: { book: 'maze', era: '迷宫纪', at: 'q5', title: '黑潮的年月', line: '黑潮的年月·头一回斩首', year: '852' },
  strife: { book: 'strife', era: '纷争纪', at: 'free', title: '第二十二张', line: '', year: '' },
  moon: { book: 'moon', era: '月银纪', at: 'm07', title: '焚原断刃', line: '万兽·焚原', year: '1690' },
  now: { book: 'maze', era: '迷宫纪', at: '1001', site: '阿卡迪亚·外环棚区', ti: '井口边的不眠之城', line: '迷宫纪1001年·阿卡迪亚·外环棚区', year: '1001' },
};
const SEED = `let a = 20261129; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  Object.defineProperty(navigator, 'clipboard', { value: { writeText: (t) => { window.__copied = t; return Promise.resolve(); } }, configurable: true }); window.__copied = ''; return 1`;

async function walk(url, tag, mobile) {
  const P = await open(W, H, { mobile, url: url + '?nogate=1&t=' + Date.now() });
  await P.until(`window.__tb && window.Shell && !document.getElementById('gate') && __tb.stage === 'intro'`, 30000); await sleep(1800);
  await P.ev('__tb.skip(); return 1'); await sleep(1000);
  await P.send('Page.bringToFront');
  const res = {}, notes = [];
  const idle = async () => { await sleep(160); await P.until('window.__bd && !__bd.busy', 15000); await sleep(260); };
  const cl = async (sel, i = 0) => { const r = await P.ev(`const e = document.querySelectorAll(${JSON.stringify('#sh-build ' + sel)})[${i}]; if (!e) return 'no'; if (e.disabled) return 'disabled'; e.scrollIntoView({ block: 'center' }); e.click(); return 'ok'`); if (r !== 'ok') notes.push(`点不到 ${sel}[${i}]：${r}`); await idle(); return r; };
  const setv = async (sel, v) => { const r = await P.ev(`const e = document.querySelector(${JSON.stringify('#sh-build ' + sel)}); if (!e) return 'no'; e.value = ${JSON.stringify(v)}; e.dispatchEvent(new Event('input', { bubbles: true })); return 'ok'`); if (r !== 'ok') notes.push(`填不到 ${sel}`); return r; };
  const closeSheet = () => P.ev(`const x = document.querySelector('#sh-build .bx'); if (x) x.classList.remove('sheet'); return 1`);          // 手机上说明那一张盖着的时候先收起来
  const nx = async () => { await P.ev(`document.querySelector('#sh-build .bx-ctl [data-a="next"]').click(); return 1`); await idle(); };
  const at = async (n, what, mode = 'step') => { const s = await P.ev('return [__bd.step, __bd.mode]'); if (!s || s[0] !== n || s[1] !== mode) notes.push(`${what}：该在第 ${n} 步（${mode}），眼下在第 ${s && s[0]} 步（${s && s[1]}）`); };
  const faceUp = async () => { await P.until(`window.__bd && !__bd.busy && !document.querySelector('#sh-build .bx-slots .bx-star:not(.cus):not(.up)')`, 25000); await idle(); };
  const head = () => P.ev(`const b = document.querySelector('#sh-build .bx'); return { h2: (b.querySelector('.bx-hd h2') || {}).textContent || '', say: [...b.querySelectorAll('.bx-say p')].map((p) => p.textContent).filter(Boolean) }`);
  const keepStar = async (pool, i) => { await cl(`[data-a="pool"][data-v="${pool}"]`); await faceUp(); await cl('.bx-slots .bx-star:not(.cus)', i); await nx(); };          // 翻开一张，主钮是“留下这一颗”
  const finish = async (id) => {          // 第十一步：取凭证，按下去，确认页点复制
    await at(11, id + ' 到了铸印'); const c11 = await P.ev('return __bd.cred()');
    await nx();
    const ok = await P.until(`document.querySelector('#sh-seal.on') && !__bd.busy`, 20000); if (!ok) notes.push(id + ' 没出确认页');
    await sleep(600);
    await P.ev(`const b = document.querySelector('#sh-seal [data-a="copy"]'); if (b) b.click(); return 1`); await sleep(400);
    const copied = await P.ev('return window.__copied || ""');
    const page = await P.ev(`return (document.querySelector('#sh-seal .sl-paper') || {}).textContent || ''`);
    res[id] = { c11, copied, page };
    await P.ev(`document.querySelector('#sh-seal [data-a="table"]').click(); return 1`); await sleep(1500);
  };
  const begin = async (id, M, way) => {
    await P.ev(`{ const F0 = __bd && __bd.F; if (F0) for (const k of Object.keys(F0)) delete F0[k]; } return 1`);
    await P.ev(`await Shell.startBuild(${JSON.stringify(M)}); return 1`); await sleep(900);
    await P.ev(SEED);
    await cl(`[data-a="way"][data-v="${way}"]`); await at(1, id + ' 进第一步');
  };
  const log = {};
  const step = async (id, n) => { (log[id] = log[id] || []).push([n, await head()]); };
  const want = (id) => !ONLY.length || ONLY.includes(id);

  if (want('bronze')) {          // 山铜纪照主线，本地之魂，带金血，掷骰子，命星三池都留，再抽一回
    const id = 'bronze'; await begin(id, MS.bronze, 'direct'); await step(id, 1);
    await cl('[data-a="soul"][data-v="native"]'); await closeSheet(); await nx(); await at(2, id); await step(id, 2);
    await setv('#b2-name', '诺拉'); await cl('[data-a="sex"][data-v="女"]'); await setv('#b2-age', '19'); await setv('#b2-height', '165cm'); await setv('#b2-look', '银灰的短发，左眼角一颗痣');
    await nx(); await at(3, id); await step(id, 3);
    await cl('.bx-race', 2); await sleep(900); await idle(); await cl('.bx-focus .sb', 0); await sleep(700); await idle(); await closeSheet();
    await nx(); await at(4, id); await step(id, 4);
    await cl('.bx-god:not(.off)', 1); await cl('[data-a="know"][data-v="1"]'); await closeSheet(); await nx(); await at(5, id); await step(id, 5);
    await cl('.bx-tier', 4); await closeSheet(); await nx(); await at(6, id); await step(id, 6);
    await cl('[data-a="stat"][data-v="roll"]'); await sleep(1300); await idle(); await nx(); await at(7, id); await step(id, 7);
    await cl('.bx-emb', 4); await closeSheet(); await setv('#b2-weapon', '塔盾'); await nx(); await at(8, id); await faceUp(); await step(id, 8);
    await keepStar('S', 0); await at(8, id + ' 留了天赋');
    await keepStar('A', 1);
    await cl('[data-a="pool"][data-v="P"]'); await faceUp(); await cl('.bx-slots .bx-star:not(.cus)', 3); await cl('[data-a="shold"]'); await closeSheet(); await cl('[data-a="draw"]'); await faceUp(); await cl('.bx-slots .bx-star:not(.cus)', 2); await nx(); await at(8, id + ' 留了体质');
    await closeSheet(); await nx(); await at(9, id); await step(id, 9);
    await cl('[data-a="oath"][data-v="守序善良"]'); await closeSheet(); await cl('[data-a="skill"]', 0); await cl('[data-a="skill"]', 2);
    await P.ev(`for (const x of document.querySelectorAll('#sh-build [data-sheet]')) if (!x.disabled) { x.value = '走查填的'; x.dispatchEvent(new Event('input', { bubbles: true })); } return 1`);
    await setv('[data-f="skill2"]', '想学会修机兵'); await nx(); await at(10, id); await step(id, 10);
    await cl('[data-a="wish"]', 1); await closeSheet(); await setv('#b2-team', '灰鸦团'); await nx(); await at(11, id); await step(id, 11);
    await setv('#b2-extra', '想要一只狗'); await cl('[data-a="entry"][data-v="open"]'); await cl('[data-a="opt"][data-v="diff|困难"]'); await cl('[data-a="opt"][data-v="tone|史诗"]');
    await finish(id);
  }
  if (want('maze')) {          // 迷宫纪照主线，身穿，带赐物，没有金血那一步
    const id = 'maze'; await begin(id, MS.maze, 'direct'); await step(id, 1);
    await cl('[data-a="soul"][data-v="isekai"]'); await closeSheet(); await setv('[data-f="world"]', '原来是城里的护士，一场车祸以后就到了这里'); await nx(); await at(2, id); await step(id, 2);
    await setv('#b2-name', '叶澄'); await cl('[data-a="sex"][data-v="女"]'); await setv('#b2-age', '26'); await nx(); await at(3, id); await step(id, 3);
    await cl('.bx-race', 0); await sleep(900); await idle(); await cl('.bx-focus .sb', 0); await sleep(700); await idle(); await closeSheet();
    await nx(); await at(5, id + ' 身穿跳过金血'); await step(id, 5);
    await cl('.bx-tier', 3); await closeSheet(); await nx(); await at(6, id); await step(id, 6);
    await cl('[data-a="stat"][data-v="cap"]'); await nx(); await at(7, id); await step(id, 7);
    await cl('.bx-emb', 9); await closeSheet(); await nx(); await at(8, id); await faceUp(); await step(id, 8);
    await keepStar('S', 0); await keepStar('A', 1); await closeSheet(); await nx(); await at(9, id); await step(id, 9);
    await cl('[data-a="oath"][data-v="混乱善良"]'); await closeSheet(); await cl('[data-a="skill"]', 1); await cl('[data-a="skill"]', 3);
    await cl('[data-a="regift"]'); await cl('[data-a="gift"]:not([data-v="-"])', 1); await closeSheet(); await nx(); await at(10, id); await step(id, 10);
    await cl('[data-a="wish"]', 0); await closeSheet(); await nx(); await at(11, id); await step(id, 11);
    await finish(id);
  }
  if (want('strife')) {          // 纷争纪自己报年份，胎穿，翻前半生：降生、家挑牌，孩童自己写，少年留白，离家挑牌
    const id = 'strife'; await begin(id, MS.strife, 'life'); await step(id, 1);
    await cl('[data-a="soul"][data-v="reborn"]'); await closeSheet(); await setv('[data-f="world"]', '前一世是个教书的'); await nx(); await at(2, id); await step(id, 2);
    await setv('#b2-name', '托尔克'); await setv('#b2-year', '3600'); await setv('#b2-age', '二十'); await nx(); await at(3, id); await step(id, 3);
    await cl('.bx-race', 1); await sleep(900); await idle(); await cl('.bx-focus .sb', 0); await sleep(700); await idle(); await closeSheet();
    await nx(); await at(3, id + ' 翻到降生', 'life');
    await cl('.bx-lopt', 0); await nx();
    await cl('.bx-lopt', 1); await nx();
    await cl('[data-a="lown"]'); await setv('.bx-lown [data-own="e"]', '跟着运粮的车队在墙后头长大，认得每一段墙的号声'); await cl('[data-a="ltag"]', 0); await setv('.bx-lown [data-own="g"]', await P.ev(`return document.querySelector('#sh-build .bx-lown [data-own="g"]').value + ' · 得了：一只铜哨'`)); await nx();
    await nx();          // 少年：留白，往下翻
    await cl('.bx-lopt', 2); await nx(); await at(4, id + ' 翻完前半生到金血'); await step(id, 4);
    await cl('[data-a="gold"][data-v="*"]'); await closeSheet(); await nx(); await at(5, id); await step(id, 5);
    await nx(); await at(6, id); await step(id, 6);
    await nx(); await at(7, id); await step(id, 7);
    await cl('.bx-emb', 13); await closeSheet(); await setv('#b2-weapon', '长戟'); await nx(); await at(8, id); await faceUp(); await step(id, 8);
    await keepStar('S', 2); await closeSheet(); await nx(); await at(9, id); await step(id, 9);
    await nx(); await at(10, id); await step(id, 10);
    await cl('[data-a="pin"]', 2); await closeSheet(); await setv('[data-f="wall"]', '北段'); await nx(); await at(11, id); await step(id, 11);
    await finish(id);
  }
  if (want('moon')) {          // 月银纪照主线，本地之魂，不要金血，兵器与技艺
    const id = 'moon'; await begin(id, MS.moon, 'direct'); await step(id, 1);
    await cl('[data-a="soul"][data-v="native"]'); await closeSheet(); await nx(); await at(2, id);
    await setv('#b2-name', '莉娅'); await cl('[data-a="sex"][data-v="自定义"]'); await setv('[data-f="sexOther"]', '不说'); await nx(); await at(3, id);
    await cl('.bx-race', 0); await sleep(900); await idle(); await cl('.bx-focus .sb', 1); await sleep(700); await idle(); await closeSheet(); await nx(); await at(4, id);
    await cl('[data-a="gold"][data-v="-"]'); await closeSheet(); await nx(); await at(5, id);
    await cl('.bx-tier', 7); await closeSheet(); await nx(); await at(6, id);
    await cl('[data-a="stat"][data-v="later"]'); await nx(); await at(7, id); await step(id, 7);
    await cl('[data-a="weapon"]', 1); await closeSheet(); await setv('#b2-style', '蓄斩'); await cl('[data-a="marts"]', 0); await closeSheet(); await cl('[data-a="school"]', 2); await closeSheet(); await nx(); await at(8, id); await faceUp();
    await nx(); await at(9, id);
    await nx(); await at(10, id); await step(id, 10);
    await setv('[data-f="wish"]', '想亲眼看一回兽王'); await nx(); await at(11, id); await step(id, 11);
    await finish(id);
  }
  if (want('now')) {          // 此刻那一本挑的起点，本地之魂
    const id = 'now'; await begin(id, MS.now, 'direct'); await step(id, 1);
    await cl('[data-a="soul"][data-v="native"]'); await closeSheet(); await nx(); await at(2, id); await step(id, 2);
    await setv('#b2-name', '米拉'); await nx(); await at(3, id);
    await cl('.bx-race', 0); await sleep(900); await idle(); await closeSheet(); await nx(); await at(4, id);
    await nx(); await at(5, id); await nx(); await at(6, id); await nx(); await at(7, id);
    await cl('.bx-emb', 10); await closeSheet(); await nx(); await at(8, id); await faceUp();
    await keepStar('P', 1); await closeSheet(); await nx(); await at(9, id); await nx(); await at(10, id); await step(id, 10);
    await cl('[data-a="rank"]', 2); await nx(); await at(11, id);
    await cl('[data-a="entry"][data-v="life"]'); await cl('[data-a="opt"][data-v="len|小说"]');
    await finish(id);
  }
  const errs = P.errs.filter((e) => !/favicon|Failed to load resource/.test(e));
  await P.close();
  return { res, notes, errs, log };
}
const mobile = W < 861;
const NEW = await walk(NEW_BASE, '改后', mobile);
const OLD = await walk(OLD_BASE, '改前', mobile);
let bad = 0;
for (const id of Object.keys(NEW.res)) {
  const a = NEW.res[id], b = OLD.res[id] || {};
  const s1 = a.c11 === b.c11, s2 = a.copied === b.copied, s3 = a.copied === a.c11, s4 = a.page === b.page;
  if (!(s1 && s2 && s3 && s4 && a.c11)) bad++;
  console.log(`${id}　第十一步的凭证 ${s1 ? '一样' : '✗ 不一样'}（${(a.c11 || '').length} 字）　确认页复制出去的 ${s2 ? '一样' : '✗ 不一样'}（${(a.copied || '').length} 字，${s3 ? '跟第十一步那一份一字不差' : '✗ 跟第十一步那一份不一样'}）　确认页上排的字 ${s4 ? '一样' : '✗ 不一样'}`);
  fs.writeFileSync(`${OUT}/${W}x${H}_${id}_改后.txt`, a.copied || a.c11 || ''); if (!(s1 && s2)) fs.writeFileSync(`${OUT}/${W}x${H}_${id}_改前.txt`, b.copied || b.c11 || '');
}
for (const [tag, R] of [['改后', NEW], ['改前', OLD]]) { if (R.notes.length) { bad += R.notes.length; console.log(tag, '走查里的毛病', R.notes.length, '处'); for (const n of R.notes) console.log('   ', n); } if (R.errs.length) { bad += R.errs.length; console.log(tag, '控制台报错', R.errs.slice(0, 6)); } }
fs.writeFileSync(`${OUT}/${W}x${H}_每一步的标题和她的话_改后.json`, JSON.stringify(NEW.log, null, 1));
fs.writeFileSync(`${OUT}/${W}x${H}_每一步的标题和她的话_改前.json`, JSON.stringify(OLD.log, null, 1));
console.log(`\n${W}x${H}　${Object.keys(NEW.res).length} 种走法，对不上或有毛病的 ${bad} 处`);
process.exitCode = bad ? 1 : 0;
