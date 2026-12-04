# 只读：把 1112 颗星切成批次文本，一行一颗：id｜类｜名｜档｜brief｜desc｜原配
import io, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
import sys
sys.path.insert(0, os.path.dirname(HERE))
import tree
ns = tree.load()
stars = {str(s['id']): s for s in ns['STARS']['stars']}
rows = []
for typ, L in (('S', ns['SPECIALS']), ('P', ns['PASSIVES'])):
    for o in L:
        s = stars[str(o['id'])]
        rows.append((str(o['id']), typ, o['n'], o['t'], s.get('brief', ''), s.get('desc', ''), o['path'], o['miao']))
os.makedirs(os.path.join(HERE, 'b'), exist_ok=True)
N = 70
tot = 0
for i in range(0, len(rows), N):
    k = i // N
    with io.open(os.path.join(HERE, 'b', '%02d.txt' % k), 'w', encoding='utf-8') as f:
        for r in rows[i:i + N]:
            d = r[5]
            line = '%s｜%s｜%s｜%s｜%s｜%s｜原:%s/%s\n' % (r[0], r[1], r[2], r[3], r[4], d, r[6], r[7])
            tot += len(line)
            f.write(line)
print(len(rows), tot, (len(rows) + N - 1) // N)
