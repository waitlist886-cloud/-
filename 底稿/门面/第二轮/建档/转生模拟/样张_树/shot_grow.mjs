// 一棵树长出来的截图（12-05 活着的那一棵）：一层一层点芽（出生地点地图上的钉再点牌），每一层截一张，最后截十八岁那页。
//   CDP_PORT=9371 node shot_grow.mjs <宽> <高> <截图前缀> [出生地编号]
const { open, sleep } = await import('file:///E:/aldran_art/底稿/门面/第二轮/建档/tools/cdp.mjs');
const [W, H] = [+(process.argv[2] || 1920), +(process.argv[3] || 945)]; const OUT = process.argv[4] || 'shots/gr';
const want = process.argv[5] || 'jy_reed';
const url = 'http://localhost:8774/' + ['第二轮', '建档', '转生模拟', '样张_树', 'tree.html'].map(encodeURIComponent).join('/');
const P = await open(W, H, { mobile: W < 980, url });
await P.until('window.__tree && document.querySelector("#tsvg")');
await sleep(900);
const log = [];
for (let g = 0; g < 20; g++) {
  const st = await P.ev(`const T=window.__tree; return T.cur >= T.LAYERS.length ? 'end' : T.LAYERS[T.cur].k`);
  await P.ev('window.scrollTo(0,0); return 1');
  await sleep(250);
  await P.shot(`${OUT}_${String(g).padStart(2, '0')}_${st}.jpg`);
  log.push(st);
  if (st === 'end') break;
  if (st === 'place') {
    await P.ev(`const T=window.__tree, n=T.options(T.cur).list.find(x=>x.place===${JSON.stringify(want)}) || T.options(T.cur).list[0]; const pin=[...document.querySelectorAll('.pin')].find(p=>p.dataset.land && n && PINS[n.place] && p.dataset.land===PINS[n.place].land); if (pin) pin.click(); return 1`);
    await sleep(500);
    await P.shot(`${OUT}_${String(g).padStart(2, '0')}_place_pin.jpg`);
    await P.ev(`const T=window.__tree, n=T.options(T.cur).list.find(x=>x.place===${JSON.stringify(want)}) || T.options(T.cur).list[0]; document.querySelector('#lay .op[data-op="'+n.id+'"]').click(); return 1`);
  } else if (st === 'star') {
    await P.ev(`const b=document.querySelector('[data-a=her]'); if (b) b.click(); return 1`); await sleep(400);
    await P.ev(`const b=document.querySelector('[data-a=starok]'); if (b) b.click(); return 1`);
  } else if (st === 'dao') {
    await P.ev(`let b=document.querySelector('[data-a=daook]'); if (!b) { const t=document.querySelector('[data-tie]'); if (t) t.click(); b=document.querySelector('[data-a=daook]'); } if (b) b.click(); else { const h=document.querySelector('[data-a=her]'); if (h) h.click(); } return 1`);
  } else {
    // 点第一枚芽；两面牌点开以后挑甲面
    await P.ev(`const b=document.querySelector('#tsvg .bud'); if (b) b.dispatchEvent(new MouseEvent('click',{bubbles:true})); else { const h=document.querySelector('[data-a=her]'); if (h) h.click(); } return 1`);
    await sleep(250);
    await P.ev(`const f=document.querySelector('#lay .two button[data-face]'); if (f) f.click(); return 1`);
  }
  await sleep(1500);
}
await sleep(2500);
await P.shot(`${OUT}_end_full.jpg`, true);
console.log(log.join(' > '));
console.log('报错', P.errs.length ? P.errs.join('\n') : 0);
await P.close();
process.exit(0);
