// 路尽头翻到下一本的那道幕：诗底下那一行白话小字画出来是什么样、压没压着别的。 node shots_veil.mjs <页面地址> <出图目录> [sizes=…]
import { open, sleep } from './cdp.mjs';
import fs from 'node:fs';
const [BASE, OUT] = [process.argv[2], process.argv[3]];
const SIZES = ((process.argv[4] || 'sizes=1920x945,390x844,320x568').split('=')[1]).split(',').map((s) => s.split('x').map(Number));
fs.mkdirSync(OUT, { recursive: true });
const MEASURE = `const v = document.querySelector('#sh-book .sh-veil'); const R = (el) => { if (!el || getComputedStyle(el).display === 'none') return null; const r = el.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; };
  const em = v.querySelector('em'), sm = em.querySelector('small');
  const lines = (el) => { if (!el) return 0; const rg = document.createRange(); rg.selectNodeContents(el); const mids = []; for (const r of rg.getClientRects()) if (r.width > 1 && r.height > 1) { const m = (r.top + r.bottom) / 2; if (!mids.some((x) => Math.abs(x - m) < Math.max(6, r.height * 0.5))) mids.push(m); } return mids.length; };
  return { turn: v.classList.contains('turn'), off: v.classList.contains('off'), u: v.querySelector('u').textContent, b: v.querySelector('b').textContent, em: em.firstChild ? em.firstChild.nodeValue : '', small: sm ? sm.textContent : null, smFont: sm ? getComputedStyle(sm).fontSize : '', emFont: getComputedStyle(em).fontSize,
    boxes: { u: R(v.querySelector('u')), b: R(v.querySelector('b')), em: R(em), small: R(sm), i: R(v.querySelector('i')), span: R(v.querySelector('span')) }, smLines: lines(sm), W: innerWidth, H: innerHeight };`;
let bad = 0;
for (const [W, H] of SIZES) {
  const mobile = W < 861, tag = `${W}x${H}`;
  const P = await open(W, H, { mobile, url: BASE + (BASE.includes('?') ? '&' : '?') + 'nogate=1&t=' + Date.now() });
  await P.until(`window.__tb && window.Shell && !document.getElementById('gate') && __tb.stage === 'intro'`, 30000); await sleep(1800);
  await P.ev('__tb.skip(); return 1'); await sleep(1000);
  for (const [from, to, name] of [['moon', 'strife', '纷争纪'], ['strife', 'bronze', '山铜纪'], ['bronze', 'maze', '迷宫纪'], ['maze', 'now', '此刻'], ['now', 'moon', '月银纪']]) {
    await P.ev(`Shell.openBook(${JSON.stringify(from)}); return 1`);
    const ok = await P.until(`document.getElementById('sh-frame') && document.querySelector('#sh-book .sh-veil').classList.contains('off') && document.getElementById('sh-frame').contentWindow.SHELL`, 40000);
    if (!ok) { console.log(tag, from, '这一本没装起来'); bad++; continue; }
    await sleep(900);
    await P.ev(`document.getElementById('sh-frame').contentWindow.SHELL.post({ t: 'goto', book: ${JSON.stringify(to)}, turn: 1 }); return 1`);
    await sleep(1700);          // 幕浮起来、字升完（升的动画一秒多），下一本这时候正在装
    await P.shot(`${OUT}/翻书的幕_${tag}_${name}.jpg`);
    const m = await P.ev(MEASURE);
    const bx = m.boxes, order = ['u', 'b', 'em', 'i', 'span'].filter((k) => bx[k]);
    const flags = [];
    for (let k = 1; k < order.length; k++) if (bx[order[k]][1] < bx[order[k - 1]][3] - 1) flags.push(order[k - 1] + ' 压着 ' + order[k]);
    if (bx.small && (bx.small[0] < 0 || bx.small[2] > m.W || bx.small[3] > m.H)) flags.push('小字出了屏幕');
    if (bx.small && bx.em && bx.small[3] > bx.em[3] + 1) flags.push('小字出了诗那一格');
    if (!m.small) flags.push('没有白话小字');
    if (flags.length) bad++;
    console.log(`${tag} 翻到${name}｜${m.u} ${m.b}｜诗「${m.em}」${m.emFont}｜小字「${m.small}」${m.smFont} ${m.smLines} 行｜诗那一格 ${JSON.stringify(bx.em)} 小字 ${JSON.stringify(bx.small)} 光点 ${JSON.stringify(bx.i)} 底下小字 ${JSON.stringify(bx.span)}${flags.length ? '｜✗ ' + flags.join('；') : ''}`);
    await P.until(`document.querySelector('#sh-book .sh-veil').classList.contains('off')`, 40000); await sleep(1200);
  }
  const errs = P.errs.filter((e) => !/favicon/.test(e)); if (errs.length) console.log(tag, '报错', errs.slice(0, 5));
  await P.close();
}
console.log('毛病', bad, '处'); process.exitCode = bad ? 1 : 0;
