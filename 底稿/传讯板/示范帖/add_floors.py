#!/usr/bin/env python3
# 12-12d 给五纪示范帖的楼补上楼号（规矩改成每一楼前头写楼号、同一帖接着数，示范不带楼号会把模型带回去）。
# 只动热帖那几行里“赞 踩 转”后头的楼：平常的帖最后一楼取热度的三成上下，肃穆的长帖取热度的一倍半，往前连着数。
# 已经带楼号的不再动，可以重跑。
#   python -I -X utf8 底稿/传讯板/示范帖/add_floors.py [--write]
import io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
write = '--write' in sys.argv
for era in ['moon', 'strife', 'bronze', 'pre', 'now']:
    p = os.path.join(HERE, era + '.md')
    raw = io.open(p, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in raw else '\n'
    out, mute, n = [], False, 0
    for line in raw.replace('\r\n', '\n').split('\n'):
        if line.startswith('§MOD｜千风原｜开板｜'):
            mute = line.rstrip().endswith('｜肃穆')
        if line.startswith('§MOD｜千风原｜热｜'):
            cells = line.split('｜')
            k = next(i for i, c in enumerate(cells) if re.match(r'赞 ?\d+ ?踩 ?\d+ ?转 ?\d+', c))
            floors = cells[k + 1:]
            heat = int(re.search(r'\d+', next(c for c in cells if c.startswith('热度'))).group(0))
            if floors and not any(re.match(r'\d+楼 ', f) for f in floors):
                last = max(len(floors), round(heat * (1.5 if mute else 0.3)))
                first = last - len(floors) + 1
                cells[k + 1:] = ['%d楼 %s' % (first + i, f) for i, f in enumerate(floors)]
                line = '｜'.join(cells)
                n += len(floors)
        out.append(line)
    new = '\n'.join(out).replace('\n', nl)
    print(era, '补了', n, '楼')
    if write and new != raw:
        io.open(p, 'w', encoding='utf-8', newline='').write(new)
