// 牌桌：量画带上那几行字各在哪、跟此刻那张牌的提示和底下那行字挨不挨着。可以先往页面里塞一段试的样式和白话小字（proto=1）。
//   node table_probe.mjs <页面地址> <出图目录> <前缀> [proto=0|1] [sizes=1920x945,390x844,320x568]
import { open, sleep } from './cdp.mjs';
import fs from 'node:fs';
const [BASE, OUT, TAG] = [process.argv[2], process.argv[3], process.argv[4] || 't'];
const PROTO = (process.argv[5] || 'proto=0').split('=')[1] === '1';
const SIZES = ((process.argv[6] || 'sizes=1920x945,390x844,320x568').split('=')[1]).split(',').map((s) => s.split('x').map(Number));
fs.mkdirSync(OUT, { recursive: true });
const PLAIN = ['魔兽横行的一万年。人从火堆边走到王国，再走到浮空的帝国。', '神和魔神开战的一万年。人在横贯大陆的长墙上守到最后。', '大战停了的九百年。两个女孩各自长成了东边和西边的王。', '大地裂开一口深井。冒险者结成公会，一层一层往下探了一千年。'];
const CSS = `.btxt .p{display:block;font-size:22px;letter-spacing:.06em;line-height:1.6;color:rgba(241,238,245,.74);margin-top:10px;text-wrap:balance;text-shadow:0 1px 10px rgba(4,5,12,.95)}
.band.off .btxt .p{display:none}
#world.wide .btxt .p{font-size:max(22px,calc(11px*var(--inv,1)))}`;
// 一行字的框，和它四个角上点得到的是不是自己那一条画带（画带是斜着裁的，裁掉的地方点不到）
const MEASURE = `const out = { W: innerWidth, H: innerHeight, bands: [] };
  const tip = document.getElementById('nowTip'), cap = document.getElementById('cap'), card = document.getElementById('nowCard');
  const R = (el) => { if (!el) return null; const r = el.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; };
  const textRects = (el) => { const rg = document.createRange(); rg.selectNodeContents(el); return [...rg.getClientRects()].filter((r) => r.width > 1 && r.height > 1); };
  const hit = (a, b) => a && b && Math.min(a[2], b[2]) - Math.max(a[0], b[0]) > 1 && Math.min(a[3], b[3]) - Math.max(a[1], b[1]) > 1;
  const others = [];
  for (const el of [...(tip ? tip.children : []), document.getElementById('line'), document.getElementById('sub')]) if (el) for (const r of textRects(el)) others.push([el.id || el.tagName, [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]]);
  if (card && card.classList.contains('on')) others.push(['nowCard', R(card)]);
  document.querySelectorAll('.band').forEach((b, k) => {
    const o = { k, cls: b.className, lines: [] };
    for (const s of b.querySelectorAll('.btxt > span')) {
      if (getComputedStyle(s).display === 'none') continue;
      for (const r of textRects(s)) {
        const box = [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)];
        const pts = [[r.left + 2, r.top + 2], [r.right - 2, r.top + 2], [r.left + 2, r.bottom - 2], [r.right - 2, r.bottom - 2]];
        const cut = pts.filter(([x, y]) => { const save = []; let e = document.elementFromPoint(x, y); /* 牌、提示这些盖在上头的先让开 */ while (e && !e.closest('.band') && e !== document.documentElement && save.length < 6) { save.push([e, e.style.pointerEvents]); e.style.pointerEvents = 'none'; e = document.elementFromPoint(x, y); } for (const [x2, v] of save) x2.style.pointerEvents = v; return !(e && e.closest('.band') === b); }).length;
        const over = others.filter(([, ob]) => hit(box, ob)).map(([n]) => n);
        o.lines.push({ c: s.className, box, cut, over, fs: Math.round(parseFloat(getComputedStyle(s).fontSize) * (box[3] - box[1]) / (parseFloat(getComputedStyle(s).lineHeight) || (box[3] - box[1])) * 10) / 10 });
      }
    }
    out.bands.push(o);
  });
  out.tip = tip && tip.classList.contains('on') ? R(tip) : null; out.cap = R(cap); out.card = card && card.classList.contains('on') ? R(card) : null;
  return out;`;
