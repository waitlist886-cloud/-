// 快速建档·此刻那一张：按下检票进站那一刻截一张，看检票戳。 CDP_PORT=9482 node stampshot.mjs <宽> <高> <截图文件>
import { open, sleep, BASE } from './cdp.mjs';
const [W, H, OUT] = [+(process.argv[2] || 1920), +(process.argv[3] || 945), process.argv[4] || 'stamp.jpg'];
const P = await open(W, H, { mobile: W < 861, url: BASE + '?t=' + Date.now() });
await P.until('window.__tb && window.Shell && Shell.quick', 30000);
await P.ev('__tb.skip(); return 1'); await sleep(1500);
await P.ev('await Shell.quick(); return 1'); await sleep(1200);
await P.ev(`document.querySelectorAll('.bq-tp')[1].click(); return 1`); await sleep(900);
await P.ev(`const n = document.querySelector('[data-f="name"]'); n.value = '卡莉'; n.dispatchEvent(new Event('input', { bubbles: true })); return 1`);
await P.ev(`const s = document.querySelector('.bq-stub'); s.scrollIntoView({ block: 'center' }); return 1`); await sleep(500);
await P.ev(`document.querySelector('[data-q="go"]').click(); return 1`); await sleep(650);
await P.shot(OUT);
console.log('戳', await P.ev(`return document.querySelector('.bq-stub') ? document.querySelector('.bq-stub').className : 'none'`));
await P.close();
