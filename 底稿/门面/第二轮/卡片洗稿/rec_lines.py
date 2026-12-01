#!/usr/bin/env python3
# 卡片 line、stars 跟 HEAD 比，出 记录/line同步_对HEAD.tsv（cw.py lines --write 写过一回以后再跑 lines 只会报“本来一样”，这一份照提交里的旧字记）。
#   python -I -X utf8 底稿/门面/第二轮/卡片洗稿/rec_lines.py
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import cw

rows = [['纪', '时代', '人', '相似', '旧', '新']]
n = low = 0
for ji, k, era, fp in cw.cards_iter():
    rel = os.path.relpath(fp, cw.ROOT).replace('\\', '/')
    old = json.loads(subprocess.run(['git', '-C', cw.ROOT, 'show', 'HEAD:' + rel], capture_output=True).stdout.decode('utf-8'))
    C = json.load(open(fp, encoding='utf-8'))
    for name, p in C.get('people', {}).items():
        a = (old.get('people', {}).get(name) or {}).get('line')
        b = p.get('line')
        if a and b and a != b:
            r = cw.sim(a, b)
            n += 1
            low += r < 0.3
            rows.append([ji, k, name, '%.2f' % r, a, b])
with open(os.path.join(cw.REC, 'line同步_对HEAD.tsv'), 'w', encoding='utf-8', newline='\n') as w:
    for r in rows:
        w.write('\t'.join(x.replace('\t', ' ') for x in r) + '\n')
print('line 换了', n, '句，其中相似不到 0.3 的', low)
