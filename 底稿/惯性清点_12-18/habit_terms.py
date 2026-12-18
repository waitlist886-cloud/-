# 指定的词在四份文本里每万字出现几回。用法：python -I -X utf8 habit_terms.py
import sys, io, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
CJK = re.compile(r'[\u4e00-\u9fff]+')

def read_card(p):
    d = json.load(io.open(p, encoding='utf-8'))
    out = []
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == 'content' and isinstance(v, str):
                    out.append(v)
                else:
                    walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(d.get('prompt', d))
    return '\n'.join(out)

def read_dir(root, exts, skip=()):
    buf = []
    for r, ds, fs in os.walk(root):
        if any(s in r.replace('\\', '/') for s in skip):
            continue
        for f in fs:
            if f.endswith(exts):
                try:
                    buf.append(io.open(os.path.join(r, f), encoding='utf-8').read())
                except Exception:
                    pass
    return '\n'.join(buf)

T = {
 'A': read_card('E:/aldran_art/out/发布卡_四纪大框/奥尔德兰_四纪大框_全本.json'),
 'B': read_dir('E:/claudeuse/import/银轨纪行_崩铁卡_工作包/08_日里版/世界书/30_地界', ('档案.md', '地界.md', '人物线.md')),
 'R1': read_dir('E:/aldran_art/语料', ('.md', '.txt', '.json'), skip=('指路单',)),
 'R2': read_dir('E:/claudeuse/import/银轨纪行_崩铁卡_工作包/06_参考/语料库/clean', ('.txt',), skip=('考据',)),
}
T = {k: '\n'.join(CJK.findall(v)) for k, v in T.items()}
N = {k: len(v) - v.count('\n') for k, v in T.items()}

GROUPS = io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'habit_terms.txt'), encoding='utf-8').read().split('\n')
rows = []
for line in GROUPS:
    line = line.strip()
    if not line or line.startswith('#'):
        continue
    grp, words = line.split('：', 1)
    for w in words.split():
        c = {k: T[k].count(w) for k in T}
        r = {k: c[k] / N[k] * 1e4 for k in T}
        ref = max((c['R1'] + 0.5) / N['R1'] * 1e4, (c['R2'] + 0.5) / N['R2'] * 1e4)
        rows.append((grp, w, c['A'], r['A'], c['B'], r['B'], r['R1'], r['R2'], min(r['A'], r['B']) / ref, r['A'] / ref))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audit', 'terms.tsv')
with io.open(out, 'w', encoding='utf-8', newline='\n') as f:
    f.write('组\t词\t奥次\t奥每万\t崩卡次\t崩卡每万\t原神每万\t崩正典每万\t两卡都多的倍数\t奥对语料倍数\n')
    for x in rows:
        f.write('%s\t%s\t%d\t%.2f\t%d\t%.2f\t%.2f\t%.2f\t%.1f\t%.1f\n' % x)
last = None
for x in sorted(rows, key=lambda x: (x[0], -x[8])):
    if x[0] != last:
        print('\n[%s]' % x[0], end=' ')
        last = x[0]
    print('%s %.0f倍(%d|%.1f/%.1f)' % (x[1], x[8], x[2], x[3], x[5]), end='  ')
print()
