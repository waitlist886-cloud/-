// 前半生·一棵树（月银纪那一页）嵌进门面建档（12-13，照 纷争纪/walk_embed_strife.mjs 改的）：月银纪那一本挑一个开局年份进建档，
// 门口点“沉浸人生”开树（外壳照 data/tree_eras.json 开 tree/moon.html），交给命运长完，带回她面前，走到铸印出凭证。
// 第七个参数写 strife 是纷争纪那一本元年开局（tree_eras.json 的 moon_s1，外壳把年份加 10080 带进树那一页，等于月银纪 10081 年）。
// 核：树那一页收到的开局年份对得上；带回来以后魂、种族、命路、六维、本事、誓心填上了，本事里通用名册的也收了；凭证里有树的几行。
//   CDP_PORT=9377 node 底稿/门面/第二轮/建档/转生模拟/铺开四纪/月银纪/walk_embed_moon.mjs <宽> <高> <截图前缀> [魂 so_n|so_e|so_i] [开局年份，默认 3500] [书 moon|strife，默认 moon]
const { open, sleep, BASE } = await import('file:///E:/aldran_art/底稿/门面/第二轮/建档/tools/cdp.mjs');
import fs from 'node:fs';
const [W, H] = [+(process.argv[2] || 1920), +(process.argv[3] || 945)];
const OUT = process.argv[4] || 'shots/emp'; const SO = process.argv[5] || 'so_n'; const YR = process.argv[6] || '3500'; const BK = process.argv[7] || 'moon';
fs.mkdirSync(OUT.replace(/\/[^/]*$/, '') || '.', { recursive: true });
const M = BK === 'strife' ? { book: 'strife', era: '纷争纪', title: '第一张', ti: '', line: '纷争纪元年', year: '元年' } : { book: 'moon', era: '月银纪', title: '月银纪', ti: '', line: '月银纪' + YR + '年', year: YR };
const WANT = BK === 'strife' ? '10081' : YR;
const P = await open(W, H, { mobile: W < 861, url: BASE + '?t=' + Date.now() });
await P.until('window.__tb && window.Shell && window.__bd', 30000);
await P.ev('__tb.skip(); return 1'); await sleep(1200);
await P.ev(`await Shell.startBuild(${JSON.stringify(M)}); return 1`);
const idle = async () => { await sleep(150); await P.until('window.__bd && !__bd.busy', 12000); await sleep(300); };
const bad = []; const must = (c, t) => { if (!c) bad.push(t); };
const TW = `document.querySelector('#sh-build .bx-tree iframe')`;
await sleep(2000);
await P.ev(`document.querySelector('#sh-build [data-a="way"][data-v="life"]').click(); return 1`);
must(await P.until(`${TW} && ${TW}.contentWindow.__tree && ${TW}.contentWindow.__tree.EMBED`, 15000), '树那一页没开');
await sleep(1500);
const land = await P.ev(`return ${TW}.contentWindow.__tree.LAND_PL`), yr = await P.ev(`return ${TW}.contentWindow.__YR()`);
console.log('树那一页认的开局年份', yr, '｜落脚', land || '（没有起点，自己挑）');
must(String(yr) === String(WANT), '开局年份没带进树那一页：' + yr);
await P.shot(`${OUT}_01_tree.jpg`);
await P.ev(`${TW}.contentWindow.__tree.fateAs(${JSON.stringify(SO)}); return 1`);
await sleep(2500);
await P.shot(`${OUT}_02_tree_end.jpg`);
const pl = await P.ev(`const T = ${TW}.contentWindow.__tree, p = T.payload(); return { soul: p.soul, race: p.race, sub: p.sub, place: p.place, gift: p.gift, path: p.path, style: p.style, school: p.school, marts: p.marts, stars: Object.fromEntries(Object.entries(p.stars).map(([k, x]) => [k, x && x.n + '|' + x.id + '|' + x.cus])), stats: p.stats, skills: p.skills, oath: p.oath, items: p.items, lines: p.lines.length }`);
console.log('交回的', JSON.stringify(pl));

