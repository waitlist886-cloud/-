# 用法：python -I -X utf8 tools/dryrun/pair_cmp.py <pair_dump.mjs 的出目录> [keeprt]
# 逐段比两套搭法展开以后的 HTML：有意改的抹掉（块尾的记号、样式链接的地址、起手多的两个空句位），剩下的差别照“甲的一截 → 乙的一截”归类数出来
import sys, os, re, json, difflib, collections
d = sys.argv[1]
keep_rt = len(sys.argv) > 2 and sys.argv[2] == 'keeprt'
idx = json.load(open(os.path.join(d, 'index.json'), encoding='utf-8'))


def norm(s):
    s = s.replace('<i class="sz-me"></i>', '')
    s = re.sub(r'(<link rel="stylesheet"[^>]*? href=")[^"]*(")', r'\1…\2', s)
    if not keep_rt:
        s = s.replace('<span class="rt-l"></span>', '')
    return s


tok = lambda s: [t for t in re.split(r'(<[^>]+>)', s) if t]
kinds = collections.Counter(); ex = {}; nd = 0; files = []
for i, f in enumerate(idx):
    a = norm(open(os.path.join(d, '%d.a.html' % i), encoding='utf-8').read()); b = norm(open(os.path.join(d, '%d.b.html' % i), encoding='utf-8').read())
    if a == b: continue
    nd += 1; files.append(os.path.basename(os.path.dirname(f)) + '/' + os.path.basename(f))
    ta, tb = tok(a), tok(b)
    sm = difflib.SequenceMatcher(None, ta, tb, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal': continue
        x, y = ''.join(ta[i1:i2]), ''.join(tb[j1:j2])
        k = (re.sub(r'>[^<]+<', '>…<', x)[:140], re.sub(r'>[^<]+<', '>…<', y)[:140])
        kinds[k] += 1
        ex.setdefault(k, (files[-1], x[:300], y[:300]))
print('比了', len(idx), '份，不一样', nd, '份；差别', len(kinds), '种')
for f in files[:40]: print('   ', f)
for k, c in kinds.most_common(40):
    f, x, y = ex[k]
    print('×%d 〔%s〕\n   甲：%s\n   乙：%s' % (c, f, x.replace('\n', '⏎'), y.replace('\n', '⏎')))
