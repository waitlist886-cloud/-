#!/usr/bin/env python3
# 12-01 手机端那一份样式（底稿/状态栏/手机端_方向稿.md「甲」）。玩家：“手机端完全玩不了，太卡了”。
# 从整份样式（css_cdn.py 加过 .custom-styles 作用域、要推上图床的那一份）过滤出手机那一份，状态栏样子不变，只拿掉量出来贵的三样：
#   一、每条规则开头的 `.rili-markdown-renderer:has(.sz-hud)` 守门换成重复一遍类名（`.rili-markdown-renderer.rili-markdown-renderer`），
#       优先级一样（:has(.sz-hud) 和多一个类都是 0,1,0），层叠先后不变；不再每变一处就回头查这条回复里有没有 .sz-hud。
#       只换“守门后头那一截认的类只有带状态栏的回复里才有”的（unguard）：管回复本身的（变量、内边距）、认 p、pre 这类通用标签的、
#       认入局和功能轮那几样类（rj-、sz-fn）的照留守门，不然没有状态栏的回复（入局、旅印、功能轮）也会被认上，样子就变了。
#       改前改后拿 tools/dryrun/mobile/csscmp.mjs 逐个元素比过算出来的样式。
#   二、立绘表：同一个人、同一个落点、同一段内容、只差纪的那几条并成一条（`:has(.sz-era:is(.era-moon,.era-pre))`，优先级跟单纪的一样），
#       连上一步去掉的守门，原来两层 :has 剩一层。并的时候查过头一条到末一条中间没有别的规则提到同一个名字，有就不并（不改先后）；
#       并好的放在末一条的位置。带年份（data-y）的那几种不动。
#   三、无限循环的动画关掉：animation 简写和装动画的变量（--rca、--fx-a……）里带 infinite 的那一项拿掉，剩下的照留，一项不剩写 none；
#       animation-iteration-count:infinite 写成 1。入场一次的动画照留。
# 别的一个字不动。
#   python -I -X utf8 mobile_css.py <整份.css> <手机那一份.css>     （css_cdn.py 也 import 它的 mobile()）
import re
import sys

GUARD2 = '.rili-markdown-renderer.rili-markdown-renderer:has(.sz-hud):not(span):not(p)'
GUARD2_NEW = '.rili-markdown-renderer.rili-markdown-renderer.rili-markdown-renderer:not(span):not(p)'
GUARD1 = '.rili-markdown-renderer:has(.sz-hud)'
GUARD1_NEW = '.rili-markdown-renderer.rili-markdown-renderer'


def split_rules(css):
    """顶层切开：一条规则、一个 @ 块、或者一个分号结尾的语句一段（括号、引号、注释里的不算）"""
    out, i, start, depth, quote, paren, n = [], 0, 0, 0, None, 0, len(css)
    while i < n:
        c = css[i]
        if quote:
            if c == '\\':
                i += 1
            elif c == quote:
                quote = None
        elif c in '"\'':
            quote = c
        elif css.startswith('/*', i):
            e = css.find('*/', i + 2)
            i = n if e < 0 else e + 1
        elif c == '(':
            paren += 1
        elif c == ')':
            paren -= 1
        elif c == '{' and not paren:
            depth += 1
        elif c == '}' and not paren:
            depth -= 1
            if not depth:
                out.append(css[start:i + 1])
                start = i + 1
        elif c == ';' and not depth and not paren:
            out.append(css[start:i + 1])
            start = i + 1
        i += 1
    if css[start:].strip():
        out.append(css[start:])
    return out


def flat(css):
    """[{media, sel, body, at}]：@media 里的规则摊平，带上它的 @media 头；别的 @ 块整块一条（at=True）"""
    res = []
    for r in split_rules(css):
        t = r.strip()
        if not t:
            continue
        b = t.find('{')
        if t.startswith('@media'):
            media = t[:b].strip()
            for x in split_rules(t[b + 1:t.rfind('}')]):
                u = x.strip()
                if not u:
                    continue
                bb = u.find('{')
                res.append({'media': media, 'sel': u[:bb], 'body': u[bb:], 'at': False})
        elif t.startswith('@') or b < 0:
            res.append({'media': None, 'sel': t, 'body': '', 'at': True})
        else:
            res.append({'media': None, 'sel': t[:b], 'body': t[b:], 'at': False})
    return res


def join(rules):
    out, cur, buf = [], None, []

    def flush():
        if buf:
            out.append(cur + '{' + '\n'.join(buf) + '}' if cur else '\n'.join(buf))
    for r in rules:
        m = r['media']
        if m != cur:
            flush()
            buf.clear()
            cur = m
        buf.append(r['sel'] + r['body'])
    flush()
    return '\n'.join(out) + '\n'


# ---- 一、守门：只在“后头那一截一定要有状态栏才有的类”的规则上换 ----
# 没有状态栏的回复（入局、旅印、功能轮）里出现的类：rj 开头的、sz-fn 开头的。这几样以外的类名都只出在带状态栏的回复里
# （拿仓库里全部样本过显示正则数过：没有 .sz-hud 的回复里只有这两组，见 tools/dryrun/mobile/csscmp.mjs 的核对）。
NON_HUD = re.compile(r'^(?:rj\b|rj-|sz-fn)')
CLS = re.compile(r'\.(-?[_a-zA-Z][\w-]*)')


