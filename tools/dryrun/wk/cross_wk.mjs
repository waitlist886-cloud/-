// 主角面板点了“饰品”，再到同行页点某位的“内层”（两边的单选钮同名），回头量主角面板的装备格。
// node cross_wk.mjs <页面.html> <截图前缀> [webkit|chromium 的调试端口不用，这里只跑 webkit]
import { webkit } from 'playwright';
import { pathToFileURL } from 'node:url';
const [file, out, W = '390', H = '844'] = process.argv.slice(2);
const b = await webkit.launch();
const ctx = await b.newContext({ viewport: { width: +W, height: +H }, deviceScaleFactor: 2, isMobile: +W < 640, hasTouch: +W < 640 });
const p = await ctx.newPage();
await p.goto(pathToFileURL(file).href); await p.waitForTimeout(3500);
const probe = () => p.evaluate(() => {
  const pn = document.querySelector('.p-panel'); const out = [];
  for (const e of pn.querySelectorAll('.sz-sl, .sz-sk')) { const cs = getComputedStyle(e); if (cs.display === 'none') continue; out.push((e.classList.contains('sz-sl') ? '穿' : '空') + e.dataset.s); }
  const ck = [...document.querySelectorAll('input[name="sz-ly"]')].map((i) => (i.checked ? '●' : '○')).join('');
  return out.join(' ') + ' ｜单选 ' + ck;
});
const openTab = (re) => p.evaluate((src) => { const t = [...document.querySelectorAll('label')].find((e) => new RegExp(src).test(e.textContent) && e.querySelector('input')); if (t) t.click(); }, re);
await openTab('面板'); await p.waitForTimeout(500);
console.log('开头　　　　　', await probe());
await p.evaluate(() => document.querySelector('.p-panel .ly-acc').click()); await p.waitForTimeout(400);
console.log('面板点饰品　　', await probe());
await openTab('同行'); await p.waitForTimeout(500);
const ok = await p.evaluate(() => { const l = document.querySelector('.sz-lay label[data-l="内层"]'); if (!l) return '同行页没有三层钮'; l.click(); return 'ok'; });
await p.waitForTimeout(400);
console.log('同行页点内层　', ok, '｜面板此刻', await probe());
await openTab('面板'); await p.waitForTimeout(600);
console.log('回到面板　　　', await probe());
await p.screenshot({ path: `${out}_回到面板.png` });
await p.evaluate(() => document.querySelector('.p-panel .ly-in').click()); await p.waitForTimeout(400);
console.log('面板点内层　　', await probe());
await p.evaluate(() => document.querySelector('.p-panel .ly-out').click()); await p.waitForTimeout(400);
console.log('面板点外层　　', await probe());
await b.close();
