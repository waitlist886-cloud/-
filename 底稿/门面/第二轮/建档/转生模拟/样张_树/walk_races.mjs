// 一族一族走（12-04，races/<族>.py 写进来以后用）：每一族每一支挑定了根和干，往后一层一层“交给她”，长若干棵。
//   CDP_PORT=9371 node 底稿/门面/第二轮/建档/转生模拟/样张_树/walk_races.mjs [每支几棵，默认 20] [宽] [高]
// 本地服务 8774（根是 底稿/门面/）要开着。数这几样：漏层、留白、报错；出生地、养大的人家、小毛病、叶子里这一族自己写的占几成；
// 叶子接着上一片长的占几成；这一支长了这么多棵，一共见过几片不同的叶子；立住命路的几成。
const { open, sleep } = await import('file:///E:/aldran_art/底稿/门面/第二轮/建档/tools/cdp.mjs');
const N = +(process.argv[2] || 20), [W, H] = [+(process.argv[3] || 1920), +(process.argv[4] || 945)];
const url = 'http://localhost:8774/' + ['第二轮', '建档', '转生模拟', '样张_树', 'tree.html'].map(encodeURIComponent).join('/');
const P = await open(W, H, { mobile: W < 980, url });
await P.until('window.__tree && document.querySelector(".op")');
await sleep(500);
const res = await P.ev(`const T = window.__tree, N = ${N};
const grow = () => { let g = 0; while (T.cur < T.LAYERS.length && g++ < 40) { if (T.LAYERS[T.cur].k === 'dao') { let b = document.querySelector('[data-a=daook]'); if (!b) { const t = document.querySelector('[data-tie]'); if (t) t.click(); b = document.querySelector('[data-a=daook]'); } if (b) b.click(); else break; } else document.querySelector('[data-a=her]').click(); } };
const reset = () => document.querySelector('[data-a=reset]').click();
reset();
const iR = T.LAYERS.findIndex((L) => L.k === 'race'), iS = T.LAYERS.findIndex((L) => L.k === 'sub'), iP = T.LAYERS.findIndex((L) => L.k === 'place'), iSo = T.LAYERS.findIndex((L) => L.k === 'soul');
const races = T.options(iR).list.map((n) => ({ id: n.id, t: n.t }));
/* 12-05 起先种种子（魂）、再挑出生地、再长根：挑一处这一族这一支长得出的出生地 */
const plant = (R, S, k) => {
  reset(); T.choose(iSo, T.options(iSo).list[k % 2].id, 'a');
  const pl = T.options(iP).list.slice().sort(() => Math.random() - .5);
  for (const p of pl) { T.choose(iP, p.id, 'a'); if (!T.options(iR).list.some((n) => n.id === R.id)) continue; T.choose(iR, R.id, 'a'); if (S && !T.options(iS).list.some((n) => n.id === S.id)) continue; if (S) T.choose(iS, S.id, 'a'); return true; }
  return false;
};
const out = [];
for (const R of races) {
  reset(); T.choose(iR, R.id, 'a');
  const subsL = T.options(iS).list.map((n) => ({ id: n.id, t: n.t })), subs = subsL.length ? subsL : [null];
  for (const S of subs) {
    const o = { race: R.t, sub: S ? S.t : '', n: 0, miss: 0, blank: 0, noend: 0, dao: 0, leaf: 0, own: 0, kid: 0, place: 0, org: 0, omen: 0, seen: new Set(), places: new Set(), bd: 0, bds: new Set() };
    for (let k = 0; k < N; k++) {
      if (!plant(R, S, k)) { o.miss++; continue; } grow();
      const p = T.picks(); o.n++;
      for (const L of T.LAYERS) { if (!p[L.k]) o.miss++; else if (L.slot != null && p[L.k].id === '-') o.blank++; }
      const nd = (id) => NODES.find((x) => x.id === id);
      const pl = p.place && nd(p.place.id); if (pl) { o.places.add(pl.t); if (pl.src) o.place++; }
      const og = p.org && nd(p.org.id); if (og && og.src) o.org++;
      const sp = p.star && p.star.P, om = sp && sp.startsWith('om:') && nd(sp.slice(3)); if (om && om.src) o.omen++;          // 命星那一层留下的体质是这一族写的小毛病
      T.LAYERS.forEach((L, i) => {
        if (L.slot == null) return; const id = p[L.k] && p[L.k].id; if (!id || id === '-') return; const n = nd(id); if (!n) return;
        o.leaf++; o.seen.add(id); if (n.src) o.own++;
        if (L.slot > 0) { const prev = p[T.LAYERS[i - 1].k].id; if (n.fr && n.fr.includes(prev)) o.kid++; }
      });
      if (!document.querySelector('#end.on')) o.noend++;
      const CC = T.ctx(T.LAYERS.length), F = T.fruit(CC); if (F.path) o.dao++; const bk = Object.keys(CC.bonds || {}); if (bk.length) o.bd++; bk.forEach((k) => o.bds.add(k));
    }
    out.push({ race: o.race, sub: o.sub, n: o.n, miss: o.miss, blank: o.blank, noend: o.noend, dao: o.dao, place: o.place, org: o.org, omen: o.omen, own: Math.round(100 * o.own / Math.max(1, o.leaf)) + '%', chain: Math.round(100 * o.kid / Math.max(1, o.leaf - o.n)) + '%', seen: o.seen.size, places: o.places.size, bd: o.bd, bds: [...o.bds].join(',') });
  }
}
return out`);
console.log('族｜支｜棵｜漏层｜留白｜没到十八岁｜立住命路｜出生地是这一族写的｜养大的人家是这一族写的｜小毛病是这一族写的｜叶子里这一族写的｜接着上一片长的｜见过几片叶子｜见过几处出生地｜照过面旅伴的棵数｜碰上过哪几位');
let bad = 0;
for (const r of res) { console.log([r.race, r.sub || '-', r.n, r.miss, r.blank, r.noend, r.dao, r.place, r.org, r.omen, r.own, r.chain, r.seen, r.places, r.bd, r.bds].join('｜')); bad += r.miss + r.blank + r.noend; }
console.log('漏层、留白、没走完合计', bad);
console.log('报错', P.errs.length ? P.errs.join('\n') : 0);
await P.close();
process.exit(0);
