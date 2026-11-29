#!/usr/bin/env python3
# 把底卡洗稿层里几条档案此刻的样子抽成一份输入稿，给 Gemini 洗台词用（11-29）。格式跟交稿一样，洗完直接拿 splice_dk.py 查、换。
#   python -I -X utf8 底稿/档案重写/tools/extract_dk.py <出.md> '#807' '#808' …
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
DK = os.path.join(ROOT, '底卡洗稿')
BLK = re.compile(r'^## (#\d+)([^\n]*)\n(?:(?!^## #)[\s\S])*?^````\n([\s\S]*?)^````', re.M)
out, want = sys.argv[1], sys.argv[2:]
got = {}
for fn in sorted(os.listdir(DK)):
    if fn.endswith('.md'):
        t = open(os.path.join(DK, fn), encoding='utf-8').read().replace('\r\n', '\n')
        for m in BLK.finditer(t):
            if m.group(1) in want:
                got[m.group(1)] = '## %s%s\n\n````\n%s````\n' % (m.group(1), m.group(2), m.group(3))
miss = [w for w in want if w not in got]
assert not miss, ('底卡洗稿里没找到', miss)
open(out, 'w', encoding='utf-8', newline='\n').write('\n'.join(got[w] for w in want))
print(os.path.basename(out), [len(got[w]) for w in want])
