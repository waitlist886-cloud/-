# 验收用：每一域正位那一位的条目里（纷争纪、月银纪两条，加《七十二殿》那一段）引号括着的现成祷词，
# 跟 Gemini 写的祷词末三行并排印出来。卡里早有短祷词的，全本要把人说的那一句原样嵌进去、收尾照它。
#   python -I -X utf8 底稿/神域/第二版/canon_chant.py [柱…] [--only]     --only 只印卡里有现成引语的域
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dom2 as D

os.chdir(D.ROOT)
data = D.data()
only = '--only' in sys.argv
want = [a for a in sys.argv[1:] if not a.startswith('-')]
for d in data['doms']:
    if want and d['柱'] not in want:
        continue
    src = '\n'.join(v for k, v in d.items() if isinstance(v, str) and k in ('正条', '正条月', '殿'))
    qs = []
    for m in re.finditer(r'“([^”]{10,160})”', src):
        if m.group(1) not in qs:
            qs.append(m.group(1))
    if only and not qs:
        continue
    op = os.path.join(D.OUT, D.fname(d))
    tail = ''
    if os.path.exists(op):
        g = D.parse(D.read(op))
        pr = g['祷词'] if isinstance(g['祷词'], list) else str(g['祷词']).split('\n')
        tail = ' ／ '.join(x.strip() for x in pr[-3:])
    print('== %02d %s（%s）' % (d['坛号'], d['域'], d['柱']))
    for q in qs:
        print('   卡里：“%s”' % q)
    if not qs:
        print('   卡里：（正位条目里没有现成的引语）')
    if tail:
        print('   新写末三行：' + tail)
