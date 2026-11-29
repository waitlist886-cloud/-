#!/usr/bin/env python3
# 注入层洗稿的护栏（11-29）：打卡时有几支脚本按原句改条目（four_era_prompt.py 的 DRIVER_EDITS、RESIDENT，
# fix_1112.py、features_1110.py 的 LORE_EDITS，prompt_src.py 的 TEMPLATE_EDITS），原句对不上打卡就停。
# 洗稿是一行对一行换的，把这些原句洗掉了就得把那一行放回去。
#   python -I -X utf8 底稿/洗稿_注入层/edit_guard.py list              列出所有按原句替换的旧串（写 护栏_旧串.json，洗稿收稿时带这些串的行不洗）
#   python -I -X utf8 底稿/洗稿_注入层/edit_guard.py check <基准提交>     哪些旧串在基准提交的源稿里有、现在没有了
#   python -I -X utf8 底稿/洗稿_注入层/edit_guard.py restore <基准提交> [--apply]   把少了旧串的那几行照基准提交放回去（行号不变才放）
import glob
import json
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
BIG = os.path.join(ROOT, '底稿', '状态栏', '大框')
sys.path.insert(0, BIG)
OUT = os.path.join(HERE, '护栏_旧串.json')
SRC = ['moon/batch1/g1_core.md', '纷争纪/补卷/第一项_常驻与纪元钟.md', '山铜纪/补卷/第一项_常驻与纪元钟.md', '迷宫纪前传/补卷/第一项_常驻与纪元钟.md'] + \
      sorted(os.path.relpath(p, ROOT).replace(os.sep, '/') for p in glob.glob(os.path.join(ROOT, '底卡洗稿', '*.md')))


def olds():
    s = []

    def take(edits):
        for v in edits.values() if isinstance(edits, dict) else [edits]:
            for tup in v:
                if isinstance(tup, (tuple, list)) and len(tup) >= 2:
                    # (名, 旧, 新) 或 (旧, 新)
                    old = tup[1] if len(tup) >= 3 else tup[0]
                    if isinstance(old, str) and len(old) >= 4:
                        s.append(old)
    import four_era_prompt as F
    for name in ('DRIVER_EDITS', 'RESIDENT'):
        if hasattr(F, name):
            take(getattr(F, name))
    for mod in ('fix_1112', 'features_1110', 'prompt_src'):
        try:
            M = __import__(mod)
        except Exception as ex:
            print('（%s 没读进来：%s）' % (mod, ex))
            continue
        for name in ('LORE_EDITS', 'TEMPLATE_EDITS', 'DRIVER_EDITS'):
            if hasattr(M, name):
                take(getattr(M, name))
    # 跨行的旧串拆成一行一行（洗稿是逐行核的），太短的碎片不要
    frag = set()
    for x in s:
        for l in x.split(chr(10)):
            l = l.strip()
            if len(l) >= 8:
                frag.add(l)
    return sorted(frag)


def resident_terms():
    """四纪常驻那四条专有的：adapt_lore 里通用替换的旧串（GENERIC），和改完不许再有的旧叫法（OLD_TERMS）。
    洗稿把带这些字的句子换了说法，通用替换就对不上，旧叫法就剩在卡里，打卡会停"""
    import four_era_prompt as F
    return sorted(set([x for x, _ in F.GENERIC] + list(F.OLD_TERMS)))


def show(rev, p):
    r = subprocess.run(['git', '-c', 'core.quotepath=off', 'show', '%s:%s' % (rev, p)], capture_output=True)
    return r.stdout.decode('utf-8').replace('\r\n', '\n') if r.returncode == 0 else None


def strip(t):
    """旧串是照打包以后的字写的，打包会剥掉（★）。比的时候两头都去掉"""
    return t.replace('（★）', '')


MOON = ('新月', '满月', '残月', '月牙', '弦月', '月亮', '月光', '月相')


def label(l):
    """洗稿层检查量的那个“冒号标签”：一行头一个冒号前头的字，去掉加粗、括号和空白"""
    import re
    if '：' not in l:
        return ''
    return re.sub('[*]{2}|（[^）]*）|[ 	]', '', l.split('：', 1)[0])


