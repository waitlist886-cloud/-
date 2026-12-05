// 12-05 叶子画分段以后的走查：本地外壳开树、交给命运长完，跳回十二年那几格，核叶子画的地址是照 leaf_cdn.json 的段拼的、取得到，截一张。
//   CDP_PORT=9371 node walk 前先起本地服务 8774：node shot_leafseg.mjs <宽> <高> <截图前缀>
import { open, sleep, BASE } from '../../tools/cdp.mjs';
import fs from 'node:fs';
const [W, H] = [+(process.argv[2] || 1920), +(process.argv[3] || 945)];
const OUT = process.argv[4] || 'shots/lf';
fs.mkdirSync(OUT.replace(/\/[^/]*$/, '') || '.', { recursive: true });
const M = { book: 'maze', era: '迷宫纪', at: '1001', now: 1, title: '此刻', site: '阿卡迪亚·钟楼区', ti: '', line: '迷宫纪1001年·阿卡迪亚·钟楼区', year: '1001' };
const P = await open(W, H, { mobile: W < 861, url: BASE + '?t=' + Date.now() });
await P.until('window.__tb && window.Shell && window.__bd', 30000);
await P.ev('__tb.skip(); return 1'); await sleep(1200);
await P.ev(`await Shell.startBuild(${JSON.stringify(M)}); return 1`);
const TW = `document.querySelector('#sh-build .bx-tree iframe')`;
await sleep(2000);
await P.ev(`document.querySelector('#sh-build [data-a="way"][data-v="life"]').click(); return 1`);
if (!await P.until(`${TW} && ${TW}.contentWindow.__tree && ${TW}.contentWindow.__tree.EMBED`, 15000)) { console.log('树那一页没开'); process.exit(1); }
await sleep(1500);
console.log('LFB', await P.ev(`return ${TW}.contentWindow.eval('JSON.stringify(LFB)')`));
await P.ev(`${TW}.contentWindow.__tree.fateAs('so_n'); return 1`);
await sleep(2500);
let res = [];
for (const want of [3, 5, 7]) {
  // 十二年那几格：LAYERS 里带 slot 的层
  const gi = await P.ev(`const T = ${TW}.contentWindow.__tree; const ix = T.LAYERS.map((L, i) => L.slot != null ? i : -1).filter((i) => i >= 0); return ix[${want} % ix.length]`);
  await P.ev(`const b = ${TW}.contentWindow.document.querySelector('[data-go="${gi}"]'); if (b) b.click(); return !!b`);
  await sleep(1800);
  const r = await P.ev(`const d = ${TW}.contentWindow.document; const us = [...d.querySelectorAll('.pic')].map((e) => (e.style.backgroundImage.match(/url\\("?([^")]+)"?\\)/) || [])[1]).filter((u) => u && /leaf_/.test(u));
    const out = []; for (const u of us.slice(0, 6)) { let st = 0; try { st = (await fetch(u)).status; } catch (e) { st = String(e).slice(0, 40); } out.push([u.replace(/^.*\\/assets\\/bx\\//, 'bx/'), st]); } return { layer: ${gi}, n: us.length, out }`);
  res.push(r);
  await P.shot(`${OUT}_layer${gi}.jpg`);
}
console.log(JSON.stringify(res, null, 1));
const bad = res.flatMap((r) => r.out).filter(([, st]) => st !== 200);
console.log('叶子画取不到的', bad.length, '／ 取了', res.reduce((a, r) => a + r.out.length, 0));
process.exit(0);