// CUS=1：交回去以前把命路、赐物换成自己写的（核外壳接不接得住）
if (process.env.CUS) await P.ev(`${TW}.contentWindow.eval("(function(){ var p = window.__tree.payload(); p.path = '*'; p.pathCustom = '灯下补网：补渔网的手艺，夜里看得清线'; if (p.soul === 'isekai') { p.gift = '走慢三分的怀表'; p.giftCus = '从原来的世界一起掉下来的表，背面刻着一个名字'; } parent.postMessage({ aldran: 1, t: 'tree-done', p: p }, '*'); })()"); return 1`);
else await P.ev(`const b = ${TW}.contentDocument.querySelector('[data-a="done"]'); b.click(); return 1`);
must(await P.until(`!${TW} && __bd.mode === 'step'`, 12000), '带回来以后没回到建档');
console.log('带回来停在第', await P.ev('return __bd.step'), '步');
await idle();
const F = await P.ev(`const F = __bd.F; return { soul: F.soul, race: F.race, sub: F.sub, kin: F.kin, name: F.name, ai2: (F._ai || {})[2], sex: F.sex, age: F.age, look: F.look, build: F.build, goldN: F.goldN, path: F.path, weapon: F.weapon, style: F.style, marts: F.marts, school: F.school, sS: F.starS, sP: F.starP, sA: F.starA, scP: F.scPn, stats: F.stats, skills: F.skills, oath: F.oath, wish: F.wish || F.wishPick, sheet: F.sheet, giftN: F.giftN, tree: !!F._tree }`);
console.log('建档里的', JSON.stringify(F));
must(F.tree && F.soul === pl.soul && F.race === pl.race, '魂或种族没带回来');
must(F.stats && Object.values(F.stats).reduce((a, b) => a + b, 0) > 6, '六维没填');
must(F.sex && F.look && F.oath && F.wish, '性别、样子、誓心、初心没带回来');
must(F.name || F.ai2, '名字没带回来，也没交给她');
if (process.env.CUS) must(F.path === '*', '自己写的命路没带回来');
else if (pl.style) must(F.style === pl.style, '风格（这一手的叫法）没带回来');
if (SO === 'so_i' && !process.env.CUS) must(F.giftN === (pl.gift || ''), '赐物没带回来');
await P.shot(`${OUT}_03_back.jpg`);
const seen = [];
for (let g = 0; g < 16; g++) {
  const st = await P.ev('return __bd.step'); seen.push(st);
  if (st === 8 || st === 9 || st === 7) await P.shot(`${OUT}_04_step${st}.jpg`);
  if (st === 11) break;
  await P.ev(`document.querySelector('#sh-build .bx-ctl [data-a="next"]').click(); return 1`); await idle();
  const st2 = await P.ev('return __bd.step');
  if (st2 === st) { const f = await P.ev(`const e = document.querySelector('#sh-build .bx-flash'); return e ? e.textContent : ''`); console.log('停在第', st, '步：', f); await P.ev(`const b = document.querySelector('#sh-build .bx-ctl [data-a="toher"]'); if (b && !b.hidden) b.click(); return 1`); await idle(); await P.ev(`document.querySelector('#sh-build .bx-ctl [data-a="next"]').click(); return 1`); await idle(); }
}
console.log('走过的步', seen.join(' '));
const cred = await P.ev('return __bd.cred()');
fs.writeFileSync(`${OUT}_凭证.txt`, cred || '');
must(/前半生·根|嫁接：/.test(cred || ''), '凭证里没有树的几行');
{ const c2 = (cred || '').split('\n').filter((l) => !/只给 AI/.test(l)).join('\n'); const PN = ['渊垒', '摧锋', '断罪', '惊弦', '死舞', '沸血', '洪流', '极光', '千锤', '天平', '鼎镬', '悲悯', '枯荣', '魔梭', '无形', '绝影', '诡刃', '熔心', '真理', '阵剑', '行猎', '铁律', '解构'];
  const hit = PN.filter((w) => c2.replace(/【[^】]*】/g, '').includes(w)); console.log('凭证里（只给 AI 那一行除外）的路名', hit.join('、') || '没有', '｜“命路”', (c2.match(/命路/g) || []).length, '处');
  const e18 = (cred || '').match(/十八岁那一刻：[^\n]*/); console.log('凭证里的十八岁那一刻', e18 ? e18[0] : '（没有）'); }
const sk0 = (pl.skills || []).map((x) => x[0]), skF = F.skills || [];
console.log('树带回的本事', sk0.join('、'), '｜建档里收下的', skF.join('、'));
must(!sk0.length || skF.length, '本事一样也没收下');
if (process.env.CUS) { must(/自定义命路：灯下补网/.test(cred || ''), '凭证里没有自己写的命路'); if (SO === 'so_i') must(/神殿赐物：走慢三分的怀表（自己写的/.test(cred || ''), '凭证里没有自己写的赐物'); }
await P.shot(`${OUT}_05_step11.jpg`);
const E1 = P.errs.filter((e) => !/favicon/.test(e)); console.log('报错', E1.length ? E1.join('\n') : 0);
console.log(bad.length ? '不对：' + bad.join('；') : '都对');
await P.close();
process.exit(0);