def _top(s):
    """去掉括号里的东西，留括号外头；另返回顶层的 :is()/:where() 的参数"""
    out, d, groups, cur, fn = '', 0, [], '', ''
    i = 0
    while i < len(s):
        c = s[i]
        if c == '(':
            if d == 0:
                m = re.search(r':(is|where|not|has|nth-[\w-]+)$', out)
                fn = m.group(1) if m else ''
                cur = ''
            else:
                cur += c
            d += 1
        elif c == ')':
            d -= 1
            if d == 0:
                if fn in ('is', 'where'):
                    groups.append(cur)
            else:
                cur += c
        elif d:
            cur += c
        else:
            out += c
        i += 1
    return out, groups


def _needs_hud(rest):
    """rest 里有没有一样非得带状态栏的回复里才有的东西（括号外头的类，或者 :is() 每一支都有这样的类）"""
    top, groups = _top(rest)
    if any(not NON_HUD.match(c) for c in CLS.findall(top)):
        return True
    for g in groups:
        alts = split_top(g)
        if alts and all(_needs_hud(a) for a in alts):
            return True
    return False


def unguard(sel):
    """一个规则的选择器（逗号分开的几支各自看）：守门后头那一截认的东西只在带状态栏的回复里有，才换掉守门"""
    parts = split_top(sel)
    out, n = [], 0
    for p in parts:
        for g, new in ((GUARD2, GUARD2_NEW), (GUARD1, GUARD1_NEW)):
            k = p.find(g)
            if k >= 0:
                if _needs_hud(p[k + len(g):]):
                    p = p[:k] + new + p[k + len(g):]
                    n += 1
                break
        out.append(p)
    return ','.join(out), n


def split_top(s, sep=','):
    parts, d, cur, q = [], 0, '', None
    for c in s:
        if q:
            cur += c
            if c == q:
                q = None
            continue
        if c in '"\'':
            q = c
        elif c in '([':
            d += 1
        elif c in ')]':
            d -= 1
        if c == sep and not d:
            parts.append(cur)
            cur = ''
        else:
            cur += c
    parts.append(cur)
    return parts


# ---- 三、无限循环的动画 ----
DECL = re.compile(r'(?<=[{;])(\s*)(animation|animation-iteration-count|--[\w-]+)(\s*:\s*)([^;{}]*?)(\s*!important)?(\s*)(?=;|})')


def _anim(m):
    pre, prop, colon, val, imp, post = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5) or '', m.group(6)
    if not re.search(r'\binfinite\b', val):
        return m.group(0)
    if prop == 'animation-iteration-count':
        val = ','.join('1' if p.strip() == 'infinite' else p for p in split_top(val))
    else:
        if prop.startswith('--') and not re.search(r'\d(?:m?s)\b', val):
            return m.group(0)   # 变量里带 infinite 却不像动画的，不碰
        keep = [p for p in split_top(val) if not re.search(r'\binfinite\b', p)]
        val = ','.join(keep).strip() or 'none'
    return pre + prop + colon + val + imp + post


def no_infinite(body):
    return DECL.sub(_anim, body)


# ---- 二、立绘表并纪 ----
ERA = re.compile(r':has\(\.sz-era(?:\.era-(\w+)|:is\(((?:\.era-\w+,?)+)\))\)')
NAME = re.compile(r'data-portrait[*^$~|]?="([^"]*)"')


def merge_eras(rules):
    groups = {}
    for i, r in enumerate(rules):
        if r['at'] or 'data-portrait' not in r['sel']:
            continue
        ms = list(ERA.finditer(r['sel']))
        if len(ms) != 1:
            continue
        m = ms[0]
        eras = [m.group(1)] if m.group(1) else re.findall(r'\.era-(\w+)', m.group(2))
        key = (r['media'], r['sel'][:m.start()] + '\0' + r['sel'][m.end():], r['body'])
        groups.setdefault(key, []).append((i, eras, m))
    drop, put = set(), {}
    merged = 0
    for key, g in groups.items():
        if len(g) < 2:
            continue
        first, last = g[0][0], g[-1][0]
        names = set(NAME.findall(rules[first]['sel']))
        mine = {i for i, _, _ in g}
        clash = any(set(NAME.findall(rules[k]['sel'])) & names for k in range(first + 1, last) if k not in mine and not rules[k]['at'])
        if clash:
            continue
        eras = []
        for _, es, _ in g:
            eras += [e for e in es if e not in eras]
        r = rules[last]
        m = g[-1][2]
        sel = r['sel'][:m.start()] + ':has(.sz-era:is(' + ','.join('.era-' + e for e in eras) + '))' + r['sel'][m.end():]
        put[last] = dict(r, sel=sel)
        drop |= mine - {last}
        merged += len(g) - 1
    out = [put.get(i, r) for i, r in enumerate(rules) if i not in drop]
    return out, merged


def mobile(css):
    rules = flat(css)
    n0 = len(rules)
    g = 0
    for r in rules:
        if r['at']:
            continue
        if GUARD1 in r['sel']:
            r['sel'], n = unguard(r['sel'])
            g += n
        r['body'] = no_infinite(r['body'])
    rules, merged = merge_eras(rules)
    out = join(rules)
    stat = {'rules_in': n0, 'rules_out': len(rules), 'guards': g, 'merged': merged,
            'has_left': out.count(':has('), 'infinite_left': len(re.findall(r'\binfinite\b', out))}
    return out, stat


if __name__ == '__main__':
    src, dst = sys.argv[1:3]
    css = open(src, encoding='utf-8').read()
    out, st = mobile(css)
    open(dst, 'w', encoding='utf-8', newline='\n').write(out)
    print('手机那一份', len(out.encode('utf-8')), '字节（整份', len(css.encode('utf-8')), '）', st)
