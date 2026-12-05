#!/usr/bin/env python3
# 12-05 手机端流畅（方向稿第二版第七节·子）：只播一回、停在最后一帧（fill forwards / both）的动画，播完以后浏览器一直当它“还在动”，
# 留着合成层（一条带检定、骰子、招式的回复一屏一百八十多层），跟它叠着的段落、头像也被迫升层。手机显卡叠不动，滑动掉帧。
# 这一支把这类动画改成：最后一帧的样子写回元素本身（接在用它的那条规则末尾），动画只管“从哪里来”，fill 换成 backwards（原来 both）或 none（原来 forwards），
# 播完浏览器就把层收回去。看上去跟原来一样，核对拿 tools/dryrun/mobile/csscmp.mjs（两边都让动画播完再逐元素比）。
#   python -I -X utf8 底稿/状态栏/大框/settle_anim.py <样式.css> [--report]     只报，不写
#   make_css_frame.py 出 frame.css 之前调 settle(css)。
import re
import sys

FILL = {'forwards', 'backwards', 'both', 'none'}
DIR = {'normal', 'reverse', 'alternate', 'alternate-reverse'}
PLAY = {'running', 'paused'}
TIMING = {'linear', 'ease', 'ease-in', 'ease-out', 'ease-in-out', 'step-start', 'step-end'}
# 不改的：手改过、或者末一帧写回元素会跟别的规则打架的（核对时查出来的，写明缘故）
SKIP = {}


def blocks(css, i=0, end=None):
    """切成一串 (前缀, 块体或 None, 起, 止)。块体是 {} 里头的原文；没有块的（@import、声明）块体是 None。认引号、注释、括号。"""
    out = []
    n = len(css) if end is None else end
    start = i
    depth = 0
    paren = 0
    quote = None
    body0 = None
    while i < n:
        c = css[i]
        if quote:
            if c == '\\':
                i += 2
                continue
            if c == quote:
                quote = None
        elif css.startswith('/*', i):          # 注释先认，注释里的撇号不当引号
            j = css.find('*/', i + 2)
            i = n if j < 0 else j + 2
            continue
        elif c in '"\'':
            quote = c
        elif c == '(':
            paren += 1
        elif c == ')':
            paren -= 1
        elif c == '{' and not paren:
            if depth == 0:
                body0 = i + 1
            depth += 1
        elif c == '}' and not paren:
            depth -= 1
            if depth == 0:
                out.append((css[start:body0 - 1], body0, i))
                start = i + 1
        elif c == ';' and depth == 0 and not paren:
            out.append((css[start:i + 1], None, i))
            start = i + 1
        i += 1
    if css[start:n].strip():
        out.append((css[start:n], None, n))
    return out


def decls(body):
    """块体切成 [(名, 值)]，认括号和引号（url(data:…;base64) 里有分号）。"""
    out = []
    cur = ''
    paren = 0
    quote = None
    for c in body:
        if quote:
            cur += c
            if c == quote:
                quote = None
            continue
        if c in '"\'':
            quote = c
        elif c == '(':
            paren += 1
        elif c == ')':
            paren -= 1
        elif c == ';' and not paren:
            if cur.strip():
                out.append(cur)
            cur = ''
            continue
        cur += c
    if cur.strip():
        out.append(cur)
    res = []
    for d in out:
        k, _, v = d.partition(':')
        if _:
            res.append((k.strip(), v.strip()))
    return res


def split_top(s, sep):
    out, cur, paren = [], '', 0
    for c in s:
        if c == '(':
            paren += 1
        elif c == ')':
            paren -= 1
        if c == sep and not paren:
            out.append(cur)
            cur = ''
        else:
            cur += c
    out.append(cur)
    return out


def tokens(s):
    return [t for t in split_top(s.strip(), ' ') if t]


def keyframes(css):
    """{名字: {偏移(0..100): [(属性, 值)]}}；同名的后一份盖前一份（照浏览器）。只认最外层和 @media 里头的，@media 里头的另记下来报。"""
    kf, nested = {}, set()

    def walk(css, a, b, inmedia):
        for pre, b0, e in blocks(css, a, b):
            p = re.sub(r'/\*.*?\*/', '', pre, flags=re.S).strip()          # 前头的注释去掉再认
            if b0 is None:
                continue
            m = re.match(r'@(?:-webkit-)?keyframes\s+([\w-]+)', p)
            if m:
                frames = {}
                for kp, kb0, ke in blocks(css, b0, e):
                    if kb0 is None:
                        continue
                    for off in kp.split(','):
                        off = off.strip()
                        v = 0.0 if off == 'from' else 100.0 if off == 'to' else float(off.rstrip('%')) if off.endswith('%') else None
                        if v is None:
                            continue
                        frames.setdefault(v, []).extend(decls(css[kb0:ke]))
                kf[m.group(1)] = frames
                if inmedia:
                    nested.add(m.group(1))
            elif p.startswith('@media') or p.startswith('@supports'):
                walk(css, b0, e, True)
    walk(css, 0, len(css), False)
    return kf, nested


