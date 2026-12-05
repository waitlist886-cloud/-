#!/usr/bin/env python3
# 12-05 电脑端打字卡顿（群里：“电脑有时候打字会卡顿”）：
#   量下来（tools/dryrun/mobile/perf.mjs 的 type 一项、bisect_has.py）是挂在整页最外层的 :has() 后头还接着往下选元素的那几种规则：
#   :root:has(#conversation)… X、*:has(.sz-zoom[open]) X。外层底下随便哪里一动（输入框旁边的字数、换个类名），浏览器都把整页标成要重算，
#   电脑 CPU 慢四倍时每敲一个字五十到一百多毫秒。:has 在选择器最右边那一截（只给外层自己设变量、画伪元素）的不碍事。
#   输入栏那几条改成“#conversation 后头的兄弟”以后，带门槛 #conversation:has(.sz-hud) ~ 的、:not(#conversation textarea) 这种带后代关系的否定照样触发，
#   所以门槛改成看继承下来的变量：@container style(--fm-on: 1)，--fm-on 由每条大框回复里那一段 <style>（era_vars.sheet）设在外壳上，
#   跟各纪的 --fm-* 颜色同时有同时没有。手机上输入栏闲着的那几条同理，闲着由外壳那一条（选择器最右边那一截是外壳自己）设 --fm-idle:1。
#   不认 @container style() 的浏览器（火狐）输入栏退回平台原样，只少配色。
# 这里在出样式的最后一步改写（源码里的模块不动），每一条的优先级补成跟原来一样（:not(#__z) 一个 id、:not(.__z) 一个类、:not(__z) 一个标签的分量）：
#   a  :root:has(#conversation):has(.sz-hud) #conversation …  →  :root #conversation:has(.sz-hud) …
#   b  :root:has(#conversation):has(.sz-hud) <输入栏>        →  @container style(--fm-on: 1){ :root #conversation ~ * <输入栏> }（div、form 开头的另加 ~ <输入栏>）
#   i  <外壳闲着那一串> X                                    →  @container style(--fm-idle: 1){ :root X }（输入栏照 b 的写法）
#   c  :root:has(#conversation):has(.sz-hud) X               →  :root #conversation:has(.sz-hud) X
#   d  :root:has(#conversation):not(:has(.sz-hud)) X         →  :root #conversation:not(:has(.sz-hud)) X
#   e  :root:has(#conversation) > X                          →  :root > X
#   f  :root:has(#conversation) X                            →  :root X          （整份样式只在这张卡的对话里才载进来，这一道门是多余的）
#   g  :root:has(.sz-hud) X                                  →  :root :where(#conversation):has(.sz-hud) X
#   h  *:has(.sz-zoom[open]) X                               →  :where(#conversation):has(.sz-zoom[open]) X
# 输入栏在 #conversation 后头的兄弟里（make_css_frame.py 104 行那条注释，12-04 对着真页面核过）。
# 量法：tools/dryrun/mobile/perf.mjs 配置写 type（敲几个字）、mut（t 字数 s 高度 c 类名）；二分 bisect_has.py。
import re

ROOT = ':root'
C = '#conversation'
FN_MAX = ('is', 'not', 'has', 'matches', '-webkit-any', '-moz-any')
LEGACY_PE = ('before', 'after', 'first-line', 'first-letter')


def split_top(sel, sep=','):
    """顶层拆开（括号、方括号、引号里的不拆）"""
    out, depth, q, cur = [], 0, None, []
    for ch in sel:
        if q:
            cur.append(ch)
            if ch == q:
                q = None
            continue
        if ch in ('"', "'"):
            q = ch
        elif ch in '([':
            depth += 1
        elif ch in ')]':
            depth -= 1
        elif ch == sep and depth == 0:
            out.append(''.join(cur))
            cur = []
            continue
        cur.append(ch)
    out.append(''.join(cur))
    return out


