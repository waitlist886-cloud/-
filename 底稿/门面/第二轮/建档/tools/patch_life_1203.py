#!/usr/bin/env python3
# 12-03 前半生的收获改明数、实时六维、本事换成卡里的 Skill 名（用户：收益要直观、看得见六维，本事别当谜语人）。
# 这一支只改 小样_外壳/shell.js，一处一处照原句换，哪一处对不上就停。跑过一回再跑会停在头一处（已经换过了），留档用。
#   python -I -X utf8 底稿/门面/第二轮/建档/tools/patch_life_1203.py
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.normpath(os.path.join(HERE, '..', '..', '..', '小样_外壳', 'shell.js'))
raw = io.open(P, encoding='utf-8', newline='').read()
CR = chr(13) + chr(10) in raw
s = raw.replace(chr(13), '')


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:70], s.count(a))
    s = s.replace(a, b)


# 1 侧栏里留一格放实时六维
rep('<div class="bx-hint">点哪一栏，就回那一步改。</div>', '<div class="bx-lp" hidden></div><div class="bx-hint">点哪一栏，就回那一步改。</div>')

# 2 身份牌一更新，实时六维跟着更新
rep("    idSideSync();\n    const set = (sel, t, empty) =>", "    idSideSync(); lpSync();\n    const set = (sel, t, empty) =>")

# 3 牌上的收益：一句话换成一排小签（属性加几点、会哪门本事、誓心往哪边偏、命星的字）
rep("${o.gain ? `<span class=\"gn\">${esc(o.gain)}</span>` : ''}${x.length ?", "${lifeChips(k, o)}${x.length ?")

rep("  const LIFE_X = [['item', '带着'], ['contact', '认得'], ['hook', '背着']];",
    """  const LIFE_X = [['item', '带着'], ['contact', '认得'], ['hook', '背着']];
  /* 12-03 牌上的收益写成明数。属性一份折成 lifeUnitNow() 点（照眼下的种族和起步那一档算），本事写卡里的正式名字，
     誓心写往哪边偏，命星写这张牌带的字（抽命星时名字里带这些字的更容易出）。起步那一档的牌照旧留那一句话，另添上限和点数 */
  const AL_CN = { law: '守序', chaos: '混乱', good: '善良', evil: '邪恶' };
  function lifeChips(k, o) {
    const c = [];
    if (o.tier) { const r = withTier(o.tier, () => lifeCalc({})); c.push(`<span class="c-tr">单项上限 ${tierOf(o.tier)[2]}</span>`, `<span class="c-tr">六维共 ${r.B} 点</span>`); }
    else { const u = lifeUnitNow(); for (const [s] of STAT) if (o.st && o.st[s] > 0) c.push(`<span class="c-st"><i>${s}</i>${STAT_CN[s]} +${o.st[s] * u}</span>`); }
    for (const n of lifeSkills([o])) c.push(`<span class="c-sk"><i>会</i>${esc(n)}</span>`);
    for (const a in (o.al || {})) if (AL_CN[a] && o.al[a] > 0) c.push(`<span class="c-al">偏${AL_CN[a]}</span>`);
    if (o.tilt && o.tilt.length) c.push(`<span class="c-tl" title="${esc(LP_TX.tilt)}"><i>命星</i>${o.tilt.map(esc).join('·')}</span>`);
    const head = o.tier && o.gain ? `<span class="gt">${esc(o.gain)}</span>` : '';
    if (!c.length) return o.gain ? `<span class="gn">${esc(o.gain)}</span>` : '';
    return `<span class="gn chips">${head}${c.join('')}</span>`;
  }""")

