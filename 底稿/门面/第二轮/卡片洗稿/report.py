#!/usr/bin/env python3
# 出 收稿记录.md 里的数（照 记录/ 下几份表和卡片源跟 HEAD 比）。
#   python -I -X utf8 底稿/门面/第二轮/卡片洗稿/report.py  → 记录/数.md
import collections
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cw  # noqa: E402

han = lambda s: len([c for c in (s or '') if '一' <= c <= '鿿'])
per = collections.defaultdict(lambda: {'人': set(), '栏': 0, '旧字': 0, '新字': 0, 'line': 0, '星说明': 0, '星名': 0, '星档': 0, '主线栏': 0})
for ji, k, era, fp in cw.cards_iter():
    rel = os.path.relpath(fp, cw.ROOT).replace('\\', '/')
    old = json.loads(subprocess.run(['git', '-C', cw.ROOT, 'show', 'HEAD:' + rel], capture_output=True).stdout.decode('utf-8'))
    C = json.load(open(fp, encoding='utf-8'))
    P = per[ji]
    for ln, v in C.get('lines', {}).items():
        o = old.get('lines', {}).get(ln, {})
        for f in ('hook', 'open'):
            if v.get(f) != o.get(f):
                P['主线栏'] += 1
                P['旧字'] += han(o.get(f))
                P['新字'] += han(v.get(f))
    for n, p in C.get('people', {}).items():
        o = old.get('people', {}).get(n, {})
        ch = False
        for f in ('bg', 'meet', 'hook'):
            if p.get(f) != o.get(f):
                P['栏'] += 1
                P['旧字'] += han(o.get(f))
                P['新字'] += han(p.get(f))
                ch = True
        if p.get('line') != o.get('line'):
            P['line'] += 1
            ch = True
        for a, b in zip(o.get('stars') or [], p.get('stars') or []):
            if a.get('text') != b.get('text'):
                P['星说明'] += 1
                ch = True
            if a.get('name') != b.get('name'):
                P['星名'] += 1
                ch = True
            if a.get('tier') != b.get('tier'):
                P['星档'] += 1
                ch = True
        if ch:
            P['人'].add(n + '@' + k)
out = ['| 书 | 改了的人 | bg/meet/hook 换的栏 | 主线 hook/open 换的栏 | 这几栏旧字→新字（汉字） | line 换的句 | 星说明换的颗 | 星改名 | 星改档 |', '|---|---|---|---|---|---|---|---|---|']
tot = collections.Counter()
for ji, P in per.items():
    out.append('| %s | %d | %d | %d | %d→%d | %d | %d | %d | %d |' % (ji, len(P['人']), P['栏'], P['主线栏'], P['旧字'], P['新字'], P['line'], P['星说明'], P['星名'], P['星档']))
    for x in ('栏', '主线栏', '旧字', '新字', 'line', '星说明', '星名', '星档'):
        tot[x] += P[x]
    tot['人'] += len(P['人'])
out.append('| 合计 | %d | %d | %d | %d→%d | %d | %d | %d | %d |' % (tot['人'], tot['栏'], tot['主线栏'], tot['旧字'], tot['新字'], tot['line'], tot['星说明'], tot['星名'], tot['星档']))
open(os.path.join(cw.REC, '数.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
print('\n'.join(out))