def final_of(frames):
    """末一帧（100%）的声明，同一属性后写的算；没有 100% 的那一份返回 None（浏览器拿元素原来的值当终点，不用写回）。"""
    if 100.0 not in frames:
        return None
    d = {}
    for k, v in frames[100.0]:
        d[k] = v
    return d


def norm_final(prop, val):
    """末一帧写回元素时，转了整圈的 3D 角度（骰子翻两圈落定）换成 none：样子一样，元素不会因为留着 3D 变换一直占一层。"""
    if prop == 'translate' and re.fullmatch(r'\s*0(px)?(\s+0(px)?)*\s*', val):
        return 'none'
    if prop == 'scale' and re.fullmatch(r'\s*1(\s+1)*\s*', val):
        return 'none'
    if prop != 'transform' or 'perspective' in val:          # 带透视的（骰子是 3D 拼的，里头几个面靠它）原样留，换成 none 骰面会翻错
        return val
    fs = re.findall(r'([a-zA-Z0-9]+)\(([^()]*)\)', val)
    if not fs or re.sub(r'[a-zA-Z0-9]+\([^()]*\)', '', val).strip():
        return val
    for f, a in fs:
        if f == 'perspective':
            continue
        if f in ('rotate', 'rotateX', 'rotateY', 'rotateZ'):
            m = re.fullmatch(r'\s*(-?\d*\.?\d+)(deg|turn)\s*', a)
            if m and (float(m.group(1)) % (360 if m.group(2) == 'deg' else 1)) == 0:
                continue
        return val
    return 'none'


def parse_item(item, names):
    """一段 animation 简写拆成 dict：name、fill、iter、delay（第二个时间值）、toks。"""
    toks = tokens(item)
    r = {'toks': toks, 'name': None, 'fill': None, 'iter': '1', 'times': [], 'var': 'var(' in item}
    for i, t in enumerate(toks):
        if t in FILL and r['fill'] is None and t != 'none':
            r['fill'] = (i, t)
        elif t == 'infinite' or re.fullmatch(r'\d*\.?\d+', t):
            r['iter'] = t
        elif re.fullmatch(r'-?\d*\.?\d+m?s', t):
            r['times'].append(t)
        elif t in names and r['name'] is None:
            r['name'] = (i, t)
    return r


def split_sel(sel):
    return [x.strip() for x in split_top(sel, ',') if x.strip()]


def last_compound(sel):
    """一条选择器最后那一截（.wz-x .x1 → .x1，.rt-bd::after → .rt-bd::after）。"""
    parts = split_top(re.sub(r'\s*([>+~])\s*', ' ', sel.strip()), ' ')
    return [x for x in parts if x][-1]


