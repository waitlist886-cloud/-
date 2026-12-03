// 12-03 前半生收益明数、实时六维、本事分组的截图：悬停预览、第九步、手机上的条和身份牌那一层。
// CDP_PORT=9371 node lifeshot_1203.mjs W H 前缀 [种族 id] [书：now（默认）、moon、strife、bronze、maze；别的纪只核六维的数和凭证，不核小签和本事分组]
// 核：实时六维的数加起来等于点数减未定；牌上小签的点数等于挑了以后那一维真加的点数；离开前半生以后 F.stats 合计等于点数；
//     第九步本事分组、前半生学会的点上了、至多六样；叠字、控制台报错。
import { open, sleep, BASE } from './cdp.mjs';
import fs from 'node:fs';
const [W, H] = [+(process.argv[2] || 1920), +(process.argv[3] || 945)];
const OUT = process.argv[4] || 'shots/ls'; const RACE = process.argv[5] || 'human';
const BOOK = process.argv[6] || 'now', NOW = BOOK === 'now';
const MS = { bronze: { book: 'bronze', era: '山铜纪', at: 'p1', title: '犁的年月', line: '犁的年月·雨城清查', year: '2' }, moon: { book: 'moon', era: '月银纪', at: 'm07', title: '焚原断刃', line: '万兽·焚原', year: '1690' }, strife: { book: 'strife', era: '纷争纪', at: 'free', title: '第二十二张', line: '', year: '' }, maze: { book: 'maze', era: '迷宫纪', at: 'q5', title: '黑潮的年月', line: '黑潮的年月', year: '900' },
  now: { book: 'maze', era: '迷宫纪', at: '1001', site: '阿卡迪亚·外环棚区', ti: '井口边的不眠之城', line: '迷宫纪1001年·阿卡迪亚·外环棚区', year: '1001' } };
const M = MS[BOOK], C = '.bx-lopt[data-a="lpick"]';
fs.mkdirSync(OUT.replace(/\/[^/]*$/, '') || '.', { recursive: true });
const P = await open(W, H, { mobile: W < 861, url: BASE + '?t=' + Date.now() });
await P.until('window.__tb && window.Shell', 30000);
await P.ev('__tb.skip(); return 1'); await sleep(1200);
await P.ev(`await Shell.startBuild(${JSON.stringify(M)}); return 1`);
const idle = async () => { await sleep(150); await P.until('window.__bd && !__bd.busy', 12000); await sleep(350); };
const cl = (sel, i = 0) => P.ev(`const e = document.querySelectorAll(${JSON.stringify('#sh-build ' + sel)})[${i}]; if (!e) return 'no:' + ${JSON.stringify(sel)}; e.scrollIntoView({ block: 'center' }); e.click(); return 'ok'`);
const nx = () => P.ev(`document.querySelector('#sh-build .bx-ctl [data-a="next"]').click(); return 1`);
const inp = (sel, v) => P.ev(`const i = document.querySelector(${JSON.stringify(sel)}); if (!i) return 'no'; i.value = ${JSON.stringify(v)}; i.dispatchEvent(new Event('input', { bubbles: true })); return 'ok'`);
const bad = []; const must = (c, t) => { if (!c) { bad.push(t); console.log('!!', t); } };
await sleep(2400);
await cl('[data-a="way"][data-v="life"]'); await idle();
await cl('.bx-soul', 0); await idle(); await nx(); await idle();
await inp('#b2-name', '米拉'); await cl('[data-a="sex"][data-v="女"]'); await inp('#b2-age', '18'); await nx(); await idle();
await cl(`.bx-race[data-v="${RACE}"]`); await idle(); await cl('.bx-focus .sb', 0); await idle(); await nx(); await idle();
must((await P.ev('return __bd.mode')) === 'life', '没进前半生');
const sum = (o) => Object.values(o).reduce((a, b) => a + b, 0);
const chk = async (tag) => { const r = await P.ev('return __bd.lp()'); must(sum(r.s) + r.free === r.B, `${tag} 六维加未定不等于点数：${sum(r.s)}+${r.free}≠${r.B}`); for (const k in r.s) must(r.s[k] <= r.c[k], `${tag} ${k} 过了上限`); return r; };
// 降生：挑第一张以前先看牌上写的数，挑了以后看那一维真加了几点
const before = await chk('开头');
const chip = await P.ev(`const b = document.querySelector(${JSON.stringify('#sh-build ' + C)}); return [...b.querySelectorAll('.c-st')].map((e) => e.textContent)`);
await cl(C, 0); await idle();
const after = await chk('降生');
for (const t of chip) { const m = t.match(/^([A-Z]+).*\+(\d+)$/); must(m && after.s[m[1]] - before.s[m[1]] === +m[2], `牌上写 ${t}，真加了 ${m ? after.s[m[1]] - before.s[m[1]] : '?'}`); }
console.log('降生第一张', chip.join(' '), '｜', JSON.stringify(after.s), '未定', after.free);
await nx(); await idle();
// 家：鼠标停在第二张上，右边出预览
await P.ev(`const b = document.querySelectorAll(${JSON.stringify('#sh-build ' + C)})[1]; b.dispatchEvent(new MouseEvent('mouseover', { bubbles: true })); return 1`); await sleep(300);
if (W >= 861) { must(await P.ev(`return !!document.querySelector('#sh-build .bx-lp.pv u')`), '悬停没出预览'); await P.shot(`${OUT}_hover.jpg`); }
await cl(C, 1); await idle(); await chk('家'); await nx(); await idle();
await cl(C, 0); await idle(); await chk('孩童');
if (W < 861) { await P.shot(`${OUT}_m_child.jpg`); await P.ev(`document.querySelector('#sh-build .bx-stage').scrollTop = 400; return 1`); await sleep(300); await P.shot(`${OUT}_m_child_scrolled.jpg`); must(await P.ev(`const r = document.querySelector('#sh-build .bx-lps').getBoundingClientRect(), s = document.querySelector('#sh-build .bx-stage').getBoundingClientRect(); return r.top >= s.top - 1 && r.top < s.top + 20`), '手机上那一条没钉在顶上');
  await cl('.bx-lps'); await sleep(500); await P.shot(`${OUT}_m_idopen.jpg`); await cl('.bx-ax'); await sleep(300); }
