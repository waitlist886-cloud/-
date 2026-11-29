// 建档每一步截一张，顺手量：标题那一行（步骤名加旁注）换没换行、溢没溢出，手机顶栏那一行有没有被省略号吃掉，电脑顶栏步子排了几行，字有没有叠。
//   node shots_build.mjs <页面地址> <出图目录> [sizes=1920x945,390x844,320x568] [extra=1]
import { open, sleep } from './cdp.mjs';
import fs from 'node:fs';
const [BASE, OUT] = [process.argv[2], process.argv[3]];
const arg = (k, d) => { const a = process.argv.slice(4).find((x) => x.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };
const SIZES = arg('sizes', '1920x945,390x844,320x568').split(',').map((s) => s.split('x').map(Number));
const EXTRA = arg('extra', '1') === '1';
fs.mkdirSync(OUT, { recursive: true });
const MS = {
  maze: { book: 'maze', era: '迷宫纪', at: 'q5', title: '黑潮的年月', line: '黑潮的年月·头一回斩首', year: '852' },
  moon: { book: 'moon', era: '月银纪', at: 'm07', title: '焚原断刃', line: '万兽·焚原', year: '1690' },
  strife: { book: 'strife', era: '纷争纪', at: 'free', title: '第二十二张', line: '', year: '' },
  now: { book: 'maze', era: '迷宫纪', at: '1001', site: '阿卡迪亚·外环棚区', ti: '井口边的不眠之城', line: '迷宫纪1001年·阿卡迪亚·外环棚区', year: '1001' },
};
const FILL = (soul, extra = '') => `const F = __bd.F, B = __bd.BS, E = B.E; const per = (E.periods || []).find((p) => (p.eras || []).includes(B.m.at)) || (E.periods || [])[0];
  F.soul = ${JSON.stringify(soul)}; F.name = '诺拉'; F.sex = '女'; F.age = '19'; F.height = '165cm'; F.look = '银灰的短发，左眼角一颗痣';
  if (F.soul !== 'native') F.world = '原来是城里的护士';
  F.race = (per.races || ['human']).includes('human') ? 'human' : per.races[0]; const R = (E.races || {})[F.race]; if (R && R.subs && R.subs.length) F.sub = R.subs[0].name;
  if (F.soul !== 'isekai') { const gs = __bd.gods().filter((g) => !g.off); if (gs.length) F.goldN = gs[1 % gs.length].n; }
  F.tier = '共鸣·寻音'; F.statMode = 'even';
  if (B.book === 'moon') { F.weapon = E.weapons[0].n; F.style = '蓄斩'; F.marts = E.arts[0].n; F.school = E.schools[0].n; } else { F.path = '渊垒'; F.weapon = '塔盾'; }
  F.oath = '守序善良'; F.wishPick = (F.soul === 'native' ? '替一个人做完一件事' : '找回去的路'); F.extra = '';
  if (B.free) F.year = '1150';
  ${extra}
  F._route = 'direct'; F._max = 11; return 1`;
const MEASURE = `const b = document.querySelector('#sh-build .bx'); if (!b) return null;
  // 几行：照每一块字的中线归行，中线差不到半个字高的算同一行（标题里大字小字不一样高，顶边差几个像素）
  const lines = (el) => { if (!el) return 0; const rg = document.createRange(); rg.selectNodeContents(el); const mids = []; for (const r of rg.getClientRects()) if (r.width > 1 && r.height > 1) { const m = (r.top + r.bottom) / 2; if (!mids.some((x) => Math.abs(x - m) < Math.max(6, r.height * 0.5))) mids.push(m); } return mids.length; };
  const vis = (el) => !!el && getComputedStyle(el).display !== 'none' && el.getBoundingClientRect().width > 0;
  const h2 = b.querySelector('.bx-hd h2'), pgb = b.querySelector('.bx-pg b'), pg = b.querySelector('.bx-pg'), st = b.querySelector('.bx-steps'), top = b.querySelector('.bx-top');
  const hr = h2 ? h2.getBoundingClientRect() : null, stage = b.querySelector('.bx-stage').getBoundingClientRect();
  const stTops = new Set(); if (st && vis(st)) for (const li of st.children) stTops.add(Math.round(li.getBoundingClientRect().top / 4));
  const cur = b.querySelector('.bx-st.cur');
  // 标题那一行的字跟右上角那几枚钮（喇叭、身份牌的小钮、“…”）挨不挨着
  const hrs = []; if (h2) { const rg = document.createRange(); rg.selectNodeContents(h2); for (const r of rg.getClientRects()) if (r.width > 1 && r.height > 1) hrs.push(r); }
  const hitBtn = []; for (const sel of ['#bgmBtn', '.bx-idm', '.bx-mn', '.bx-rt', '.bx-out']) { const e = document.querySelector(sel); if (!e || !vis(e) || getComputedStyle(e).visibility === 'hidden' || +getComputedStyle(e).opacity === 0) continue; const q = e.getBoundingClientRect(); for (const r of hrs) if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 1) hitBtn.push(sel); }
  return { hitBtn: [...new Set(hitBtn)], h2box: hrs.length ? [Math.round(hrs[0].left), Math.round(hrs[0].top), Math.round(hrs[hrs.length - 1].right), Math.round(hrs[hrs.length - 1].bottom)] : null, bgm: (() => { const e = document.querySelector('#bgmBtn'); if (!e || !vis(e)) return null; const q = e.getBoundingClientRect(); return [Math.round(q.left), Math.round(q.top), Math.round(q.right), Math.round(q.bottom)]; })(),
    h2: h2 ? h2.textContent : '', h2lines: lines(h2), h2right: hr ? Math.round(hr.left + h2.scrollWidth) : 0, h2over: h2 ? h2.scrollWidth > h2.clientWidth + 1 : false, stageRight: Math.round(stage.right),
    spanRight: h2 && h2.querySelector('span') ? Math.round(h2.querySelector('span').getBoundingClientRect().right) : 0,
    pg: vis(pg) ? pgb.textContent : '', pgCut: vis(pg) ? pg.scrollWidth > pg.clientWidth + 1 : false, pgLines: vis(pg) ? lines(pgb) : 0,
    railRows: stTops.size, railCur: cur && vis(cur) ? cur.textContent : '', railTitle: cur ? cur.getAttribute('title') : '',
    topH: top ? Math.round(top.getBoundingClientRect().height) : 0, p: (b.querySelector('.bx-hd p') || {}).textContent || '', pLines: lines(b.querySelector('.bx-hd p')),
    say: [...b.querySelectorAll('.bx-say p')].map((p) => p.textContent).filter(Boolean) };`;
// 字叠没叠（照 第二轮/建档/tools/walk.mjs 的查法）
const OV = `const out = []; const els = []; const w = document.createTreeWalker(document.querySelector('#sh-build .bx'), NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) { if (!n.nodeValue.trim()) continue; const el = n.parentElement; if (!el || el.closest('.bx-hand,.bx-say,svg,.bx-lay .bx-race .face.a')) continue; const cs = getComputedStyle(el); if (cs.visibility === 'hidden' || cs.opacity === '0') continue;
    const rg = document.createRange(); rg.selectNodeContents(n); for (const r of rg.getClientRects()) if (r.width > 2 && r.height > 2 && r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth) { const t = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); if (t && (t === el || el.contains(t) || t.contains(el))) els.push([r, n.nodeValue.trim().slice(0, 8), el]); } }
  for (let i = 0; i < els.length; i++) for (let j = i + 1; j < els.length; j++) { const [a, ta, ea] = els[i], [b, tb, eb] = els[j]; if (ea === eb) continue;
    const x = Math.min(a.right, b.right) - Math.max(a.left, b.left), y = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top); if (x > 3 && y > 3) out.push(ta + '×' + tb); }
  return out.slice(0, 12);`;
const TO = (sel, where) => `{ const el = document.querySelector(${JSON.stringify('#sh-build ' + sel)}), st = document.querySelector('#sh-build .bx-stage'); if (el && st) { const r = el.getBoundingClientRect(), sr = st.getBoundingClientRect(); st.scrollTop += ${where === 'end' ? 'r.bottom - sr.bottom + 16' : '(r.top + r.height / 2) - (sr.top + sr.height / 2)'}; } }`;
const report = [];
let bad = 0;
for (const [W, H] of SIZES) {
  const mobile = W < 861, tag = `${W}x${H}`;
  const P = await open(W, H, { mobile, url: BASE + (BASE.includes('?') ? '&' : '?') + 'nogate=1&t=' + Date.now() });
  await P.until(`window.__tb && window.Shell && !document.getElementById('gate') && __tb.stage === 'intro'`, 30000); await sleep(1800);
  await P.ev('__tb.skip(); return 1'); await sleep(1200);
  const idle = async () => { await sleep(200); await P.until('window.__bd && !__bd.busy', 15000); await sleep(350); };
  const snap = async (file, what, opt = {}) => {
    await idle();
    if (opt.stars) { await P.until(`window.__bd && !__bd.busy && !document.querySelector('#sh-build .bx-slots .bx-star:not(.cus):not(.up)')`, 25000); await idle(); }
    await sleep(opt.wait || 900);
    await P.shot(`${OUT}/${file}.jpg`);
    const m = await P.ev(MEASURE), ov = await P.ev(OV);
    const flags = [];
    if (m) {
      if (m.h2lines > 1) flags.push('标题换行');
      if (m.h2over || (m.spanRight && m.spanRight > m.stageRight + 1)) flags.push('标题溢出');
      if (m.pgCut) flags.push('顶栏那一行被截');
      if (m.pgLines > 1) flags.push('顶栏那一行换行');
      if (m.hitBtn && m.hitBtn.length) flags.push('标题压着 ' + m.hitBtn.join(' '));
      if (!mobile && m.railRows > 1) flags.push('顶栏步子排了 ' + m.railRows + ' 行');
    }
    if (ov && ov.length) flags.push('叠字 ' + ov.join(' '));
    if (flags.some((f) => !/^顶栏步子排了/.test(f) && !/^叠字/.test(f))) bad++;
    report.push({ size: tag, file, what, ...(m || {}), flags });
    console.log(`${tag} ${what}｜标题「${m ? m.h2 : ''}」${m && m.h2box ? '到 x=' + m.h2box[2] + (m.bgm ? '（喇叭从 x=' + m.bgm[0] + ' 起，y ' + m.bgm[1] + '~' + m.bgm[3] + '，标题 y ' + m.h2box[1] + '~' + m.h2box[3] + '）' : '') : ''}${m && m.pg ? '｜顶栏「' + m.pg + '」' : ''}${m && !mobile ? '｜顶栏步子 ' + m.railRows + ' 行，当前「' + m.railCur + '」title「' + m.railTitle + '」' : ''}｜说明 ${m ? m.pLines : 0} 行${flags.length ? '｜✗ ' + flags.join('；') : ''}`);
    if (m && m.say.length) console.log('      她：' + m.say.join(' ／ '));
  };
  // 主套：迷宫纪照一条主线开局、本地之魂，十一步
  await P.ev(`await Shell.startBuild(${JSON.stringify(MS.maze)}); return 1`); await sleep(1500);
  await P.shot(`${OUT}/建档_${tag}_00_两条路.jpg`);
  await P.ev(FILL('native'));
  const NAME = ['', '魂', '睁眼之前', '胎骨', '金血', '起点', '六维', '命路', '命星', '誓心与出身', '初心与旅印', '铸印'];
  for (let n = 1; n <= 11; n++) {
    await P.ev(`await __bd.go(${n}); return 1`);
    await snap(`建档_${tag}_${String(n).padStart(2, '0')}_${NAME[n]}`, `第${n}步 ${NAME[n]}`, { stars: n === 8, wait: n === 11 ? 1800 : 900 });
  }
  if (EXTRA) {
    // 第十一步挑“径直推开门扉”，她那一句
    await P.ev(TO('[data-a="entry"][data-v="open"]', 'center') + ` document.querySelector('#sh-build [data-a="entry"][data-v="open"]').click(); return 1`);
    await snap(`她的话_${tag}_11_径直推开门扉`, '第11步 挑径直推开门扉', { wait: 1200 });
    // 第一步点开胎穿那一张（说明里有她两句）
    await P.ev(`await __bd.go(1); return 1`); await idle();
    await P.ev(`document.querySelector('#sh-build [data-a="soul"][data-v="reborn"]').click(); return 1`);
    await snap(`她的话_${tag}_01_胎穿`, '第1步 点开胎穿', { wait: 1400 });
    await P.ev(`document.querySelector('#sh-build [data-a="soul"][data-v="isekai"]').click(); return 1`);
    await snap(`她的话_${tag}_01_身穿`, '第1步 点开身穿', { wait: 1400 });
    await P.ev(`document.querySelector('#sh-build [data-a="soul"][data-v="native"]').click(); return 1`);
    await snap(`她的话_${tag}_01_本地`, '第1步 点开本地', { wait: 1400 });
    await P.ev(`const u = document.querySelector('#sh-build [data-a="unfocus"]'); if (u) u.click(); const x = document.querySelector('#sh-build .bx'); x.classList.remove('sheet'); return 1`); await idle();
    // 第二步底下那一句（开局是书里带过来的）
    await P.ev(`await __bd.go(2); return 1`); await idle();
    await P.ev(TO('.b2-when', 'end') + ' return 1');
    await snap(`她的话_${tag}_02_书里带来的开局`, '第2步 底下那一句', { wait: 700 });
    // 身穿：第四步没有金血，第九步有神殿赐物（她两句）
    await P.ev(`{ const F0 = __bd.F; for (const k of Object.keys(F0)) delete F0[k]; } await Shell.startBuild(${JSON.stringify(MS.maze)}); return 1`); await sleep(900);
    await P.ev(FILL('isekai'));
    await P.ev(`await __bd.go(4); return 1`);
    await snap(`另几种_${tag}_04_金血_身穿没有这一步`, '第4步 身穿没有金血');
    await P.ev(`await __bd.go(9); return 1`); await idle();
    await P.ev(TO('.b2-gmeta', 'center') + ' return 1');
    await snap(`她的话_${tag}_09_神殿赐物`, '第9步 神殿赐物', { wait: 700 });
    // 月银纪第七步：兵器与技艺
    await P.ev(`{ const F0 = __bd.F; for (const k of Object.keys(F0)) delete F0[k]; } await Shell.startBuild(${JSON.stringify(MS.moon)}); return 1`); await sleep(900);
    await P.ev(FILL('native'));
    await P.ev(`await __bd.go(7); return 1`);
    await snap(`另几种_${tag}_07_兵器与技艺_月银纪`, '第7步 月银纪 兵器与技艺');
    // 纷争纪自己报年份：第二步报年份、第十步落在哪
    await P.ev(`{ const F0 = __bd.F; for (const k of Object.keys(F0)) delete F0[k]; } await Shell.startBuild(${JSON.stringify(MS.strife)}); return 1`); await sleep(900);
    await P.ev(FILL('native'));
    await P.ev(`await __bd.go(2); return 1`);
    await snap(`另几种_${tag}_02_睁眼之前_自己报年份`, '第2步 自己报年份');
    await P.ev(`await __bd.go(10); return 1`);
    await snap(`另几种_${tag}_10_落在哪_自己报年份`, '第10步 自己报年份 落在哪');
    // 命星：落星空着点归叠，她那一句
    await P.ev(`await __bd.go(8); return 1`);
    await P.until(`window.__bd && !__bd.busy && !document.querySelector('#sh-build .bx-slots .bx-star:not(.cus):not(.up)')`, 25000); await idle();
    await P.ev(`const k = __bd.BS.pool || 'S'; const b = document.querySelector('#sh-build .bx-tray [data-a="sreset"]'); b.disabled = false; b.click(); return 1`);
    await snap(`她的话_${tag}_08_落星空着归叠`, '第8步 落星空着点归叠', { wait: 1200 });
  }
  const errs = P.errs.filter((e) => !/favicon/.test(e)); if (errs.length) { bad += errs.length; console.log(tag, '报错', errs.slice(0, 5)); }
  await P.close();
}
fs.writeFileSync(`${OUT}/_量的数.json`, JSON.stringify(report, null, 1));
console.log('\n要紧的毛病（标题换行、溢出、顶栏被截、报错）', bad, '处');
process.exitCode = bad ? 1 : 0;
