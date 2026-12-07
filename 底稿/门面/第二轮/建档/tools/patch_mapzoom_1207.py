#!/usr/bin/env python3
# 12-07 建档两处出生地地图加放大（玩家“中立的人”：选出生地的地图太小了容易误触，加个放大功能）。补丁留档，跑过一回，重跑会停在“对不上”。
#   常规建档第十步“落在哪”（小样_外壳/shell.js、shell.css，此刻那一纪 141 枚钉）
#   前半生树“生在哪”那一层（样张_树/tree_src.html，68 枚钉；改完跑 mk_tree.py 重出 小样_外壳/tree/index.html）
#   python -I -X utf8 底稿/门面/第二轮/建档/tools/patch_mapzoom_1207.py
# 两处共用一段 mapZoom（各抄一份）：触屏两指捏合、放大以后一指拖；鼠标点角上的钮或双击、放大以后滚轮和按住拖；钉的大小不跟着变；
# 手指点到挤着的几枚钉先放大不选；底下一排地名能按名字找，点名字地图转过去。
# 树那一页顺手修了一处：钉原来是“圆点加名字”一整条居中在坐标上，圆点偏在坐标左边半个名字宽，看不见的名字那一截也算点得着的地方（误触的一个来路）。
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FRONT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
SHELL_JS = os.path.join(FRONT, '小样_外壳', 'shell.js')
SHELL_CSS = os.path.join(FRONT, '小样_外壳', 'shell.css')
TREE = os.path.join(FRONT, '第二轮', '建档', '转生模拟', '样张_树', 'tree_src.html')

