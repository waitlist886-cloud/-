// 12-07 建档两处出生地地图的放大：走查加截图。
//   CDP_PORT=9371 node 底稿/门面/第二轮/建档/tools/mapzoom_check.mjs <宽> <高> <截图目录> [shell|tree|both]
// 宽在 861 以下当手机（开触屏），试：点到挤着的钉先放大不选、放大以后点得准、两指捏合、一指拖动、角上的钮、底下点名字地图转过去、按名字找。
// 电脑试：直接点钉、角上的钮、滚轮、按住拖动以后不误选、双击放大。末行“不对的 0”才算过。
import { open, sleep, BASE } from './cdp.mjs';
import fs from 'node:fs';
const [W, H] = [+(process.argv[2] || 1920), +(process.argv[3] || 945)];
const OUT = process.argv[4] || 'shots/mz'; const WHICH = process.argv[5] || 'both';
fs.mkdirSync(OUT, { recursive: true });
const M = W < 861, tag = M ? '手机' : '电脑';
const bad = [];
const ok = (c, what) => { console.log((c ? '  对 ' : '  不对 ') + what); if (!c) bad.push(what); };

async function run(name, P, BOX, sel, pinSel, chipSel, qSel) {
  const touch = (type, pts) => P.send('Input.dispatchTouchEvent', { type, touchPoints: pts.map(([x, y], i) => ({ x, y, id: i })) });
  const tap = async (x, y) => { await touch('touchStart', [[x, y]]); await sleep(50); await touch('touchEnd', []); await sleep(420); };
  const st = () => P.ev(`const b = document.querySelector(${JSON.stringify(BOX)}); if (!b) return null; const r = b.getBoundingClientRect(); const on = b.querySelector('.pin.on');
    return { s: parseFloat(b.style.getPropertyValue('--mz') || '1'), tf: b.querySelector('.mz').style.transform, x: r.left, y: r.top, w: r.width, h: r.height, on: on ? (on.getAttribute('aria-label') || on.title || on.textContent).trim() : '', zoomed: b.classList.contains('zoomed') }`);
  const pins = () => P.ev(`const b = document.querySelector(${JSON.stringify(BOX)}), br = b.getBoundingClientRect(); return [...b.querySelectorAll(${JSON.stringify(pinSel)})].map((p) => { const r = p.getBoundingClientRect(); return { n: (p.getAttribute('aria-label') || p.title || p.textContent).trim(), x: r.left + r.width / 2, y: r.top + r.height / 2, in: r.left > br.left + 6 && r.left < br.right - 6 && r.top > br.top + 6 && r.top < br.bottom - 6 }; })`);
  const view = () => P.ev(`document.querySelector(${JSON.stringify(BOX)}).scrollIntoView({ block: 'center' }); return 1`);
  const shot = async (n) => { await sleep(380); await P.shot(`${OUT}/${name}_${tag}_${n}.jpg`); };
  await view(); await sleep(300);
  // 手机上她说话、或者选了一处摊开说明的时候，地图上盖着一层暗幕，头一下点的是它：先点掉，等地图露出来
  const uncover = async () => { for (let k = 0; k < 4; k++) {
    const free = await P.ev(`const b = document.querySelector(${JSON.stringify(BOX)}), r = b.getBoundingClientRect(), e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); if (e && b.contains(e)) return true; if (e) e.click(); return false`);
    if (free) break; await sleep(500); } await view(); await sleep(300); };
  await uncover();
  let s = await st(), ps = await pins();
  console.log(name, tag, '地图', Math.round(s.w) + '×' + Math.round(s.h), '钉', ps.length);
  ok(ps.length > 2, '钉都在');
  ok(Math.abs(s.s - 1) < .01, '开头没放大');
  await shot('1全图');
  // 圆点落在坐标上：钉的锚点换算回百分比，跟行内写的 left/top 对得上
  const off = await P.ev(`const b = document.querySelector(${JSON.stringify(BOX)}), m = b.querySelector('.mz').getBoundingClientRect(); let worst = 0; for (const p of b.querySelectorAll(${JSON.stringify(pinSel)})) { const r = p.getBoundingClientRect(), dot = p.querySelector('i').getBoundingClientRect();
    const px = parseFloat(p.style.left) / 100 * m.width + m.left, py = parseFloat(p.style.top) / 100 * m.height + m.top; worst = Math.max(worst, Math.hypot(dot.left + dot.width / 2 - px, dot.top + dot.height / 2 - py)); } return worst`);
  ok(off < 1.5, '圆点落在坐标上（最偏的 ' + off.toFixed(1) + ' 像素）');
  if (M) {
    // 找两枚挤着的钉，点它们中间
    const clear = (x, y) => P.ev(`const e = document.elementFromPoint(${x}, ${y}); return !!(e && e.closest('.mz'))`);          // 这一点上没被角上的钮盖住
    let pair = null; for (let i = 0; i < ps.length && !pair; i++) for (let j = i + 1; j < ps.length; j++) { const d = Math.hypot(ps[i].x - ps[j].x, ps[i].y - ps[j].y); if (d > 3 && d < 16 && ps[i].in && ps[j].in && await clear((ps[i].x + ps[j].x) / 2, (ps[i].y + ps[j].y) / 2)) { pair = [ps[i], ps[j]]; break; } }
    const before = s.on;
    if (pair) {
      await tap((pair[0].x + pair[1].x) / 2, (pair[0].y + pair[1].y) / 2);
      s = await st(); ok(s.s >= 2.3 && s.on === before, `点到挤着的两枚（${pair[0].n.slice(0, 8)}、${pair[1].n.slice(0, 8)}）先放大不选：${s.s}`);
      await shot('2点挤着的先放大');
      ps = await pins(); const a = ps.find((p) => p.n === pair[0].n);
      const far = ps.filter((p) => p !== a).every((p) => Math.hypot(p.x - a.x, p.y - a.y) > 12);
      if (a && a.in && far && await clear(a.x, a.y)) { await tap(a.x, a.y); s = await st(); ok(s.on === a.n, '放大以后点得准：' + a.n.slice(0, 10)); ok(s.s >= 2.3, '选了以后还放大着（重画没丢）：' + s.s); }
      else console.log('  （那一枚放大以后还挤或出了框，这一项没试）');
    } else console.log('  （没有挤着的两枚，点挤着的那一项没试）');
    await uncover(); s = await st();
    if (s.s < 1.05) { await P.ev(`document.querySelector(${JSON.stringify(BOX + ' [data-mz="in"]')}).click(); return 1`); await sleep(400); s = await st(); ok(s.s > 1.7, '角上的 ＋：' + s.s); }
    // 一指拖动
    const cx = s.x + s.w / 2, cy = s.y + s.h / 2, tf0 = s.tf, on0 = s.on;
    await touch('touchStart', [[cx, cy]]); for (let k = 1; k <= 6; k++) { await touch('touchMove', [[cx - k * 12, cy - k * 6]]); await sleep(16); } await touch('touchEnd', []); await sleep(300);
    s = await st(); ok(s.tf !== tf0 && s.on === on0, '放大以后一指拖得动，不误选');
    // 两指捏合（先回全图）
    await P.ev(`document.querySelector(${JSON.stringify(BOX + ' [data-mz="fit"]')}).click(); return 1`); await sleep(400);
    s = await st(); ok(Math.abs(s.s - 1) < .01, '全图钮回到一倍');
    await touch('touchStart', [[cx - 30, cy], [cx + 30, cy]]);
    for (let k = 1; k <= 8; k++) { await touch('touchMove', [[cx - 30 - k * 9, cy], [cx + 30 + k * 9, cy]]); await sleep(16); }
    await touch('touchEnd', []); await sleep(300);
    s = await st(); ok(s.s > 2.5 && s.on === on0, '两指捏合放大：' + s.s);
    await shot('3捏合以后');
    // 点底下的名字，地图转过去
    await P.ev(`document.querySelector(${JSON.stringify(BOX + ' [data-mz="fit"]')}).click(); return 1`); await sleep(350);
    const chip = await P.ev(`const cs = [...document.querySelectorAll(${JSON.stringify(chipSel)})]; const c = cs[Math.min(cs.length - 1, 9)]; if (!c) return null; const t = c.firstChild.textContent.trim(); c.click(); return t`);
    await sleep(700); await uncover(); s = await st(); ps = await pins();
    const tp = ps.find((p) => p.n.includes(chip) && p.in);
    ok(!!chip && s.on.includes(chip), '点名字选中：' + chip);
    ok(s.s >= 2.5 && !!tp, '点名字以后地图放大转到那一处');
    await shot('4点名字转过去');
  } else {
    const p0 = ps.find((p) => p.in && ps.every((q) => q === p || Math.hypot(q.x - p.x, q.y - p.y) > 14)) || ps[0];
    await P.click(p0.x, p0.y); await sleep(500); await view(); await sleep(200);
    s = await st(); ok(s.on === p0.n, '鼠标直接点钉：' + p0.n.slice(0, 10));
    await P.ev(`document.querySelector(${JSON.stringify(BOX + ' [data-mz="in"]')}).click(); return 1`); await sleep(400);
    s = await st(); ok(s.s > 1.7 && s.zoomed, '角上的 ＋：' + s.s);
    const cx = s.x + s.w / 2, cy = s.y + s.h / 2;
    await P.send('Input.dispatchMouseEvent', { type: 'mouseWheel', x: cx, y: cy, deltaX: 0, deltaY: -300 }); await sleep(300);
    const s2 = await st(); ok(s2.s > s.s, '放大以后滚轮接着放大：' + s2.s);
    const tf0 = s2.tf, on0 = s2.on;
    await P.drag(cx, cy, cx - 160, cy - 70); await sleep(400);
    s = await st(); ok(s.tf !== tf0 && s.on === on0, '按住拖得动，松手不误选');
    await shot('2放大拖动');
    await P.ev(`document.querySelector(${JSON.stringify(BOX + ' [data-mz="fit"]')}).click(); return 1`); await sleep(400);
    await P.send('Input.dispatchMouseEvent', { type: 'mouseWheel', x: cx, y: cy, deltaX: 0, deltaY: -300 }); await sleep(300);
    s = await st(); ok(Math.abs(s.s - 1) < .01, '没放大时滚轮不抢页面');
    const chip = await P.ev(`const cs = [...document.querySelectorAll(${JSON.stringify(chipSel)})]; const c = cs[Math.min(cs.length - 1, 9)]; if (!c) return null; const t = c.firstChild.textContent.trim(); c.click(); return t`);
    await sleep(600); s = await st(); ok(!!chip && s.on.includes(chip), '点名字选中：' + chip);
  }
  // 按名字找
  const f = await P.ev(`const q = document.querySelector(${JSON.stringify(qSel)}); if (!q) return null; const all = document.querySelectorAll(${JSON.stringify(chipSel)}).length; const w = [...document.querySelectorAll(${JSON.stringify(chipSel)})][3].firstChild.textContent.trim().slice(0, 1);
    q.value = w; q.dispatchEvent(new Event('input', { bubbles: true })); const left = [...document.querySelectorAll(${JSON.stringify(chipSel)})].filter((c) => !c.hidden).length; q.value = ''; q.dispatchEvent(new Event('input', { bubbles: true })); return [all, left, w]`);
  if (f) ok(f[1] > 0 && f[1] < f[0], `按名字找“${f[2]}”：${f[0]} 个里剩 ${f[1]} 个`); else console.log('  （这一张钉少，没有按名字找那一格）');
  await P.ev(`const q = document.querySelector(${JSON.stringify(BOX + ' [data-mz="fit"]')}); if (q) q.click(); return 1`);
}

