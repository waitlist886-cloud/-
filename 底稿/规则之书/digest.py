#!/usr/bin/env python3
# 12-03 规则之书·把笔记收成一张表，定条目单子用。
#   python -I -X utf8 底稿/规则之书/digest.py            写 笔记_总表.tsv（一条一行），印各文件夹几条、各档几条
#   python -I -X utf8 底稿/规则之书/digest.py titles     照文件夹印标题（档不是明面的在前头标出来）
#   python -I -X utf8 底稿/规则之书/digest.py show 词…   标题或别名里有这些词的，印整节笔记
# 列：序号、块、文件夹、纪、档、标题、一句、别名、要点字数、包名。
import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scan  # noqa: E402

NOTE = os.path.join(HERE, '笔记')
NL = chr(10)
TAB = chr(9)


def notes():
    """笔记里一节一个 dict：i、title、类、纪、档、一句、要点、剧透点、别名、相关、pack、raw"""
    out = []
    for fn in sorted(os.listdir(NOTE)):
        if not fn.endswith('.md'):
            continue
        s = open(os.path.join(NOTE, fn), encoding='utf-8').read()
        for blk in re.split(r'(?m)^(?=## #\d+｜)', s):
            m = re.match(r'## #(\d+)｜(.+)', blk)
            if not m:
                continue
            d = {'i': int(m.group(1)), 'title': m.group(2).strip(), 'pack': fn[:-3], 'raw': blk.strip()}
            for l in blk.split(NL)[1:]:
                mm = re.match(r'- (类|纪|档|一句|要点|剧透点|别名|相关)：(.*)', l.strip())
                if mm:
                    d[mm.group(1)] = mm.group(2).strip()
            out.append(d)
    return out


def main(a):
    ns = notes()
    src = {e['i']: e for e in scan.entries()}
    for d in ns:
        e = src.get(d['i'])
        d['folder'] = e['folder'] if e else '?'
        d['block'] = d['pack'][0]
    if a and a[0] == 'show':
        for d in ns:
            hay = d['title'] + '｜' + d.get('别名', '')
            if any(w in hay for w in a[1:]):
                print(d['raw'] + NL + '（%s，%s）' % (d['pack'], d['folder']) + NL)
        return
    if a and a[0] == 'titles':
        by = collections.OrderedDict()
        for d in ns:
            by.setdefault(d['folder'], []).append(d)
        for f, ds in by.items():
            print('【%s】%d 条' % (f, len(ds)))
            line = []
            for d in ds:
                t = d['title']
                t = re.sub(r'^[^｜]{0,14}·[^｜]{0,8}｜', '', t) if '｜' in t else t
                mark = {'明面': '', '剧透': '〔剧〕', '真相': '〔真〕', '不收': '〔不〕'}.get(d.get('档', ''), '〔？〕')
                line.append(mark + t)
            print('  ' + '、'.join(line))
        return
    with open(os.path.join(HERE, '笔记_总表.tsv'), 'w', encoding='utf-8', newline=NL) as w:
        w.write(TAB.join(['序号', '块', '文件夹', '纪', '档', '标题', '一句', '别名', '要点字数', '包名']) + NL)
        for d in ns:
            w.write(TAB.join(str(v).replace(TAB, ' ') for v in [
                d['i'], d['block'], d['folder'], d.get('纪', ''), d.get('档', ''), d['title'],
                d.get('一句', ''), d.get('别名', ''), len(d.get('要点', '')), d['pack']]) + NL)
    c = collections.Counter((d['block'], d.get('档', '？')) for d in ns)
    print('笔记 %d 节' % len(ns))
    for k in sorted(c):
        print('  %s %s %d' % (k[0], k[1], c[k]))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main(sys.argv[1:])