ZOOM_JS = r'''/* ---------- 地图放大（12-07，玩家：建档选出生地的地图太小，容易误触）----------
   box 是裁边的那一层，lay 是跟着放大的那一层（图和钉），st 存 {s,x,y}（倍数和偏移，重画以后还在），pick(钉) 是选中一枚钉以后做什么。
   触屏：两指捏合放大，放大以后一指拖动；没放大时一指照旧滚页面。鼠标：角上的钮或者双击放大，放大以后滚轮接着缩放、按住拖动；Ctrl 加滚轮随时能用。
   钉的大小不跟着变（样式里拿 --mz 缩回去）。手指点下去，附近挤着两枚差不多远的钉，先放大不选；分得清才选。
   小样_外壳/shell.js 和 样张_树/tree_src.html 各抄了一份，改了两边一起改。 */
function mapZoom(box, lay, st, pick) {
  const MAX = 5; let moved = 0, kind = 'mouse', t0 = null, m0 = null, tp = null;
  const fit = () => {
    const w = box.clientWidth, h = box.clientHeight; if (!w || !h || !box.isConnected) return;          // 重画以后旧的那一块已经摘掉，它的尺寸回调不许动存着的位置
    st.s = Math.min(MAX, Math.max(1, st.s || 1));
    st.x = Math.min(0, Math.max(w - w * st.s, st.x || 0));
    st.y = Math.min(0, Math.max(h - h * st.s, st.y || 0));
    lay.style.transform = st.s > 1.001 ? `translate(${st.x.toFixed(1)}px,${st.y.toFixed(1)}px) scale(${st.s.toFixed(3)})` : '';
    box.style.setProperty('--mz', st.s.toFixed(3));
    box.classList.toggle('zoomed', st.s > 1.05); box.classList.toggle('zfar', st.s >= 3);
  };
  const at = (cx, cy, s1, glide) => {          // 以 box 里的 (cx,cy) 为不动点放到 s1 倍
    const s0 = st.s; s1 = Math.min(MAX, Math.max(1, s1));
    st.x = cx - (cx - st.x) * s1 / s0; st.y = cy - (cy - st.y) * s1 / s0; st.s = s1;
    lay.classList.toggle('glide', !!glide); fit();
  };
  const loc = (x, y) => { const r = box.getBoundingClientRect(); return [x - r.left, y - r.top]; };
  const tin = (e) => {
    const a = e.touches[0], b = e.touches[1]; if (!a) return null;
    const [ax, ay] = loc(a.clientX, a.clientY); if (!b) return { n: 1, x: ax, y: ay, d: 0 };
    const [bx, by] = loc(b.clientX, b.clientY); return { n: 2, x: (ax + bx) / 2, y: (ay + by) / 2, d: Math.hypot(ax - bx, ay - by) };
  };
  box.addEventListener('touchstart', (e) => { if (e.target.closest('[data-mz]')) return; kind = 'touch'; t0 = tin(e); tp = [e.touches[0].clientX, e.touches[0].clientY]; moved = e.touches.length > 1 ? 99 : 0; lay.classList.remove('glide'); }, { passive: true });
  box.addEventListener('touchmove', (e) => {
    const t = tin(e); if (!t0 || !t) return;
    if (t.n === 2) { e.preventDefault(); if (t0.n === 2 && t0.d > 0) { st.x += t.x - t0.x; st.y += t.y - t0.y; at(t.x, t.y, st.s * t.d / t0.d); } moved = 99; t0 = t; return; }
    moved += Math.abs(t.x - t0.x) + Math.abs(t.y - t0.y);
    if (st.s > 1.05 && t0.n === 1) { e.preventDefault(); st.x += t.x - t0.x; st.y += t.y - t0.y; fit(); }
    t0 = t;
  }, { passive: false });
  box.addEventListener('touchend', (e) => { t0 = tin(e); }, { passive: true });
  box.addEventListener('touchcancel', () => { t0 = null; moved = 99; }, { passive: true });
  box.addEventListener('pointerdown', (e) => { if (e.pointerType === 'touch' || e.button || e.target.closest('[data-mz]')) return; kind = e.pointerType || 'mouse'; m0 = [e.clientX, e.clientY]; moved = 0; lay.classList.remove('glide'); });
  box.addEventListener('pointermove', (e) => {
    if (!m0 || e.pointerType === 'touch') return; if (!(e.buttons & 1)) { m0 = null; return; }
    const dx = e.clientX - m0[0], dy = e.clientY - m0[1]; moved += Math.abs(dx) + Math.abs(dy); m0 = [e.clientX, e.clientY];
    if (st.s > 1.05 && moved > 5) { try { box.setPointerCapture(e.pointerId); } catch (_) {} st.x += dx; st.y += dy; fit(); }
  });
  box.addEventListener('pointerup', (e) => { if (e.pointerType !== 'touch') m0 = null; });
  box.addEventListener('wheel', (e) => {
    if (!(e.ctrlKey || e.metaKey) && st.s <= 1.05) return;          // 没放大时滚轮照旧滚页面
    e.preventDefault(); const [cx, cy] = loc(e.clientX, e.clientY), dy = e.deltaMode === 1 ? e.deltaY * 33 : e.deltaY;
    at(cx, cy, st.s * Math.exp(-dy * (e.ctrlKey ? .012 : .0022)));
  }, { passive: false });
  box.addEventListener('dblclick', (e) => { if (kind === 'touch' || e.target.closest('[data-mz],.pin')) return; const [cx, cy] = loc(e.clientX, e.clientY); at(cx, cy, st.s * 2, true); });
  box.addEventListener('click', (e) => {
    if (e.target.closest('[data-mz]')) return;
    if (!e.isTrusted || e.detail === 0) return;          // 自己派出去的那一下、键盘按下的，照常往外走
    e.preventDefault(); e.stopPropagation();
    if (moved > 8) return;          // 拖过了，不算点
    const on = kind !== 'touch' && e.target.closest('.pin'); if (on) return pick(on);
    // 手指点的地方照按下去的那一点算：安卓上的浏览器会把点击的坐标挪到最近一枚钮上，照点击事件的坐标量，挤着的两枚就分不出来了
    const [X, Y] = kind === 'touch' && tp ? tp : [e.clientX, e.clientY], R = kind === 'touch' ? 26 : 14, hit = [];
    for (const p of lay.querySelectorAll('.pin')) { const r = p.getBoundingClientRect(), d = Math.hypot(r.left + r.width / 2 - X, r.top + r.height / 2 - Y); if (d <= R) hit.push([d, p]); }
    if (!hit.length) return;
    hit.sort((a, b) => a[0] - b[0]);
    if (kind === 'touch' && hit.length > 1 && hit[1][0] - hit[0][0] < 12 && st.s < MAX - .05) { const [cx, cy] = loc(X, Y); return at(cx, cy, Math.max(2.4, st.s * 1.9), true); }
    pick(hit[0][1]);
  }, true);
  for (const b of box.querySelectorAll('[data-mz]')) b.addEventListener('click', (e) => {
    e.stopPropagation(); const k = b.dataset.mz;
    if (k === 'fit') { st.s = 1; st.x = st.y = 0; lay.classList.add('glide'); fit(); } else at(box.clientWidth / 2, box.clientHeight / 2, st.s * (k === 'in' ? 1.8 : 1 / 1.8), true);
  });
  const focus = (px, py, s1) => { const w = box.clientWidth, h = box.clientHeight; st.s = Math.max(st.s, s1 || 1); st.x = w / 2 - px / 100 * w * st.s; st.y = h / 2 - py / 100 * h * st.s; lay.classList.add('glide'); fit(); };
  if (window.ResizeObserver) new ResizeObserver(fit).observe(box);
  fit();
  return { fit, focus };
}
'''

