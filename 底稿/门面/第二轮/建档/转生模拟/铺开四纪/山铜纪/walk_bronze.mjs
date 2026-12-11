// 前半生·一棵树（山铜纪）那一页的走查（12-10，照 样张_树/walk_races.mjs、fate_check.mjs、shot_tree.mjs 改的）。
//   先出页面：python -I -X utf8 底稿/门面/第二轮/建档/转生模拟/样张_树/mk_tree.py --era bronze
//   CDP_PORT=9377 node 底稿/门面/第二轮/建档/转生模拟/铺开四纪/山铜纪/walk_bronze.mjs [交给命运几回，默认 300] [每支几棵，默认 2] [截图目录，不写不截]
// 本地服务 8774（根是 底稿/门面/）要开着。开局年份 20、150、350、450、700、900、990 各开一回（页面认 ?y=），每一年：
//   一、交给命运（回数照年份摊开），数漏层、留白、没走完、报错，长出来的东西年份对不对得上（出生地、养大的人家、叶子、星、赐物、老家族、捡回去的老传奇都带年份窗）；
//   二、各族各支：照 walk_races 的种法，挑一处这一族这一支长得出的出生地，往后一层一层“替我挑一个”，长不出来的列出来（一年里长不出不算错，九个年份都长不出才算）；
//   三、给了截图目录的，电脑 1920×945、手机 390×844 各截几张（种在哪里、谁把你养大、十二年头一格、命星、十八岁那页）。
const { open, sleep } = await import('file:///E:/aldran_art/底稿/门面/第二轮/建档/tools/cdp.mjs');
const N = +(process.argv[2] || 300), PER = +(process.argv[3] || 2), SHOT = process.argv[4] || '';
const YEARS = [20, 150, 350, 500, 620, 700, 800, 900, 940];
const base = 'http://localhost:8774/' + ['第二轮', '建档', '转生模拟', '样张_树', 'tree_bronze.html'].map(encodeURIComponent).join('/');
const fs = await import('node:fs');
if (SHOT) fs.mkdirSync(SHOT, { recursive: true });
let bad = 0, errs = 0;
const cover = {};          // 族·支 → 长得出的年份
for (const Y of YEARS) {
  const P = await open(1920, 945, { url: base + '?y=' + Y });
  await P.until('window.__tree && document.querySelector(".op")'); await sleep(500);
  const yr = await P.ev('return window.__YR()');
  const r = await P.ev(`const T = window.__tree, Y = ${Y}, N = ${Math.ceil(N / YEARS.length)};
const inW = (n) => !n || !n.ys || (Y >= n.ys[0] && Y <= n.ys[1]);
const BYID = Object.fromEntries(NODES.map((n) => [n.id, n]));
const o = { n: 0, miss: 0, blank: 0, noend: 0, yrBad: [], isk: 0, dao: 0, places: new Set(), orgs: new Set(), leaves: 0, adopt: 0, gift: 0, kin: 0, bad: [] };
for (let k = 0; k < N; k++) {
  document.querySelector('[data-a=fate]').click(); o.n++;
  const p = T.picks(), so = (p.soul || {}).id, isk = so === 'so_i'; if (isk) o.isk++;
  for (const L of T.LAYERS) { if (!p[L.k] || p[L.k].part) { o.miss++; if (o.bad.length < 6) o.bad.push(so + ' 漏 ' + L.k); } else if (L.slot != null && p[L.k].id === '-' && !isk) { o.blank++; if (o.bad.length < 6) o.bad.push('留白 ' + L.k + ' @' + (p.place || {}).id); } }
  if (!document.querySelector('#end.on')) o.noend++;
  for (const L of T.LAYERS) { const id = (p[L.k] || {}).id; const n = id && BYID[id]; if (n && !inW(n)) o.yrBad.push(L.k + ':' + id + ' ' + JSON.stringify(n.ys)); if (n && L.k === 'place') o.places.add(n.t); if (n && L.k === 'org') o.orgs.add(n.t); if (n && L.slot != null) o.leaves++; }
  const c = T.ctx(T.LAYERS.length);
  if (c.adopter) { o.adopt++; if (!inW(c.adopter)) o.yrBad.push('老传奇 ' + c.adopter.n); }
  const F = T.fruit(c); if (F.path) o.dao++;
  for (const x of [F.spec, F.pas, F.art]) if (x && x.id && !x.om && !x.cus) { const s = [...SPECIALS, ...PASSIVES, ...ARTS].find((z) => String(z.id) === String(x.id)); if (s && !inW(s)) o.yrBad.push('星 ' + x.n + ' ' + JSON.stringify(s.ys)); }
  if (isk && c.gift && c.gift !== '-') { o.gift++; const g = GIFTS.find((z) => z.n === c.gift); if (g && !inW(g)) o.yrBad.push('赐物 ' + g.n); }
}
const cred = window.__tree.cred || '';
return { n: o.n, miss: o.miss, blank: o.blank, noend: o.noend, isk: o.isk, dao: o.dao, adopt: o.adopt, gift: o.gift, places: o.places.size, orgs: o.orgs.size, leaves: o.leaves, yrBad: o.yrBad.slice(0, 8), yrBadN: o.yrBad.length, bad: o.bad, e18: (cred.match(/十八岁那一刻：[^\\n]*/) || [''])[0].slice(0, 60) };`);
  // 各族各支
  const cv = await P.ev(`const T = window.__tree, PER = ${PER};
const grow = () => { let g = 0; while (T.cur < T.LAYERS.length && g++ < 40) { if (T.LAYERS[T.cur].k === 'dao') { let b = document.querySelector('[data-a=daook]'); if (!b) { const t = document.querySelector('[data-tie]'); if (t) t.click(); b = document.querySelector('[data-a=daook]'); } if (b) b.click(); else break; } else document.querySelector('[data-a=her]').click(); } };
const reset = () => document.querySelector('[data-a=reset]').click();
const iR = T.LAYERS.findIndex((L) => L.k === 'race'), iS = T.LAYERS.findIndex((L) => L.k === 'sub'), iP = T.LAYERS.findIndex((L) => L.k === 'place'), iSo = T.LAYERS.findIndex((L) => L.k === 'soul');
reset(); T.choose(iSo, 'so_n', 'a');
const races = NODES.filter((n) => n.L === 'race').map((n) => ({ id: n.id, t: n.t }));
const out = [];
for (const R of races) {
  const subs = NODES.filter((n) => n.L === 'sub' && ((n.need || {}).race || []).includes(R.id.slice(2))).map((n) => ({ id: n.id, t: n.t }));
  for (const S of subs.length ? subs : [null]) {
    let ok = 0, miss = 0, blank = 0, noend = 0; const why = [];
    for (let k = 0; k < PER; k++) {
      reset(); T.choose(iSo, 'so_n', 'a');
      const pl = T.options(iP).list.slice().sort(() => Math.random() - .5); let planted = false;
      for (const p of pl) { T.choose(iP, p.id, 'a'); if (!T.options(iR).list.some((n) => n.id === R.id)) continue; T.choose(iR, R.id, 'a'); if (S && !T.options(iS).list.some((n) => n.id === S.id)) continue; if (S) T.choose(iS, S.id, 'a'); planted = true; break; }
      if (!planted) continue;
      grow(); ok++; const p = T.picks();
      for (const L of T.LAYERS) { if (!p[L.k]) { miss++; why.push('漏 ' + L.k); } else if (L.slot != null && p[L.k].id === '-') { blank++; why.push('留白 ' + L.k + ' @' + (p.place || {}).id); } }
      if (!document.querySelector('#end.on')) { noend++; why.push('停在 ' + (T.LAYERS[T.cur] || {}).k + ' @' + (p.place || {}).id); }
    }
    out.push({ k: R.t + (S ? '·' + S.t : ''), ok, miss, blank, noend, why: why.slice(0, 3) });
  }
}
return out;`);
  let cb = 0;
  for (const x of cv) { (cover[x.k] = cover[x.k] || []); if (x.ok) cover[x.k].push(Y); cb += x.miss + x.blank + x.noend; }
  const grownSub = cv.filter((x) => x.ok).length;
  console.log(`开局 ${Y} 年（页面认的 ${yr}）：命运 ${r.n} 回，漏层 ${r.miss}，留白 ${r.blank}，没走完 ${r.noend}，年份对不上 ${r.yrBadN}｜见过出生地 ${r.places} 处、人家 ${r.orgs} 家，立住命路 ${r.dao}，老传奇捡回去 ${r.adopt}，身穿 ${r.isk}（系了赐物 ${r.gift}）｜各族各支长得出 ${grownSub}/${cv.length}，那几棵漏层留白合计 ${cb}`);
  if (r.bad.length) console.log('  ', r.bad.join('；'));
  const nog = cv.filter((x) => !x.ok).map((x) => x.k); if (nog.length) console.log('   这一年长不出：', nog.join('、'));
  for (const x of cv) if (x.why.length) console.log('   ', x.k, x.why.join('；'));
  if (r.yrBad.length) console.log('  年份：', r.yrBad.join('；'));
  console.log('  ', r.e18);
  const E1 = P.errs.filter((e) => !/favicon/.test(e)); bad += r.miss + r.blank + r.noend + r.yrBadN + cb; errs += E1.length;
  if (E1.length) console.log('  报错', E1.slice(0, 4).join('\n'));
  await P.close();
}
const never = Object.entries(cover).filter(([, ys]) => !ys.length).map(([k]) => k);
console.log('九个年份都长不出来的族·支：', never.join('、') || '没有');
console.log('各族各支长得出的年份：', Object.entries(cover).map(([k, ys]) => k + ' ' + (ys.length === YEARS.length ? '全' : ys.join('/') || '—')).join('｜'));
// 截图
if (SHOT) {
  for (const [W, H, tag] of [[1920, 945, 'pc'], [390, 844, 'mb']]) {
    const P = await open(W, H, { mobile: W < 980, url: base + '?y=500' });
    await P.until('window.__tree && document.querySelector(".op")'); await sleep(700);
    const pick = (k, f) => P.ev(`const T=window.__tree,i=T.LAYERS.findIndex((L)=>L.k===${JSON.stringify(k)}),L=T.options(i).list,n=L.find(${f})||L[0]; T.choose(i,n.id,(n.two&&n.two[0].face)||'a'); return n.t`);
    await P.ev('window.scrollTo(0,0); return 1'); await sleep(300); await P.shot(`${SHOT}/${tag}_0_种子.jpg`);
    await pick('soul', "n=>n.id==='so_n'"); await sleep(900); await P.shot(`${SHOT}/${tag}_1_种在哪里.jpg`);
    await pick('place', "n=>/雨城|门洞/.test(n.t)"); await sleep(600);
    for (const k of ['race', 'sub', 'blood', 'month']) { await pick(k, 'n=>1'); await sleep(500); }
    await P.ev('window.scrollTo(0,0); return 1'); await sleep(500); await P.shot(`${SHOT}/${tag}_2_谁把你养大.jpg`);
    await pick('org', 'n=>1'); await sleep(600);
    await P.ev(`const T=window.__tree; let g=0; while (T.cur < T.LAYERS.length && T.LAYERS[T.cur].k !== 's0' && g++ < 10) document.querySelector('[data-a=her]').click(); return 1`); await sleep(2600);
    await P.ev('window.scrollTo(0,0); return 1'); await sleep(300); await P.shot(`${SHOT}/${tag}_3_头一格.jpg`);
    await P.ev(`const T=window.__tree; let g=0; while (T.cur < T.LAYERS.length && g++ < 40) { if (T.LAYERS[T.cur].k === 'dao') { let b = document.querySelector('[data-a=daook]'); if (!b) { const t = document.querySelector('[data-tie]'); if (t) t.click(); b = document.querySelector('[data-a=daook]'); } if (b) b.click(); else break; } else document.querySelector('[data-a=her]').click(); } return 1`); await sleep(3200);
    await P.ev('window.scrollTo(0,0); return 1'); await sleep(400); await P.shot(`${SHOT}/${tag}_4_十八岁.jpg`);
    await P.ev(`const e=document.querySelector('#end .note'); if (e) e.scrollIntoView({block:'center'}); return 1`); await sleep(400); await P.shot(`${SHOT}/${tag}_5_十八岁那一刻.jpg`);
    const E2 = P.errs.filter((e) => !/favicon/.test(e)); errs += E2.length; if (E2.length) console.log('截图那一回报错', E2.slice(0, 4).join('\n'));
    await P.close();
  }
  console.log('截图在', SHOT);
}
console.log('漏层、留白、没走完、年份对不上合计', bad, '｜报错', errs);
process.exit(0);
