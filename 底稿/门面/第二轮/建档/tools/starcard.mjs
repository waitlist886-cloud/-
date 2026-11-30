// 命星牌面（描述、稀有度、持有者三行）看样子：进某一本书的建档，走到命星那一步，点开指定的几颗星，各截一张。
//   CDP_PORT=9482 node starcard.mjs <宽> <高> <截图前缀> <书> <星名,星名,…>
// 书：moon strife bronze maze now。星名照这一纪池子里的名字；不在这一纪池子里的会报“不在池子”。
// 另印出：这一颗写进凭证的那一行（看 Unique 的原主人那一句进没进）。
import { open, sleep, BASE } from './cdp.mjs';
import fs from 'node:fs';
const [W, H] = [+(process.argv[2] || 1920), +(process.argv[3] || 945)];
const OUT = process.argv[4] || 'shots/star'; const book = process.argv[5] || 'now';
const NAMES = (process.argv[6] || '').split(',').filter(Boolean);
const MS = { bronze: { book: 'bronze', era: '山铜纪', at: 'p6', title: '麦的年月', line: '麦的年月', year: '900' }, moon: { book: 'moon', era: '月银纪', at: 'm07', title: '焚原断刃', line: '万兽·焚原', year: '1690' },
  strife: { book: 'strife', era: '纷争纪', at: 'free', title: '第二十二张', line: '', year: '' }, maze: { book: 'maze', era: '迷宫纪', at: 'q5', title: '黑潮的年月', line: '黑潮的年月·头一回斩首', year: '852' },
  now: { book: 'maze', era: '迷宫纪', at: '1001', site: '阿卡迪亚·井环', ti: '井口边的不眠之城', line: '迷宫纪1001年·阿卡迪亚·井环', year: '1001' } };
const M = MS[book];
fs.mkdirSync(OUT.replace(/\/[^/]*$/, ''), { recursive: true });
const P = await open(W, H, { mobile: W < 861, url: BASE + '?t=' + Date.now() });
await P.until('window.__tb && window.Shell', 30000);
await P.ev('__tb.skip(); return 1'); await sleep(1200);
await P.ev(`await Shell.startBuild(${JSON.stringify(M)}); return 1`);
const idle = async () => { await sleep(150); await P.until('window.__bd && !__bd.busy', 12000); await sleep(250); };
await idle();
await P.ev('__bd.go(8); return 1'); await idle(); await sleep(900);
for (const nm of NAMES) {
  const hit = await P.ev(`for (const k of ['S', 'P', 'A']) { const t = __bd.pool(k).find((x) => x.name === ${JSON.stringify(nm)}); if (t) return { k, id: t.id, tier: t.tier, brief: t.brief, rare: t.rare, holder: t.holder }; } return null`);
  if (!hit) { console.log(nm, '不在池子'); continue; }
  // 借页面自己的点击委托打开详情：临时放一枚带 sview 的钮
  await P.ev(`const b = document.createElement('button'); b.type = 'button'; b.dataset.a = 'sview'; b.dataset.v = ${JSON.stringify(hit.k + '|' + hit.id)}; b.style.cssText = 'position:absolute;left:-99px'; (document.querySelector('#sh-build .bx-slots') || document.querySelector('#sh-build .bx')).appendChild(b); b.click(); b.remove(); return 1`);
  await idle(); await sleep(500);
  const txt = await P.ev(`const p = [...document.querySelectorAll('#sh-build .bx-sbrief, #sh-build .bx-srare, #sh-build .bx-shold')].map((e) => e.className + '｜' + e.innerText.replace(/\\n/g, ' / ')); return p`);
  await P.shot(`${OUT}_${nm}.jpg`);
  console.log(nm, hit.tier, JSON.stringify(hit.holder || null)); for (const l of txt || []) console.log('   ', l);
  // 凭证里这一颗怎么写：临时留下它，取凭证里带星名的那一行
  const line = await P.ev(`const F = __bd.F; const key = 'star' + ${JSON.stringify(hit.k)}; const old = F[key]; F[key] = ${JSON.stringify(hit.id)}; const c = __bd.cred(); F[key] = old; const l = c.split('\\n').find((x) => x.includes(${JSON.stringify(nm)})); return l || ''`);
  console.log('    凭证｜' + (line || '（没取到）').slice(0, 420));
}
if (P.errs && P.errs.length) console.log('报错', P.errs.slice(0, 5));
await P.close();