MZB = '<div class="{c}"><button type="button" data-mz="in" aria-label="放大">＋</button><button type="button" data-mz="out" aria-label="缩小">－</button><button type="button" data-mz="fit" aria-label="看全图">全图</button></div>'
HINT = '<span class="m">两指捏合可以放大地图，放大以后拖着看。点到挤在一起的地方，会先放大再让你挑。</span><span class="d">点角上的 ＋ 或者双击，可以放大地图；放大以后滚轮缩放，按住拖动。</span>'


def sub(text, old, new, name):
    n = text.count(old)
    assert n == 1, ('对不上', name, n)
    return text.replace(old, new)


def shell():
    s = io.open(SHELL_JS, encoding='utf-8').read()
    # 一，图和钉包进跟着放大的那一层
    s = sub(s, '''<div class="in" style="aspect-ratio:${MP.M.w || 2200}/${MP.M.h || 1400}"><img src=''',
            '''<div class="in" style="aspect-ratio:${MP.M.w || 2200}/${MP.M.h || 1400}"><div class="mz"><img src=''', '外壳·图层')
    s = sub(s, '''${on ? `<span class="bx-pinseal" style="left:${on.x}%;top:${on.y}%"></span>` : ''}</div><span class="cap">''',
            '''${on ? `<span class="bx-pinseal" style="left:${on.x}%;top:${on.y}%"></span>` : ''}</div></div>''' + MZB.format(c='bx-mzb')
            + '''${on ? `<span class="bx-mzon">落在<b>${esc(on.name)}</b></span>` : ''}<span class="cap">''', '外壳·钮')
    # 二，底下的地名：原来只列头四十个，现在全列，能按名字找
    s = sub(s, '''<div class="b2-chips pins">${pins.filter((p) => p.hot).concat(pins.filter((p) => !p.hot)).slice(0, 40).map(''',
            '<p class="b2-note bx-mzh">' + HINT + '''</p>
<div class="bx-mzl">${pins.length > 24 ? `<input type="search" class="bx-mzq" placeholder="按名字找一处" aria-label="按名字找一处" autocomplete="off" value="${esc(MZ.q)}">` : ''}<div class="b2-chips pins">${pins.filter((p) => p.hot).concat(pins.filter((p) => !p.hot)).map(''', '外壳·地名')
    s = sub(s, '''class="${p.hot ? 'hot' : ''}">${esc(p.name)}</button>`).join('')}</div>`;''',
            '''class="${p.hot ? 'hot' : ''}">${esc(p.name)}</button>`).join('')}</div></div>`;''', '外壳·地名收尾')
    # 三，这一步画完挂上放大
    s = sub(s, '''<h3 class="bx-gh">旅印<small>${esc(BS.era)}拿什么认你</small></h3><div class="bx-paper">${seal}</div>`,
      primary: '往下走',''', '''<h3 class="bx-gh">旅印<small>${esc(BS.era)}拿什么认你</small></h3><div class="bx-paper">${seal}</div>`,
      after: () => mzMount(MP),
      primary: '往下走',''', '外壳·挂')
    s = sub(s, '''case 'pin': if (BS.free) { F.placeI = +v; F.place = ''; } keep('pin', v);''',
            '''case 'pin': if (BS.free) { F.placeI = +v; F.place = ''; } MZ.go = t.closest('.bx-mzl') ? +v : null; keep('pin', v);''', '外壳·点名字')
    helper = '\n'.join(('  ' + l if l else l) for l in ZOOM_JS.split('\n')) + r'''  const MZ = { s: 1, x: 0, y: 0, key: '', go: null, q: '' };
  function mzMount(MP) {
    const box = $b('.bx-map'); if (!box || !MP) return;
    const key = BS.book + '|' + MP.per.img; if (MZ.key !== key) { MZ.key = key; MZ.s = 1; MZ.x = MZ.y = 0; MZ.q = ''; }
    const z = mapZoom(box, box.querySelector('.mz'), MZ, (pin) => pin.click());
    if (MZ.go != null) { const p = MP.pins.find((q) => q.i === MZ.go); MZ.go = null; if (p && (isM() || MZ.s > 1.05)) z.focus(p.x, p.y, isM() ? 2.6 : MZ.s); }          // 点底下的名字：地图转到那一处
    const qi = $b('.bx-mzq'), filt = () => { for (const c of $$b('.bx-mzl .pins button')) c.hidden = !!MZ.q && !c.textContent.includes(MZ.q); };
    if (qi) qi.addEventListener('input', () => { MZ.q = qi.value.trim(); filt(); });
    filt();
  }
'''
    s = sub(s, '''  /* ---------- 落在哪 ---------- */
  function mapNow() {''', helper + '''  /* ---------- 落在哪 ---------- */
  function mapNow() {''', '外壳·脚本')
    io.open(SHELL_JS, 'w', encoding='utf-8', newline='\n').write(s)

    c = io.open(SHELL_CSS, encoding='utf-8').read()
    c = sub(c, '.bx-map .pin{all:unset;position:absolute;cursor:pointer;width:0;height:0}',
            '.bx-map .pin{all:unset;position:absolute;cursor:pointer;width:0;height:0;transform:scale(calc(1/var(--mz,1)));transform-origin:0 0}', '样式·钉')
    c = sub(c, '@keyframes bxDrop{0%{transform:translateY(-120px) scale(1.6);opacity:0}60%{transform:translateY(4px) scale(.94);opacity:1}100%{transform:none}}',
            '''@keyframes bxDrop{0%{transform:translateY(-120px) scale(calc(1.6/var(--mz,1)));opacity:0}60%{transform:translateY(4px) scale(calc(.94/var(--mz,1)));opacity:1}100%{transform:scale(calc(1/var(--mz,1)))}}
/* 12-07 地图放大（mapZoom）：.mz 是跟着放大的那一层，钉和印拿 --mz 缩回原来的大小；没放大时一指照旧滚页面，放大了才归地图 */
.bx-map{touch-action:pan-x pan-y}
.bx-map.zoomed{touch-action:none;cursor:grab}
.bx-map .mz{position:absolute;inset:0;transform-origin:0 0}
.bx-map .mz.glide,.bx-map .mz.glide .pin,.bx-map .mz.glide .bx-pinseal{transition:transform .28s ease}
.bx-pinseal{transform:scale(calc(1/var(--mz,1)));transform-origin:22px 50px}
.bx-map.zfar .pin span{opacity:.95}
.bx-mzb{position:absolute;right:8px;top:8px;display:flex;flex-direction:column;gap:6px;z-index:4}
.bx-mzb button{all:unset;box-sizing:border-box;width:34px;height:34px;border-radius:9px;display:grid;place-items:center;font-size:19px;line-height:1;color:#f6efe0;background:rgba(10,11,18,.74);box-shadow:inset 0 0 0 1px rgba(217,192,140,.5);cursor:pointer;-webkit-tap-highlight-color:transparent}
.bx-mzb button:hover{background:rgba(40,32,18,.86)}
.bx-mzb button:focus-visible{outline:2px solid rgb(var(--amber));outline-offset:1px}
.bx-mzb button[data-mz=fit]{font-size:11px;letter-spacing:.06em}
.bx-map:not(.zoomed) .bx-mzb button:not([data-mz=in]){opacity:.38}
.bx-mzon{position:absolute;left:10px;top:9px;z-index:4;padding:3px 10px;border-radius:9px;font-size:12px;letter-spacing:.1em;color:#f6efe0;background:rgba(10,11,18,.74);box-shadow:inset 0 0 0 1px rgba(217,192,140,.4);pointer-events:none;max-width:calc(100% - 70px);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.bx-mzon b{margin-left:.5em;font-weight:600;color:rgb(var(--amber))}
.bx-mzh{margin:8px 0 6px}
.bx-mzh .m{display:none}
@media (pointer:coarse){.bx-mzh .m{display:inline}.bx-mzh .d{display:none}}
.bx-mzl{max-width:1000px}
.bx-mzq{all:unset;box-sizing:border-box;display:block;width:min(100%,280px);margin:0 0 8px;padding:6px 12px;border-radius:9px;font-size:13.5px;color:#f3ead6;background:rgba(10,12,20,.6);box-shadow:inset 0 0 0 1px rgba(214,176,112,.45)}
.bx-mzq::placeholder{color:rgba(243,234,214,.5)}
.bx-mzq:focus-visible{box-shadow:inset 0 0 0 1px rgb(var(--amber))}
.bx-mzl .b2-chips.pins{max-height:172px;overflow-y:auto;overscroll-behavior:contain;padding:2px}
.bx-mzl .b2-chips.pins button[hidden]{display:none}
/* 手机上钮横着排成一小条：竖着一列在三百来像素宽的图上会盖住右边一排钉 */
@media (max-width:860px){.bx-mzb{flex-direction:row;right:6px;top:6px;gap:5px}.bx-mzb button{width:36px;height:32px}.bx-mzon{top:44px;max-width:calc(100% - 20px)}.bx-mzl .b2-chips.pins{max-height:132px}}''', '样式·落印和新添的')
    io.open(SHELL_CSS, 'w', encoding='utf-8', newline='\n').write(c)


