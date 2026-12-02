#!/usr/bin/env python3
# 规则之书收稿：write.py recv 报的“出处里没有的数”再核一遍（12-03）。
# recv 只拿阿拉伯数字对笔记；这里把出处那几条的卡里原文也拿来对，汉字写的数（一百七十、两倍、半）也算。
#   python -I -X utf8 底稿/规则之书/numcheck.py [-v]     列出核不到的数和它在成稿里的那一句
import io
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import write as W  # noqa: E402

D = '零一二三四五六七八九'


def cn(n):
    """整数的汉字写法（几种都给）：170 → 一百七十、一百七；12 → 十二；20 → 二十、廿"""
    out = set()
    if n < 10:
        out.add(D[n])
        if n == 2:
            out.add('两')
        return out
    s = ''
    th, h, t, o = n // 1000 % 10, n // 100 % 10, n // 10 % 10, n % 10
    if n >= 10000:
        return out
    if th:
        s += D[th] + '千'
    if h:
        s += D[h] + '百'
    elif th and (t or o):
        s += '零'
    if t:
        s += ('' if (t == 1 and not th and not h) else D[t]) + '十'
    elif (th or h) and o:
        s += '零'
    if o:
        s += D[o]
    out.add(s)
    out.add(s.replace('二百', '两百').replace('二千', '两千'))
    if n >= 100 and o == 0 and t:
        out.add(s[:-1])          # 一百七
    if n >= 1000 and o == 0 and t == 0 and h:
        out.add(s[:-1])          # 三千五
    return out


def forms(tok):
    out = {tok}
    if re.fullmatch(r'\d+', tok):
        out |= cn(int(tok))
    elif re.fullmatch(r'\d+\.\d', tok):
        a, b = tok.split('.')
        for x in cn(int(a)):
            out.add(x + '点' + D[int(b)])
            out.add(x + '倍' + ('半' if b == '5' else D[int(b)] + '成'))
            out.add(x + '成' + D[int(b)])
        if b == '5':
            out.add({'0': '', '1': '一', '2': '两'}.get(a, a) + '倍半')
            out.add('半')
    return {x for x in out if x}


def main():
    verbose = '-v' in sys.argv
    es, by, src = W.load()
    ent = {e['名']: e for e in es}
    tab = W.table()
    bad = 0
    for key in sorted(tab):
        got, probs = W.check(key)
        f = os.path.join(HERE, '成稿', key + '.md')
        text = W.parse(open(f, encoding='utf-8').read()) if os.path.exists(f) else {}
        for p in probs:
            m = re.match(r'出处里没有的数｜(.+?)｜(.+)', p)
            if not m:
                continue
            name, nums = m.group(1), m.group(2).split()
            e = ent.get(name)
            if not e:
                continue
            raw = ''
            for i in e['notes'] + e.get('raws', []):
                if i in src:
                    raw += (src[i].get('content') or src[i].get('text') or '') + chr(10)
                if i in by:
                    raw += by[i]['raw'] + chr(10)
            for fp in e.get('files', []):
                p2 = os.path.join(ROOT, fp)
                if os.path.exists(p2):
                    raw += open(p2, encoding='utf-8').read()
            body = chr(10).join(text.get(name, {}).values())
            for n in nums:
                if any(x in raw for x in forms(n)):
                    continue
                bad += 1
                ctx = [s for s in re.split(r'[。\n｜|]', body) if re.search(r'(?<![\d.])' + re.escape(n) + r'(?![\d.])', s)]
                print('%s｜%s｜%s' % (key, name, n))
                if verbose or True:
                    for c in ctx[:2]:
                        print('     ', c.strip()[:110])
    print('核不到的数', bad)


if __name__ == '__main__':
    main()
