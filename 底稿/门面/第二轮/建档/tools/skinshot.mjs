// 快速建档按纪换皮：五纪各进一回表格，填个名字，截票面、表中段、按印那一刻。
//   CDP_PORT=9482 node skinshot.mjs <宽> <高> <截图目录> [纪,纪…]
import { open, sleep, BASE } from './cdp.mjs';
import fs from 'node:fs';
const [W, H, DIR] = [+(process.argv[2] || 1920), +(process.argv[3] || 945), process.argv[4] || 'shots/skin'];
const ONLY = (process.argv[5] || 'now,maze,bronze,strife,moon').split(',');
const M = {
  now: null,
  maze: { book: 'maze', era: '迷宫纪', at: 'q1', title: '探井的年月', line: '探井的年月·头一回下井', year: '7' },
  bronze: { book: 'bronze', era: '山铜纪', at: 'p1', title: '犁的年月', line: '犁的年月·雨城清查', year: '2' },
  strife: { book: 'strife', era: '纷争纪', at: 's13', title: '空鞍的白马', line: '空鞍的白马·第七座营垒', year: '3399' },
  moon: { book: 'moon', era: '月银纪', at: 'm01', title: '灰桥初火', line: '祭火·第一堆火', year: '1' },
};
fs.mkdirSync(DIR, { recursive: true });
const P = await open(W, H, { mobile: W < 861, url: BASE + '?t=' + Date.now() });
await P.until('window.__tb && window.Shell && Shell.quick', 30000);
await P.ev('__tb.skip(); return 1'); await sleep(1500);
for (const k of ONLY) {
  await P.ev(`await Shell.quick(${JSON.stringify(M[k])}); return 1`); await sleep(1400);
  await P.ev(`const n = document.querySelector('[data-f="name"]'); n.value = '艾琳'; n.dispatchEvent(new Event('input', { bubbles: true })); return 1`); await sleep(300);
  const info = await P.ev(`const b = document.querySelector('.bq'); const f = document.querySelector('.bq-tkf'); const im = document.querySelector('.qk-vig img');
    return [b.dataset.skin, f ? getComputedStyle(f).backgroundImage.slice(-40) : 'no face', im ? (im.complete && im.naturalWidth) : 'no vig', document.querySelector('.st-stamp b') ? document.querySelector('.st-stamp b').textContent : ''].join('｜')`);
  console.log(k, info);
  await P.ev(`document.querySelector('.bq-scroll').scrollTop = 0; return 1`); await sleep(500);
  await P.shot(`${DIR}/${W}_${k}_1.jpg`);
  await P.ev(`const s = document.querySelector('.bq-scroll'); const g = document.querySelector('.bq-grid'); s.scrollTop = g.offsetTop - 20; return 1`); await sleep(500);
  await P.shot(`${DIR}/${W}_${k}_2.jpg`);
  await P.ev(`document.querySelector('.bq-stub').classList.add('stamped'); const s = document.querySelector('.bq-stub'); s.scrollIntoView({ block: 'center' }); return 1`); await sleep(700);
  await P.shot(`${DIR}/${W}_${k}_3.jpg`);
}
if (P.errs && P.errs.length) console.log('报错', P.errs.filter((e) => !/favicon/.test(e)).slice(0, 6));
await P.close();
