// 12-03 查背包格子的图标落在哪一格（玩家：有一格是空的）。
// 用法：CDP_PORT=9371 node tools/dryrun/icon_probe.mjs <render.mjs 出的 页面.html>
// 每个背包格印：名字、品阶、类别、类型、用的哪张拼图、列、行、总行数；列过 11、行过总行数的（落到图外头）标 !!。
import { open, sleep } from '../../底稿/门面/第二轮/建档/tools/cdp.mjs';
import { pathToFileURL } from 'node:url';
const [file] = process.argv.slice(2);
const P = await open(1920, 1080, { url: pathToFileURL(file).href });
await sleep(3000);
const rows = await P.ev(`return [...document.querySelectorAll('.sz-it.sz-cell')].map((e) => { const ic = e.querySelector('.sz-pad .sz-ic') || e.querySelector('.sz-ic'); const cs = getComputedStyle(ic);
  const t = document.createElement('i'); t.style.cssText = 'position:absolute;width:calc(var(--ix, 10) * 1px);height:calc(var(--iy, 4) * 1px);min-width:calc(var(--iny, 17) * 1px)'; ic.appendChild(t); const ts = getComputedStyle(t);
  const r = [e.dataset.n, e.dataset.q, e.dataset.c, e.dataset.t || '', (cs.backgroundImage.match(/[a-z_]+\.webp/) || ['?'])[0], parseFloat(ts.width), parseFloat(ts.height), parseFloat(ts.minWidth), cs.backgroundImage === 'none']; t.remove(); return r; })`);
let bad = 0;
const seen = {};
for (const r of rows) {
  const [n, q, c, t, img, x, y, ny, none] = r;
  const k = img + ' ' + x + ',' + y;
  (seen[k] = seen[k] || []).push(n);
  const out = none || x > 11 || y > ny || x < 0 || y < 0 || !Number.isInteger(x) || !Number.isInteger(y);
  if (out) { bad++; console.log('!!', r.join('｜')); }
}
console.log('格子 %d 个，落到图外头的 %d 个', rows.length, bad);
if (process.argv[3]) (await import('node:fs')).writeFileSync(process.argv[3], JSON.stringify(rows));
await P.close();
process.exit(0);