def settle(css, report=None):
    """改写，返回新的样式。report 给一个 list 就往里写每一处做了什么。
    原规则里只改 fill（both → backwards，forwards → 不写）；末一帧另写成规则接在样式末尾，包在 (prefers-reduced-motion:no-preference) 里
    （开了“减少动态效果”的人原来看到的是不播动画的样子，照旧）。末尾那几条跟原规则同一个选择器、排在最后，同权重时压得住，
    跟原来动画停在末一帧时压过所有普通声明最接近。拿变量挂的动画（--x1-a，消费的那条写 animation: var(--x1-a)），
    末一帧写到“设变量的选择器 + 空格 + 消费那条的最后一截”上。"""
    kf, nested = keyframes(css)
    names = set(kf)
    edits = []          # (起, 止, 新块体)
    inject = []         # (外层 @media 条件 list, 选择器, {属性: 值})
    var_users = {}      # 变量名 → 消费那条选择器的最后一截
    for m in re.finditer(r'([^{};]+)\{[^{}]*animation\s*:\s*var\((--[\w-]+)', re.sub(r'/\*.*?\*/', '', css, flags=re.S)):
        for sel in split_sel(m.group(1)):
            var_users.setdefault(m.group(2), set()).add(last_compound(sel))

    def fix_items(vv):
        """一串 animation 值，改 fill，返回 (新值, [末一帧 dict…], [(名, fill)…])。"""
        items = split_top(vv, ',')
        out, fins, done = [], [], []
        for it in items:
            r = parse_item(it, names)
            if not r['fill'] or r['fill'][1] not in ('forwards', 'both') or r['iter'] == 'infinite' or not r['name'] or r['name'][1] in nested or r['name'][1] in SKIP:
                out.append(it.strip())
                continue
            i, f = r['fill']
            toks = list(r['toks'])
            if f == 'both':
                toks[i] = 'backwards'
            else:
                toks.pop(i)
            out.append(' '.join(toks))
            fin = final_of(kf[r['name'][1]])
            if fin:
                fins.append({k: norm_final(k, v) for k, v in fin.items()})
            done.append((r['name'][1], f))
        return ', '.join(out), fins, done

    def walk(a, b, media):
        for pre, b0, e in blocks(css, a, b):
            if b0 is None:
                continue
            p = re.sub(r'/\*.*?\*/', '', pre, flags=re.S).strip()          # 前头的注释去掉再认
            if p.startswith('@media'):
                walk(b0, e, media + [p[6:].strip()])
                continue
            if p.startswith('@supports'):
                walk(b0, e, media)
                continue
            if p.startswith('@'):
                continue
            body0 = css[b0:e]
            changed = [False]
            sels = split_sel(p)

            def fix_decl(m):
                k, v = m.group(1), m.group(2)
                imp = '!important' in v
                vv, fins, done = fix_items(v.replace('!important', '').strip())
                if not done:
                    return m.group(0)
                changed[0] = True
                fin = {}
                for d in fins:
                    fin.update(d)
                if k.startswith('--'):
                    users = sorted(var_users.get(k, ()))
                    tgt = [s + ' ' + u for s in sels for u in users]
                    if not users and report is not None:
                        report.append(('变量没人用', p[:70], k))
                else:
                    tgt = sels
                if fin and tgt:
                    inject.append((media, ','.join(tgt), fin))
                if report is not None:
                    report.append(('变量' if k.startswith('--') else '改', p[:70] + ('  ' + k if k.startswith('--') else ''),
                                   '、'.join('%s %s' % x for x in done) + '｜末一帧 ' + ('、'.join('%s:%s' % kv for kv in fin.items()) or '无')))
                return k + ':' + vv + (' !important' if imp else '')

            # 只改 animation 简写和装动画的变量（值里认得出动画名的）；单写 animation-fill-mode 的报出来
            body = re.sub(r'(?<![\w-])(animation|-webkit-animation|--[\w-]+)\s*:\s*([^;{}]*)', fix_decl, body0)
            if report is not None and re.search(r'animation-fill-mode\s*:\s*(forwards|both)', body0):
                report.append(('单写 fill', p[:90], ''))
            if changed[0]:
                edits.append((b0, e, body))
    walk(0, len(css), [])
    out = []
    last = 0
    for a, b, nb in sorted(edits):
        out.append(css[last:a])
        out.append(nb)
        last = b
    out.append(css[last:])
    if inject:
        out.append('\n/* ==== settle_anim.py（12-05）：一次性动画播完以后的样子写回元素，动画不再停在末一帧占着合成层 ==== */\n')
        for media, sel, fin in inject:
            body = ';'.join('%s:%s' % kv for kv in fin.items())
            for m in reversed(media):
                pass
            cond = ' and '.join(['(prefers-reduced-motion:no-preference)'] + ['(%s)' % m.strip('()') if ',' not in m and not m.lower().startswith(('not', 'only', 'screen', 'print', 'all')) else None for m in media]) if all(',' not in m and not m.lower().startswith(('not', 'only', 'screen', 'print', 'all')) for m in media) else None
            if cond:
                out.append('@media %s{%s{%s}}\n' % (cond, sel, body))
            else:          # 外层 @media 复杂（带逗号、not），套两层
                inner = '%s{%s}' % (sel, body)
                for m in reversed(media):
                    inner = '@media %s{%s}' % (m, inner)
                out.append('@media (prefers-reduced-motion:no-preference){%s}\n' % inner)
    return ''.join(out)


if __name__ == '__main__':
    src = open(sys.argv[1], encoding='utf-8').read()
    rep = []
    new = settle(src, rep)
    kinds = {}
    for k, sel, what in rep:
        kinds[k] = kinds.get(k, 0) + 1
        print(k, '｜', sel, '｜', what)
    print('合计', kinds, '｜样式', len(src), '→', len(new), '字')
    if '--write' in sys.argv:
        open(sys.argv[sys.argv.index('--write') + 1], 'w', encoding='utf-8').write(new)
