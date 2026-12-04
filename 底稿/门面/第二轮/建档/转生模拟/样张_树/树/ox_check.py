# 誓心倾向那一轮的收稿核对（12-05）：121 棵树跟 git HEAD 比，只许多了或改了 ox（含 b.ox），别的字段一个不动；数每棵带 ox 的片和 L、C、G、E。
#   python -I -X utf8 树/ox_check.py [编号…]
import io, json, os, subprocess, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '成稿')
REPO = os.path.normpath(os.path.join(HERE, *(['..'] * 7)))
rel = os.path.relpath(D, REPO).replace('\\', '/')
ids = sys.argv[1:] or sorted(f[:-5] for f in os.listdir(D) if f.endswith('.json'))
strip = lambda n: {k: (strip(v) if k == 'b' and isinstance(v, dict) else v) for k, v in n.items() if k != 'ox'}
bad = 0; tot = collections.Counter(); low = []
for t in ids:
    try:
        now = json.load(io.open(os.path.join(D, t + '.json'), encoding='utf-8'))
    except Exception as e:
        print('读不了', t, e); bad += 1; continue
    old = subprocess.run(['git', 'show', 'HEAD:%s/%s.json' % (rel, t)], cwd=REPO, capture_output=True).stdout.decode('utf-8')
    old = json.loads(old)
    nl = now['nodes'] if isinstance(now, dict) else now
    ol = old['nodes'] if isinstance(old, dict) else old
    if [strip(n) for n in nl] != [strip(n) for n in ol] or (isinstance(now, dict) and {k: v for k, v in now.items() if k != 'nodes'} != {k: v for k, v in old.items() if k != 'nodes'}):
        print('除了 ox 还动了别的', t); bad += 1
    c = collections.Counter(); has = 0
    for n in nl:
        if n.get('ox') or (n.get('b') or {}).get('ox'):
            has += 1
        for x in (n.get('ox') or '') + ((n.get('b') or {}).get('ox') or ''):
            c[x] += 1
    tot.update(c); tot['片'] += has; tot['总'] += len(nl)
    if has < len(nl) * 0.2 or not c['E']:
        low.append('%s %d/%d %s' % (t, has, len(nl), dict(c)))
print('合计', dict(tot), '不对', bad)
print('偏少或没有 E 的：', len(low)); [print('  ' + x) for x in low[:40]]
