#!/usr/bin/env python3
# 尊号后半段在全卷里出现在哪：成对的（神号，后半段）和单独出现的各几处。python -I -X utf8 底稿/神名/尊号重审_11-29/scan.py [--where]
import glob, os, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zh
D = zh.D
ROOT = zh.ROOT
os.chdir(ROOT)
SKIP = ('out' + os.sep, '语料', '.git' + os.sep, 'node_modules', os.sep + '包' + os.sep, '尊号重审_11-29', '交接存档', '_日志')
files = [f for f in glob.glob('**/*', recursive=True) if os.path.isfile(f) and f.rsplit('.', 1)[-1] in ('md', 'tsv', 'json', 'py', 'js', 'txt', 'html')
         and not any(s in f for s in SKIP) and os.path.getsize(f) < 30_000_000]
txt = {}
for f in files:
    try:
        txt[f] = open(f, encoding='utf-8').read()
    except Exception:
        pass
data = D.data()['by']
where = '--where' in sys.argv
tp = ts = 0
for dom, side, seg in zh.C:
    d = data[dom]
    zun = d['正尊号'] if side == '正' else d['逆尊号']
    k = zun.find(seg)
    pair = zun[:k + len(seg)]          # 从头到这一段（神号，……，这一段）
    head = zun[:k].rstrip('，')
    np_ = ns = 0
    solo = collections.Counter()
    for f, t in txt.items():
        a = t.count(seg)
        if not a:
            continue
        b = t.count(pair)
        np_ += b
        if a - b:
            ns += a - b
            solo[f] += a - b
    tp += np_; ts += ns
    print('%s｜%s｜%s｜成对 %d｜单独 %d' % (dom, side, seg, np_, ns))
    if where:
        for f, n in solo.most_common(6):
            print('      单独：%s ×%d' % (f.replace(os.sep, '/')[:70], n))
print('文件', len(txt), '成对合计', tp, '单独合计', ts)