# 4 折算：权重改成明数
old_lean = s[s.index("  function lean(w) {"):s.index("  /* ---------- 铸印：这一纪的印自己压下去")]
new_lean = """  /* 12-03 前半生的收获改成明数（原来是权重，牌上只写得出“多一点”）。
     六维的点数（单项上限总和的一半）先扣出四章的份（LIFE_SHARES 份，一份 lifeUnit 点，启源的人类是 3 点），剩下的照上限摊成底子；
     一张牌 st 里写几份，那一维就加几份的点，加到上限为止。没挑满的份记成“未定”，离开前半生时照上限摊回去（lean），六维那一步照样能改。 */
  const LIFE_SHARES = 8;
  const LP_TX = { title: '六维', unit: (t, u) => `照${t}算，一份 ${u} 点`, free: '未定', freeNote: '留白的份，到六维那一步平摊，还能自己改', sk: '本事', al: '誓心', tilt: '抽命星时，名字里带这些字的更容易出', tl: '命星', none: '还没有', strip: '看六维' };
  function withTier(t, fn) { const old = F.tier; if (t) F.tier = t; try { return fn(); } finally { F.tier = old; } }
  function lifeCalc(w) {
    const c = caps(), T = capSum(c), B = Math.max(6, Math.floor(T * 0.5)), u = Math.max(1, Math.round(B / 30)), R = Math.min(LIFE_SHARES * u, Math.max(0, B - 6)), B0 = B - R;
    const base = {}, gain = {}, st = {}; let used = 0; const rem = [];
    for (const [k] of STAT) { const raw = B0 * c[k] / T, v = Math.max(1, Math.min(c[k], Math.floor(raw))); base[k] = v; used += v; rem.push([raw - v, k]); }
    rem.sort((a, b) => b[0] - a[0]);
    for (let g = 0; used < B0 && g < 5000; g++) { let mv = false; for (const [, k] of rem) { if (used >= B0) break; if (base[k] < c[k]) { base[k]++; used++; mv = true; } } if (!mv) break; }
    let left = B - used;
    for (const [k] of STAT) { const g = Math.max(0, Math.min(Math.round((+(w || {})[k] || 0) * u), c[k] - base[k], left)); gain[k] = g; st[k] = base[k] + g; left -= g; }
    return { c, B, u, base, gain, s: st, free: left };
  }
  function lean(w) {
    const r = lifeCalc(w), c = r.c, st = Object.assign({}, r.s), T = capSum(c), left = r.free;
    const add = {}; let given = 0; const rem = [];
    for (const [k] of STAT) { const raw = left * c[k] / T, v = Math.max(0, Math.min(c[k] - st[k], Math.floor(raw))); add[k] = v; given += v; rem.push([raw - v, k]); }
    rem.sort((a, b) => b[0] - a[0]);
    for (let g = 0; given < left && g < 5000; g++) { let mv = false; for (const [, k] of rem) { if (given >= left) break; if (st[k] + add[k] < c[k]) { add[k]++; given++; mv = true; } } if (!mv) break; }
    for (const [k] of STAT) st[k] += add[k];
    return st;
  }
  // 这一章眼下挑的是哪张（over 是临时换一章的选法，悬停预览用：{章: 第几张}）
  function lifeOptX(ch, over) {
    if (over && ch in over) { const G = lifeGroup(), o = over[ch] == null || !G || !G[ch] ? null : G[ch][over[ch]] || null; return optOn(o) ? o : null; }
    if (!F._life) return null;
    return isOwn(ch) && ownFilled(ch) ? ownParse(ch) : lifeOpt(ch);
  }
  const lifeOptsX = (over) => ['birth', 'home', 'child', 'youth', 'depart'].map((ch) => lifeOptX(ch, over)).filter(Boolean);
  function lifeW(opts) { const w = {}; for (const [k] of STAT) w[k] = 0; for (const o of opts) for (const k in (o.st || {})) if (k in w) w[k] += +o.st[k] || 0; return w; }
  const lifeTierX = (over) => { const dp = lifeOptX('depart', over); return dp && dp.tier && TIERS.some((t) => t[0] === dp.tier) ? dp.tier : ''; };
  const lifeUnitNow = () => withTier(lifeTierX(null), () => lifeCalc({}).u);
  function lpCalc(over) {
    const opts = lifeOptsX(over), tier = lifeTierX(over);
    const r = withTier(tier, () => Object.assign(lifeCalc(lifeW(opts)), { tier: tierKey() }));
    r.sk = lifeSkills(opts);
    const al = { law: 0, chaos: 0, good: 0, evil: 0 }; for (const o of opts) for (const k in (o.al || {})) if (k in al) al[k] += +o.al[k] || 0;
    const lc = al.law - al.chaos, ge = al.good - al.evil, a1 = lc >= 1 ? '守序' : lc <= -1 ? '混乱' : '中立', a2 = ge >= 1 ? '善良' : ge <= -1 ? '邪恶' : '中立';
    r.oath = opts.some((o) => o.al) ? (a1 === '中立' && a2 === '中立' ? '绝对中立' : a1 + a2) : '';
    r.tilt = []; for (const o of opts) for (const t of (o.own ? [] : o.tilt) || []) if (t && !r.tilt.includes(t)) r.tilt.push(t);
    return r;
  }
  /* 实时六维：电脑上在右边身份牌底下（.bx-lp），手机上是这一章顶上一条（.bx-lps，点一下开身份牌那一层）。
     over 是鼠标停在哪张牌上（{章: 第几张}），那几维旁边写出挑了它会加减几点 */
  function lpSync(over) {
    const x = root(), el = $b('.bx-lp'); if (!x || !BS) return;
    const on = BS.mode === 'life' && lifeActive() && !!F._life;
    x.classList.toggle('lifing', on);
    if (el) el.hidden = !on;
    if (!on) return;
    const now = lpCalc(null), pv = over ? lpCalc(over) : null, v = pv || now;
    const rows = STAT.map(([k]) => {
      const c = v.c[k], d = pv ? pv.s[k] - now.s[k] : 0, cd = pv ? pv.c[k] - now.c[k] : 0;
      return `<div class="rw${v.gain[k] ? ' g' : ''}${d ? (d > 0 ? ' up' : ' dn') : ''}"><i>${k}</i><em>${STAT_CN[k]}</em><span class="bar"><s class="b" style="width:${(100 * v.base[k] / c).toFixed(1)}%"></s><s class="a" style="width:${(100 * v.gain[k] / c).toFixed(1)}%"></s></span><b>${v.s[k]}</b><small>/${c}</small>${d ? `<u>${d > 0 ? '+' : '−'}${Math.abs(d)}</u>` : cd ? `<u>上限${cd > 0 ? '+' : '−'}${Math.abs(cd)}</u>` : ''}</div>`;
    }).join('');
    const fd = pv ? pv.free - now.free : 0;
    const html = `<div class="hd"><b>${LP_TX.title}</b><small>${esc(LP_TX.unit(v.tier, v.u))}</small></div>${rows}
<div class="fr${v.free ? '' : ' z'}"><em>${LP_TX.free}</em><b>${v.free}</b> 点${fd ? `<u>${fd > 0 ? '+' : '−'}${Math.abs(fd)}</u>` : ''}<small>${LP_TX.freeNote}</small></div>
<div class="ex"><em>${LP_TX.sk}</em>${v.sk.length ? v.sk.map((n) => `<span${pv && !now.sk.includes(n) ? ' class="nw"' : ''}>${esc(n)}</span>`).join('') : `<span class="e">${LP_TX.none}</span>`}</div>
<div class="ex"><em>${LP_TX.al}</em>${v.oath ? `<span${pv && pv.oath !== now.oath ? ' class="nw"' : ''}>${esc(v.oath)}</span>` : `<span class="e">${LP_TX.none}</span>`}${v.tilt.length ? `<em title="${esc(LP_TX.tilt)}">${LP_TX.tl}</em><span title="${esc(LP_TX.tilt)}">${v.tilt.map(esc).join('·')}</span>` : ''}</div>`;
    if (el) { el.innerHTML = html; el.classList.toggle('pv', !!pv); }
    const sp = $b('.bx-lps'); if (sp) sp.innerHTML = lpStrip(now);
  }
  const lpStrip = (r) => STAT.map(([k]) => `<span${r.gain[k] ? ' class="g"' : ''}><i>${k}</i>${r.s[k]}</span>`).join('') + `<span class="f${r.free ? '' : ' z'}"><i>${LP_TX.free}</i>${r.free}</span>`;
"""
rep(old_lean, new_lean)