def _close(s, i, o, c):
    """s[i] 是开括号 o，回它配对的那个 c 的位置"""
    d, q = 0, None
    for j in range(i, len(s)):
        ch = s[j]
        if q:
            if ch == q:
                q = None
            continue
        if ch in ('"', "'"):
            q = ch
        elif ch == o:
            d += 1
        elif ch == c:
            d -= 1
            if d == 0:
                return j
    return len(s) - 1


def spec(sel):
    """一个复合选择器链（不带顶层逗号）的优先级 (a, b, c)"""
    a = b = c = 0
    s = sel.strip()
    i, n = 0, len(s)
    IDC = re.compile(r'-?[_a-zA-Z\u0080-￿][-_a-zA-Z0-9\u0080-￿]*|\\.')
    while i < n:
        ch = s[i]
        if ch == '#':
            m = IDC.match(s, i + 1)
            a += 1
            i = m.end() if m else i + 1
        elif ch == '.':
            m = IDC.match(s, i + 1)
            b += 1
            i = m.end() if m else i + 1
        elif ch == '[':
            b += 1
            i = _close(s, i, '[', ']') + 1
        elif ch == ':':
            pe = s.startswith('::', i)
            j = i + (2 if pe else 1)
            m = IDC.match(s, j)
            name = m.group(0).lower() if m else ''
            k = m.end() if m else j
            if k < n and s[k] == '(':
                e = _close(s, k, '(', ')')
                arg = s[k + 1:e]
                if pe:
                    c += 1
                elif name in FN_MAX:
                    best = (0, 0, 0)
                    for x in split_top(arg):
                        x = x.strip().lstrip('>~+ ')
                        if x:
                            best = max(best, spec(x))
                    a, b, c = a + best[0], b + best[1], c + best[2]
                elif name == 'where':
                    pass
                elif name in ('nth-child', 'nth-last-child') and ' of ' in arg:
                    best = max(spec(x) for x in split_top(arg.split(' of ', 1)[1]))
                    a, b, c = a + best[0], b + 1 + best[1], c + best[2]
                else:
                    b += 1
                i = e + 1
            else:
                if pe or name in LEGACY_PE:
                    c += 1
                else:
                    b += 1
                i = k
        elif ch == '*':
            i += 1
        elif ch in ' >+~\t\n':
            i += 1
        else:
            m = IDC.match(s, i)
            if m:
                c += 1
                i = m.end()
            else:
                i += 1
    return (a, b, c)


def pad(new, want, after):
    """在 new 里 after 那一截后头补 :not(#__z)/:not(.__z)/:not(__z)，补到优先级等于 want；补不上（new 比原来还高）回 None"""
    have = spec(new)
    d = [w - h for w, h in zip(want, have)]
    if any(x < 0 for x in d):
        return None
    p = ':not(#__z)' * d[0] + ':not(.__z)' * d[1] + ':not(__z)' * d[2]
    k = new.index(after) + len(after)
    return new[:k] + p + new[k:]


def _input(rest):
    """输入栏那一截：往后找兄弟以后，“不在对话框里”的两道否定多余，而且带后代关系的 :not() 自己也会牵动整页（量过），去掉"""
    return rest.replace('textarea:not(%s textarea)' % C, 'textarea').replace(':not(:has(%s))' % C, '')


