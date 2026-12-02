// 12-03 量一页回复的样式重算有多贵（玩家：玩着玩着巨卡、页面自己重载）。
// 用法：CDP_PORT=9371 node tools/dryrun/recalc_probe.mjs <render.mjs 出的 页面.html> [宽] [高]
// 往页里插一条空样式逼整页重算，看 CDP 的 RecalcStyleDuration、LayoutDuration 涨了多少；另报元素数、地标数、样式表数。
import { open, sleep } from '../../底稿/门面/第二轮/建档/tools/cdp.mjs';
import { pathToFileURL } from 'node:url';
const [file, W = '390', H = '844'] = process.argv.slice(2);
const P = await open(+W, +H, { mobile: +W < 700, url: pathToFileURL(file).href });
await sleep(4000);
await P.send('Performance.enable');
const metric = async () => { const r = await P.send('Performance.getMetrics'); const m = Object.fromEntries(r.result.metrics.map((x) => [x.name, x.value])); return [m.RecalcStyleDuration, m.LayoutDuration, m.JSHeapUsedSize]; };
const info = await P.ev(`return { all: document.querySelectorAll('*').length, msgs: document.querySelectorAll('.rili-markdown-renderer').length, pins: document.querySelectorAll('label.m').length, sheets: document.styleSheets.length, rules: [...document.styleSheets].reduce((a, s) => { try { return a + s.cssRules.length } catch (e) { return a } }, 0), links: [...document.querySelectorAll('link[rel=stylesheet]')].map((l) => l.href.slice(-36)) }`);
console.log(JSON.stringify(info));
const a = await metric();
const N = 5;
for (let i = 0; i < N; i++) {
  await P.ev(`const s = document.createElement('style'); s.textContent = '.zz' + Date.now() + '{color:red}'; document.head.appendChild(s); document.body.offsetHeight; getComputedStyle(document.querySelector('.sz-hud') || document.body).color; return 1`);
  await sleep(200);
}
const b = await metric();
console.log('逼整页重算一回：样式 %d ms，排版 %d ms；JS 堆 %d MB', Math.round((b[0] - a[0]) * 1000 / N), Math.round((b[1] - a[1]) * 1000 / N), Math.round(b[2] / 1048576));
await P.close();
process.exit(0);
