#!/usr/bin/env python3
# 把完整版（本体加全部 DLC 的 _全本.json）拆成每份小于 --max-mb 的导入包（12-15，用户要发到另一个平台试）。
#   python -I -X utf8 底稿/门面/共用/split_small.py <全本.json> <DLC目录> <DLC版本> <出目录> [--max-mb 1.95]
# 第 01 份是整张卡（提示词、显示正则、样式、介绍页），世界书只带头一段；后面各份是日里“世界书导入”的格式。
# 先本体（通用底卡，再四纪），后 DLC，导到哪一份停都是一张能玩的卡。格式、条目一个字不改。
import collections, copy, glob, json, os, re, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import split_card as S

src, dlc, ver, out = [a for a in sys.argv[1:] if not a.startswith('--')][:4]
MAX = int(float(sys.argv[sys.argv.index('--max-mb') + 1] if '--max-mb' in sys.argv else 1.95) * 1000 * 1000)
card = json.load(open(src, encoding='utf-8'))
lb = card['prompt']['lorebook']
assert not S.check_card(card) and not any(S.check_entry(e) for e in lb)
own = {}
for f in sorted(glob.glob(os.path.join(dlc, '奥尔德兰DLC_*_%s.json' % ver))):
    n = os.path.basename(f)[len('奥尔德兰DLC_'):-len('_%s.json' % ver)]
    for e in json.load(open(f, encoding='utf-8'))['prompt']['lorebook']:
        assert own.setdefault(S.norm(e), n) == n
G = collections.OrderedDict((g, []) for g in ['底卡'] + S.ERAS)
D = collections.OrderedDict()
for e in lb:
    n = own.get(S.norm(e))
    (D.setdefault('DLC ' + n, []) if n else G[S.group_of(e)]).append(e)
sk = copy.deepcopy(card)
sk['prompt']['lorebook'] = []
sk['publicAccess'] = False
room = MAX - S.nbytes(sk)
assert room > 0, '骨架自己就过线了'
bins, cur, size = [], [], room      # 头一份先装骨架剩下的地方


def close():
    global cur, size
    if cur:
        bins.append(cur)
    cur, size = [], MAX - 100


for g, es in list(G.items()) + list(D.items()):
    tot = sum(S.nbytes(e) + 1 for e in es)
    # 各纪各包尽量不混：整包装得下就跟着装，装不下另起一份；本体各纪一律另起
    if cur and g in S.ERAS or (cur and tot > size and g != '底卡'):
        close()
    for e in es:
        b = S.nbytes(e) + 1
        if b > size:
            close()
        cur.append((g, e))
        size -= b
close()
os.makedirs(out, exist_ok=True)
assert not os.listdir(out), '出目录要是空的'
names, rows, back = collections.Counter(), [], collections.Counter()
lab = ['、'.join(collections.OrderedDict.fromkeys(g for g, _ in b)) for b in bins]
for i, b in enumerate(bins):
    es = [e for _, e in b]
    same = [k for k in range(len(bins)) if lab[k] == lab[i]]
    nm = lab[i].replace('DLC ', '')
    if 'DLC ' in lab[i]:
        nm = 'DLC_' + (nm if nm.count('、') < 3 else nm.split('、')[0] + '等%d包' % (nm.count('、') + 1))
    nm += '_%d' % (same.index(i) + 1) if len(same) > 1 else ''
    if i == 0:
        o = sk
        o['prompt']['lorebook'] = es
        nm = '整卡骨架'
        assert not S.check_card(o)
    else:
        o = {'prompt': {'lorebook': es}}
    fn = '%02d_%s.json' % (i + 1, nm)
    open(os.path.join(out, fn), 'w', encoding='utf-8', newline='').write(S.dumps(o))
    raw = open(os.path.join(out, fn), 'rb').read()
    assert len(raw) < 2 * 1000 * 1000, fn
    back.update(S.norm(e) for e in json.loads(raw)['prompt']['lorebook'])
    rows.append((fn, len(es), len(raw), lab[i]))
assert back == collections.Counter(S.norm(e) for e in lb) and max(back.values()) == 1
n_main = max(i for i, b in enumerate(bins) if not b[0][0].startswith('DLC')) + 1
L = ['# 奥尔德兰完整版 %s，分批导入包' % ver, '',
     '本体加十七包 DLC，世界书 %d 条，拆成 %d 份，每份都小于 2MB。合起来跟完整版一条不多、一条不少。' % (len(lb), len(rows)), '',
     '1. 先导 01，它是一张完整的卡：提示词、显示正则、样式、介绍页都在里面，世界书只带了开头一段。它会整张替换，所以只能第一个导，只导一次。',
     '2. 02 到 %02d 是本体的世界书，照编号在“世界书”那一栏里一份份追加。导完本体就能正常玩。' % n_main,
     '3. %02d 往后是 DLC，想要哪包导哪包。' % (n_main + 1),
     '4. 01 里可见性写的是私密，全导完再改成公开。', '',
     '| 文件 | 条数 | 大小 |', '|---|---|---|'] + ['| %s | %d | %.2f MB |' % (a, b, c / 1e6) for a, b, c, _ in rows]
L += ['', '混装的几份里各有什么：'] + ['- %s：%s' % (a, d) for a, _, _, d in rows if '、' in d]
open(os.path.join(out, '00_导入说明.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')
z = out.rstrip('/\\') + '.zip'
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as f:
    for n in sorted(os.listdir(out)):
        f.write(os.path.join(out, n), n)
print('\n'.join(L)); print(z, os.path.getsize(z) / 1e6)