def one(p, root=ROOT):
    """一个选择器（不带逗号）改写；回 ([改写后的…], 用了哪一条, @container 的条件或 None)"""
    s = p.strip()
    HH = root + ':has(%s):has(.sz-hud)' % C
    HN = root + ':has(%s):not(:has(.sz-hud))' % C
    H = root + ':has(%s)' % C
    HUD = root + ':has(.sz-hud)'
    want = spec(s)
    R = root + ' '

    def fin(parts, k, cq=None, after=root):
        out = []
        for x in parts:
            y = pad(x, want, after)
            if y is None:
                return [p], None, None
            out.append(y)
        return out, k, cq
    if s.startswith(HH + ':has(') and ':placeholder-shown)' in s:          # 外壳闲着那一串
        m = re.match(re.escape(HH) + r'((?::has\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)|:not\(:has\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)\))+)(.*)$', s)
        rest = m.group(2) if m else ''
        if not rest.strip() or rest.startswith(('::', ':')):
            return [p], None, None
        rest = rest.strip()
        if 'textarea' in rest or rest.startswith((':is(div,form)', 'div')):
            r2 = _input(rest)
            parts = [R + C + ' ~ * ' + r2] + ([R + C + ' ~ ' + r2] if r2.startswith((':is(div,form)', 'div')) else [])
            return fin(parts, 'i', '--fm-idle: 1')
        return fin([R + rest], 'i', '--fm-idle: 1')
    if s.startswith(HH + ' ' + C):
        return fin([R + C + ':has(.sz-hud)' + s[len(HH + ' ' + C):]], 'a')
    if s.startswith(HH + ' '):
        rest = s[len(HH) + 1:]
        if 'textarea' in rest:
            r2 = _input(rest)
            parts = [R + C + ' ~ * ' + r2] + ([R + C + ' ~ ' + r2] if r2.startswith((':is(div,form)', 'div')) else [])
            return fin(parts, 'b', '--fm-on: 1')
        return fin([R + C + ':has(.sz-hud) ' + rest], 'c')
    if s.startswith(HN + ' '):
        return fin([R + C + ':not(:has(.sz-hud)) ' + s[len(HN) + 1:]], 'd')
    if s.startswith(H + ' > '):
        return fin([root + ' > ' + s[len(H) + 3:]], 'e')
    if s.startswith(H + ' '):
        return fin([R + s[len(H) + 1:]], 'f')
    if s.startswith(HUD + ' '):
        return fin([R + ':where(' + C + '):has(.sz-hud) ' + s[len(HUD) + 1:]], 'g')
    m = re.search(r'(^|\s)\*:has\(\.sz-zoom\[open\]\)(?=\s)', s)
    if m:
        lead = s[:m.start()] + m.group(1)
        return fin([lead + ':where(' + C + '):has(.sz-zoom[open])' + s[m.end():]], 'h', after=':where(' + C + '):has(.sz-zoom[open])')
    return [p], None, None


def rewrite(css, root=ROOT):
    """整份样式里改写；回 (新样式, {用了哪一条: 几回})。一条规则里各选择器要的 @container 条件不一样的，拆成几条"""
    used = {}
    rx = re.compile(r'([^{}]*)\{([^{}]*)\}')

    def rep(m):
        head = m.group(1)
        cm = re.match(r'^((?:\s*/\*.*?\*/)*\s*)', head, re.S)          # 选择器前头的注释、空白原样留
        pre, sel = cm.group(1), head[cm.end():]
        if ':has(' not in sel or sel.lstrip().startswith('@'):
            return m.group(0)
        groups, changed = {}, False
        for p in split_top(sel):
            new, k, cq = one(p, root)
            if k:
                used[k] = used.get(k, 0) + 1
                changed = True
            groups.setdefault(cq, []).extend(x.strip() for x in new)
        if not changed:
            return m.group(0)
        out = []
        for cq, parts in groups.items():
            r = ','.join(parts) + '{' + m.group(2) + '}'
            out.append('@container style(%s){%s}' % (cq, r) if cq else r)
        return pre + '\n'.join(out)
    return rx.sub(rep, css), used


if __name__ == '__main__':
    import io
    import sys
    if sys.argv[1:2] == ['spec']:
        for x in sys.argv[2:]:
            print(spec(x), x)
        sys.exit(0)
    src, dst = sys.argv[1], sys.argv[2]
    root = sys.argv[3] if len(sys.argv) > 3 else ROOT
    t, u = rewrite(io.open(src, encoding='utf-8').read(), root)
    io.open(dst, 'w', encoding='utf-8').write(t)
    print('改写', u)
