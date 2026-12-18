# 查惯性用词：拿两张卡（奥尔德兰全本、崩铁世界书）对两份正典语料（原神、崩铁），
# 找两张卡里都多、两份语料里都少的字和词。专名两张卡不一样，自然筛掉。
# 用法：python -I -X utf8 habit_audit.py <出目录>
import sys, io, os, re, json, glob, collections

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
CJK = re.compile(r'[\u4e00-\u9fff]+')

def read_card(p):
    d = json.load(io.open(p, encoding='utf-8'))
    out = []
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ('content',) and isinstance(v, str):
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

def runs(text):
    return CJK.findall(text)

def count(rs, n, keep=None):
    c = collections.Counter()
    for s in rs:
        if len(s) < n:
            continue
        if keep is None:
            c.update(s[i:i + n] for i in range(len(s) - n + 1))
        else:
            for i in range(len(s) - n + 1):
                g = s[i:i + n]
                if g in keep:
                    c[g] += 1
    return c

A = read_card('E:/aldran_art/out/发布卡_四纪大框/奥尔德兰_四纪大框_全本.json')
B = read_dir('E:/claudeuse/import/银轨纪行_崩铁卡_工作包/08_日里版/世界书/30_地界', ('档案.md', '地界.md', '人物线.md'))
R1 = read_dir('E:/aldran_art/语料', ('.md', '.txt', '.json'), skip=('指路单',))
R2 = read_dir('E:/claudeuse/import/银轨纪行_崩铁卡_工作包/06_参考/语料库/clean', ('.txt',), skip=('考据',))
rs = {k: runs(v) for k, v in (('A', A), ('B', B), ('R1', R1), ('R2', R2))}
N = {k: sum(len(s) for s in v) for k, v in rs.items()}
print('汉字数', N)
del A, B, R1, R2

res = {}
for n, minA in ((1, 300), (2, 150), (3, 80), (4, 50)):
    cA = count(rs['A'], n)
    keep = {g for g, c in cA.items() if c >= minA}
    cA = {g: cA[g] for g in keep}
    cB = count(rs['B'], n, keep)
    keep = {g for g in keep if cB.get(g, 0) >= minA * N['B'] / N['A'] * 0.5}
    c1 = count(rs['R1'], n, keep)
    c2 = count(rs['R2'], n, keep)
    rows = []
    for g in keep:
        ra = cA[g] / N['A'] * 1e4
        rb = cB[g] / N['B'] * 1e4
        r1 = (c1.get(g, 0) + 0.5) / N['R1'] * 1e4
        r2 = (c2.get(g, 0) + 0.5) / N['R2'] * 1e4
        score = min(ra, rb) / max(r1, r2)
        rows.append((score, g, cA[g], ra, cB[g], rb, c1.get(g, 0), r1, c2.get(g, 0), r2))
    rows.sort(reverse=True)
    res[n] = rows
    with io.open(os.path.join(OUT, 'gram%d.tsv' % n), 'w', encoding='utf-8', newline='\n') as f:
        f.write('词\t倍数\t奥次\t奥每万\t崩卡次\t崩卡每万\t原神次\t原神每万\t崩正典次\t崩正典每万\n')
        for s, g, a, ra, b, rb, x1, r1, x2, r2 in rows:
            f.write('%s\t%.1f\t%d\t%.2f\t%d\t%.2f\t%d\t%.2f\t%d\t%.2f\n' % (g, s, a, ra, b, rb, x1, r1, x2, r2))
    print('n=%d 候选 %d' % (n, len(rows)))

json.dump({'N': N}, io.open(os.path.join(OUT, 'meta.json'), 'w', encoding='utf-8'))
