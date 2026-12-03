// 时间轴收放的截图（12-04）：页头那两枚钮、收着的几年、点开一年。
//   CDP_PORT=9371 node 底稿/门面/小样_此刻书/tools/shot_zoom.mjs <宽> <高> <截图前缀>
const { open, sleep } = await import('file:///E:/aldran_art/底稿/门面/第二轮/建档/tools/cdp.mjs');
const [W, H] = [+(process.argv[2] || 390), +(process.argv[3] || 844)]; const OUT = process.argv[4] || 'shots/z';
const P = await open(W, H, { mobile: W < 861, url: 'http://localhost:8774/' + encodeURIComponent('小样_此刻书') + '/local.html?t=' + Date.now() });
await P.until('window.__now && __now.D && document.querySelectorAll(".st").length', 30000); await sleep(1500);
const at = async (sel, dy, name) => { await P.ev(`const e = document.querySelector(${JSON.stringify(sel)}); scrollTo(0, e.getBoundingClientRect().top + scrollY + (${dy})); return 1`); await sleep(900); await P.shot(`${OUT}_${name}.jpg`); };
await at('#road .head', -70, '1_页头两枚钮');
await at('#g2', -260, '2_收着的几年');
await P.ev('document.querySelector("#g5 .gopen").click(); return 1'); await sleep(700);
await at('#g5', -150, '3_点开一年');
console.log('整页高', await P.ev('return document.documentElement.scrollHeight'));
await P.ev('document.querySelector("[data-zm=all]").click(); return 1'); await sleep(500);
console.log('全部摊开以后整页高', await P.ev('return document.documentElement.scrollHeight'));
await P.close();
process.exit(0);