if (WHICH !== 'tree') {
  const P = await open(W, H, { mobile: M, url: BASE + '?t=' + Date.now() });
  await P.until('window.__tb && window.Shell', 30000);
  await P.ev('__tb.skip(); return 1'); await sleep(1200);
  await P.ev(`await Shell.startBuild({ book: 'strife', era: '纷争纪', at: 'free', title: '第二十二张', line: '', year: '' }); return 1`);
  const idle = async () => { await sleep(150); await P.until('window.__bd && !__bd.busy', 12000); await sleep(250); };
  await sleep(2400); await idle();
  await P.ev(`document.querySelector('#sh-build [data-a="way"][data-v="direct"]').click(); return 1`); await sleep(500); await idle();
  await P.ev(`document.querySelector('#sh-build .bx-soul').click(); return 1`); await idle();
  await P.ev(`document.querySelector('#sh-build .bx-ctl [data-a="next"]').click(); return 1`); await idle();
  await P.ev(`const set = (id, v) => { const i = document.querySelector(id); if (i) { i.value = v; i.dispatchEvent(new Event('input', { bubbles: true })); } }; set('#b2-name', '诺拉'); set('#b2-year', '9300'); set('#b2-age', '18'); const s = document.querySelector('#sh-build [data-a="sex"][data-v="女"]'); if (s) s.click(); return 1`);
  await idle();
  await P.ev(`__bd.F._max = 11; await __bd.go(10); return 1`); await idle(); await sleep(600);
  const at = await P.ev(`return [__bd.step, __bd.free, !!document.querySelector('#sh-build .bx-map')]`);
  console.log('外壳第十步', JSON.stringify(at));
  if (at && at[2]) await run('起点', P, '#sh-build .bx-map', null, '.pin', '#sh-build .bx-mzl .pins button', '#sh-build .bx-mzq');
  else bad.push('外壳没走到第十步的地图');
  console.log('外壳报错', JSON.stringify(P.errs.filter((e) => !/favicon/.test(e)).slice(0, 6)));
  if (P.errs.filter((e) => !/favicon/.test(e)).length) bad.push('外壳有报错');
  await P.close();
}
if (WHICH !== 'shell') {
  const url = 'http://localhost:8774/' + ['第二轮', '建档', '转生模拟', '样张_树', 'tree.html'].map(encodeURIComponent).join('/') + '?t=' + Date.now();
  const P = await open(W, H, { mobile: M, url });
  await P.until('window.__tree && document.querySelector(".op")');
  await sleep(600);
  await P.ev(`document.querySelector('#lay .op[data-op]').click(); return 1`);
  await P.until('document.querySelector("#lay .soil")', 12000); await sleep(900);
  const has = await P.ev('return !!document.querySelector("#lay .soil .mz")');
  if (has) await run('树', P, '#lay .soil', null, '.pin', '#lay .lands .ld', '#soilq');
  else bad.push('树没走到生在哪那一层');
  console.log('树报错', JSON.stringify(P.errs.filter((e) => !/favicon/.test(e)).slice(0, 6)));
  if (P.errs.filter((e) => !/favicon/.test(e)).length) bad.push('树有报错');
  await P.close();
}
console.log(tag, W + '×' + H, '不对的', bad.length, bad.length ? JSON.stringify(bad) : '');
process.exit(bad.length ? 1 : 0);
