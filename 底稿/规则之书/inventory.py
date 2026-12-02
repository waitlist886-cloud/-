#!/usr/bin/env python3
# 12-03 规则之书：清点全本卡的世界书，按文件夹数条目和字数，写 清点_文件夹.tsv、清点_条目.tsv（给切活和归章用）。
#   python -I -X utf8 底稿/规则之书/inventory.py [全本卡]
import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CARD = sys.argv[1] if len(sys.argv) > 1 else 'out/发布卡_四纪大框/奥尔德兰_四纪大框_全本.json'
lb = [e for e in json.load(open(CARD, encoding='utf-8'))['prompt']['lorebook'] if 'content' in e]   # 加权条目（骰子、种子）不是设定，不数


def title(e):
    for l in e['content'].split('\n'):
        l = l.strip()
        if l:
            return re.sub(r'^#+\s*', '', l)[:60]
    return ''


def era(folder):
    for k in ('月银纪', '纷争纪', '山铜纪', '迷宫纪'):
        if k in folder:
            return k
    return '通用或1001'


rows = []
by = collections.OrderedDict()
for i, e in enumerate(lb):
    f = e.get('folder') or '（无）'
    n = len(e['content'])
    ai_only = '只给 AI' in e['content'] or '只给AI' in e['content']
    rows.append((i, f, era(f), title(e), n, 'AI' if ai_only else ''))
    d = by.setdefault(f, [0, 0, 0])
    d[0] += 1
    d[1] += n
    d[2] += ai_only
with open(os.path.join(HERE, '清点_条目.tsv'), 'w', encoding='utf-8', newline='\n') as w:
    w.write('序号\t文件夹\t纪\t标题\t字数\t带只给AI\n')
    for r in rows:
        w.write('\t'.join(str(x) for x in r) + '\n')
with open(os.path.join(HERE, '清点_文件夹.tsv'), 'w', encoding='utf-8', newline='\n') as w:
    w.write('文件夹\t条目\t字数\t带只给AI的条数\n')
    for f, d in sorted(by.items()):
        w.write('%s\t%d\t%d\t%d\n' % (f, d[0], d[1], d[2]))
# 按门类（去掉纪名）合起来看
kind = collections.Counter()
kn = collections.Counter()
for f, d in by.items():
    k = re.sub(r'^\d+·', '', f)
    k = re.sub(r'^(月银纪|纷争纪|山铜纪|迷宫纪)｜', '', k)
    kind[k] += d[1]
    kn[k] += d[0]
print('条目', len(lb), '字', sum(r[4] for r in rows), '文件夹', len(by))
for k, v in kind.most_common():
    print('%-22s %5d 条 %8d 字' % (k, kn[k], v))