# 5 六维往哪边偏：照新算法，沿用 F._lean
rep("    const w = {}; for (const [k] of STAT) w[k] = 0;\n    for (const o of opts) for (const k in (o.st || {})) if (k in w) w[k] += +o.st[k] || 0;\n    F.stats = lean(w);",
    "    const w = lifeW(opts);\n    F.stats = lean(w);")
rep("6: '六维照几章的收获往两头偏'", "6: '六维照几章的收获加好了，没定的点数摊平了，还能改'")

# 6 手机上这一章顶上的那一条
rep("${intro ? `<p data-a=\"hdp\">${esc(intro)}</p>` : ''}</header>${hasArt(img) ?",
    "${intro ? `<p data-a=\"hdp\">${esc(intro)}</p>` : ''}</header><button type=\"button\" class=\"bx-lps\" data-a=\"idopen\" aria-label=\"${LP_TX.strip}\"></button>${hasArt(img) ?")

# 7 本事：前半生里学会的照牌上写的全记（带分组的名册至多六样，老名册照旧两样），先找一字不差的
rep("""    for (const o of opts) for (const h of o.sk || []) { const hit = o.own && ok.includes(h) ? (out.includes(h) ? '' : h) : ok.find((s) => s.indexOf(h) >= 0 && !out.includes(s)); if (hit && out.length < 2) out.push(hit); }          // 自述认出来的是整名，照整名""",
    """    for (const o of opts) for (const h of o.sk || []) { const hit = ok.includes(h) ? (out.includes(h) ? '' : h) : o.own ? '' : ok.find((s) => s.indexOf(h) >= 0 && !out.includes(s)); if (hit && out.length < skLim()) out.push(hit); }          // 先找一字不差的；自述认出来的只照整名""")
