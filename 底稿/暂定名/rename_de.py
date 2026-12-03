#!/usr/bin/env python3
# 照 names.py 通换“某某的”这类暂定名。可重跑（换过的不再认）。
#   python -I -X utf8 底稿/暂定名/rename_de.py [--write] [--show 旧名] [--also 路径…]
# 不加 --write 只报：每个名字换几处、没换的（后头跟着的字说明它不是名字）列出来给人看。--show 列出那个名字每一处换完的样子。
# --also：平常不管的文件（器物补全的成稿）点名也换。
# 条目设置那一行里的触发正则：旧名留着（老存档认得），新名添在它前头，写成 新名|旧名。
import collections
import io
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from names import NAMES, POSS, POSS_MORE, DROP, DROP_MORE  # noqa: E402

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
NL = chr(10)
SKIP = ('out/', 'src/', 'canon/', '交接存档/', '语料/', 'tools/dryrun/', '底稿/暂定名/', '大旻长夜/', 'CLAUDE.md', '底稿/器物补全/活/', '底稿/器物补全/成稿/')
EXT = ('.md', '.json', '.tsv', '.py', '.js', '.txt', '.html', '.mjs')


def one(t, o, n, ex, log):
    out, i = [], 0
    poss = re.compile(POSS + ('|' + POSS_MORE[o] if o in POSS_MORE else ''))
    drop = re.compile(DROP + ('|' + DROP_MORE[o] if o in DROP_MORE else ''))
    exre = re.compile(ex) if ex else None
    while True:
        k = t.find(o, i)
        if k < 0:
            out.append(t[i:])
            break
        e = k + len(o)
        out.append(t[i:k])
        ctx = t[max(0, k - 10):e + 6].replace(NL, '⏎')
        if exre and exre.match(t, e):
            out.append(o)
            log[2][ctx] += 1
            i = e
            continue
        ls = t.rfind(NL, 0, k) + 1
        le = t.find(NL, k)
        line = t[ls: le if le >= 0 else len(t)]
        prev, nxt = t[k - 1:k], t[e:e + 1]
        if '条目设置' in line and prev in '/|(' and (nxt in '|)/' or t[e:e + 3] == '(?:'):
            if t[max(0, k - len(n) - 2):k] == n + '的|' or t[max(0, k - len(n) - 1):k] == n + '|':
                new = o                                                    # 上一回换过了
            elif t[e:e + 3] == '(?:':
                new = '(?:%s的|%s)' % (n, o)                              # 守层的(?:牙|角) → (?:守层者的|守层的)(?:牙|角)
            else:
                new = n + '|' + o if (n + '|' + o) not in line else o  # 触发里两个名字都认
        else:
            m = drop.match(t, e)
            if m:
                new, e = n, m.end()
            elif poss.match(t, e):
                new = n + '的'
            else:
                new = n
        out.append(new)
        log[0] += 1
        log[1][ctx + ' → ' + new + t[e:e + 6].replace(NL, '⏎')] += 1
        i = e
    return ''.join(out)


def main():
    write = '--write' in sys.argv
    show = sys.argv[sys.argv.index('--show') + 1] if '--show' in sys.argv else None
    also = sys.argv[sys.argv.index('--also') + 1:] if '--also' in sys.argv else []
    files = [p for p in subprocess.check_output(['git', '-c', 'core.quotepath=off', 'ls-files'], cwd=ROOT).decode('utf-8').split(NL)
             if p.endswith(EXT) and not p.startswith(SKIP)] + also
    stat = collections.OrderedDict((o, [0, collections.Counter(), collections.Counter()]) for o, *_ in NAMES)
    nfile = 0
    for p in files:
        try:
            s = io.open(os.path.join(ROOT, p), encoding='utf-8', newline='').read()
        except Exception:
            continue
        t = s
        for o, n, scope, ex, _ in NAMES:
            if o not in t or (scope and not re.search(scope, p) and p not in also):
                continue
            t = one(t, o, n, ex, stat[o])
        if t != s:
            nfile += 1
            if write:
                io.open(os.path.join(ROOT, p), 'w', encoding='utf-8', newline='').write(t)
    for o, (k, yes, no) in stat.items():
        print('%s 换 %d 处；没换 %d 处：%s' % (o, k, sum(no.values()), '｜'.join('%s×%d' % kv for kv in no.most_common(6))))
        if show in (o, '全部'):
            for c, v in yes.most_common(500):
                print('    %3d %s' % (v, c))
    print('文件', nfile, '' if write else '（没写盘）')


if __name__ == '__main__':
    main()
