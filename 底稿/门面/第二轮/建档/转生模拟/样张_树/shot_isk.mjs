// 身穿那一枝（12-05，嫁接）：魂挑“连人带身落进来”，落在哪、种族、支系、接口上的赐物、两枚芽、命路，一层一截图，末了落地那天。
//   CDP_PORT=9371 node shot_isk.mjs <宽> <高> <截图前缀>
const { open, sleep } = await import('file:///E:/aldran_art/底稿/门面/第二轮/建档/tools/cdp.mjs');
const [W, H] = [+(process.argv[2] || 1920), +(process.argv[3] || 945)]; const OUT = process.argv[4] || 'shots/isk';
const url = 'http://localhost:8774/' + ['第二轮', '建档', '转生模拟', '样张_树', 'tree.html'].map(encodeURIComponent).join('/');
const P = await open(W, H, { mobile: W < 980, url });
await P.until('window.__tree && document.querySelector("#tsvg")');
await sleep(800);
const log = [];
const clickOp = (id) => P.ev(`const e = document.querySelector('#lay .op[data-op="${id}"]') || document.querySelector('#lay [data-op="${id}"]'); if (!e) return 'no'; e.click(); return 'ok'`);
for (let g = 0; g < 14; g++) {
  const st = await P.ev(`const T=window.__tree; return T.cur >= T.LAYERS.length ? 'end' : T.LAYERS[T.cur].k`);
  await P.ev('window.scrollTo(0,0); return 1'); await sleep(300);
  await P.shot(`${OUT}_${String(g).padStart(2, '0')}_${st}.jpg`); log.push(st);
  if (st === 'end') break;
  if (st === 'soul') await clickOp('so_i');
  else if (st === 'place') { await P.ev(`const p = document.querySelector('.pin'); p.click(); return 1`); await sleep(300); await P.ev(`document.querySelector('#lay .soil ~ .opts .op').click(); return 1`); }
  else if (st === 'star') { await P.ev(`document.querySelector('[data-a=her]').click(); return 1`); await sleep(300); await P.ev(`const b=document.querySelector('[data-a=starok]'); if (b) b.click(); return 1`); }
  else if (st === 'dao') { await P.ev(`document.querySelector('#lay .paths.isk .pe:nth-child(5)').click(); return 1`); await sleep(300); await P.ev(`document.querySelector('[data-a=daook]').click(); return 1`); }
  else await P.ev(`const e = document.querySelector('#lay .op'); e.click(); return 1`);
  await sleep(1300);
}
await sleep(4200);
await P.shot(`${OUT}_end2.jpg`);
console.log(log.join(' > '));
console.log(await P.ev(`return window.__tree.cred`));
console.log('报错', P.errs.length ? P.errs.join('\n') : 0);
await P.close(); process.exit(0);