def fix_dk(p, old, new, crlf, apply, S):
    """洗稿层的文件一行一行对着基准提交看：带护栏旧串的行、冒号标签洗长了的行、新添了月相字的行，照基准放回去"""
    ol, nl = old.split(chr(10)), new.split(chr(10))
    if len(ol) != len(nl):
        print(p, '行数不一样，不动')
        return
    n = 0
    for i, (x, y) in enumerate(zip(ol, nl)):
        if x == y:
            continue
        why = ''
        if any(s in strip(x) for s in S):
            why = '护栏'
        elif label(y) != label(x) and len(label(y)) > 8:
            why = '冒号标签洗长了'
        elif sum(y.count(w) for w in MOON) > sum(x.count(w) for w in MOON):
            why = '月相'
        if why:
            n += 1
            print('   %s 第 %d 行　%s　%s' % (os.path.basename(p), i + 1, why, x.strip()[:30]))
            nl[i] = x
    if n and apply:
        out = chr(10).join(nl)
        open(p, 'w', encoding='utf-8', newline='').write(out.replace(chr(10), chr(13) + chr(10)) if crlf else out)


def main():
    os.chdir(ROOT)
    a = sys.argv[1:]
    S = olds()
    if not a or a[0] == 'list':
        json.dump({'旧串': S, '常驻专有': resident_terms(), '常驻文件': SRC[:4]}, open(OUT, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
        print('按原句替换的旧串', len(S), '条，写到', os.path.relpath(OUT, ROOT))
        return
    rev = a[1]
    apply = '--apply' in a
    tot = 0
    for p in SRC:
        old = show(rev, p)
        if old is None or not os.path.exists(p):
            continue
        raw = open(p, encoding='utf-8', newline='').read()
        crlf = '\r\n' in raw
        new = raw.replace('\r\n', '\n')
        S2 = S + (resident_terms() if p in SRC[:4] else [])     # 四纪常驻那四份另有一批不许动的旧叫法
        if a[0] == 'fixdk':
            fix_dk(p, old, new, crlf, apply, S)
            continue
        ol, nl = old.split('\n'), new.split('\n')
        # 一行一行比：哪一行里护栏串的个数跟基准不一样，就是洗动了
        lost = sorted({s for i in range(min(len(ol), len(nl))) for s in S2 if s in strip(ol[i]) and strip(ol[i]).count(s) != strip(nl[i]).count(s)} |
                      {s for s in S2 if s in strip(old) and s not in strip(new)})
        if not lost:
            continue
        # 行数不一样的（示范条换成定稿以后多了几行）：示范条标题以前的行号还对得上，只放回那以前的
        lim = len(ol) if len(ol) == len(nl) else 0
        if not lim:
            ko = [i for i, l in enumerate(ol) if l.startswith(('## ', '=== ')) and '示范' in l]
            kn = [i for i, l in enumerate(nl) if l.startswith(('## ', '=== ')) and '示范' in l]
            if ko and kn and ko[0] == kn[0]:
                lim = ko[0]
        print('%s　少了 %d 条旧串%s' % (p, len(lost), '' if len(ol) == len(nl) else '　（行数 %d→%d，第 %d 行以前对得上）' % (len(ol), len(nl), lim)))
        tot += len(lost)
        for s in lost:
            k = [i for i, l in enumerate(ol) if s in strip(l) and (i >= len(nl) or strip(l).count(s) != strip(nl[i]).count(s))]
            print('   第 %s 行　%s' % ('、'.join(str(i + 1) for i in k) or '跨行', s[:36]))
            if a[0] == 'restore':
                for i in k:
                    if i < lim:
                        nl[i] = ol[i]
                    else:
                        print('      这一行放不回去')
        if a[0] == 'restore' and apply and lim:
            out = '\n'.join(nl)
            open(p, 'w', encoding='utf-8', newline='').write(out.replace('\n', '\r\n') if crlf else out)
    print('合计少了', tot, '条', '（已放回）' if a[0] == 'restore' and apply else '')


if __name__ == '__main__':
    main()
