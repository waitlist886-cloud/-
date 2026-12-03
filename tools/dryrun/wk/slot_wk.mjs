// 在 WebKit 里开 render.mjs 出的 页面.html，量面板装备格：哪些显示着、落在哪一格、标签是什么；点三层的钮各量一遍。
// node slot_wk.mjs <页面.html> <截图前缀> [宽] [高]
import { webkit } from 'playwright';
import { pathToFileURL } from 'node:url';
const [file, out, W = '390', H = '844'] = process.argv.slice(2);
const b = await webkit.launch();
const ctx = await b.newContext({ viewport: { width: +W, height: +H }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
const p = await ctx.newPage();
const errs = []; p.on('console', (m) => { if (m.type() === 'error') errs.push(m.text().slice(0, 200)); });
await p.goto(pathToFileURL(file).href); await p.waitForTimeout(3500);
const probe = () => p.evaluate(() => {
  const pn = document.querySelector('.p-panel'); if (!pn) return ['没有 .p-panel'];
  const out = [];
  for (const e of pn.querySelectorAll('.sz-sl, .sz-sk')) { const r = e.getBoundingClientRect(), cs = getComputedStyle(e); if (cs.display === 'none' || !r.width) continue; const lab = e.querySelector('.sz-part, small'); out.push([e.className.replace('sz-it ', ''), e.dataset.s, e.dataset.n || '', Math.round(r.left) + ',' + Math.round(r.top), lab ? lab.textContent : ''].join('｜')); }
  return out;
});
const tab = async (cls) => { const ok = await p.evaluate((c) => { const l = document.querySelector('.p-panel ' + c); if (!l) return false; l.click(); return true; }, cls); await p.waitForTimeout(400); return ok; };
// 先切到面板页
await p.evaluate(() => { const t = [...document.querySelectorAll('label, button')].find((e) => /面板/.test(e.textContent) && e.querySelector('input')); if (t) t.click(); });
await p.waitForTimeout(600);
const over = (rows) => { const m = {}; for (const r of rows) { const k = r.split('｜')[3]; (m[k] = m[k] || []).push(r.split('｜')[1]); } return Object.entries(m).filter(([, v]) => v.length > 1).map(([k, v]) => k + ' 叠着 ' + v.join('+')); };
for (const [nm, cls] of [['开头', null], ['饰品', '.ly-acc'], ['内层', '.ly-in'], ['外层', '.ly-out, .sz-ly label:first-child'], ['再点内层', '.ly-in']]) {
  if (cls) console.log('点', nm, await tab(cls));
  const rows = await probe();
  console.log('==', nm, rows.length, '格｜', over(rows).join('；') || '没有叠着的');
  for (const r of rows) console.log('   ', r);
  await p.screenshot({ path: `${out}_${nm}.png` });
}
console.log('报错', errs.slice(0, 3));
await b.close();
