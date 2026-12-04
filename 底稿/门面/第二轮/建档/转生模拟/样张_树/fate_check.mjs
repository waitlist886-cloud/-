// 交给命运 N 回（12-05，补了名字、样子、誓心几层以后）：数漏层、留白、没走完、报错，誓心九格各几回、名字和样子填没填、交回的东西齐不齐。
//   CDP_PORT=9371 node fate_check.mjs [回数，默认 300]
const { open, sleep } = await import('file:///E:/aldran_art/底稿/门面/第二轮/建档/tools/cdp.mjs');
const N = +(process.argv[2] || 300);
const url = 'http://localhost:8774/' + ['第二轮', '建档', '转生模拟', '样张_树', 'tree.html'].map(encodeURIComponent).join('/');
const P = await open(1920, 945, { url });
await P.until('window.__tree && document.querySelector(".op")'); await sleep(500);
const r = await P.ev(`const T = window.__tree, o = { n: 0, miss: 0, blank: 0, noend: 0, soul: {}, oath: {}, noname: 0, nolook: 0, nosex: 0, nowish: 0, gift: 0, isk: 0, god: 0, gold: 0, items: 0, path: 0, bad: [] };
for (let k = 0; k < ${N}; k++) {
  document.querySelector('[data-a=fate]').click(); o.n++;
  const p = T.picks(), c = T.ctx(T.LAYERS.length), so = (p.soul || {}).id, isk = so === 'so_i';
  o.soul[so] = (o.soul[so] || 0) + 1;
  for (const L of T.LAYERS) { if (!p[L.k] || p[L.k].part) { o.miss++; if (o.bad.length < 6) o.bad.push(so + ' 漏 ' + L.k); } else if (L.slot != null && p[L.k].id === '-' && !isk) o.blank++; }
  if (!document.querySelector('#end.on')) o.noend++;
  const P = T.payload();
  o.oath[P.oath] = (o.oath[P.oath] || 0) + 1;
  if (!P.sex) o.nosex++; if (!P.look) o.nolook++; if (!P.name && !P.nameAi) o.noname++; if (!P.wish) o.nowish++;
  if (isk) { o.isk++; if (P.gift) o.gift++; }
  if (P.gold) { o.gold++; if (P.goldGod) o.god++; }
  if (P.items.length) o.items++; if (P.path) o.path++;
}
return o`);
console.log(JSON.stringify(r, null, 1));
console.log('报错', P.errs.length ? P.errs.slice(0, 5).join('\n') : 0);
await P.close(); process.exit(0);