def tree():
    s = io.open(TREE, encoding='utf-8').read()
    s = sub(s, '.pins{position:absolute;inset:0}\n', '''.pins{position:absolute;inset:0}
/* 12-07 地图放大（mapZoom）：.mz 跟着放大，钉拿 --mz 缩回去。钉改成以圆点为准落在坐标上（原来圆点加名字一整条居中，圆点偏左半个名字宽，看不见的名字那一截也点得着） */
.soil{touch-action:pan-x pan-y}
.soil.zoomed{touch-action:none;cursor:grab}
.soil .mz{position:relative;transform-origin:0 0}
.soil .mz.glide,.soil .mz.glide .pin{transition:transform .28s ease}
.soil.zfar .pin span{opacity:.95;transform:translate(0,-50%)}
.mzb{position:absolute;right:8px;top:8px;display:flex;flex-direction:column;gap:6px;z-index:4}
.mzb button{all:unset;box-sizing:border-box;width:34px;height:34px;border-radius:9px;display:grid;place-items:center;font-size:19px;line-height:1;color:#f6efe0;background:rgba(10,11,18,.74);box-shadow:inset 0 0 0 1px rgba(var(--brass),.6);cursor:pointer;-webkit-tap-highlight-color:transparent}
.mzb button:hover{background:rgba(40,32,18,.86)}
.mzb button:focus-visible{outline:2px solid rgb(var(--amber));outline-offset:1px}
.mzb button[data-mz=fit]{font-size:11px;letter-spacing:.06em}
.soil:not(.zoomed) .mzb button:not([data-mz=in]){opacity:.38}
.soiln{margin:8px auto 0;max-width:1100px;font-size:12.5px;line-height:1.6;color:var(--dim);text-align:center}
.soiln .m{display:none}
@media (pointer:coarse){.soiln .m{display:inline}.soiln .d{display:none}}
.soilf{max-width:1100px;margin:10px auto 0}
.soilf input{all:unset;box-sizing:border-box;display:block;width:min(100%,280px);margin:0 auto 8px;padding:6px 12px;border-radius:9px;font-size:13.5px;color:#f3ead6;background:rgba(10,12,20,.6);box-shadow:inset 0 0 0 1px rgba(214,176,112,.45)}
.soilf input::placeholder{color:rgba(243,234,214,.5)}
.soilf input:focus-visible{box-shadow:inset 0 0 0 1px rgb(var(--amber))}
.lands{display:flex;flex-wrap:wrap;justify-content:center;gap:6px;max-height:112px;overflow-y:auto;overscroll-behavior:contain;padding:2px}
.ld{all:unset;box-sizing:border-box;padding:3px 10px;border-radius:9px;font-size:12.5px;letter-spacing:.04em;white-space:nowrap;color:#e9dcc0;background:rgba(10,11,18,.5);box-shadow:inset 0 0 0 1px rgba(var(--brass),.4);cursor:pointer;-webkit-tap-highlight-color:transparent}
.ld b{margin-left:4px;font-weight:600;color:rgb(var(--amber))}
.ld:hover{background:rgba(40,32,18,.8)}
.ld.on{color:#1a1206;background:rgb(var(--amber));box-shadow:none}.ld.on b{color:#4a3208}
.ld:focus-visible{outline:2px solid rgb(var(--amber));outline-offset:1px}
.ld[hidden]{display:none}
''', '树·样式')
    s = sub(s, '.pin{all:unset;box-sizing:border-box;position:absolute;transform:translate(-50%,-50%);cursor:pointer;display:flex;align-items:center;gap:5px;z-index:1}',
            '.pin{all:unset;box-sizing:border-box;position:absolute;width:0;height:0;cursor:pointer;z-index:1;transform:scale(calc(1/var(--mz,1)));transform-origin:0 0}', '树·钉')
    s = sub(s, '.pin i{flex:none;width:12px;height:12px;border-radius:50%;', '.pin i{position:absolute;left:0;top:0;transform:translate(-50%,-50%);width:12px;height:12px;border-radius:50%;', '树·圆点')
    s = sub(s, 'background:rgba(10,11,18,.72);color:#f3e6c6;opacity:0;transform:translateX(-4px);transition:opacity .2s,transform .2s;pointer-events:none}',
            'background:rgba(10,11,18,.72);color:#f3e6c6;opacity:0;position:absolute;left:11px;top:0;transform:translate(-4px,-50%);transition:opacity .2s,transform .2s;pointer-events:none}', '树·名字')
    s = sub(s, '.pin:hover span,.pin:focus-visible span,.pin.on span,.pin.got span{opacity:1;transform:none}',
            '.pin:hover span,.pin:focus-visible span,.pin.on span,.pin.got span{opacity:1;transform:translate(0,-50%)}', '树·名字亮')
    s = sub(s, '@keyframes pinBeat{50%{transform:scale(1.18)}}', '@keyframes pinBeat{50%{transform:translate(-50%,-50%) scale(1.18)}}', '树·跳')
    s = sub(s, '@media (max-width:980px){.pin span{font-size:10px;padding:0 5px}', '@media (max-width:980px){.pin span{font-size:10px;padding:0 5px;left:8px}.mzb{flex-direction:row;right:6px;top:6px;gap:5px}.mzb button{width:36px;height:32px}.lands{max-height:96px}', '树·窄屏')
    # 地图那一块
    s = sub(s, '''  return `<div class="soil"><img src="img/map_now.webp" alt="奥尔德兰全图" loading="lazy"><div class="pins">${pins}</div></div>
<div class="soilh">''', '''  const byN = lands.slice().sort((a, b) => b.items.length - a.items.length || a.x - b.x);
  return `<div class="soil"><div class="mz"><img src="img/map_now.webp" alt="奥尔德兰全图" loading="lazy"><div class="pins">${pins}</div></div>''' + MZB.format(c='mzb') + '''</div>
<p class="soiln">''' + HINT + '''</p>
<div class="soilf"><input type="search" id="soilq" placeholder="按名字找一处" aria-label="按名字找一处" autocomplete="off" value="${esc(SZ.q)}"><div class="lands">${byN.map((x) => `<button type="button" class="ld${x.land === landSel ? ' on' : ''}" data-land="${esc(x.land)}" data-x="${x.x}" data-y="${x.y}">${esc(nm(x.land))}${x.items.length > 1 ? `<b>${x.items.length}</b>` : ''}</button>`).join('')}</div></div>
<div class="soilh">''', '树·地图')
    s = sub(s, '''  if ((b = q('land'))) { landSel = b.dataset.land; render();''',
            '''  if ((b = q('land'))) { landSel = b.dataset.land; SZ.go = b.closest('.soilf') ? [+b.dataset.x, +b.dataset.y] : null; render();''', '树·点名字')
    s = sub(s, '''  fillWrite();
}
/* 额外那一件（命路）''', '''  fillWrite();
  soilMount();
}
/* 额外那一件（命路）''', '树·挂')
    helper = ZOOM_JS + r'''const SZ = { s: 1, x: 0, y: 0, go: null, q: '' };
function soilMount() {
  const box = document.querySelector('#lay .soil'); if (!box) return;
  const z = mapZoom(box, box.querySelector('.mz'), SZ, (pin) => pin.click());
  if (SZ.go) { const g = SZ.go; SZ.go = null; if (isM() || SZ.s > 1.05) z.focus(g[0], g[1], isM() ? 2.6 : SZ.s); }          // 点底下的名字：地图转到那一处
  const qi = document.getElementById('soilq'), filt = () => { for (const c of document.querySelectorAll('#lay .lands .ld')) c.hidden = !!SZ.q && !c.dataset.land.includes(SZ.q); };
  if (qi) qi.addEventListener('input', () => { SZ.q = qi.value.trim(); filt(); });
  filt();
}
'''
    s = sub(s, '/* 种在哪里：一张奥尔德兰全图，一处一枚钉', helper + '/* 种在哪里：一张奥尔德兰全图，一处一枚钉', '树·脚本')
    io.open(TREE, 'w', encoding='utf-8', newline='\n').write(s)


if __name__ == '__main__':
    shell()
    tree()
    print('改好了：shell.js、shell.css、tree_src.html；接着跑 mk_tree.py 重出树那一页')