const brief = (m) => m.bands.map((b) => `    带${b.k}${/sel/.test(b.cls) ? '(选中)' : /off/.test(b.cls) ? '(让开)' : ''} ` + b.lines.map((l) => `${l.c}[${l.box[1]}~${l.box[3]}${l.cut ? ' 裁' + l.cut : ''}${l.over.length ? ' 压' + [...new Set(l.over)].join('/') : ''}]`).join(' ')).join('\n') + `\n    提示 ${JSON.stringify(m.tip)} 底下那行 ${JSON.stringify(m.cap)} 此刻牌 ${JSON.stringify(m.card)}`;
for (const [W, H] of SIZES) {
  const mobile = W < 861;
  const P = await open(W, H, { mobile, url: BASE + (BASE.includes('?') ? '&' : '?') + 'nogate=1&t=' + Date.now() });
  await P.until('window.__tb && window.Shell', 30000);
  await P.until(`!document.getElementById('gate') && __tb.stage === 'intro'`, 20000);          // 开场起了头（载入页拆了）再跳过，不然开场会把牌桌又摆回去
  await P.until(`document.getElementById('line').classList.contains('on') && document.getElementById('line').textContent`, 12000); await sleep(1100);
  await P.shot(`${OUT}/${TAG}_${W}x${H}_0_开场那一句.jpg`); console.log(`== ${W}x${H} 开场那一句：` + await P.ev(`return document.getElementById('line').textContent`));
  await P.ev('__tb.skip(); return 1');
  await P.until(`__tb.stage === 'choose' && document.querySelectorAll('.band.txt').length === 4`, 20000);
  await sleep(3200);          // 此刻那张牌落下来
  if (PROTO) await P.ev(`const st = document.createElement('style'); st.textContent = ${JSON.stringify(CSS)}; document.head.appendChild(st); const PL = ${JSON.stringify(PLAIN)}; document.querySelectorAll('.band .btxt').forEach((t, k) => { if (!t.querySelector('.p')) { const s = document.createElement('span'); s.className = 'p'; s.textContent = PL[k]; t.appendChild(s); } }); return 1`);
  await sleep(400);
  const tag = `${TAG}_${W}x${H}`;
  console.log(`== ${W}x${H}${PROTO ? '（试：诗底下塞一行小字）' : ''}`);
  await P.shot(`${OUT}/${tag}_1_四条等着.jpg`); console.log('  四条等着\n' + brief(await P.ev(MEASURE)));
  if (!mobile) {          // 电脑：指到此刻那张牌上，提示浮出来
    await P.ev(`document.getElementById('nowTip').classList.add('on'); return 1`); await sleep(600);
    await P.shot(`${OUT}/${tag}_2_此刻提示.jpg`); console.log('  四条等着，此刻的提示出来\n' + brief(await P.ev(MEASURE)));
    await P.ev(`document.getElementById('nowTip').classList.remove('on'); return 1`);
  }
  for (const k of [2, 1, 0, 3]) {
    await P.ev(mobile ? `__tb.tap(${k}); return 1` : `__tb.select(${k}, true); return 1`); await sleep(1100);
    await P.shot(`${OUT}/${tag}_3_点开${k}.jpg`); console.log(`  点开第 ${k} 条\n` + brief(await P.ev(MEASURE)));
    if (!mobile && (k === 2 || k === 1)) { await P.ev(`document.getElementById('nowTip').classList.add('on'); return 1`); await sleep(500); await P.shot(`${OUT}/${tag}_4_点开${k}_此刻提示.jpg`); console.log(`  点开第 ${k} 条，此刻的提示出来\n` + brief(await P.ev(MEASURE))); await P.ev(`document.getElementById('nowTip').classList.remove('on'); return 1`); }
  }
  const errs = P.errs.filter((e) => !/favicon/.test(e)); if (errs.length) console.log('  报错', errs.slice(0, 4));
  await P.close();
}
