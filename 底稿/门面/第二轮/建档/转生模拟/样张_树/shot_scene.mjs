// 十二年那几格的面板截图（看出生地小画垫在背后的样子）。
//   CDP_PORT=9371 node shot_scene.mjs <宽> <高> <截图前缀> [出生地编号…]
// 交给命运，挑到给定的出生地为止（不给就随便一处有树的），再点开第 2 格和第 5 格各截一张。
const { open, sleep } = await import('file:///E:/aldran_art/底稿/门面/第二轮/建档/tools/cdp.mjs');
const [W, H] = [+(process.argv[2] || 1920), +(process.argv[3] || 945)]; const OUT = process.argv[4] || 'shots/sc';
const want = process.argv.slice(5);
const url = 'http://localhost:8774/' + ['第二轮', '建档', '转生模拟', '样张_树', 'tree.html'].map(encodeURIComponent).join('/');
const P = await open(W, H, { mobile: W < 980, url });
await P.until('window.__tree && document.querySelector(".op")');
await sleep(500);
const places = want.length ? want : [''];
for (const pl of places) {
  const got = await P.ev(`const T=window.__tree, btn=[...document.querySelectorAll('button')].find(b=>b.textContent.includes('让命运来选')); let p=''; for (let k=0;k<400;k++){ btn.click(); p=T.ctx(T.LAYERS.length).place; if (${JSON.stringify(pl)} ? p===${JSON.stringify(pl)} : document.querySelector('#lay')) { if (!${JSON.stringify(pl)}) break; else break; } } return p;`);
  for (const s of [2, 5]) {
    await P.ev(`const T=window.__tree, i=T.LAYERS.findIndex(L=>L.slot===${s}); const el=[...document.querySelectorAll('#path > *, .path > *, nav > *')][i] || [...document.querySelectorAll('*')].find(e=>e.children.length<3 && e.textContent.startsWith(T.LAYERS[i].g+'·'+T.LAYERS[i].h)); el && el.click(); return 1`);
    await sleep(700);
    await P.ev('window.scrollTo(0,0); return 1');
    await sleep(300);
    await P.shot(`${OUT}_${got}_${s}.jpg`);
  }
  console.log('出生地', got);
}
process.exit(0);