rep("  function lifeSkills(opts) {", "  const skLim = () => ((curP().skills || []).some((s) => s && s.g) ? 6 : 2);          // 12-03 带分组的名册（卡里的正式 Skill 名）起步至多六样\n  function lifeSkills(opts) {")
rep("else { if (s.length >= 2) return; s.push(v); }", "else { if (s.length >= skLim()) { flashErr(`本事至多挑${skLim() === 6 ? '六' : '两'}样，先撤掉一样再点。`); return; } s.push(v); }")

# 8 第九步：名册带分组的分组排
rep("""<h3 class="bx-gh">这一段的本事<small>挑一两样想往哪边长，也可以自己写</small></h3><div class="bx-sks">${sks.map((k) => `<button type="button" class="bx-sk${k.d ? ' d' : ''}" data-a="skill" data-v="${esc(k.s)}" aria-pressed="${(F.skills || []).includes(k.s)}"><b>${esc(k.s)}</b>${k.d ? `<small>${esc(clean(k.d))}</small>` : ''}</button>`).join('')}</div>""",
    """<h3 class="bx-gh">这一段的本事<small>${skG.length ? (lifeActive() && F._life && F._life.left ? '前半生里学会的已经点上，还能再添，一共至多六样' : '挑几样起步就会的，至多六样') : '挑一两样想往哪边长，也可以自己写'}</small></h3>${skG.length ? skG.map((g) => `<div class="bx-skg"><h4>${esc(g)}</h4><div class="bx-sks">${sks.filter((k) => (k.g || '') === g).map(skBtn).join('')}</div></div>`).join('') : `<div class="bx-sks">${sks.map(skBtn).join('')}</div>`}""")
rep("    const sks = (P.skills || []).map((s) => (typeof s === 'string' ? { s } : s)).filter((s) => visible(s, y));",
    "    const sks = (P.skills || []).map((s) => (typeof s === 'string' ? { s } : s)).filter((s) => visible(s, y)), skG = sks.some((k) => k.g) ? [...new Set(sks.map((k) => k.g || ''))] : [];\n    const skBtn = (k) => `<button type=\"button\" class=\"bx-sk${k.d ? ' d' : ''}\" data-a=\"skill\" data-v=\"${esc(k.s)}\" aria-pressed=\"${(F.skills || []).includes(k.s)}\"><b>${esc(k.s)}</b>${k.d ? `<small>${esc(clean(k.d))}</small>` : ''}</button>`;")

# 9 鼠标停在牌上，右边预览加减
rep("  for (const ev of ['pointerdown', 'keydown']) buildEl.addEventListener(ev, poke);",
    """  for (const ev of ['pointerdown', 'keydown']) buildEl.addEventListener(ev, poke);
  // 12-03 前半生：鼠标停在一张牌上，右边六维写出挑了它会加减几点；挪开恢复
  { let hv = '';
    const pick = (t) => { const b = t && t.closest ? t.closest('.bx-lopt[data-a="lpick"]') : null; return b ? b.dataset.v : ''; };
    const set = (v) => { if (v === hv || !BS || BS.mode !== 'life') { if (!v) hv = ''; return; } hv = v; if (!v) { lpSync(); return; } const [k, i] = v.split('|'); lpSync(F._life && F._life.picks[k] === +i ? null : { [k]: +i }); };
    buildEl.addEventListener('mouseover', (e) => { if (matchMedia('(hover:hover)').matches) set(pick(e.target)); });
    buildEl.addEventListener('mouseleave', () => set(''));
    buildEl.addEventListener('focusin', (e) => { const v = pick(e.target); if (v) set(v); }); }""")

# 10 调试接口
rep("window.__bd = { go: (n) => BS && go(n),", "window.__bd = { lp: (o) => (BS ? lpCalc(o || null) : null), go: (n) => BS && go(n),")

io.open(P, 'w', encoding='utf-8', newline='').write(s.replace(chr(10), chr(13) + chr(10)) if CR else s)
print('ok', len(s))
