#!/usr/bin/env python3
# 规则之书成稿去八股那一轮的核对（12-03）：拿改后的成稿跟 HEAD 逐条比。
#   python -I -X utf8 底稿/规则之书/八股修/check.py [-v] [文件名前缀…]
# 核：标题和条数没变；别名、名词、相关、出处、剧透五栏一字没动；表格行数列数没变；改过的栏只减不增；
#     改后没有新冒出来的数；改后的字有多少是原文里没有的（四字串），多的列出来给人读；被删掉的带数的句子列出来。
import io
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
DONE = os.path.join(ROOT, '底稿', '规则之书', '成稿')
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
NL = chr(10)
KEEP = ('别名', '名词', '相关', '出处', '剧透')
NUM = re.compile(r'\d+(?:\.\d+)?%?|[零一二两三四五六七八九十百千万]{2,}')


def entries(s):
    out = []
    for blk in re.split(r'(?m)^(?=## )', s.replace(chr(13), '')):
        if not blk.startswith('## '):
            continue
        title, _, body = blk.partition(NL)
        f = {}
        cur = None
        for ln in body.split(NL):
            m = re.match(r'- (别名|一句话|怎么用|例子|剧透|名词|相关|出处)：(.*)$', ln)
            if m:
                cur = m.group(1)
                f[cur] = m.group(2)
            elif cur:
                f[cur] += NL + ln
        out.append((title[3:].strip(), {k: v.rstrip() for k, v in f.items()}))
    return out


def grams(t, n=4):
    t = re.sub(r'[\s，。、：；“”（）｜|\-:*`>#]', '', t)
    return set(t[i:i + n] for i in range(len(t) - n + 1))


def main():
    verbose = '-v' in sys.argv
    pre = [a for a in sys.argv[1:] if not a.startswith('-')]
    nfile = nent = nbad = 0
    cut = 0
    for fn in sorted(os.listdir(DONE)):
        if not fn.endswith('.md') or (pre and not fn.startswith(tuple(pre))):
            continue
        rel = '底稿/规则之书/成稿/' + fn
        new = io.open(os.path.join(DONE, fn), encoding='utf-8').read()
        try:
            old = subprocess.check_output(['git', 'show', 'HEAD:' + rel], cwd=ROOT).decode('utf-8')
        except Exception:
            continue
        if old.replace(chr(13), '') == new.replace(chr(13), ''):
            continue
        nfile += 1
        eo, en = entries(old), entries(new)
        if [t for t, _ in eo] != [t for t, _ in en]:
            print('✗ %s 标题或条数变了' % fn)
            nbad += 1
            continue
        for (t, a), (_, b) in zip(eo, en):
            if a == b:
                continue
            nent += 1
            bad, note = [], []
            for k in KEEP:
                if a.get(k) != b.get(k):
                    bad.append(k + '栏动了')
            for k in ('一句话', '怎么用', '例子'):
                x, y = a.get(k, ''), b.get(k, '')
                if x == y:
                    continue
                cut += len(x) - len(y)
                if len(y) > len(x) + 4:
                    bad.append('%s长了 %d 字' % (k, len(y) - len(x)))
                if x.count(NL + '|') != y.count(NL + '|') or [r.count('|') for r in x.split(NL) if r.startswith('|')] != [r.count('|') for r in y.split(NL) if r.startswith('|')]:
                    bad.append(k + '的表格行列变了')
                nn = set(NUM.findall(y)) - set(NUM.findall(x))
                if nn:
                    bad.append('%s多出数：%s' % (k, '、'.join(sorted(nn))))
                gy = grams(y)
                fresh = gy - grams(x)
                if gy and len(fresh) > max(12, 0.06 * len(gy)):
                    note.append('%s有 %d 个四字串是原文没有的（%d%%）' % (k, len(fresh), 100 * len(fresh) // len(gy)))
                # 被整句删掉、又带数的句子
                for sent in re.split(r'(?<=[。？])', x):
                    if NUM.search(sent) and sent.strip() and sent.strip() not in y and len(set(NUM.findall(sent)) - set(NUM.findall(y))) > 0:
                        note.append('%s少了数：%s｜%s' % (k, '、'.join(sorted(set(NUM.findall(sent)) - set(NUM.findall(y)))), sent.strip()[:60]))
            if bad:
                nbad += 1
                print('✗ %s｜%s｜%s' % (fn[:3], t, '；'.join(bad)))
            if note and (verbose or bad):
                for x in note:
                    print('  · %s｜%s｜%s' % (fn[:3], t, x))
    print('改了 %d 份、%d 条，不过 %d 条，一共减了 %d 字' % (nfile, nent, nbad, cut))


if __name__ == '__main__':
    main()
