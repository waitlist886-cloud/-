// 测试页本地走一遍（12-05）：开 _tree_test.html，点一处起点，门口点沉浸人生，树交给命运，带回去，走到铸印。
//   python -I -X utf8 mk_test.py --local 以后：CDP_PORT=9371 node walk_test.mjs <宽> <高> <截图前缀> [魂]
const { open, sleep } = await import('file:///E:/aldran_art/底稿/门面/第二轮/建档/tools/cdp.mjs');
const [W, H] = [+(process.argv[2] || 1920), +(process.argv[3] || 945)]; const OUT = process.argv[4] || 'shots/t'; const SO = process.argv[5] || 'so_n';
const url = 'http://localhost:8774/' + encodeURIComponent('小样_外壳') + '/_tree_test.html?t=' + Date.now();
const P = await open(W, H, { mobile: W < 861 });
if (process.env.BLOCK) { await P.send('Network.enable'); await P.send('Network.setBlockedURLs', { urls: ['*.json*', '*tree/index.html*'] }); }          // 模拟 artifact 查看器里外壳 fetch 不到资料
await P.go(url);
await P.until('window.Shell && document.querySelector("#lau button")', 20000); await sleep(1200);
await P.shot(`${OUT}_0_lau.jpg`);
await P.ev(`document.querySelectorAll('#lau button[data-n]')[2].click(); return 1`);
await P.until(`window.__bd && __bd.mode === 'gate'`, 15000); await sleep(2500);
await P.shot(`${OUT}_1_gate.jpg`);
await P.ev(`document.querySelector('#sh-build [data-a="way"][data-v="life"]').click(); return 1`);
const TW = `document.querySelector('#sh-build .bx-tree iframe')`;
await P.until(`${TW} && ${TW}.contentWindow.__tree && ${TW}.contentWindow.__tree.LAND_PL !== undefined`, 15000); await sleep(1800);
await P.shot(`${OUT}_2_tree.jpg`);
await P.ev(`${TW}.contentWindow.__tree.fateAs(${JSON.stringify(SO)}); return 1`); await sleep(4500);
await P.shot(`${OUT}_3_end.jpg`);
await P.ev(`${TW}.contentDocument.querySelector('[data-a="done"]').click(); return 1`);
await P.until(`!${TW} && __bd.mode === 'step'`, 12000); await sleep(800);
await P.ev(`const i = document.querySelector('#b2-name'); if (i) { i.value = '试长一棵'; i.dispatchEvent(new Event('input', { bubbles: true })); } return 1`);
for (let g = 0; g < 16; g++) {
  const st = await P.ev('return __bd.step'); if (st === 11) break;
  await P.ev(`document.querySelector('#sh-build .bx-ctl [data-a="next"]').click(); return 1`); await sleep(400); await P.until('!__bd.busy', 8000); await sleep(400);
  if ((await P.ev('return __bd.step')) === st) { await P.ev(`const b = document.querySelector('#sh-build .bx-ctl [data-a="toher"]'); if (b && !b.hidden) b.click(); return 1`); await sleep(500); await P.ev(`document.querySelector('#sh-build .bx-ctl [data-a="next"]').click(); return 1`); await sleep(800); }
}
await P.shot(`${OUT}_4_mint.jpg`);
console.log('第几步', await P.ev('return __bd.step'), '凭证带树', /前半生·根|嫁接：/.test(await P.ev('return __bd.cred()') || ''));
console.log('报错', P.errs.length ? P.errs.join('\n') : 0);
await P.close(); process.exit(0);