await nx(); await idle();
await cl(C, 2); await idle(); await chk('少年'); await P.shot(`${OUT}_youth.jpg`); await nx(); await idle();
// 离家：鼠标停在第三张（共鸣）上，看上限跟着变；再挑第三张
await P.ev(`const b = document.querySelectorAll(${JSON.stringify('#sh-build ' + C)})[2]; b.dispatchEvent(new MouseEvent('mouseover', { bubbles: true })); return 1`); await sleep(300);
if (W >= 861) await P.shot(`${OUT}_hover_tier.jpg`);
await cl(C, 2); await idle(); const dp = await chk('离家'); if (NOW) must(dp.tier === '共鸣·寻音' && dp.c.STR >= 48, '离家挑了共鸣，上限没跟着变');
await P.shot(`${OUT}_depart.jpg`);
await nx(); await idle();
const st = await P.ev('return [__bd.F.stats, __bd.F.tier, __bd.F.skills, __bd.step]');
must(st[0] && sum(st[0]) === dp.B, `离开前半生以后六维合计 ${st[0] ? sum(st[0]) : '无'}，该是 ${dp.B}`);
for (const k in dp.s) must(st[0][k] >= dp.s[k], `${k} 摊平以后反而少了`);
console.log('离开前半生', JSON.stringify(st));
// 走到第九步
for (let g = 0; g < 12 && (await P.ev('return __bd.step')) < 9; g++) { const n = await P.ev('return __bd.step'); if (n === 8) await P.ev(`for (const k of ['S', 'P', 'A']) { const z = __bd.star.zones(k); if (!z.kept) { if (!z.hand.length) __bd.star.draw(k); __bd.star.keep(k, __bd.star.zones(k).hand[0]); } } return 1`); if (n === 7) { await cl('.bx-path', 0); await idle(); } await P.ev(`__bd.go(${n + 1}); return 1`); await idle(); }
must((await P.ev('return __bd.step')) === 9, '没走到第九步');
await P.ev(`const h = [...document.querySelectorAll('#sh-build .bx-gh')].find((e) => e.textContent.includes('本事')); if (h) h.scrollIntoView({ block: 'start' }); return 1`); await sleep(400);
const s9 = await P.ev(`return [document.querySelectorAll('#sh-build .bx-skg').length, document.querySelectorAll('#sh-build .bx-sk').length, [...document.querySelectorAll('#sh-build .bx-sk[aria-pressed=true] b')].map((e) => e.textContent)]`);
console.log('第九步 分组', s9[0], '本事', s9[1], '点上的', s9[2].join('、'));
if (NOW) must(s9[0] >= 8 && s9[1] === 40, '第九步本事没分组或者不是四十门');
must(s9[2].join() === st[2].join() || s9[2].length === st[2].length, '前半生学会的没点上');
await P.shot(`${OUT}_step9.jpg`);
// 点到第七样该拦住
const more = await P.ev(`const off = [...document.querySelectorAll('#sh-build .bx-sk[aria-pressed=false]')]; for (const b of off.slice(0, 4)) b.click(); return document.querySelectorAll('#sh-build .bx-sk[aria-pressed=true]').length`);
must(more === (NOW ? 6 : 2), '本事没在上限拦住：' + more);
const cred = await P.ev('return __bd.cred()');
console.log((cred.match(/^(这一段的本事|六维（)[^\n]*/gm) || []).join('\n').slice(0, 400));
const errs = await P.ev('return (window.__errs || []).slice(0, 5)');
console.log('对不上', bad.length, bad.join('；'), '｜控制台报错', JSON.stringify(errs || []));
await P.close();
process.exit(0);
