# 收 r/*.txt（一行：id 命路 苗）→ 核对 → 写 ../星_痕苗.json；印分布和跟自动配的差
import collections, glob, io, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PATHS = '摧锋 沸血 熔心 洪流 真理 悲悯 断罪 无形 绝影 诡刃 惊弦 行猎 魔梭 渊垒 死舞 阵剑 极光 天平 鼎镬 千锤 枯荣 铁律 解构'.split()
MIAO = 'fire light wind dark ear nose hand earth beast mind body heart'.split()
allr = json.load(io.open(os.path.join(HERE, 'all.json'), encoding='utf-8'))
byid = {x['id']: x for x in allr}
res, bad = {}, []
for f in sorted(glob.glob(os.path.join(HERE, 'r', '*.txt'))):
    for ln in io.open(f, encoding='utf-8'):
        p = ln.split()
        if not p:
            continue
        sid, path, miao = p
        if sid not in byid or path not in PATHS or miao not in MIAO or (sid in res and not os.path.basename(f).startswith('zz')):
            bad.append((os.path.basename(f), ln.strip()))
        res[sid] = (path, miao)
miss = [x['id'] for x in allr if x['id'] not in res]
print('收', len(res), '应有', len(allr), '漏', len(miss), miss[:20], '坏', bad)
if '--write' in sys.argv and not miss and not bad:
    out = {x['id']: {'path': res[x['id']][0], 'miao': res[x['id']][1]} for x in allr}
    json.dump(out, io.open(os.path.join(os.path.dirname(HERE), '星_痕苗.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('写了')
cp = collections.Counter(v[0] for v in res.values()); cm = collections.Counter(v[1] for v in res.values())
print(' '.join('%s%d' % kv for kv in cp.most_common()))
print(' '.join('%s%d' % kv for kv in cm.most_common()))
dp = sum(1 for k, v in res.items() if byid[k]['path'] != v[0]); dm = sum(1 for k, v in res.items() if byid[k]['miao'] != v[1])
print('改了痕', dp, '改了苗', dm)
for ty in 'SP':
    c = collections.Counter(res[k][0] for k in res if byid[k]['ty'] == ty)
    print(ty, ' '.join('%s%d' % kv for kv in c.most_common()))
