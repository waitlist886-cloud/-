// 每一层截一张（看美化用）：交给命运走一遍，再从上头那一行点回每一层截图。
//   CDP_PORT=9371 node shot_layers.mjs <宽> <高> <截图前缀> [出生地编号]
const { open, sleep } = await import('file:///E:/aldran_art/底稿/门面/第二轮/建档/tools/cdp.mjs');
const [W, H] = [+(process.argv[2] || 1920), +(process.argv[3] || 945)]; const OUT = process.argv[4] || 'shots/ly';
const want = process.argv[5] || '';
const url = 'http://localhost:8774/' + ['第二轮', '建档', '转生模拟', '样张_树', 'tree.html'].map(encodeURIComponent).join('/');
const P = await open(W, H, { mobile: W < 980, url });
await P.until('window.__tree && document.querySelector(".op")');
await sleep(600);
await P.shot(`${OUT}_00_开头.jpg`);
const got = await P.ev(`const T=window.__tree, btn=[...document.querySelectorAll('button')].find(b=>b.dataset.a==='fate'); let p=''; for (let k=0;k<400;k++){ btn.click(); p=T.ctx(T.LAYERS.length).place; if (!${JSON.stringify(want)} || p===${JSON.stringify(want)}) break; } return p;`);
const n = await P.ev('return window.__tree.LAYERS.length');
for (let i = 0; i <= n; i++) {
  await P.ev(`const b=document.querySelector('[data-go="${i}"]'); if (b) b.click(); else { const e=[...document.querySelectorAll('[data-go]')].pop(); } return 1`);
  if (i === n) { await P.ev(`const T=window.__tree, btn=[...document.querySelectorAll('button')].find(b=>b.dataset.a==='fate'); return 1`); }
  await sleep(i === 7 ? 2600 : 700);
  await P.ev('window.scrollTo(0,0); return 1');
  await sleep(200);
  await P.shot(`${OUT}_${String(i + 1).padStart(2, '0')}.jpg`);
}
console.log('出生地', got, '层', n);
process.exit(0);
