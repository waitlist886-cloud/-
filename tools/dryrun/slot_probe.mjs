// 12-03 量装备格（主角人偶 .sz-sl、同行页 .sz-sk）的图标落在哪张拼图的哪一格。
// 用法：CDP_PORT=9371 node tools/dryrun/slot_probe.mjs <render.mjs 出的 页面.html>
// 每格印：部位、名字、用的哪张拼图、列、行、总行数；落到图外头的标 !!。
import { open, sleep } from '../../底稿/门面/第二轮/建档/tools/cdp.mjs';
import { pathToFileURL } from 'node:url';
const [file] = process.argv.slice(2);
const P = await open(1920, 1080, { url: pathToFileURL(file).href });
await sleep(3000);
const rows = await P.ev(`return [...document.querySelectorAll('.sz-sl, .sz-sk')].map((e) => { const ic = e.querySelector('.sz-face .sz-ic') || e.querySelector('.sz-ic'); if (!ic) return [e.className, e.dataset.s, e.dataset.n || '', '没有图标元素', 0, 0, 0];
  const cs = getComputedStyle(ic);
  const t = document.createElement('i'); t.style.cssText = 'position:absolute;width:calc(var(--ix, 10) * 1px);height:calc(var(--iy, 4) * 1px);min-width:calc(var(--iny, 17) * 1px)'; ic.appendChild(t);
  const ts = getComputedStyle(t);
  const r = [e.className, e.dataset.s, e.dataset.n || '', (cs.backgroundImage.match(/[a-z_0-9]+\\.webp/) || [cs.backgroundImage.slice(0, 40)])[0], parseFloat(ts.width), parseFloat(ts.height), parseFloat(ts.minWidth)];
  t.remove(); return r; })`);
let bad = 0;
for (const r of rows) {
  const [cls, s, n, img, x, y, ny] = r;
  const out = x > 11 || y > ny || x < 0 || y < 0;
  if (out) bad++;
  console.log((out ? '!! ' : '   ') + [cls.replace('sz-it ', ''), s, n, img, x + ',' + y, '共' + (ny + 1) + '行'].join('｜'));
}
console.log('装备格 %d 个，落到图外头的 %d 个', rows.length, bad);
await P.close();
process.exit(0);
