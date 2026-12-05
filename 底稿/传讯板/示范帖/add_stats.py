#!/usr/bin/env python3
# 12-05 千风原改成论坛的样子（赞、踩、转），示范帖跟着添一格“赞 n 踩 n 转 n”：数照这一帖的热度、回帖数折，肃穆那一组不点踩。可重跑（添过的跳过）。
#   python -I -X utf8 底稿/传讯板/示范帖/add_stats.py
import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))


def stats(n, kind, solemn, seed):
    if kind == '热':
        up, dn, rt = round(n * 0.42), max(1, round(n * 0.05)), round(n * 0.15)
    else:
        up, dn, rt = round(n * 1.8) + 3, round(n * 0.12), round(n * 0.35)
    up += seed % 7
    if solemn:
        dn = 0
    return '赞 %d 踩 %d 转 %d' % (up, dn, rt)


for f in sorted(os.listdir(HERE)):
    if not re.fullmatch(r'(moon|strife|bronze|pre|now)\.md', f):
        continue
    p = os.path.join(HERE, f)
    s = io.open(p, encoding='utf-8').read()
    groups = s.strip().split('\n\n')
    out = []
    for gi, g in enumerate(groups):
        solemn = '肃穆' in g.split('\n')[0]
        lines = []
        for i, L in enumerate(g.split('\n')):
            if '｜赞 ' in L:
                lines.append(L)
                continue
            m = re.match(r'(§MOD｜千风原｜热｜(?:[^｜]*｜){4}热度 ?(\d+))(.*)$', L)
            if m:
                L = '%s｜%s%s' % (m.group(1), stats(int(m.group(2)), '热', solemn, i), m.group(3))
            m = re.match(r'(§MOD｜千风原｜帖｜(?:[^｜]*｜){3,4}回 ?(\d+))(.*)$', L)
            if m:
                L = '%s｜%s%s' % (m.group(1), stats(int(m.group(2)), '帖', solemn, i), m.group(3))
            lines.append(L)
        out.append('\n'.join(lines))
    io.open(p, 'w', encoding='utf-8', newline='\n').write('\n\n'.join(out) + '\n')
    print(f, s.count('§MOD'), '行')
