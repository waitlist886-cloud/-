// 快速建档（11-30）走一遍：牌桌那一枚进表格、点一张模版、填名字、看凭证预览、按进门、取确认页的凭证；再从书里进门口点第三张牌。
//   CDP_PORT=9482 node quickwalk.mjs <宽> <高> <截图前缀>
import { open, sleep, BASE } from './cdp.mjs';
import fs from 'node:fs';
const [W, H] = [+(process.argv[2] || 1920), +(process.argv[3] || 945)];
const OUT = process.argv[4] || 'shots/q';
fs.mkdirSync(OUT.replace(/\/[^/]*$/, ''), { recursive: true });
const P = await open(W, H, { mobile: W < 861, url: BASE + '?t=' + Date.now() });
await P.until('window.__tb && window.Shell && Shell.quick', 30000);
await P.ev('__tb.skip(); return 1'); await sleep(6000);
console.log('牌桌那一枚', await P.ev(`const b = document.querySelector('#qkBtn'); if (!b) return 'no'; const r = b.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height), getComputedStyle(b).opacity].join(',')`));
await P.shot(`${OUT}_00_牌桌.jpg`);
await P.ev(`document.querySelector('#qkBtn').click(); return 1`);
await P.until(`document.querySelector('#sh-build .bq')`, 15000); await sleep(900);
await P.shot(`${OUT}_01_表格.jpg`);
// 点头一张模版
console.log('模版', await P.ev(`return [...document.querySelectorAll('.bq-tp b')].map((b) => b.textContent).join('、')`));
await P.ev(`document.querySelector('.bq-tp').click(); return 1`); await sleep(900);
await P.ev(`const n = document.querySelector('[data-f="name"]'); n.value = '莉薇'; n.dispatchEvent(new Event('input', { bubbles: true })); return 1`); await sleep(300);
// 随机抽一颗 Special
await P.ev(`document.querySelector('[data-q="rand"][data-k="S"]').click(); return 1`); await sleep(700);
await P.shot(`${OUT}_02_填了模版.jpg`);
await P.ev(`const s = document.querySelector('.bq-scroll'); s.scrollTop = s.scrollHeight * 0.52; return 1`); await sleep(400); await P.shot(`${OUT}_02b_命星.jpg`);
await P.ev(`const s = document.querySelector('.bq-scroll'); s.scrollTop = s.scrollHeight; return 1`); await sleep(400); await P.shot(`${OUT}_02c_世界设置.jpg`);
await P.ev(`document.querySelector('.bq-scroll').scrollTop = 0; return 1`);
const pre = await P.ev(`return document.querySelector('.bq-pre').textContent`);
console.log('预览头三行｜' + pre.split('\n').slice(0, 3).join('｜'));
console.log('预览末两行｜' + pre.trim().split('\n').slice(-2).join('｜'));
// 换时代：纷争纪，自己报年份
await P.ev(`const s = document.querySelector('[data-q="book"]'); s.value = 'strife'; s.dispatchEvent(new Event('change', { bubbles: true })); return 1`); await sleep(1500);
await P.ev(`const s = document.querySelector('[data-q="start"]'); s.value = 'free'; s.dispatchEvent(new Event('change', { bubbles: true })); return 1`); await sleep(1200);
await P.ev(`const y = document.querySelector('[data-f="year"]'); y.value = '20000'; y.dispatchEvent(new Event('input', { bubbles: true })); return 1`);
await P.ev(`const n = document.querySelector('[data-f="name"]'); n.value = '托尔克'; n.dispatchEvent(new Event('input', { bubbles: true })); return 1`);
await P.ev(`document.querySelector('[data-q="go"]').click(); return 1`); await sleep(500);
console.log('年份报错｜' + await P.ev(`return document.querySelector('.bq-err').textContent`));
await P.ev(`const y = document.querySelector('[data-f="year"]'); y.value = '1150'; y.dispatchEvent(new Event('input', { bubbles: true })); return 1`); await sleep(300);
await P.shot(`${OUT}_03_纷争纪自报年份.jpg`);
await P.ev(`document.querySelector('[data-q="go"]').click(); return 1`);
await P.until(`(() => { const s = document.querySelector('#sh-seal'); return s && !s.hidden && s.querySelector('.sl-paper'); })()`, 20000); await sleep(800);
const cred = await P.ev(`return Shell.credential()`);
console.log('交出去的凭证头一行｜' + cred.split('\n')[0] + '｜末行｜' + cred.trim().split('\n').pop());
await P.shot(`${OUT}_04_确认页.jpg`);
// 回去改：回到表格
await P.ev(`const b = document.querySelector('#sh-seal [data-a="edit"]'); if (b) b.click(); return 1`); await P.until(`document.querySelector('#sh-build .bq')`, 15000); await sleep(800);
console.log('回去改以后名字｜' + await P.ev(`return document.querySelector('[data-f="name"]').value`));
// 从书里进：门口第三张牌
await P.ev(`await Shell.startBuild({ book: 'bronze', era: '山铜纪', at: 'p1', title: '犁的年月', line: '犁的年月·雨城清查', year: '2' }); return 1`); await sleep(1800);
console.log('门口的牌', await P.ev(`return [...document.querySelectorAll('#sh-build .bx-way b')].map((b) => b.textContent).join('、')`));
await P.shot(`${OUT}_05_门口.jpg`);
await P.ev(`document.querySelector('#sh-build .bx-way.quick').click(); return 1`); await P.until(`document.querySelector('#sh-build .bq')`, 15000); await sleep(800);
console.log('从门口进的起点｜' + await P.ev(`return document.querySelector('[data-q="start"]').value + '｜' + document.querySelector('[data-q="book"]').value`));
await P.shot(`${OUT}_06_从门口进.jpg`);
if (P.errs && P.errs.length) console.log('报错', P.errs.filter((e) => !/favicon/.test(e)).slice(0, 6));
await P.close();
