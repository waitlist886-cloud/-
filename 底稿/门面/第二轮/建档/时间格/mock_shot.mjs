// 前半生时间格样张的截图和几条逻辑核对。 CDP_PORT=9371 node mock_shot.mjs [截图目录]
// 本地服务要起着（launch.json 的 front-utf8，8774，根是 底稿/门面/）。
import { open, sleep } from '../tools/cdp.mjs';
import fs from 'node:fs';
const OUT = process.argv[2] || new URL('./截图', import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1');
fs.mkdirSync(decodeURIComponent(OUT), { recursive: true });
const URL0 = 'http://127.0.0.1:8774/' + ['第二轮', '建档', '时间格', 'mock.html'].map(encodeURIComponent).join('/') + '?t=' + Date.now();
const bad = []; const must = (c, t) => { if (!c) { bad.push(t); console.log('!!', t); } };
const D = decodeURIComponent(OUT);
for (const [W, H, tag, mobile] of [[1920, 945, '电脑', false], [390, 844, '手机', true]]) {
  const P = await open(W, H, { mobile, url: URL0 });
  await P.until('window.__mk', 10000); await sleep(600);
  const cl = (sel) => P.ev(`const e = document.querySelector(${JSON.stringify(sel)}); if (!e) return 'no'; e.click(); return 'ok'`);
  const put = () => P.ev('return __mk.put()');
  const sum = async () => { const r = await P.ev('return __mk.calc()'); return Object.values(r.s).reduce((a, b) => a + b, 0) + r.free; };
  await P.shot(`${D}/${tag}_1_空着.jpg`);
  must((await sum()) === 90, tag + ' 空着的时候合计不是 90');
  // 学院线：没考学院，后续牌锁着；考了以后解开；收回入学，后续跟着收回
  must((await P.ev(`return document.querySelector('[data-card="academy_lab"]').classList.contains('lock')`)), tag + ' 没考学院，通宵实验没锁');
  await cl('[data-card="guild_counter"]'); await cl('[data-card="academy_enter"]'); await cl('[data-card="academy_lab"]');
  let p = await put(); must(p[0] === 'guild_counter' && p[3] === 'academy_enter' && p[4] === 'academy_lab', tag + ' 点牌没放到该放的格：' + p.join());
  must((await sum()) === 90, tag + ' 排了三张以后合计不是 90');
  must((await P.ev(`return document.querySelectorAll('[data-meet]').length`)) === 2, tag + ' 考进学院以后邂逅不是两位');
  await cl('[data-meet="ariya"]');
  if (!mobile) { await P.ev(`document.querySelector('[data-card="back_alley"]').dispatchEvent(new MouseEvent('mouseover', { bubbles: true })); return 1`); await sleep(250); }
  await P.shot(`${D}/${tag}_2_学院线${mobile ? '' : '_悬停'}.jpg`);
  await cl('[data-put="academy_enter"]'); p = await put();
  must(!p.includes('academy_lab') && !p.includes('academy_enter'), tag + ' 收回入学，通宵实验没跟着收回');
  // 圣堂线：灰斗篷藏着 → 排了见习露面但锁着 → 练过身手才排得上
  await cl('[data-pre="-1"]');
  must((await P.ev(`return !!document.querySelector('.cd.back')`)), tag + ' 灰斗篷一开始没藏着');
  await cl('[data-card="sanctuary_novice"]'); p = await put();
  must(p[2] === 'sanctuary_novice' && p[3] === 'sanctuary_novice', tag + ' 圣堂见习没横跨孩童末格和少年头格');
  must((await P.ev(`const c = document.querySelector('[data-card="grey_cloak"]'); return !!c && c.classList.contains('lock')`)), tag + ' 排了见习，灰斗篷没露面或者没锁');
  await cl('[data-card="outskirt_hunt"]'); await cl('[data-card="grey_cloak"]'); p = await put();
  must(p[5] === 'grey_cloak', tag + ' 灰斗篷没排上');
  await cl('[data-pre="2"]'); await sleep(200); await cl('[data-meet="fiona"]'); await cl('[data-meet="fiona"]');
  await P.shot(`${D}/${tag}_3_圣堂线_灰斗篷.jpg`);
  const cred = await P.ev(`return document.querySelector('#cred').textContent`);
  if (!mobile) console.log(cred);
  if (mobile) { await P.ev(`window.scrollTo(0, 900); return 1`); await sleep(300); await P.shot(`${D}/${tag}_4_往下滚_时间轴钉着.jpg`); await P.ev(`document.querySelector('.side').scrollIntoView(); return 1`); await sleep(300); await P.shot(`${D}/${tag}_5_六维和存档.jpg`); }
  // 样板三套都排得出、都合规
  for (const i of [0, 1, 2]) { await cl(`[data-pre="${i}"]`); must((await sum()) === 90, `${tag} 样板 ${i} 合计不是 90`); must((await P.ev(`return document.querySelectorAll('.put').length`)) >= 5, `${tag} 样板 ${i} 没排满`); }
  const ov = await P.ev(`return [...document.querySelectorAll('.pg *')].filter((e) => e.scrollWidth > e.clientWidth + 2 && getComputedStyle(e).overflowX === 'visible' && e.children.length === 0).map((e) => e.className + ':' + e.textContent.slice(0, 12)).slice(0, 6)`);
  if (ov.length) console.log(tag, '有字撑出去', JSON.stringify(ov));
  must((await P.ev('return document.documentElement.scrollWidth <= innerWidth + 1')), tag + ' 页面横向撑出去了');
  await P.close();
}
console.log('对不上', bad.length, bad.join('；'));
process.exit(0);
