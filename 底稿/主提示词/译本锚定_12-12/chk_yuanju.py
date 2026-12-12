#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""核 原句示范.md 里第二批（来处标着“指路单”的）：每一截都要能在本机语料里逐字找到。

用法（仓库根上）：python -I -X utf8 底稿/主提示词/译本锚定_12-12/chk_yuanju.py
核法：一段照“／”切成几截，去掉开头的“甲：乙：丙：”，两边都拿掉省略号、破折号、逗号、冒号和空白再比
（省略号统一过，四处破折号换过，所以标点不比，字要一个不差）；语料里 wiki 写的“他(她)”取“他”。
另查：全部原句里不许有破折号，省略号都是“……”，不许有月相字（卡面口径）。语料不进库，语料不在就只做后一项。"""
import io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CORPUS = ['语料/原神武器文本.md', '语料/原神圣遗物文本.md', '语料/原神书籍文本.md',
          '语料/原神魔神任务对白.md', '语料/原神委托任务对白.md']
DROP = re.compile(r'[…—，：:\s]')
MOON = ['新月', '满月', '残月', '月牙', '弦月', '月亮', '月光']   # 跟 tools/check_people_v7.py 的 MOON 一样


def norm(s):
    return DROP.sub('', s.replace('(她)', '').replace('（她）', ''))


def main():
    cur, src, rows = None, '', []
    for l in io.open(os.path.join(HERE, '原句示范.md'), encoding='utf8').read().split('\n'):
        if l.startswith('## '):
            cur, src = l[3:].strip(), ''
        elif cur and l.startswith('- 来处：'):
            src = l[len('- 来处：'):].strip()
        elif cur and l.startswith('>') and l[1:].strip():
            rows.append((cur, src, l[1:].strip()))
            src = ''
    bad = 0
    for tone, src, text in rows:
        if '——' in text or '—' in text:
            print('有破折号：', tone, src); bad += 1
        if '…' in text.replace('……', ''):
            print('省略号没统一：', tone, src); bad += 1
        moon = [w for w in MOON if w in text]
        if moon:
            print('有月相字：', tone, src, moon); bad += 1
    have = [p for p in CORPUS if os.path.exists(p)]
    new = [r for r in rows if '指路单' in r[1]]
    if len(have) < len(CORPUS):
        print('语料不全（%d/%d），逐字那一项没核' % (len(have), len(CORPUS)))
    else:
        big = norm(''.join(io.open(p, encoding='utf8').read() for p in have))
        for tone, src, text in new:
            for seg in text.split('／'):
                seg = re.sub(r'^[甲乙丙]：', '', seg.strip())
                if norm(seg) not in big:
                    print('语料里找不到：', tone, '｜', src, '｜', seg[:24]); bad += 1
    by = {}
    for tone, src, text in rows:
        a = by.setdefault(tone, [0, 0, 0])
        a[0] += 1; a[1] += len(text); a[2] += 1 if '指路单' in src else 0
    print('一共 %d 段（第二批 %d 段），%d 字' % (len(rows), len(new), sum(len(r[2]) for r in rows)))
    print('  '.join('%s %d段%d字' % (k, v[0], v[1]) for k, v in by.items()))
    print('有问题的 %d' % bad)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
