#!/usr/bin/env python3
# 改稿跟原稿逐句对：dui.py 份… 只印改后新出现的句子
import os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
B = os.path.dirname(os.path.abspath(__file__))
def ent(p):
    t = open(p, encoding='utf-8').read().split('\n## 设计备注')[0]
    return {x.split('\n')[0].split('｜')[-1].strip(): x for x in re.split(r'(?m)^(?=## )', t)[1:]}
sp = lambda s: [x.strip() for x in re.split(r'(?<=[。\n])', s) if x.strip()]
for k in sys.argv[1:]:
    q = os.path.join(B, '成稿_改', k + '.md')
    if not os.path.exists(q): print('没有', k); continue
    A, C = ent(os.path.join(B, '成稿', k + '.md')), ent(q)
    for h in A:
        if h not in C: print('缺条', k, h); continue
        a = sp(A[h])
        for s in sp(C[h]):
            if s not in a: print('[%s·%s] %s' % (k[:4], h, s[:190]))
